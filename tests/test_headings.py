from __future__ import annotations

import io
import json

import pytest
from fakes import EMBEDDER, OPTIONS, FakeClient, FakeHeadliner, video

from channeltrans import headings, ingest, openrouter, search
from channeltrans.db import connect
from channeltrans.headings import Excerpt
from channeltrans.transcript import PASSAGE_TARGET_CHARS


def _passage(word: str) -> str:
    """A line long enough to be a passage of its own."""
    return " ".join([word] * (PASSAGE_TARGET_CHARS // (len(word) + 1) + 1))


@pytest.fixture
def conn(tmp_path):
    conn = connect(tmp_path / "t.db")
    yield conn
    conn.close()


def _sync(conn, videos, headliner):
    client = FakeClient(videos)
    channel_id = ingest.discover(conn, client, "u")
    ingest.process_queue(conn, client, EMBEDDER, channel_id, OPTIONS, headliner)


def _headings(conn) -> dict[str, str | None]:
    return {
        row[0].split()[0]: row[1] for row in conn.execute("SELECT text, heading FROM passages")
    }


TALK = {"talk": video("talk", _passage("hooding"), _passage("moulting"), _passage("weighing"))}


def test_a_database_has_no_headings_until_reindex_switches_them_on(conn):
    _sync(conn, TALK, headings.for_database(conn))
    assert headings.for_database(conn) is None
    assert set(_headings(conn).values()) == {None}
    assert search.search_passages(conn, EMBEDDER, ["hooding"])[0]["heading"] is None

    headliner = FakeHeadliner()
    ingest.reindex(conn, EMBEDDER, headliner)
    assert headings.enabled_identity(conn) == "fake-headliner"
    assert _headings(conn) == {
        "hooding": "HOODING headingword",
        "moulting": "MOULTING headingword",
        "weighing": "WEIGHING headingword",
    }
    # The model saw each passage with its video title and its neighbours.
    assert headliner.excerpts[1] == Excerpt(
        "Title talk", _passage("moulting"), _passage("hooding"), _passage("weighing")
    )
    assert (headliner.excerpts[0].before, headliner.excerpts[2].after) == (None, None)


def test_headings_are_embedded_but_never_count_as_spoken_text(conn):
    _sync(conn, TALK, None)
    ingest.reindex(conn, EMBEDDER, FakeHeadliner())
    # "headingword" occurs only in headings: found by meaning, not as text, and it is
    # no mention and no spelling of anything said.
    hits = search.search_passages(conn, EMBEDDER, ["headingword"], match="any")
    assert len(hits) == 3
    assert {hit["text_match"] for hit in hits} == {False}
    assert all(hit["semantic_similarity"] > 0 for hit in hits)
    assert hits[0]["heading"].endswith("headingword")
    assert search.find_mentions(conn, ["headingword"])["total_passages"] == 0
    vocabulary = {row[0] for row in conn.execute("SELECT term FROM passages_vocabulary")}
    assert "hooding" in vocabulary and "headingword" not in vocabulary


def test_reindex_reuses_headings_and_can_remove_them(conn):
    _sync(conn, TALK, None)
    first = FakeHeadliner()
    ingest.reindex(conn, EMBEDDER, first)
    again = FakeHeadliner()
    ingest.reindex(conn, EMBEDDER, again)
    assert again.excerpts == []  # same passages, same headliner: nothing is asked again
    assert _headings(conn)["hooding"] == "HOODING headingword"

    ingest.reindex(conn, EMBEDDER, None)
    assert headings.enabled_identity(conn) is None
    assert set(_headings(conn).values()) == {None}
    assert search.search_passages(conn, EMBEDDER, ["headingword"], match="any")[0][
        "semantic_similarity"
    ] == 0


def test_sync_heads_new_passages_and_never_embeds_one_without_its_heading(conn, monkeypatch):
    ingest.reindex(conn, EMBEDDER, FakeHeadliner())  # empty database, headings on
    monkeypatch.setenv(openrouter.API_KEY_ENV, "secret")
    monkeypatch.setattr(headings.OpenRouterHeadliner, "identity", "fake-headliner")
    assert isinstance(headings.for_database(conn), headings.OpenRouterHeadliner)

    class Failing(FakeHeadliner):
        def headings(self, excerpts):
            raise headings.HeadingError("down")

    with pytest.raises(headings.HeadingError):
        _sync(conn, TALK, Failing())
    counts = "SELECT (SELECT count(*) FROM passages), (SELECT count(*) FROM passage_vectors)"
    assert tuple(conn.execute(counts).fetchone()) == (3, 0)

    _sync(conn, TALK, FakeHeadliner())  # the next run catches up
    assert tuple(conn.execute(counts).fetchone()) == (3, 3)
    assert None not in _headings(conn).values()


def test_a_database_refuses_another_headliner_and_a_missing_key(conn, monkeypatch):
    ingest.reindex(conn, EMBEDDER, FakeHeadliner())
    monkeypatch.delenv(openrouter.API_KEY_ENV, raising=False)
    with pytest.raises(headings.HeadingError, match=openrouter.API_KEY_ENV):
        headings.for_database(conn)
    monkeypatch.setenv(openrouter.API_KEY_ENV, "secret")
    with pytest.raises(headings.HeadingError, match="reindex --headings on"):
        headings.for_database(conn)


# --- Client of the heading model ----------------------------------------------------------


def _completion(content: str) -> io.BytesIO:
    return io.BytesIO(json.dumps({"choices": [{"message": {"content": content}}]}).encode())


def test_client_sends_one_passage_with_its_context_and_reads_the_heading(monkeypatch):
    sent = []

    def urlopen(request, timeout):
        sent.append(json.loads(request.data))
        return _completion('{"heading": "  Hooding a\\n falcon "}')

    monkeypatch.setattr(openrouter.urllib.request, "urlopen", urlopen)
    headliner = headings.OpenRouterHeadliner("secret")
    assert headliner.headings([Excerpt("Title", "the text", "before it", None)]) == [
        "Hooding a falcon"
    ]
    assert sent[0]["model"] == headings.MODEL
    assert sent[0]["messages"][1]["content"] == (
        "Video title: Title\n\nThe passage before it (context only):\nbefore it\n\n"
        "The passage to write the heading for:\nthe text"
    )


def test_client_reports_unusable_answers(monkeypatch):
    outcomes: list = []
    monkeypatch.setattr(
        openrouter.urllib.request, "urlopen", lambda request, timeout: outcomes.pop(0)
    )
    headliner = headings.OpenRouterHeadliner("secret")
    for content in ('{"heading": " "}', "not json", '{"title": "x"}'):
        outcomes[:] = [_completion(content)]
        with pytest.raises(headings.HeadingError, match="Unexpected answer"):
            headliner.headings([Excerpt("Title", "text", None, None)])
