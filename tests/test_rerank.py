from __future__ import annotations

import http.client
import io
import json
import threading
import urllib.error

import pytest
from fakes import EMBEDDER, OPTIONS, FakeClient, FakeReranker, video

from channeltrans import ingest, openrouter, rerank, search
from channeltrans.db import connect


@pytest.fixture
def conn(tmp_path, monkeypatch):
    """Twelve one-passage videos about hawks; reranking covers the first five hits."""
    monkeypatch.setattr(search, "RERANK_DEPTH", 5)
    conn = connect(tmp_path / "t.db")
    client = FakeClient(
        {f"v{i}": video(f"v{i}", f"hawk number{i} " + "word " * i) for i in range(12)}
    )
    channel_id = ingest.discover(conn, client, "u")
    ingest.process_queue(conn, client, EMBEDDER, channel_id, OPTIONS, None)
    yield conn
    conn.close()


def _texts(conn, **kwargs) -> list[str]:
    return [h["text"].split()[1] for h in search.search_passages(conn, EMBEDDER, ["hawk"], **kwargs)]


# --- Reranking inside the search --------------------------------------------------------


def test_reranker_resorts_only_the_first_hits(conn):
    plain = _texts(conn, limit=12)
    reranker = FakeReranker({plain[4]: 2.0, plain[2]: 1.0, plain[9]: 2.0})
    hits = search.search_passages(conn, EMBEDDER, ["hawk"], limit=12, reranker=reranker)
    order = [h["text"].split()[1] for h in hits]
    # Best score first, equal scores in the fused order; the hit at position 9 lies
    # beyond the rerank depth and is neither sent to the model nor moved.
    assert order == [plain[4], plain[2], plain[0], plain[1], plain[3], *plain[5:]]
    assert [h["rerank_score"] for h in hits] == [2.0, 1.0, 0.0, 0.0, 0.0] + [None] * 7
    (queries, passages), = reranker.calls
    assert queries == ["hawk"]
    assert len(passages) == 5 and passages[0][0].startswith("Title v")


def test_pages_of_a_reranked_search_continue_the_same_ranking(conn):
    plain = _texts(conn, limit=12)
    reranker = FakeReranker({plain[4]: 2.0, plain[3]: 1.0})
    everything = _texts(conn, limit=12, reranker=reranker)
    pages = [_texts(conn, limit=3, offset=offset, reranker=reranker) for offset in (0, 3, 6, 9)]
    assert sum(pages, []) == everything
    # The model is asked for every page that starts inside the reranked part, always
    # about the same passages, and not at all for pages beyond it.
    assert len(reranker.calls) == 3
    assert len({json.dumps(call) for call in reranker.calls}) == 1


def test_search_without_reranker_reports_no_rerank_score(conn):
    assert {h["rerank_score"] for h in search.search_passages(conn, EMBEDDER, ["hawk"])} == {None}


def test_a_failing_reranker_fails_the_search(conn):
    class Broken(FakeReranker):
        def score(self, queries, passages):
            raise rerank.RerankError("down")

    with pytest.raises(rerank.RerankError):
        search.search_passages(conn, EMBEDDER, ["hawk"], reranker=Broken())


# --- Score cache -----------------------------------------------------------------------


class _Counting:
    """Returns a different score on every call, like the hosted model may."""

    identity = "counting"

    def __init__(self):
        self.requested: list[tuple[str, str]] = []

    def score(self, queries, passages):
        self.requested += passages
        return [float(len(self.requested) + index) for index in range(len(passages))]


def test_cache_returns_the_first_score_and_asks_only_for_new_passages(tmp_path):
    inner = _Counting()
    cached = rerank.CachedReranker(inner, tmp_path / "cache")
    first = cached.score(["q"], [("T", "a"), ("T", "b")])
    again = cached.score(["q"], [("T", "b"), ("T", "c"), ("T", "a")])
    assert [again[2], again[0]] == first
    assert inner.requested == [("T", "a"), ("T", "b"), ("T", "c")]
    # Other queries are another request; a second cache object reads the same file.
    cached.score(["q", "other"], [("T", "a")])
    assert len(inner.requested) == 4
    assert rerank.CachedReranker(_Counting(), tmp_path / "cache").score(["q"], [("T", "a")]) == first[:1]


def test_cache_keeps_scores_of_different_models_apart(tmp_path):
    one, other = _Counting(), _Counting()
    other.identity = "other"
    rerank.CachedReranker(one, tmp_path / "cache").score(["q"], [("T", "a")])
    rerank.CachedReranker(other, tmp_path / "cache").score(["q"], [("T", "a")])
    assert other.requested == [("T", "a")]


# --- Client of the Decisions API --------------------------------------------------------


def _answer(score: float) -> io.BytesIO:
    return io.BytesIO(json.dumps({"answers": {"relevance": {"type": "score", "score": score}}}).encode())


def test_client_sends_queries_title_and_text_and_reads_the_score(monkeypatch):
    sent = []

    def urlopen(request, timeout):
        sent.append(request)
        return _answer(1.5)

    monkeypatch.setattr(openrouter.urllib.request, "urlopen", urlopen)
    scores = rerank.DecisionsReranker("secret").score(["why weigh", "Warum wiegen"], [("Title", "text")])
    assert scores == [1.5]
    body = json.loads(sent[0].data)
    assert body["model"] == rerank.MODEL
    assert body["state"] == [
        "Search queries:\n- why weigh\n- Warum wiegen", "Video title: Title", "Transcript passage: text",
    ]
    assert body["questions"]["relevance"]["type"] == "score"
    assert sent[0].get_header("Authorization") == "Bearer secret"


def test_client_retries_once_and_reports_failures(monkeypatch):
    outcomes: list = []

    def urlopen(request, timeout):
        outcome = outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    def http_error(code: int) -> urllib.error.HTTPError:
        return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(b"details"))

    monkeypatch.setattr(openrouter.urllib.request, "urlopen", urlopen)
    client = rerank.DecisionsReranker("secret")

    outcomes[:] = [http_error(503), _answer(2.0)]
    assert client.score(["q"], [("T", "a")]) == [2.0]

    outcomes[:] = [TimeoutError(), urllib.error.URLError("no route")]
    with pytest.raises(rerank.RerankError, match="could not be reached"):
        client.score(["q"], [("T", "a")])

    outcomes[:] = [http_error(401)]  # not retried: the second answer is never asked for
    with pytest.raises(rerank.RerankError, match="HTTP 401: details"):
        client.score(["q"], [("T", "a")])
    assert outcomes == []

    outcomes[:] = [io.BytesIO(b'{"answers": {}}')]
    with pytest.raises(rerank.RerankError, match="Unexpected answer"):
        client.score(["q"], [("T", "a")])

    # A connection that breaks while the answer is read is retried like one never made.
    outcomes[:] = [http.client.IncompleteRead(b""), ConnectionResetError()]
    with pytest.raises(rerank.RerankError, match="could not be reached"):
        client.score(["q"], [("T", "a")])


def test_client_gives_up_at_the_deadline_and_on_the_first_failure(monkeypatch):
    release = threading.Event()
    started = []

    def urlopen(request, timeout):
        started.append(request)
        if len(started) == 1:
            raise urllib.error.HTTPError("u", 401, "x", {}, io.BytesIO(b"no"))
        release.wait(5)
        return _answer(1.0)

    monkeypatch.setattr(openrouter.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(rerank, "_PARALLEL_REQUESTS", 2)
    client = rerank.DecisionsReranker("secret")
    # The failure ends the search at once: the hanging request is not waited for and
    # the queued ones are never sent.
    with pytest.raises(rerank.RerankError, match="HTTP 401"):
        client.score(["q"], [("T", str(i)) for i in range(6)])
    assert len(started) <= 3

    started[:] = [None]  # no failure this time: every request hangs
    monkeypatch.setattr(rerank, "_DEADLINE_S", 0.05)
    with pytest.raises(rerank.RerankError, match="did not answer within"):
        client.score(["q"], [("T", "a")])
    release.set()


def test_an_unusable_cache_is_reported_as_a_rerank_error(tmp_path):
    (tmp_path / "cache").mkdir()  # a directory where the cache file should be
    with pytest.raises(rerank.RerankError, match="score cache"):
        rerank.CachedReranker(_Counting(), tmp_path / "cache").score(["q"], [("T", "a")])


def test_reranking_requires_an_api_key(tmp_path, monkeypatch):
    monkeypatch.delenv(openrouter.API_KEY_ENV, raising=False)
    with pytest.raises(rerank.RerankError, match=openrouter.API_KEY_ENV):
        rerank.from_environment(tmp_path / "t.db")
    monkeypatch.setenv(openrouter.API_KEY_ENV, "secret")
    assert isinstance(rerank.from_environment(tmp_path / "t.db"), rerank.CachedReranker)
