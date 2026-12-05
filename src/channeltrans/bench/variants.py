"""Retrieval variants under test. Each returns passage IDs, best first."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable

from .. import search, spelling
from ..embedding import Embedder
from ..rerank import Reranker
from . import metrics
from .dataset import Case

Variant = Callable[[sqlite3.Connection, Embedder, Reranker | None, Case, int], list[int]]


def _hybrid(match: search.Match, with_keywords: bool = False, rerank: bool = False) -> Variant:
    def run(
        conn: sqlite3.Connection,
        embedder: Embedder,
        reranker: Reranker | None,
        case: Case,
        depth: int,
    ) -> list[int]:
        if rerank and reranker is None:
            raise ValueError("This variant needs a reranker.")
        queries = case.queries + ([case.keywords] if with_keywords and case.keywords else [])
        ids: list[int] = []
        while len(ids) < depth:  # page through the ranking like an agent would
            page = search.search_passages(
                conn, embedder, queries, match=match, offset=len(ids),
                limit=min(search.MAX_LIMIT, depth - len(ids)),
                reranker=reranker if rerank else None,
            )
            ids += [hit["passage_id"] for hit in page]
            if len(page) < search.MAX_LIMIT:
                break
        return ids

    return run


def _all_mentions(conn: sqlite3.Connection, terms: list[str], depth: int) -> list[int]:
    """Every passage find_mentions returns for the terms, paging through all videos."""
    ids: list[int] = []
    offset = 0
    while True:
        page = search.find_mentions(conn, terms, limit=search.MAX_LIMIT, offset=offset)
        ids += [p["passage_id"] for video in page["videos"] for p in video["passages"]]
        offset += search.MAX_LIMIT
        if offset >= page["total_videos"]:
            return ids[:depth]


def _mentions(
    conn: sqlite3.Connection,
    embedder: Embedder,
    reranker: Reranker | None,
    case: Case,
    depth: int,
) -> list[int]:
    """All passages naming the case's queries as terms, video by video."""
    return _all_mentions(conn, case.queries, depth)


def _mentions_spelled(
    conn: sqlite3.Connection,
    embedder: Embedder,
    reranker: Reranker | None,
    case: Case,
    depth: int,
) -> list[int]:
    """find_mentions with the queries plus the suggest_spellings results a perfect judge
    would accept (those the case lists as spellings of the term): the upper bound for an
    agent using both tools with the default number of suggestions."""
    known = metrics.mention_pattern(case.terms)
    terms = list(case.queries)
    for query in case.queries:
        terms += [
            s["spelling"]
            for s in spelling.suggest_spellings(conn, query)["suggestions"]
            if known.fullmatch(s["spelling"])
        ]
    return _all_mentions(conn, terms[: search.MAX_TERMS], depth)


def _semantic(
    conn: sqlite3.Connection,
    embedder: Embedder,
    reranker: Reranker | None,
    case: Case,
    depth: int,
) -> list[int]:
    return search.fuse_rankings(
        list(search.semantic_candidates(conn, embedder.embed_query(query), search.Scope(), depth))
        for query in case.queries
    )[:depth]


def _fts_any(
    conn: sqlite3.Connection,
    embedder: Embedder,
    reranker: Reranker | None,
    case: Case,
    depth: int,
) -> list[int]:
    return search.fuse_rankings(
        search.text_candidates(conn, search.build_fts_query(query, "any"), search.Scope(), depth)
        for query in case.queries
    )[:depth]


VARIANTS: dict[str, Variant] = {
    "hybrid": _hybrid("all"),
    "hybrid_any": _hybrid("any"),
    "hybrid_kw": _hybrid("all", with_keywords=True),
    "hybrid_rerank": _hybrid("all", rerank=True),
    "hybrid_kw_rerank": _hybrid("all", with_keywords=True, rerank=True),
    "semantic": _semantic,
    "fts_any": _fts_any,
    "mentions": _mentions,
    "mentions_spelled": _mentions_spelled,
}

# Variants that only make sense for some case kinds (default: all kinds).
APPLIES_TO: dict[str, frozenset[str]] = {
    "mentions": frozenset({"mention"}),
    "mentions_spelled": frozenset({"mention"}),
    "hybrid_kw": frozenset({"fact", "sweep"}),
    "hybrid_rerank": frozenset({"fact", "sweep"}),
    "hybrid_kw_rerank": frozenset({"fact", "sweep"}),
}

# Variants calling the hosted relevance model (see rerank.py); run only when asked for.
NEEDS_RERANKER = frozenset({"hybrid_rerank", "hybrid_kw_rerank"})


def applies(variant: str, kind: str) -> bool:
    return kind in APPLIES_TO.get(variant, frozenset({kind}))
