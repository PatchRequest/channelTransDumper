from __future__ import annotations

import io
import json

import pytest
from fakes import EMBEDDER, OPTIONS, FakeClient, video

from channeltrans import ingest, librarian, openrouter, search
from channeltrans.db import connect
from channeltrans.librarian import Reply, ToolCall


@pytest.fixture
def conn(tmp_path):
    conn = connect(tmp_path / "t.db")
    client = FakeClient(
        {
            "a": video("a", "my kestrel flies at 110 grams", "in cold weather 105 grams"),
            "b": video("b", "the goshawk moults in summer"),
        }
    )
    channel_id = ingest.discover(conn, client, "u")
    ingest.process_queue(conn, client, EMBEDDER, channel_id, OPTIONS, None)
    yield conn
    conn.close()


class ScriptedChat:
    """Plays the model: each entry is the tool calls of one reply, or a report."""

    def __init__(self, *script: list[tuple[str, dict]] | dict | str, context_tokens: int = 100):
        self.script = list(script)
        self.requests: list[tuple[list[dict], bool]] = []
        self.timeouts: list[float] = []
        self.context_tokens = context_tokens

    def reply(self, messages, *, tools, timeout_s):
        self.requests.append((json.loads(json.dumps(messages)), tools))
        self.timeouts.append(timeout_s)
        step = self.script.pop(0)
        if isinstance(step, list):
            calls = [
                ToolCall(f"call{len(self.requests)}-{index}", name, json.dumps(arguments))
                for index, (name, arguments) in enumerate(step)
            ]
            return Reply({"role": "assistant", "tool_calls": "…"}, calls, None, self.context_tokens)
        text = step if isinstance(step, str) else json.dumps(step)
        return Reply({"role": "assistant", "content": text}, [], text, self.context_tokens)


def _passage_id(conn, word: str) -> int:
    return conn.execute("SELECT id FROM passages WHERE text LIKE ?", (f"%{word}%",)).fetchone()[0]


def _report(*findings: tuple[str, int, str]) -> dict:
    return {
        "summary": "Summary.",
        "findings": [
            {"statement": statement, "passage_id": passage_id, "quote": quote}
            for statement, passage_id, quote in findings
        ],
        "gaps": "Nothing on females.",
    }


def test_research_runs_the_searches_and_ties_findings_to_their_passages(conn):
    kestrel = _passage_id(conn, "kestrel")
    chat = ScriptedChat(
        [("search_transcripts", {"queries": ["kestrel weight"], "match": "any"})],
        _report(("Flies at 110 g.", kestrel, "kestrel flies at   110 grams")),
    )
    result = librarian.research(conn, EMBEDDER, chat, "What weight does a kestrel fly at?")

    assert result["summary"] == "Summary." and result["gaps"] == "Nothing on females."
    assert result["findings"] == [
        {
            "statement": "Flies at 110 g.",
            "quote": "kestrel flies at   110 grams",
            "passage_id": kestrel,
            "video_id": "a",
            "video_title": "Title a",
            "channel": "Falconer",
            "upload_date": "2026-01-02",
            "start": "0:00:00",
            "url": "https://www.youtube.com/watch?v=a&t=0s",
        }
    ]
    assert result["discarded_findings"] == 0
    assert result["searches"] == [
        {"tool": "search_transcripts", "queries": ["kestrel weight"], "match": "any"}
    ]
    # The model saw the question with the channels, then the hits of its search.
    first, second = (messages for messages, _ in chat.requests)
    assert "What weight does a kestrel fly at?" in first[1]["content"]
    assert '"languages": {"en": 2}' in first[1]["content"]
    hits = json.loads(second[-1]["content"])
    assert second[-1]["tool_call_id"] == "call1-0"
    assert hits[0]["passage_id"] == kestrel and "110 grams" in hits[0]["text"]


def test_findings_whose_quote_is_not_in_the_cited_passage_are_discarded(conn):
    kestrel, goshawk = _passage_id(conn, "kestrel"), _passage_id(conn, "goshawk")
    chat = ScriptedChat(
        _report(
            ("Right.", kestrel, "in cold weather 105 grams"),
            ("Reworded quote.", kestrel, "My kestrel flies at 110 grams."),
            ("Quote of another passage.", goshawk, "my kestrel flies at 110 grams"),
            ("Unknown passage.", 9999, "my kestrel flies at 110 grams"),
            ("Empty quote.", kestrel, " "),
        )
    )
    result = librarian.research(conn, EMBEDDER, chat, "question")
    assert [f["statement"] for f in result["findings"]] == ["Right."]
    assert result["discarded_findings"] == 4


def test_every_tool_reaches_its_search_and_errors_go_back_to_the_model(conn):
    kestrel = _passage_id(conn, "kestrel")
    chat = ScriptedChat(
        [
            ("find_mentions", {"terms": ["kestrel"]}),
            ("suggest_spellings", {"term": "kestrel"}),
            ("get_passage_context", {"passage_id": kestrel}),
            ("find_similar_passages", {"passage_id": kestrel}),
            ("search_transcripts", {"queries": []}),
            ("search_transcripts", {"query": "wrong argument name"}),
            ("read_everything", {}),
        ],
        _report(),
    )
    result = librarian.research(conn, EMBEDDER, chat, "question")
    results = [json.loads(m["content"]) for m in chat.requests[1][0] if m["role"] == "tool"]
    assert results[0]["total_passages"] == 1
    assert "suggestions" in results[1]
    assert [p["passage_id"] for p in results[2]] == [kestrel]
    assert [p["video_title"] for p in results[3]] == ["Title b"]
    assert all("error" in result for result in results[4:])
    # Only the calls that ran are listed as searches.
    assert [s["tool"] for s in result["searches"]] == [
        "find_mentions", "suggest_spellings", "get_passage_context", "find_similar_passages",
    ]


def test_channel_restricts_the_research(conn):
    with pytest.raises(search.QueryError, match="not found"):
        librarian.research(conn, EMBEDDER, ScriptedChat(), "question", channel="@nobody")
    chat = ScriptedChat([("search_transcripts", {"queries": ["kestrel"]})], _report())
    librarian.research(conn, EMBEDDER, chat, "question", channel="@falconer")
    assert json.loads(chat.requests[1][0][-1]["content"])


def test_the_model_must_report_when_its_budget_is_used_up(conn, monkeypatch):
    search_call = [("search_transcripts", {"queries": ["kestrel"]})]

    monkeypatch.setattr(librarian, "MAX_ROUNDS", 2)
    chat = ScriptedChat(search_call, search_call, _report())
    librarian.research(conn, EMBEDDER, chat, "question")
    assert [tools for _, tools in chat.requests] == [True, True, False]
    assert chat.requests[2][0][-1] == {"role": "user", "content": librarian._REPORT_NOW}

    # Too little time left for another round after the first. Each request may take
    # what is left of the time; the forced report has its own allowance.
    ticks = iter([0.0, 10.0, librarian.DEADLINE_S - 5.0])
    chat = ScriptedChat(search_call, _report())
    librarian.research(conn, EMBEDDER, chat, "question", clock=lambda: next(ticks))
    assert [tools for _, tools in chat.requests] == [True, False]
    assert chat.timeouts == [librarian.DEADLINE_S - 10.0, librarian._REPORT_TIMEOUT_S]

    # The conversation has grown too large.
    chat = ScriptedChat(search_call, _report(), context_tokens=librarian.MAX_CONTEXT_TOKENS)
    librarian.research(conn, EMBEDDER, chat, "question")
    assert [tools for _, tools in chat.requests] == [True, False]


def test_an_unusable_report_and_an_empty_question_are_errors(conn):
    with pytest.raises(librarian.LibrarianError, match="agreed form"):
        librarian.research(conn, EMBEDDER, ScriptedChat("I could not find anything."), "question")
    with pytest.raises(librarian.LibrarianError, match="agreed form"):
        librarian.research(conn, EMBEDDER, ScriptedChat({"summary": "x"}), "question")
    with pytest.raises(search.QueryError, match="empty"):
        librarian.research(conn, EMBEDDER, ScriptedChat(), "  ")


# --- Client of the chat model ------------------------------------------------------------


def _completion(message: dict, finish_reason: str = "stop") -> io.BytesIO:
    answer = {
        "choices": [{"message": message, "finish_reason": finish_reason}],
        "usage": {"prompt_tokens": 1234},
    }
    return io.BytesIO(json.dumps(answer).encode())


def test_chat_client_sends_tools_and_report_format_and_reads_tool_calls(monkeypatch):
    sent = []
    message = {
        "role": "assistant",
        "content": None,
        "reasoning_details": [{"kept": "as is"}],
        "tool_calls": [
            {"id": "c1", "function": {"name": "search_transcripts", "arguments": '{"queries": ["x"]}'}}
        ],
    }

    def urlopen(request, timeout):
        sent.append(json.loads(request.data))
        return _completion(message)

    monkeypatch.setattr(openrouter.urllib.request, "urlopen", urlopen)
    chat = librarian.OpenRouterChat("secret")
    reply = chat.reply([{"role": "user", "content": "q"}], tools=True, timeout_s=5)
    assert reply.message == message
    assert reply.tool_calls == [ToolCall("c1", "search_transcripts", '{"queries": ["x"]}')]
    assert reply.context_tokens == 1234
    assert sent[0]["model"] == librarian.MODEL and sent[0]["tool_choice"] == "auto"
    assert {tool["function"]["name"] for tool in sent[0]["tools"]} == {
        "search_transcripts", "find_mentions", "suggest_spellings", "get_passage_context",
        "find_similar_passages",
    }
    assert sent[0]["response_format"]["json_schema"]["schema"]["required"] == [
        "summary", "findings", "gaps",
    ]

    chat.reply([{"role": "user", "content": "q"}], tools=False, timeout_s=5)
    assert sent[1]["tool_choice"] == "none"


def test_chat_client_reports_failures_as_librarian_errors(monkeypatch):
    outcomes: list = []
    monkeypatch.setattr(
        openrouter.urllib.request, "urlopen", lambda request, timeout: outcomes.pop(0)
    )
    chat = librarian.OpenRouterChat("secret")

    outcomes[:] = [_completion({"role": "assistant", "content": "{"}, finish_reason="length")]
    with pytest.raises(librarian.LibrarianError, match="cut off"):
        chat.reply([], tools=True, timeout_s=5)

    outcomes[:] = [io.BytesIO(b'{"choices": []}')]
    with pytest.raises(librarian.LibrarianError, match="Unexpected answer"):
        chat.reply([], tools=True, timeout_s=5)


def test_the_librarian_requires_an_api_key(monkeypatch):
    monkeypatch.delenv(openrouter.API_KEY_ENV, raising=False)
    with pytest.raises(librarian.LibrarianError, match=openrouter.API_KEY_ENV):
        librarian.from_environment()
