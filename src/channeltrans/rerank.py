"""Optional reranking of the first hits by a hosted relevance model.

Off by default: with it, every search sends its queries and the first
``search.RERANK_DEPTH`` passages (video title and text) to OpenRouter.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Sequence
from concurrent.futures import FIRST_EXCEPTION, ThreadPoolExecutor, wait
from contextlib import closing
from pathlib import Path
from typing import Protocol

from . import openrouter

# Dated model ID, so recorded benchmark runs refer to one model version.
MODEL = "typesafe/jev-1.13-20260917"
# The model grades each passage on this scale and returns the expected grade (0–2).
_QUESTION = {
    "type": "score",
    "instructions": (
        "How relevant is the transcript passage to the search request? The queries are "
        "alternative wordings of one request and may be in another language than the "
        "passage; judge by meaning. The passage is an automatic caption, so misspelled "
        "words count as the intended word. Judge the passage text only; the video title "
        "is context, not evidence."
    ),
    "criteria": [
        "Not relevant; shared keywords alone are not relevance",
        "On the topic, but it does not give what the request asks for, or only in passing",
        "Gives what the request asks for: it states the answer, or makes a substantive, "
        "specific statement about the requested topic",
    ],
}
_PARALLEL_REQUESTS = 32
_REQUEST_TIMEOUT_S = 10
_DEADLINE_S = 30  # for all requests of one search together


class RerankError(Exception):
    """Reranking is not configured or the relevance model could not be reached."""


class Reranker(Protocol):
    # Names the model and its instructions; scores are only comparable within one identity.
    identity: str

    def score(self, queries: Sequence[str], passages: Sequence[tuple[str, str]]) -> list[float]:
        """Relevance of each (video title, text) passage to the request; higher is better."""


class DecisionsReranker:
    """Scores passages with OpenRouter's Decisions API, one request per passage."""

    identity = hashlib.sha256(
        json.dumps([MODEL, _QUESTION], sort_keys=True).encode()
    ).hexdigest()[:16]

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def score(self, queries: Sequence[str], passages: Sequence[tuple[str, str]]) -> list[float]:
        request = "Search queries:\n" + "\n".join(f"- {query}" for query in queries)
        pool = ThreadPoolExecutor(_PARALLEL_REQUESTS)
        try:
            futures = [pool.submit(self._score, request, *passage) for passage in passages]
            done, pending = wait(futures, timeout=_DEADLINE_S, return_when=FIRST_EXCEPTION)
            for future in done:
                future.result()  # raises the failure that ended the wait early
            if pending:
                raise RerankError(
                    f"The relevance model did not answer within {_DEADLINE_S} seconds."
                )
            return [future.result() for future in futures]
        finally:
            # On failure, requests not yet started are dropped; those under way end by
            # their own timeout without holding up the error.
            pool.shutdown(wait=False, cancel_futures=True)

    def _score(self, request: str, title: str, text: str) -> float:
        body = {
            "model": MODEL,
            "state": [request, f"Video title: {title}", f"Transcript passage: {text}"],
            "questions": {"relevance": _QUESTION},
        }
        try:
            answer = openrouter.post(
                "alpha/decisions", body, self._api_key, timeout_s=_REQUEST_TIMEOUT_S
            )
            return float(answer["answers"]["relevance"]["score"])
        except openrouter.OpenRouterError as exc:
            raise RerankError(str(exc)) from exc
        except (KeyError, TypeError, ValueError) as exc:
            raise RerankError(f"Unexpected answer of the relevance model: {exc!r}") from exc


class CachedReranker:
    """Remembers scores in a SQLite file next to the database.

    The model does not return exactly the same score for the same request twice. A
    search is reranked anew for each page read, so without stored scores two pages of
    one ranking could repeat or skip a passage.
    """

    def __init__(self, reranker: Reranker, path: Path) -> None:
        self._reranker = reranker
        self._path = path
        self.identity = reranker.identity

    def score(self, queries: Sequence[str], passages: Sequence[tuple[str, str]]) -> list[float]:
        keys = [self._key(queries, passage) for passage in passages]
        try:
            with closing(self._connect()) as conn:
                known = self._lookup(conn, keys)
                missing = [index for index, key in enumerate(keys) if key not in known]
                if missing:
                    scores = self._reranker.score(
                        queries, [passages[index] for index in missing]
                    )
                    with conn:
                        # Another process may have stored a score meanwhile; the first stays.
                        conn.executemany(
                            "INSERT OR IGNORE INTO scores (key, score) VALUES (?, ?)",
                            [(keys[index], score) for index, score in zip(missing, scores)],
                        )
                    known = self._lookup(conn, keys)
        except (sqlite3.Error, OSError) as exc:
            raise RerankError(f"The score cache {self._path} cannot be used: {exc}") from exc
        return [known[key] for key in keys]

    def _key(self, queries: Sequence[str], passage: tuple[str, str]) -> bytes:
        return hashlib.sha256(
            json.dumps([self.identity, list(queries), *passage]).encode()
        ).digest()

    def _connect(self) -> sqlite3.Connection:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self._path)
        conn.execute("PRAGMA busy_timeout = 10000")
        conn.execute("CREATE TABLE IF NOT EXISTS scores (key BLOB PRIMARY KEY, score REAL NOT NULL)")
        return conn

    @staticmethod
    def _lookup(conn: sqlite3.Connection, keys: list[bytes]) -> dict[bytes, float]:
        unique = list(set(keys))
        rows = conn.execute(
            f"SELECT key, score FROM scores WHERE key IN ({','.join('?' * len(unique))})", unique
        )
        return dict(rows)


def cache_path(db_path: Path) -> Path:
    return db_path.with_name(db_path.name + ".rerank-cache")


def from_environment(db_path: Path) -> Reranker:
    """The reranker for a database, with its API key taken from the environment."""
    try:
        api_key = openrouter.api_key()
    except openrouter.OpenRouterError as exc:
        raise RerankError(str(exc)) from exc
    return CachedReranker(DecisionsReranker(api_key), cache_path(db_path))
