"""Synchronisation: list a channel and pull its transcripts into the database bit by bit."""

from __future__ import annotations

import logging
import sqlite3
import time
from dataclasses import dataclass
from datetime import UTC, datetime

from . import duplicates, headings
from .embedding import Embedder
from .headings import Headliner
from .transcript import Cue, build_passages, cues_from_json, cues_to_json
from .youtube import FetchedVideo, FetchError, VideoNotReady, YouTubeClient

log = logging.getLogger("channeltrans.ingest")


@dataclass(frozen=True)
class SyncOptions:
    limit: int | None = None  # fetch at most this many videos in this run
    delay_s: float = 3.0  # pause between two videos
    max_attempts: int = 5  # a failed video is not retried beyond this
    # A video without transcript is checked in this many runs before it counts as final:
    # YouTube occasionally answers without captions for a video that has them.
    missing_checks: int = 3
    # Several failures in a row suggest we are being blocked; the run then stops.
    max_consecutive_failures: int = 3


@dataclass
class SyncResult:
    done: int = 0
    no_transcript: int = 0
    failed: int = 0
    not_ready: int = 0
    aborted: bool = False


_EMBED_BATCH = 64


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def discover(conn: sqlite3.Connection, client: YouTubeClient, channel_url: str) -> str:
    """Reconcile the channel's video list with the database and return the channel ID."""
    listing = client.list_channel(channel_url)
    now = _now()
    with conn:
        conn.execute(
            """INSERT INTO channels (id, handle, title, url, added_at, last_discovered_at)
               VALUES (?, ?, ?, ?, ?, ?)
               ON CONFLICT (id) DO UPDATE SET
                   handle = excluded.handle, title = excluded.title, url = excluded.url,
                   last_discovered_at = excluded.last_discovered_at""",
            (listing.channel_id, listing.handle, listing.title, listing.url, now, now),
        )
        conn.executemany(
            """INSERT INTO videos (id, channel_id, title, listing_rank) VALUES (?, ?, ?, ?)
               ON CONFLICT (id) DO UPDATE SET
                   title = excluded.title, listing_rank = excluded.listing_rank""",
            [
                (video.id, listing.channel_id, video.title, rank)
                for rank, video in enumerate(listing.videos)
            ],
        )
    log.info("%s: %d videos listed", listing.title, len(listing.videos))
    return listing.channel_id


# Availability values for which YouTube withholds captions from anonymous requests.
RESTRICTED = ("subscriber_only", "premium_only", "needs_auth")


def requeue_missing(conn: sqlite3.Connection, channel_id: str) -> int:
    """Check all videos without a transcript again, including final and members-only ones
    (captions are sometimes added long after upload)."""
    with conn:
        cursor = conn.execute(
            """UPDATE videos SET status = 'pending', missing_checks = 0
               WHERE channel_id = ? AND status = 'no_transcript'""",
            (channel_id,),
        )
    return cursor.rowcount


def process_queue(
    conn: sqlite3.Connection,
    client: YouTubeClient,
    embedder: Embedder,
    channel_id: str,
    options: SyncOptions,
    headliner: Headliner | None,
) -> SyncResult:
    """Work through a channel's open videos, newest first.

    ``headliner``: the heading model of a database with headings
    (``headings.for_database``), None for a database without.
    """
    # Catch up on what an interrupted run or an older database still owes.
    index_missing(conn, embedder, headliner)
    queue = conn.execute(
        f"""SELECT id, title FROM videos
           WHERE channel_id = ?
             AND (status = 'pending'
                  OR (status = 'failed' AND attempts < ?)
                  OR (status = 'no_transcript' AND missing_checks < ?
                      AND coalesce(availability, '') NOT IN ({",".join("?" * len(RESTRICTED))})))
           ORDER BY listing_rank
           LIMIT ?""",
        (
            channel_id,
            options.max_attempts,
            options.missing_checks,
            *RESTRICTED,
            -1 if options.limit is None else options.limit,
        ),
    ).fetchall()

    result = SyncResult()
    consecutive_failures = 0
    for index, row in enumerate(queue):
        if index:
            time.sleep(options.delay_s)
        prefix = f"[{index + 1}/{len(queue)}] {row['id']} {row['title']!r}"
        try:
            video = client.fetch_video(row["id"])
        except VideoNotReady:
            result.not_ready += 1
            log.info("%s: live stream is running or scheduled, will retry later", prefix)
            continue
        except FetchError as exc:
            _mark_failed(conn, row["id"], str(exc))
            result.failed += 1
            consecutive_failures += 1
            log.warning("%s: fetch failed: %s", prefix, exc)
            if consecutive_failures >= options.max_consecutive_failures:
                result.aborted = True
                log.error(
                    "%d failures in a row – run aborted. Start it again later.",
                    consecutive_failures,
                )
                break
            continue

        consecutive_failures = 0
        passages = _store(conn, video)
        index_missing(conn, embedder, headliner)
        if video.transcript is None:
            result.no_transcript += 1
            log.info("%s: no transcript available", prefix)
        else:
            result.done += 1
            log.info("%s: %d passages (%s)", prefix, passages, video.transcript.kind)
    return result


def reindex(conn: sqlite3.Connection, embedder: Embedder, headliner: Headliner | None) -> int:
    """Rebuild all passages and their vectors from the stored transcripts.

    With a ``headliner`` the database gets headings (those already generated for an
    unchanged passage text are reused), with None it loses them.
    """
    headings.set_enabled(conn, headliner)
    rows = conn.execute("SELECT video_id, cues FROM transcripts").fetchall()
    with conn:
        for row in rows:
            _replace_passages(conn, row["video_id"], cues_from_json(row["cues"]))
    index_missing(conn, embedder, headliner)
    return len(rows)


def index_missing(
    conn: sqlite3.Connection, embedder: Embedder, headliner: Headliner | None
) -> None:
    """Bring the derived data up to date: headings (in a database that has them), then
    vectors (computed from the headings), then duplicate links (which need vectors)."""
    if headliner is not None:
        written = headings.write_missing(conn, headliner)
        if written > _EMBED_BATCH:
            log.info("Wrote the headings of %d passages.", written)
    embed_missing(conn, embedder)
    duplicates.link_missing(conn)


def embed_missing(conn: sqlite3.Connection, embedder: Embedder) -> int:
    """Compute the vectors of all passages that do not have one yet."""
    rows = conn.execute(
        """SELECT p.id, p.text, p.heading, v.title, v.channel_id,
                  coalesce(v.upload_date, '') AS upload_date
           FROM passages p JOIN videos v ON v.id = p.video_id
           WHERE p.id NOT IN (SELECT passage_id FROM passage_vectors)
           ORDER BY p.id"""
    ).fetchall()
    if len(rows) > _EMBED_BATCH:
        log.info("Computing vectors for %d passages …", len(rows))
    for start in range(0, len(rows), _EMBED_BATCH):
        batch = rows[start : start + _EMBED_BATCH]
        vectors = embedder.embed_documents(
            [(row["title"], embedded_text(row["heading"], row["text"])) for row in batch]
        )
        with conn:  # stored per batch so an interruption loses little work
            conn.executemany(
                """INSERT INTO passage_vectors (passage_id, channel_id, upload_date, embedding)
                   VALUES (?, ?, ?, ?)""",
                [
                    (row["id"], row["channel_id"], row["upload_date"], vector)
                    for row, vector in zip(batch, vectors)
                ],
            )
    return len(rows)


def embedded_text(heading: str | None, text: str) -> str:
    """What a passage's vector is computed from besides the video title: its heading,
    if the database has headings, followed by what was said."""
    return text if heading is None else f"{heading}\n{text}"


def _store(conn: sqlite3.Connection, video: FetchedVideo) -> int:
    transcript = video.transcript
    # A transcript without text (e.g. music only) counts as not available.
    has_text = transcript is not None and bool(transcript.cues)
    passages = 0
    with conn:
        conn.execute(
            """UPDATE videos SET title = ?, upload_date = ?, duration_s = ?, description = ?,
                   availability = ?, status = ?, last_error = NULL, processed_at = ?,
                   missing_checks = CASE WHEN ? THEN 0 ELSE missing_checks + 1 END
               WHERE id = ?""",
            (
                video.title,
                video.upload_date,
                video.duration_s,
                video.description,
                video.availability,
                "done" if has_text else "no_transcript",
                _now(),
                has_text,
                video.id,
            ),
        )
        if has_text:
            conn.execute(
                """INSERT INTO transcripts (video_id, language, kind, cues) VALUES (?, ?, ?, ?)
                   ON CONFLICT (video_id) DO UPDATE SET
                       language = excluded.language, kind = excluded.kind, cues = excluded.cues""",
                (video.id, transcript.language, transcript.kind, cues_to_json(transcript.cues)),
            )
            passages = _replace_passages(conn, video.id, transcript.cues)
    return passages


def _replace_passages(conn: sqlite3.Connection, video_id: str, cues: list[Cue]) -> int:
    passages = build_passages(cues)
    conn.execute("DELETE FROM passages WHERE video_id = ?", (video_id,))
    conn.executemany(
        "INSERT INTO passages (video_id, seq, start_ms, end_ms, text) VALUES (?, ?, ?, ?, ?)",
        [(video_id, seq, p.start_ms, p.end_ms, p.text) for seq, p in enumerate(passages)],
    )
    return len(passages)


def _mark_failed(conn: sqlite3.Connection, video_id: str, error: str) -> None:
    with conn:
        conn.execute(
            """UPDATE videos SET status = 'failed', attempts = attempts + 1,
                   last_error = ?, processed_at = ?
               WHERE id = ?""",
            (error, _now(), video_id),
        )
