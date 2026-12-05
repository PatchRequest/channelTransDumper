"""Command line: synchronise, search, show status, start the MCP server."""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from contextlib import closing
from pathlib import Path

from . import headings, ingest, librarian, rerank, search, spelling
from .db import DatabaseError, connect, connect_read_only, writer_lock
from .embedding import LocalEmbedder
from .youtube import FetchError, FetchSettings, YouTubeClient

DEFAULT_DB = Path.home() / ".channeltrans" / "transcripts.db"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="channeltrans",
        description="YouTube channel transcripts in a searchable database for AI agents.",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=Path(os.environ.get("CHANNELTRANS_DB", DEFAULT_DB)),
        help="path of the SQLite database (env CHANNELTRANS_DB, default: %(default)s)",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="also show yt-dlp messages")
    commands = parser.add_subparsers(dest="command", required=True)

    sync = commands.add_parser("sync", help="list a channel and fetch its open transcripts")
    sync.add_argument("channel_url", help="e.g. https://www.youtube.com/@somechannel")
    sync.add_argument("--limit", type=int, help="fetch at most this many videos in this run")
    sync.add_argument("--delay", type=float, default=3.0, help="pause between videos in seconds")
    sync.add_argument(
        "--recheck-missing",
        action="store_true",
        help="check videos without a transcript again (captions often appear late)",
    )
    sync.add_argument(
        "--proxy",
        default=os.environ.get("CHANNELTRANS_PROXY"),
        help="HTTP proxy for YouTube, e.g. http://127.0.0.1:1234 (env CHANNELTRANS_PROXY)",
    )
    sync.add_argument(
        "--proxy-insecure-tls",
        action="store_true",
        default=os.environ.get("CHANNELTRANS_PROXY_INSECURE_TLS") == "1",
        help="do not verify TLS certificates; needed for TLS-intercepting proxies such as "
        "thermoptic (env CHANNELTRANS_PROXY_INSECURE_TLS=1)",
    )

    find = commands.add_parser("search", help="hybrid search (full text + semantic), JSON output")
    find.add_argument(
        "queries",
        nargs="+",
        metavar="query",
        help="one or more phrasings of the question (e.g. in several languages), fused",
    )
    find.add_argument("--channel", help="channel ID, @handle or title")
    find.add_argument("--any", action="store_true", help="one search term is enough (not all)")
    find.add_argument("--since", help="only videos uploaded on or after this date (YYYY-MM-DD)")
    find.add_argument("--until", help="only videos uploaded on or before this date (YYYY-MM-DD)")
    find.add_argument("--limit", type=int, default=10)
    find.add_argument("--offset", type=int, default=0, help="skip this many hits (paging)")
    _add_rerank_option(find)

    ask = commands.add_parser(
        "ask",
        help="let the librarian research a question: a hosted model searches the transcripts "
        "and reports findings with verbatim quotes, JSON output. Sends the question and the "
        "passages it reads to OpenRouter, needs OPENROUTER_API_KEY",
    )
    ask.add_argument("question")
    ask.add_argument("--channel", help="channel ID, @handle or title")
    _add_rerank_option(ask)

    mentions = commands.add_parser(
        "mentions", help="every passage naming one of the terms, grouped by video, JSON output"
    )
    mentions.add_argument("terms", nargs="+", metavar="term")
    mentions.add_argument("--channel", help="channel ID, @handle or title")
    mentions.add_argument("--since", help="only videos uploaded on or after this date")
    mentions.add_argument("--until", help="only videos uploaded on or before this date")
    mentions.add_argument("--limit", type=int, default=50, help="videos per page")
    mentions.add_argument("--offset", type=int, default=0, help="skip this many videos")

    similar = commands.add_parser(
        "similar", help="passages closest in meaning to a passage, JSON output"
    )
    similar.add_argument("passage_id", type=int)
    similar.add_argument("--channel", help="channel ID, @handle or title")
    similar.add_argument("--limit", type=int, default=10)

    spell = commands.add_parser(
        "spellings", help="transcription variants of a term found in the transcripts, JSON output"
    )
    spell.add_argument("term")
    spell.add_argument("--channel", help="channel ID, @handle or title")
    spell.add_argument("--limit", type=int, default=20)

    commands.add_parser("status", help="capture progress per channel, JSON output")
    reindex = commands.add_parser(
        "reindex", help="rebuild passages and vectors from stored transcripts"
    )
    reindex.add_argument(
        "--headings",
        choices=["on", "off"],
        help="give the database generated headings (on) or remove them (off); default: as "
        "the database is. With headings, reindex and every later sync send each passage's "
        "text and video title to OpenRouter and need OPENROUTER_API_KEY",
    )
    mcp = commands.add_parser("mcp", help="start the MCP server on stdio")
    _add_rerank_option(mcp)
    mcp.add_argument(
        "--librarian",
        action="store_true",
        default=os.environ.get("CHANNELTRANS_LIBRARIAN") == "1",
        help="offer the ask_librarian tool: a hosted model researches a question and reports "
        "findings with quotes. Sends questions and the passages it reads to OpenRouter, "
        "needs OPENROUTER_API_KEY (env CHANNELTRANS_LIBRARIAN=1)",
    )
    return parser


def _add_rerank_option(command: argparse.ArgumentParser) -> None:
    command.add_argument(
        "--rerank",
        action="store_true",
        default=os.environ.get("CHANNELTRANS_RERANK") == "1",
        help="re-sort the first hits with a hosted relevance model: sends the queries and "
        "those passages to OpenRouter, needs OPENROUTER_API_KEY (env CHANNELTRANS_RERANK=1)",
    )


def main() -> None:
    args = _parser().parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(message)s", stream=sys.stderr)
    logging.getLogger("channeltrans").setLevel(logging.INFO)
    logging.getLogger("channeltrans.ytdlp").setLevel(logging.DEBUG if args.verbose else logging.ERROR)
    try:
        sys.exit(_run(args))
    except (
        DatabaseError,
        FetchError,
        search.QueryError,
        rerank.RerankError,
        librarian.LibrarianError,
        headings.HeadingError,
    ) as exc:
        sys.exit(f"Error: {exc}")


def _run(args: argparse.Namespace) -> int:
    if args.command == "sync":
        return _sync(args)
    if args.command == "mcp":
        from .mcp_server import build_server

        chat = librarian.from_environment() if args.librarian else None
        build_server(args.db, _reranker(args), chat).run()
        return 0
    if args.command == "reindex":
        with writer_lock(args.db), closing(connect(args.db)) as conn:
            if args.headings == "on":
                headliner = headings.from_environment()
            elif args.headings == "off":
                headliner = None
            else:
                headliner = headings.for_database(conn)
            count = ingest.reindex(conn, LocalEmbedder(), headliner)
            print(
                f"Rebuilt the passages of {count} transcripts "
                f"{'with' if headliner else 'without'} headings."
            )
        return 0

    with closing(connect_read_only(args.db)) as conn:
        if args.command == "search":
            output = search.search_passages(
                conn,
                LocalEmbedder(),
                args.queries,
                channel=args.channel,
                since=args.since,
                until=args.until,
                match="any" if args.any else "all",
                limit=args.limit,
                offset=args.offset,
                reranker=_reranker(args),
            )
        elif args.command == "ask":
            output = librarian.research(
                conn,
                LocalEmbedder(),
                librarian.from_environment(),
                args.question,
                channel=args.channel,
                reranker=_reranker(args),
            )
        elif args.command == "mentions":
            output = search.find_mentions(
                conn,
                args.terms,
                channel=args.channel,
                since=args.since,
                until=args.until,
                limit=args.limit,
                offset=args.offset,
            )
        elif args.command == "similar":
            output = search.similar_passages(
                conn, args.passage_id, channel=args.channel, limit=args.limit
            )
        elif args.command == "spellings":
            output = spelling.suggest_spellings(
                conn, args.term, channel=args.channel, limit=args.limit
            )
        else:
            output = search.channel_stats(conn)
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


def _reranker(args: argparse.Namespace) -> rerank.Reranker | None:
    return rerank.from_environment(args.db) if args.rerank else None


def _sync(args: argparse.Namespace) -> int:
    if args.proxy_insecure_tls and not args.proxy:
        sys.exit("Error: --proxy-insecure-tls is only allowed together with --proxy.")
    client = YouTubeClient(FetchSettings(args.proxy, args.proxy_insecure_tls))
    with writer_lock(args.db), closing(connect(args.db)) as conn:
        channel_id = ingest.discover(conn, client, args.channel_url)
        if args.recheck_missing:
            ingest.requeue_missing(conn, channel_id)
        result = ingest.process_queue(
            conn,
            client,
            LocalEmbedder(),
            channel_id,
            ingest.SyncOptions(limit=args.limit, delay_s=args.delay),
            headings.for_database(conn),
        )
    print(
        f"Done: {result.done} transcripts, {result.no_transcript} without transcript, "
        f"{result.failed} failed, {result.not_ready} not yet available.",
        file=sys.stderr,
    )
    return 1 if result.aborted else 0


if __name__ == "__main__":
    main()
