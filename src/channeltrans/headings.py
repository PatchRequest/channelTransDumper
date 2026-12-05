"""Generated headings: one line per passage saying what it is about.

Automatic captions are unpunctuated and full of misheard words, and a passage taken out
of its video often does not name its subject. A heading written by a hosted model names
it, with the intended spelling, and is embedded together with the passage text
(see ingest.py). Headings are never mixed into the passage text or the full-text
indexes: those hold only what was said.

Optional, switched on per database (``channeltrans reindex --headings on``): with it,
every passage's text and video title are sent to OpenRouter during ``sync``.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Protocol

from . import openrouter

MODEL = "anthropic/claude-haiku-5.5"

_INSTRUCTIONS = """\
You write the heading of one passage of a video transcript, for a search index. The \
passage is about one minute of speech from automatic captions: unpunctuated, with \
misheard words and names.

Write one heading of at most 20 words that says concretely what is talked about in the \
passage: the subject, the animals, people, places, gear or methods involved, and the \
point made or question answered. Someone searching for exactly this content should \
recognise it from the heading.

- Describe only what the passage itself says. The video title and the passages before \
and after it are given to understand it, not to add content.
- Where the captions garbled a name or term and the intended word is clear from \
context, write the intended word.
- Write in the language of the transcript. No lead-ins such as "The speaker discusses"; \
start with the subject.
- A passage with no content (music, greetings, filler) gets a plain description of \
that, e.g. "Intro and greeting".\
"""
_SCHEMA = {
    "type": "object",
    "properties": {"heading": {"type": "string"}},
    "required": ["heading"],
    "additionalProperties": False,
}
_PARALLEL_REQUESTS = 16
_REQUEST_TIMEOUT_S = 60
# sync is not interactive: wait out rate limits and short outages.
_RETRY_PAUSES_S = (2.0, 10.0, 30.0)
_MAX_ANSWER_TOKENS = 2000


class HeadingError(Exception):
    """Headings are not configured or the model did not deliver one."""


@dataclass(frozen=True)
class Excerpt:
    """A passage as the heading model sees it: with its video title and neighbours."""

    video_title: str
    text: str
    before: str | None  # text of the passage before it in the video, if any
    after: str | None


class Headliner(Protocol):
    # Names the model and its instructions. A database's headings all come from one
    # identity, so their vectors are comparable.
    identity: str

    def headings(self, excerpts: Sequence[Excerpt]) -> list[str]:
        """One non-empty heading per excerpt."""


class OpenRouterHeadliner:
    """Writes headings with a hosted model, one request per passage.

    One passage per request, although several per request would be cheaper: asked for
    the headings of several passages at once, the model at times returned one heading
    too many (a passage covering two topics got two), which shifts every heading after
    it onto the wrong passage.
    """

    identity = hashlib.sha256(json.dumps([MODEL, _INSTRUCTIONS]).encode()).hexdigest()[:16]

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def headings(self, excerpts: Sequence[Excerpt]) -> list[str]:
        with ThreadPoolExecutor(_PARALLEL_REQUESTS) as pool:
            return list(pool.map(self._heading, excerpts))

    def _heading(self, excerpt: Excerpt) -> str:
        parts = [f"Video title: {excerpt.video_title}"]
        if excerpt.before is not None:
            parts.append(f"The passage before it (context only):\n{excerpt.before}")
        parts.append(f"The passage to write the heading for:\n{excerpt.text}")
        if excerpt.after is not None:
            parts.append(f"The passage after it (context only):\n{excerpt.after}")
        body = {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": _INSTRUCTIONS},
                {"role": "user", "content": "\n\n".join(parts)},
            ],
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "heading", "strict": True, "schema": _SCHEMA},
            },
            "reasoning": {"effort": "low"},
            "max_tokens": _MAX_ANSWER_TOKENS,
        }
        try:
            answer = openrouter.post(
                "v1/chat/completions", body, self._api_key,
                timeout_s=_REQUEST_TIMEOUT_S, retry_pauses_s=_RETRY_PAUSES_S,
            )
            heading = json.loads(answer["choices"][0]["message"]["content"])["heading"]
            if not isinstance(heading, str) or not heading.strip():
                raise ValueError("empty heading")
        except openrouter.OpenRouterError as exc:
            raise HeadingError(str(exc)) from exc
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise HeadingError(f"Unexpected answer of the heading model: {exc!r}") from exc
        return " ".join(heading.split())


def from_environment() -> Headliner:
    """The heading model, with its API key taken from the environment."""
    try:
        return OpenRouterHeadliner(openrouter.api_key())
    except openrouter.OpenRouterError as exc:
        raise HeadingError(str(exc)) from exc


# --- The database's setting ---------------------------------------------------------------


def enabled_identity(conn: sqlite3.Connection) -> str | None:
    """The identity of the headliner this database's headings come from, or None if the
    database has no headings."""
    row = conn.execute("SELECT value FROM settings WHERE name = 'headings'").fetchone()
    return None if row is None else row[0]


def set_enabled(conn: sqlite3.Connection, headliner: Headliner | None) -> None:
    """Record whose headings the database holds (None: no headings). Not a switch for
    existing passages: the caller rebuilds them (see ``ingest.reindex``)."""
    with conn:
        conn.execute("DELETE FROM settings WHERE name = 'headings'")
        if headliner is not None:
            conn.execute(
                "INSERT INTO settings (name, value) VALUES ('headings', ?)", (headliner.identity,)
            )


def for_database(conn: sqlite3.Connection) -> Headliner | None:
    """The headliner a database with headings needs for new passages; None without headings.

    Fails if the database's headings come from another model or other instructions than
    this version writes: mixing the two would make the passages' vectors incomparable.
    """
    identity = enabled_identity(conn)
    if identity is None:
        return None
    headliner = from_environment()
    if headliner.identity != identity:
        raise HeadingError(
            "The database's headings were written by another model or with other "
            "instructions than this version uses. Run `channeltrans reindex --headings on` "
            "to write them anew, or `--headings off` to drop them."
        )
    return headliner


# --- Writing the missing headings ----------------------------------------------------------

_BATCH = 64


def write_missing(conn: sqlite3.Connection, headliner: Headliner) -> int:
    """Give every passage without a heading one; returns how many were written.

    A heading already generated for the same text by the same headliner is reused, so
    rebuilding the passages (``reindex``) does not pay for the model again.
    """
    rows = conn.execute(
        """SELECT id, title, text, before, after FROM (
               SELECT p.id, p.heading, v.title, p.text,
                      lag(p.text) OVER video AS before, lead(p.text) OVER video AS after
               FROM passages p JOIN videos v ON v.id = p.video_id
               WINDOW video AS (PARTITION BY p.video_id ORDER BY p.seq))
           WHERE heading IS NULL ORDER BY id"""
    ).fetchall()
    for start in range(0, len(rows), _BATCH):
        batch = rows[start : start + _BATCH]
        keys = [_key(headliner, row["text"]) for row in batch]
        known = dict(
            conn.execute(
                f"SELECT key, heading FROM generated_headings WHERE key IN ({','.join('?' * len(keys))})",
                keys,
            )
        )
        new = [index for index, key in enumerate(keys) if key not in known]
        written = headliner.headings(
            [
                Excerpt(batch[i]["title"], batch[i]["text"], batch[i]["before"], batch[i]["after"])
                for i in new
            ]
        )
        known |= {keys[index]: heading for index, heading in zip(new, written, strict=True)}
        with conn:  # stored per batch so an interruption loses little work
            conn.executemany(
                "INSERT OR IGNORE INTO generated_headings (key, heading) VALUES (?, ?)",
                [(keys[index], known[keys[index]]) for index in new],
            )
            conn.executemany(
                "UPDATE passages SET heading = ? WHERE id = ?",
                [(known[key], row["id"]) for key, row in zip(keys, batch)],
            )
    return len(rows)


def _key(headliner: Headliner, text: str) -> bytes:
    return hashlib.sha256(json.dumps([headliner.identity, text]).encode()).digest()
