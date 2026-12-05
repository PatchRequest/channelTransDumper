"""The librarian: a hosted model that researches a question in the transcripts.

An agent asking the librarian gets back the statements the transcripts make on its
question, each with a verbatim quote and its source, instead of reading the passages
itself. The librarian works with the same searches the agent could run (search.py,
spelling.py); every quote is checked against the passage it cites before it is returned.

Optional, like reranking: the question and every passage the librarian reads are sent
to OpenRouter.
"""

from __future__ import annotations

import json
import sqlite3
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol

from . import openrouter, search, spelling
from .embedding import Embedder
from .rerank import Reranker

MODEL = "anthropic/claude-haiku-5.5"
EFFORT = "medium"  # how much the model reasons between its searches
# Rounds of searches the model may run before it must report.
MAX_ROUNDS = 15
# Time for the rounds of searches. A request to the model is cut off when this time is
# up, and no round is started with less than _MIN_ROUND_S of it left.
DEADLINE_S = 240
_MIN_ROUND_S = 30
# Time for the report when the librarian had to be stopped (budget used up).
_REPORT_TIMEOUT_S = 120
# Once a request has grown to this many tokens the librarian must report.
MAX_CONTEXT_TOKENS = 150_000
_MAX_ANSWER_TOKENS = 32_000
# Hits per search call: enough to judge a page, small enough to read many pages.
_SEARCH_LIMIT = 20

_INSTRUCTIONS = """\
You are the librarian of an archive of YouTube video transcripts. A researcher asks \
you a question. You search the archive with your tools and report what the transcripts \
say about it, so that the researcher does not have to read the passages.

The archive
- A passage is about one minute of speech with its video and timestamp. Most \
transcripts are automatic captions: unpunctuated, with misheard words and misspelled names.
- search_transcripts is a hybrid search (full text plus meaning). It finds clearly more \
when the queries are in the language of the transcripts, so translate the question. \
Pass several wordings in one call, and for broad questions add a short keyword query.
- For questions about a named thing (a species, person, place, product), call \
suggest_spellings for its distinctive word and then find_mentions with the name and the \
suggested spellings that really mean it. find_mentions is exhaustive; read the passages \
it lists with get_passage_context.
- get_passage_context shows the passages around a hit when a statement is cut off.
- find_similar_passages lists the passages closest in meaning to one you found: the \
same subject elsewhere in its video and in other videos, also in other words.

How thorough to be
- A specific question needs the passages that answer it: usually one to three searches. \
Check a second wording before you conclude that the archive does not answer it.
- A question for everything on a topic, or for all statements of a kind, needs breadth, \
and the first page of one search holds only a small part of it. Split the topic into \
its aspects and search each one, several searches per round. Read on with offset as \
long as a page still brings relevant passages. Call find_similar_passages on the best \
hits to reach passages your wordings miss. Expect five to ten rounds.
- Stop when further searching brings nothing new.

The report
- findings: every distinct statement of the transcripts that bears on the question. \
Each finding has the statement in your own words (specific: numbers, names, \
conditions), the id of the passage that makes it, and a quote from \
that passage that carries the statement. Copy the quote character for character from \
the passage text, caption errors included, one to three sentences long. A quote that is \
not found in the passage is discarded together with its finding.
- The same statement made in several videos is one finding per video only if the \
researcher gains from knowing it was repeated; otherwise report it once.
- summary: the answer to the question in a few sentences, drawn only from the findings.
- gaps: what the question asks for that the archive did not yield, contradictions \
between passages, and what you did not check.
- Write statements, summary and gaps in the language of the question; quotes stay as \
they are in the passage.
- Report only what the passages say. Do not add knowledge of your own. If the archive \
does not answer the question, say so in gaps and leave findings empty.\
"""

_REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "statement": {"type": "string"},
                    "passage_id": {"type": "integer"},
                    "quote": {"type": "string"},
                },
                "required": ["statement", "passage_id", "quote"],
                "additionalProperties": False,
            },
        },
        "gaps": {"type": "string"},
    },
    "required": ["summary", "findings", "gaps"],
    "additionalProperties": False,
}

_REPORT_NOW = (
    "The research budget is used up. Write the report now from what you have read; "
    "name in gaps what you could not check."
)


class LibrarianError(Exception):
    """The librarian is not configured or its model did not deliver a report."""


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: str  # JSON as the model wrote it


@dataclass(frozen=True)
class Reply:
    message: dict[str, Any]  # the assistant message, to be sent back unchanged
    tool_calls: list[ToolCall]
    text: str | None
    context_tokens: int  # size of the request that produced this reply


class ChatModel(Protocol):
    def reply(self, messages: list[dict[str, Any]], *, tools: bool, timeout_s: float) -> Reply:
        """The model's next message: tool calls, or (always when ``tools`` is false)
        the report as JSON text. Gives up after ``timeout_s`` seconds."""


def _tool(name: str, description: str, properties: dict[str, Any], required: list[str]) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False,
            },
        },
    }


_STRINGS = {"type": "array", "items": {"type": "string"}}
_DATE = {"type": "string", "description": "ISO date, e.g. 2024-01-31"}
_TOOLS = [
    _tool(
        "search_transcripts",
        f"Hybrid search; returns {_SEARCH_LIMIT} passages per call, best first. Passages "
        "repeating speech of a better hit are folded into it (repeated_in).",
        {
            "queries": _STRINGS | {
                "description": f"1–{search.MAX_QUERIES} wordings of one request, in the "
                'language of the transcripts. Full text: "…" is an exact phrase, word* a prefix.'
            },
            "match": {
                "type": "string",
                "enum": ["all", "any"],
                "description": "Full-text part: every term must occur (default) or one is enough.",
            },
            "offset": {"type": "integer", "description": "Skip this many hits (next pages)."},
            "since": _DATE,
            "until": _DATE,
        },
        ["queries"],
    ),
    _tool(
        "find_mentions",
        "Every passage naming one of the terms, grouped by video (most mentions first). "
        "Exhaustive; returns passage ids and timestamps, not texts.",
        {
            "terms": _STRINGS | {"description": f"Up to {search.MAX_TERMS} names or spellings."},
            "offset": {"type": "integer", "description": "Skip this many videos."},
            "since": _DATE,
            "until": _DATE,
        },
        ["terms"],
    ),
    _tool(
        "suggest_spellings",
        "Spellings close to a term that occur in the transcripts, each with an example. "
        "Many are other words that merely sound alike; judge by the example.",
        {"term": {"type": "string", "description": "One distinctive word, at least 5 letters."}},
        ["term"],
    ),
    _tool(
        "find_similar_passages",
        "The passages closest in meaning to a passage, most similar first, without its "
        "repetitions and direct neighbours.",
        {"passage_id": {"type": "integer"}},
        ["passage_id"],
    ),
    _tool(
        "get_passage_context",
        "A passage with the passages before and after it in the same video.",
        {
            "passage_id": {"type": "integer"},
            "before": {"type": "integer", "description": "Default 1."},
            "after": {"type": "integer", "description": "Default 1."},
        },
        ["passage_id"],
    ),
]


class OpenRouterChat:
    """The librarian's model, through OpenRouter's chat completions."""

    def __init__(self, api_key: str, model: str = MODEL, effort: str = EFFORT) -> None:
        self._api_key = api_key
        self._model = model
        self._effort = effort

    def reply(self, messages: list[dict[str, Any]], *, tools: bool, timeout_s: float) -> Reply:
        body = {
            "model": self._model,
            "messages": messages,
            "tools": _TOOLS,
            "tool_choice": "auto" if tools else "none",
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "report", "strict": True, "schema": _REPORT_SCHEMA},
            },
            "reasoning": {"effort": self._effort},
            "max_tokens": _MAX_ANSWER_TOKENS,
        }
        try:
            answer = openrouter.post(
                # One retry; the two attempts share the time allowed.
                "v1/chat/completions", body, self._api_key,
                timeout_s=timeout_s / 2, retry_pauses_s=(0.0,),
            )
            choice = answer["choices"][0]
            message = choice["message"]
            calls = [
                ToolCall(call["id"], call["function"]["name"], call["function"]["arguments"])
                for call in message.get("tool_calls") or []
            ]
            context_tokens = int(answer["usage"]["prompt_tokens"])
        except openrouter.OpenRouterError as exc:
            raise LibrarianError(str(exc)) from exc
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise LibrarianError(f"Unexpected answer of the librarian's model: {exc!r}") from exc
        if choice.get("finish_reason") == "length":
            raise LibrarianError("The librarian's answer was cut off at its length limit.")
        return Reply(message, calls, message.get("content"), context_tokens)


def from_environment() -> ChatModel:
    """The librarian's model, with its API key taken from the environment."""
    try:
        return OpenRouterChat(openrouter.api_key())
    except openrouter.OpenRouterError as exc:
        raise LibrarianError(str(exc)) from exc


def research(
    conn: sqlite3.Connection,
    embedder: Embedder,
    chat: ChatModel,
    question: str,
    *,
    channel: str | None = None,
    reranker: Reranker | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> dict[str, Any]:
    """Research a question in the transcripts and report the findings.

    Returns ``summary``, ``findings`` (statement, verbatim ``quote`` and its passage with
    video, timestamp and link), ``gaps``, the ``searches`` that were run and
    ``discarded_findings``: how many findings the model reported with a quote that is
    not in the cited passage. ``channel`` restricts all searches to one channel.
    """
    if not question.strip():
        raise search.QueryError("The question is empty.")
    scope = search.resolve_scope(conn, channel)  # fails early for an unknown channel
    channels = [
        {"channel": c["title"], "transcripts": c["done"], "languages": c["transcript_languages"]}
        for c in search.channel_stats(conn)
        if scope.channel_id in (None, c["id"])
    ]
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": _INSTRUCTIONS},
        {
            "role": "user",
            "content": f"Channels in the archive: {json.dumps(channels, ensure_ascii=False)}\n\n"
            f"Question: {question.strip()}",
        },
    ]
    desk = _Desk(conn, embedder, channel, reranker)
    deadline = clock() + DEADLINE_S
    searches: list[dict[str, Any]] = []
    for _ in range(MAX_ROUNDS):
        reply = chat.reply(messages, tools=True, timeout_s=deadline - clock())
        messages.append(reply.message)
        if not reply.tool_calls:
            return _report(conn, reply.text, searches)
        for call in reply.tool_calls:
            result = desk.run(call, searches)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )
        if (
            deadline - clock() < _MIN_ROUND_S
            or reply.context_tokens >= MAX_CONTEXT_TOKENS
        ):
            break
    messages.append({"role": "user", "content": _REPORT_NOW})
    reply = chat.reply(messages, tools=False, timeout_s=_REPORT_TIMEOUT_S)
    return _report(conn, reply.text, searches)


class _Desk:
    """Runs the librarian's tool calls on the database; results are trimmed to what the
    model needs to read."""

    def __init__(
        self,
        conn: sqlite3.Connection,
        embedder: Embedder,
        channel: str | None,
        reranker: Reranker | None,
    ) -> None:
        self._conn = conn
        self._embedder = embedder
        self._channel = channel
        self._reranker = reranker

    def run(self, call: ToolCall, searches: list[dict[str, Any]]) -> Any:
        """The tool's result, or an ``error`` the model can react to."""
        handler = {
            "search_transcripts": self._search,
            "find_mentions": self._mentions,
            "suggest_spellings": self._spellings,
            "get_passage_context": self._context,
            "find_similar_passages": self._similar,
        }.get(call.name)
        if handler is None:
            return {"error": f"Unknown tool {call.name!r}."}
        try:
            arguments = json.loads(call.arguments)
            if not isinstance(arguments, dict):
                raise ValueError("The arguments must be a JSON object.")
            _check_arguments(call.name, arguments)
        except ValueError as exc:  # invalid JSON, or arguments the tool does not declare
            return {"error": str(exc)}
        try:
            result = handler(**arguments)
        except search.QueryError as exc:  # a request the search rejects, e.g. no search terms
            return {"error": str(exc)}
        searches.append({"tool": call.name} | arguments)
        return result

    def _search(
        self,
        queries: list[str],
        match: search.Match = "all",
        offset: int = 0,
        since: str | None = None,
        until: str | None = None,
    ) -> list[dict[str, Any]]:
        hits = search.search_passages(
            self._conn, self._embedder, queries, channel=self._channel, since=since,
            until=until, match=match, limit=_SEARCH_LIMIT, offset=offset,
            reranker=self._reranker,
        )
        return [
            _shown(hit) | {"repeated_in": [d["video_title"] for d in hit["duplicates"]]}
            for hit in hits
        ]

    def _mentions(
        self,
        terms: list[str],
        offset: int = 0,
        since: str | None = None,
        until: str | None = None,
    ) -> dict[str, Any]:
        return search.find_mentions(
            self._conn, terms, channel=self._channel, since=since, until=until,
            limit=_SEARCH_LIMIT, offset=offset,
        )

    def _spellings(self, term: str) -> dict[str, Any]:
        return spelling.suggest_spellings(self._conn, term, channel=self._channel)

    def _similar(self, passage_id: int) -> list[dict[str, Any]]:
        return [
            _shown(passage)
            for passage in search.similar_passages(self._conn, passage_id, channel=self._channel)
        ]

    def _context(self, passage_id: int, before: int = 1, after: int = 1) -> list[dict[str, Any]]:
        return [
            _shown(passage)
            for passage in search.passage_context(
                self._conn, passage_id, before=min(before, 5), after=min(after, 5)
            )
        ]


def _check_arguments(name: str, arguments: dict[str, Any]) -> None:
    """Reject arguments that do not match the tool's declared parameters."""
    schema = next(t["function"]["parameters"] for t in _TOOLS if t["function"]["name"] == name)
    for key in schema["required"]:
        if key not in arguments:
            raise ValueError(f"Missing argument {key!r}.")
    for key, value in arguments.items():
        declared = schema["properties"].get(key)
        if declared is None:
            raise ValueError(f"Unknown argument {key!r}.")
        if declared["type"] == "array":
            valid = isinstance(value, list) and all(isinstance(item, str) for item in value)
        elif declared["type"] == "integer":
            valid = isinstance(value, int) and not isinstance(value, bool)
        else:
            valid = isinstance(value, str) and value in declared.get("enum", [value])
        if not valid:
            raise ValueError(f"Argument {key!r} is not what the tool declares: {declared}.")


_SOURCE_FIELDS = (
    "passage_id", "video_id", "video_title", "channel", "upload_date", "start", "url",
)


def _shown(passage: dict[str, Any]) -> dict[str, Any]:
    return {
        key: passage[key]
        for key in ("passage_id", "video_title", "upload_date", "start", "text")
    }


def _report(
    conn: sqlite3.Connection, text: str | None, searches: list[dict[str, Any]]
) -> dict[str, Any]:
    """The model's report with every finding tied to its passage; findings whose quote
    is not in the cited passage are dropped and counted."""
    try:
        report = json.loads(text or "")
        summary, gaps = str(report["summary"]), str(report["gaps"])
        claimed = [
            (str(f["statement"]), int(f["passage_id"]), str(f["quote"])) for f in report["findings"]
        ]
    except (ValueError, KeyError, TypeError) as exc:
        raise LibrarianError(f"The librarian's report is not in the agreed form: {exc!r}") from exc
    passages = search.passages_by_id(conn, {passage_id for _, passage_id, _ in claimed})
    findings = []
    for statement, passage_id, quote in claimed:
        passage = passages.get(passage_id)
        if passage is None or not quote.split() or _squeeze(quote) not in _squeeze(passage["text"]):
            continue
        source = {key: passage[key] for key in _SOURCE_FIELDS}
        findings.append({"statement": statement, "quote": quote} | source)
    return {
        "summary": summary,
        "findings": findings,
        "gaps": gaps,
        "discarded_findings": len(claimed) - len(findings),
        "searches": searches,
    }


def _squeeze(text: str) -> str:
    """Text with every run of whitespace as one space, for comparing quotes."""
    return " ".join(text.split())

