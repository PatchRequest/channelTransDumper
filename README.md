# channeltrans

Pulls the transcripts of every video of a YouTube channel into a SQLite database with
hybrid search (full text plus semantic similarity), so AI agents can look up what was
said on the channel.

## Setup

Requirements: Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/PatchRequest/channelTransDumper.git
cd channelTransDumper
uv sync
```

yt-dlp needs a JavaScript runtime for YouTube: `node` or `deno` on the `PATH`.

The first `sync` or `search` downloads the embedding model `google/embeddinggemma-300m`
(about 1.2 GB) once into `~/.channeltrans/models`. After that it runs locally;
transcripts and search queries never leave the machine, unless you switch on
[reranking](#reranking-optional), [the librarian](#the-librarian-optional) or
[headings](#generated-headings-optional).

## Capturing a channel

```bash
uv run channeltrans sync https://www.youtube.com/@somechannel
```

- Lists the channel's videos, live streams and shorts and works through them from the
  top (newest first). Running it again continues where the last run stopped and picks
  up newly published videos.
- `--limit N` caps a run, `--delay S` sets the pause between videos (default 3 s).
- Failed videos are retried in later runs, up to five times. After three failures in a
  row the run stops (exit code 1), because that suggests YouTube is blocking requests.
- A video without transcript is checked again in the next two runs: YouTube now and
  then answers without captions for a video that has them (in one full re-check, 41 of
  283 such videos turned out to have a transcript). Members-only videos are not
  checked again. `--recheck-missing` checks every video without a transcript once
  more, e.g. long after publication, when automatic captions may have been added.
- Only one `sync` or `reindex` runs at a time per database; a second one stops with an
  error. Capture several channels one after the other.
- Only the subtitle track in the video's original language is stored (manually
  maintained subtitles win over automatic captions), never a translation.

### Proxy (e.g. thermoptic)

```bash
uv run channeltrans sync <channel-url> --proxy http://127.0.0.1:1234 --proxy-insecure-tls
```

`--proxy-insecure-tls` turns off certificate verification. That is needed for proxies
that intercept TLS with their own CA; the proxy then verifies YouTube's certificate.
Both can also be set through `CHANNELTRANS_PROXY` and `CHANNELTRANS_PROXY_INSECURE_TLS=1`.

## Database

Default path `~/.channeltrans/transcripts.db`, changeable with `--db` or `CHANNELTRANS_DB`.

| Table             | Content                                                              |
| ----------------- | -------------------------------------------------------------------- |
| `channels`        | captured channels                                                    |
| `videos`          | all videos with status `pending`/`done`/`no_transcript`/`failed`     |
| `transcripts`     | raw transcript per video as timestamped lines (JSON)                 |
| `passages`        | sections of about 1000 characters (roughly one minute), timestamped  |
| `generated_headings` | headings by passage text, reused when passages are rebuilt (only with headings) |
| `passages_fts`    | FTS5 full-text index over `passages` (stemmed)                       |
| `passages_words`  | unstemmed FTS5 index; its vocabulary feeds spelling suggestions      |
| `passage_duplicates` | passages repeating speech of another video (compilations, clips)  |
| `passage_vectors` | embedding per passage (sqlite-vec), computed from video title + text |

`channeltrans reindex` rebuilds passages and vectors from the raw transcripts (after
changing `PASSAGE_TARGET_CHARS`) without querying YouTube again; with `--headings` it
also switches [generated headings](#generated-headings-optional) on or off. Querying
`passage_vectors` directly with SQL requires the sqlite-vec extension.

### Files and disk space

Everything lives under `~/.channeltrans/`:

| Path | Content | Safe to delete? |
| ---- | ------- | --------------- |
| `transcripts.db` | the database (two channels with ~900 videos: about 125 MB) | no – it is the data |
| `transcripts.db.lock` | lock file of `sync`/`reindex` | yes, when no run is active |
| `transcripts.db.rerank-cache` | relevance scores of reranked searches (only with `--rerank`) | yes; a repeated search may then order its first hits slightly differently |
| `models/` | embedding model cache (about 1.2 GB) | yes; downloaded again on next use |
| `snapshots/` | frozen copies for the benchmark (see `benchmark/README.md`) | yes, except the one the recorded results refer to |

A schema upgrade happens in place the first time `sync` or `reindex` opens the database,
and older versions of channeltrans cannot read it afterwards; to keep a way back, copy
the database first (`sqlite3 ~/.channeltrans/transcripts.db ".backup backup.db"`).

## Searching

```bash
uv run channeltrans search 'hawk* "weight control"' --channel @somechannel
uv run channeltrans search "how do I stop my hawk screaming" "hawk screaming at home"
uv run channeltrans spellings goshawk
uv run channeltrans mentions goshawk "gosh hawk" "goss hawk" gossock
uv run channeltrans similar 4711
uv run channeltrans status
```

Several queries in one call (alternative wordings, or the same question in each
language the channel's transcripts are in) are searched separately and fused into one
ranking; passages found by several of them rank higher.

Every search runs twice and is fused into one ranking (reciprocal rank fusion):

- **Full text** finds exact terms and names. Words are searched individually (English
  stemming), `"…"` is an exact phrase, `word*` a prefix. `--any` requires only one of
  the terms instead of all.
- **Semantic** finds hits by meaning, even when a word was mistranscribed. It also
  works across languages, but clearly better when the query is in the transcript's
  language: in a test with German questions on English transcripts, translating the
  question first raised the share of correct first hits from 5 of 12 to 9 of 12.

Output is JSON. For each hit, `text_match` tells whether the terms occur literally and
`semantic_similarity` (0–1) how close it is in meaning. A passage that repeats speech
from a better hit of another video (compilations, re-uploaded clips: at least half of
its word 5-grams recur) is folded into that hit and listed under `duplicates`, so a
page shows distinct statements. `--offset` pages through the same ranking;
`--since`/`--until` (upload dates, `YYYY-MM-DD`, inclusive) restrict it to a period. For research that must not miss anything on a topic, add a short keyword
query next to the question and keep paging: in the benchmark this raised the share of
known relevant passages within 200 hits from 0.89 to 0.96–0.99 (its effect on the first
ten hits was inconsistent between the two case splits).

**Everything about a named thing.** `mentions` returns every passage naming one of the
terms, grouped by video – exhaustive, not ranked. Automatic captions misspell names
("goshawk" also appears as "gosh hawk", "goss hawk", "gossock"), so `spellings` lists
the variants that occur in the transcripts, each with the number of passages it adds
and an example; many are sound-alikes of other words, so pick the real ones and pass
them to `mentions`. In the benchmark, an agent doing so raised the share of mentions
found for "goshawk" from 48 to 100 %, "caracara" from 71 to 100 % and "ferruginous"
from 89 to 100 %; for names with few misspellings it changes little. Its precision is
not measured: the agent also accepted a few sound-alikes ("burnout" for barn owl).

**Links between passages.** Every passage names the passages spoken right before and
after it (`previous_passage_id`, `next_passage_id`). `similar <passage_id>` lists the
passages closest in meaning to one passage: the same subject elsewhere in its video and
in other videos, also in other words than a query used. It leaves out the passage's own
repetitions and its direct neighbours. Nothing is stored for it: the similarity is
computed when asked for (about 10 ms), so it always covers the whole database. On the
benchmark's development cases, of the judged passages similar to a relevant hit 98 %
were relevant for topic searches and 82 % for specific questions; about a third of the
similar passages came from the hit's own video.

### Reranking (optional)

```bash
export OPENROUTER_API_KEY=...
uv run channeltrans search --rerank "how do I stop my hawk screaming"
```

With `--rerank` (or `CHANNELTRANS_RERANK=1`) a hosted relevance model
(`typesafe/jev-1.13` through OpenRouter's Decisions API) grades the first 100 hits of the
ranking against the queries and re-sorts them; each hit then carries its `rerank_score`
(0 = not relevant, 2 = gives what was asked for). Hits beyond the first 100 keep
their place.

In the benchmark (held-out test split) this raised the quality of the first ten hits
(nDCG@10) from 0.69 to 0.82 for specific questions and from 0.88 to 0.99 for
"everything on a topic"; for German questions on the English transcripts from 0.57 to
0.74. It was better than the plain ranking in 21 of 28 test cases and worse in 5. The
instructions the model works from are close to the rubric the benchmark's judges use,
so part of this gain may be agreement with that rubric; a differently worded
instruction gained about half as much on specific questions in a comparison on the
development cases. Details are in `benchmark/RESULTS.md`.

It is off by default because it gives up the local operation: every reranked search
sends its queries and those 100 passages (video title and text) to OpenRouter, needs
network access and an API key, and adds about a second and roughly $0.002 per search.
The endpoint is in alpha and, at the time of writing, not available through
OpenRouter's EU routing. If the model cannot be reached, the search fails with an error
instead of silently returning the unranked order. The model does not answer exactly
the same twice, so scores are stored in `transcripts.db.rerank-cache`: pages of one
search and repeated searches see the same order.

### The librarian (optional)

```bash
export OPENROUTER_API_KEY=...
uv run channeltrans ask "everything about hoods and hood training"
```

`ask` hands a question to the librarian: a hosted model (Claude Haiku 5.5 through
OpenRouter) that runs the searches above itself – several wordings, paging, spelling
variants, context, similar passages – and reports what the transcripts say instead of
returning the passages. The report is JSON:

- `summary`: the answer in a few sentences,
- `findings`: each a statement in the librarian's words with a verbatim `quote`, the
  video, timestamp and link,
- `gaps`: what the question asked for that was not found or not checked,
- `searches`: every search it ran,
- `discarded_findings`: how many findings were dropped.

Every quote is compared with the passage it cites before the report is returned; a
finding whose quote is not in that passage word for word is dropped and counted. That
guards against invented quotes and wrong sources. It does not guard against a statement
that misreads its quote, or a summary that claims more than the findings; check the
quote when a finding matters.

The librarian exists to save an agent's context. In the benchmark (held-out test
split) its report on a specific question was 23 % of the text of the first 20 hits and
cited 77 % of the known answering passages, against 74 % among those 20 hits; 93 % of
its judged citations were relevant. For "everything on a topic" the report was half the
text and cited 36 % against 34 %: it is no substitute for paging through a broad topic
yourself. A specific question took about 15 seconds, a topic about 35; the librarian
stops searching after 15 rounds, four minutes or 150,000 tokens of reading, whichever
comes first, and then has up to two minutes to write its report. Like reranking it gives up the local operation: the question and every
passage the librarian reads go to OpenRouter. `--rerank` makes its searches reranked
ones.

### Generated headings (optional)

```bash
export OPENROUTER_API_KEY=...
uv run channeltrans reindex --headings on    # off removes them again
```

With headings, a hosted model (Claude Haiku 5.5 through OpenRouter) writes one line per
passage saying what it is about, with the intended spelling of names the captions
garbled ("Trapping a prairie falcon with a dho-gazza net" for a passage that says "doe
gazanet"). The heading is returned with every hit (`heading`) and is embedded together
with the passage text. It is never mixed into the text or the full-text indexes, so
`mentions` and `spellings` still see only what was said.

Headings are a setting of the database, changed only by `reindex`, so that all vectors
are computed the same way. Once on, every `sync` writes the headings of new passages
first and needs the API key; it sends each passage's text, its neighbours and the video
title to OpenRouter. Writing them for 10,900 passages took 57 minutes including the
re-embedding and cost an estimated $1.50. Rebuilding the passages reuses the headings
already written. If the model cannot be reached, `sync` stops with an error and catches
up in the next run; a passage is never embedded without its heading.

Off by default, because in the benchmark headings did not improve the search: the
quality of the first ten hits changed by 0.01 or less on the held-out test split, with
and without reranking (details in `benchmark/RESULTS.md`). What they offer is a readable
label per hit; whether that helps an agent was not measured.

## Search quality

Measured with the benchmark in `benchmark/` (65 cases on two falconry channels, about
4,600 relevance-judged passages; held-out test split, repeated speech counted once).
Relevance was judged for the passages any tested search variant ranked in its top 30
(questions) or top 50 (topics), so the shares below are of the *known* relevant
passages:

| | first 10 hits (nDCG@10) | known relevant passages within 50 / 200 hits |
|---|---|---|
| Specific questions | 0.69 | 76 % / 91 % |
| "Everything on a topic" | 0.88 | 55 % / 89 % |
| Specific questions, with `--rerank` | 0.82 | 77 % / 91 % |
| "Everything on a topic", with `--rerank` | 0.99 | 63 % / 89 % |

For specific questions the reranked top 50 were only judged down to rank 10, so their
share within 50 hits is a lower bound.

For broad topics there are many more relevant passages than were judged: in a sample
of three topic cases, hybrid ranks 51–200 still held an estimated 50–125 relevant
passages each that no variant had ranked in its top 50. Thorough research on a broad
topic therefore means paging far, adding a keyword query, and using `find_mentions`
for the names involved. Every run, and the ideas that were measured and dropped (a
local cross-encoder reranker, BGE-M3 embeddings, weighted keyword fusion, chapter
titles, video descriptions, a shorts filter), are in `benchmark/RESULTS.md`.

## MCP server for agents

```bash
claude mcp add channeltrans -- uv run --directory /path/to/channelTransDumper channeltrans mcp
```

Append `--rerank` to serve reranked searches (see [Reranking](#reranking-optional)) and
`--librarian` to offer the `ask_librarian` tool (see
[The librarian](#the-librarian-optional)); the server then needs `OPENROUTER_API_KEY`
in its environment.

Tools: `list_channels`, `search_transcripts`, `find_mentions`, `suggest_spellings`,
`get_passage_context`, `find_similar_passages`, `get_video_transcript`, `list_videos`. The server opens the
database read-only; after an update that changes the schema, run `channeltrans sync`
or `channeltrans reindex` once to upgrade the database.

## Tests

```bash
uv run pytest
```

## License

MIT, see [LICENSE](LICENSE).
