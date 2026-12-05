# Benchmark results

One entry per run, appended by `channeltrans-bench evaluate --record`. Compare runs only
within the same snapshot.

## 2026-11-15 – Phase 0 gate: partial corpus, one judged span per fact case

- code: `a97dd81` (uncommitted changes in src/)
- snapshot: `2026-11-15-phase0.db` (8409 passages, created 2026-11-15T22:04:50+00:00)
- split: dev

| variant | group | cases | nDCG@10 | R@10 | R@50 | unjudged@10 | mention_R@50 |
|---|---|---|---|---|---|---|---|
| hybrid | fact | 16 | 0.762 | 0.844 | 0.938 | 0.894 |  |
| hybrid | fact/de | 6 | 0.558 | 0.667 | 0.833 | 0.917 |  |
| hybrid | fact/en | 10 | 0.884 | 0.950 | 1.000 | 0.880 |  |
| hybrid | mention | 4 |  |  |  |  | 0.489 |
| hybrid | mention/en | 4 |  |  |  |  | 0.489 |
| semantic | fact | 16 | 0.762 | 0.844 | 0.938 | 0.894 |  |
| semantic | fact/de | 6 | 0.558 | 0.667 | 0.833 | 0.917 |  |
| semantic | fact/en | 10 | 0.884 | 0.950 | 1.000 | 0.880 |  |
| semantic | mention | 4 |  |  |  |  | 0.338 |
| semantic | mention/en | 4 |  |  |  |  | 0.338 |
| hybrid_any | fact | 16 | 0.573 | 0.750 | 0.875 | 0.906 |  |
| hybrid_any | fact/de | 6 | 0.359 | 0.667 | 0.667 | 0.917 |  |
| hybrid_any | fact/en | 10 | 0.702 | 0.800 | 1.000 | 0.900 |  |
| hybrid_any | mention | 4 |  |  |  |  | 0.482 |
| hybrid_any | mention/en | 4 |  |  |  |  | 0.482 |
| fts_any | fact | 16 | 0.231 | 0.375 | 0.531 | 0.950 |  |
| fts_any | fact/de | 6 | 0.000 | 0.000 | 0.000 | 1.000 |  |
| fts_any | fact/en | 10 | 0.370 | 0.600 | 0.850 | 0.920 |  |
| fts_any | mention | 4 |  |  |  |  | 0.564 |
| fts_any | mention/en | 4 |  |  |  |  | 0.564 |

## 2026-11-15 – Paging (offset, fused depth 1000) and find_mentions; before: mention_R@200 = R@50 (0.451 dev / 0.302 test), nDCG@10 unchanged

- code: `b158718` (uncommitted changes in src/)
- snapshot: `2026-11-15-phase0.db` (8409 passages, created 2026-11-15T22:04:50+00:00)
- split: dev
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `daa26e9f2f99`)
- Skipped 14 cases without relevant judgments: fact-en-34, fact-de-35, fact-en-36, fact-de-37, fact-en-40, fact-en-41, sweep-en-05, sweep-en-08, sweep-en-09, sweep-en-10, sweep-en-11, sweep-en-13, sweep-en-14, sweep-en-15

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 |
|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 15 | 0.809 | 0.900 | 0.967 | 1.000 | 0.873 |  |  |
| hybrid | fact/de | 5 | 0.582 | 0.700 | 0.900 | 1.000 | 0.860 |  |  |
| hybrid | fact/en | 10 | 0.922 | 1.000 | 1.000 | 1.000 | 0.880 |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.497 | 0.719 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.497 | 0.719 |
| mentions | mention | 4 |  |  |  |  |  | 0.487 | 0.655 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.487 | 0.655 |

## 2026-11-15 – Paging (offset, fused depth 1000) and find_mentions; before: mention_R@200 = R@50 (0.451 dev / 0.302 test), nDCG@10 unchanged

- code: `b158718` (uncommitted changes in src/)
- snapshot: `2026-11-15-phase0.db` (8409 passages, created 2026-11-15T22:04:50+00:00)
- split: test
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `daa26e9f2f99`)
- Skipped 12 cases without relevant judgments: fact-en-32, fact-en-33, fact-en-38, fact-de-39, sweep-en-01, sweep-en-02, sweep-de-03, sweep-en-04, sweep-en-06, sweep-de-07, sweep-de-12, sweep-de-16

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 |
|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 16 | 0.641 | 0.844 | 0.938 | 1.000 | 0.912 |  |  |
| hybrid | fact/de | 7 | 0.480 | 0.714 | 0.857 | 1.000 | 0.929 |  |  |
| hybrid | fact/en | 9 | 0.766 | 0.944 | 1.000 | 1.000 | 0.900 |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.316 | 0.674 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.316 | 0.674 |
| mentions | mention | 4 |  |  |  |  |  | 0.288 | 0.457 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.288 | 0.457 |

## 2026-11-16 – Official baseline: full corpus, 4122 new judgments (strict rubric, 27/28 controls, 175/200 judge agreement)

- code: `c3efb13`
- snapshot: `2026-11-16-full.db` (10882 passages, created 2026-11-16T00:11:35+00:00)
- split: dev
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `1537d6354413`)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 |
|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 21 | 0.675 | 0.316 | 0.730 | 0.909 | 0.000 |  |  |
| hybrid | fact/de | 7 | 0.579 | 0.274 | 0.615 | 0.901 | 0.000 |  |  |
| hybrid | fact/en | 14 | 0.724 | 0.337 | 0.788 | 0.913 | 0.000 |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.447 | 0.657 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.447 | 0.657 |
| hybrid | sweep | 8 | 0.829 | 0.155 | 0.652 | 0.881 | 0.000 |  |  |
| hybrid | sweep/en | 8 | 0.829 | 0.155 | 0.652 | 0.881 | 0.000 |  |  |
| hybrid_any | fact | 21 | 0.533 | 0.285 | 0.757 | 0.967 | 0.000 |  |  |
| hybrid_any | fact/de | 7 | 0.346 | 0.188 | 0.547 | 0.902 | 0.000 |  |  |
| hybrid_any | fact/en | 14 | 0.626 | 0.333 | 0.862 | 1.000 | 0.000 |  |  |
| hybrid_any | mention | 4 |  |  |  |  |  | 0.402 | 0.657 |
| hybrid_any | mention/en | 4 |  |  |  |  |  | 0.402 | 0.657 |
| hybrid_any | sweep | 8 | 0.705 | 0.142 | 0.582 | 0.964 | 0.000 |  |  |
| hybrid_any | sweep/en | 8 | 0.705 | 0.142 | 0.582 | 0.964 | 0.000 |  |  |
| hybrid_kw | fact | 21 | 0.629 | 0.331 | 0.794 | 0.937 | 0.000 |  |  |
| hybrid_kw | fact/de | 7 | 0.651 | 0.353 | 0.816 | 0.992 | 0.000 |  |  |
| hybrid_kw | fact/en | 14 | 0.617 | 0.320 | 0.783 | 0.909 | 0.000 |  |  |
| hybrid_kw | sweep | 8 | 0.759 | 0.147 | 0.619 | 0.962 | 0.000 |  |  |
| hybrid_kw | sweep/en | 8 | 0.759 | 0.147 | 0.619 | 0.962 | 0.000 |  |  |
| semantic | fact | 21 | 0.675 | 0.316 | 0.730 | 0.909 | 0.000 |  |  |
| semantic | fact/de | 7 | 0.579 | 0.274 | 0.615 | 0.901 | 0.000 |  |  |
| semantic | fact/en | 14 | 0.724 | 0.337 | 0.788 | 0.913 | 0.000 |  |  |
| semantic | mention | 4 |  |  |  |  |  | 0.266 | 0.553 |
| semantic | mention/en | 4 |  |  |  |  |  | 0.266 | 0.553 |
| semantic | sweep | 8 | 0.840 | 0.155 | 0.652 | 0.880 | 0.000 |  |  |
| semantic | sweep/en | 8 | 0.840 | 0.155 | 0.652 | 0.880 | 0.000 |  |  |
| fts_any | fact | 21 | 0.319 | 0.198 | 0.423 | 0.586 | 0.000 |  |  |
| fts_any | fact/de | 7 | 0.014 | 0.018 | 0.087 | 0.173 | 0.000 |  |  |
| fts_any | fact/en | 14 | 0.472 | 0.288 | 0.592 | 0.793 | 0.000 |  |  |
| fts_any | mention | 4 |  |  |  |  |  | 0.466 | 0.585 |
| fts_any | mention/en | 4 |  |  |  |  |  | 0.466 | 0.585 |
| fts_any | sweep | 8 | 0.569 | 0.126 | 0.435 | 0.630 | 0.000 |  |  |
| fts_any | sweep/en | 8 | 0.569 | 0.126 | 0.435 | 0.630 | 0.000 |  |  |
| mentions | mention | 4 |  |  |  |  |  | 0.466 | 0.585 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.466 | 0.585 |
| reranked | fact | 21 | 0.657 | 0.309 | 0.730 | 0.730 | 0.000 |  |  |
| reranked | fact/de | 7 | 0.489 | 0.246 | 0.615 | 0.615 | 0.000 |  |  |
| reranked | fact/en | 14 | 0.740 | 0.340 | 0.788 | 0.788 | 0.000 |  |  |
| reranked | mention | 4 |  |  |  |  |  | 0.447 | 0.447 |
| reranked | mention/en | 4 |  |  |  |  |  | 0.447 | 0.447 |
| reranked | sweep | 8 | 0.844 | 0.152 | 0.652 | 0.652 | 0.000 |  |  |
| reranked | sweep/en | 8 | 0.844 | 0.152 | 0.652 | 0.652 | 0.000 |  |  |

## 2026-11-16 – Official baseline: full corpus, 4122 new judgments (strict rubric, 27/28 controls, 175/200 judge agreement)

- code: `c3efb13`
- snapshot: `2026-11-16-full.db` (10882 passages, created 2026-11-16T00:11:35+00:00)
- split: test
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `1537d6354413`)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 |
|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 20 | 0.690 | 0.383 | 0.797 | 0.919 | 0.000 |  |  |
| hybrid | fact/de | 8 | 0.571 | 0.401 | 0.756 | 0.875 | 0.000 |  |  |
| hybrid | fact/en | 12 | 0.769 | 0.371 | 0.823 | 0.948 | 0.000 |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.215 | 0.525 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.215 | 0.525 |
| hybrid | sweep | 8 | 0.877 | 0.170 | 0.640 | 0.874 | 0.000 |  |  |
| hybrid | sweep/de | 4 | 0.823 | 0.171 | 0.606 | 0.836 | 0.000 |  |  |
| hybrid | sweep/en | 4 | 0.931 | 0.170 | 0.674 | 0.912 | 0.000 |  |  |
| hybrid_any | fact | 20 | 0.514 | 0.268 | 0.771 | 0.949 | 0.000 |  |  |
| hybrid_any | fact/de | 8 | 0.263 | 0.177 | 0.634 | 0.874 | 0.000 |  |  |
| hybrid_any | fact/en | 12 | 0.681 | 0.329 | 0.862 | 1.000 | 0.000 |  |  |
| hybrid_any | mention | 4 |  |  |  |  |  | 0.215 | 0.525 |
| hybrid_any | mention/en | 4 |  |  |  |  |  | 0.215 | 0.525 |
| hybrid_any | sweep | 8 | 0.703 | 0.147 | 0.575 | 0.893 | 0.000 |  |  |
| hybrid_any | sweep/de | 4 | 0.603 | 0.123 | 0.442 | 0.785 | 0.000 |  |  |
| hybrid_any | sweep/en | 4 | 0.803 | 0.170 | 0.708 | 1.000 | 0.000 |  |  |
| hybrid_kw | fact | 20 | 0.738 | 0.425 | 0.883 | 0.965 | 0.000 |  |  |
| hybrid_kw | fact/de | 8 | 0.768 | 0.510 | 0.927 | 0.969 | 0.000 |  |  |
| hybrid_kw | fact/en | 12 | 0.718 | 0.369 | 0.853 | 0.962 | 0.000 |  |  |
| hybrid_kw | sweep | 8 | 0.900 | 0.185 | 0.728 | 0.988 | 0.000 |  |  |
| hybrid_kw | sweep/de | 4 | 0.920 | 0.196 | 0.779 | 0.996 | 0.000 |  |  |
| hybrid_kw | sweep/en | 4 | 0.880 | 0.174 | 0.677 | 0.979 | 0.000 |  |  |
| semantic | fact | 20 | 0.690 | 0.383 | 0.797 | 0.919 | 0.000 |  |  |
| semantic | fact/de | 8 | 0.571 | 0.401 | 0.756 | 0.875 | 0.000 |  |  |
| semantic | fact/en | 12 | 0.769 | 0.371 | 0.823 | 0.948 | 0.000 |  |  |
| semantic | mention | 4 |  |  |  |  |  | 0.190 | 0.412 |
| semantic | mention/en | 4 |  |  |  |  |  | 0.190 | 0.412 |
| semantic | sweep | 8 | 0.877 | 0.170 | 0.640 | 0.874 | 0.000 |  |  |
| semantic | sweep/de | 4 | 0.823 | 0.171 | 0.606 | 0.836 | 0.000 |  |  |
| semantic | sweep/en | 4 | 0.931 | 0.170 | 0.674 | 0.912 | 0.000 |  |  |
| fts_any | fact | 20 | 0.308 | 0.152 | 0.418 | 0.523 | 0.000 |  |  |
| fts_any | fact/de | 8 | 0.007 | 0.031 | 0.031 | 0.049 | 0.000 |  |  |
| fts_any | fact/en | 12 | 0.509 | 0.233 | 0.675 | 0.839 | 0.000 |  |  |
| fts_any | mention | 4 |  |  |  |  |  | 0.215 | 0.527 |
| fts_any | mention/en | 4 |  |  |  |  |  | 0.215 | 0.527 |
| fts_any | sweep | 8 | 0.413 | 0.094 | 0.393 | 0.550 | 0.000 |  |  |
| fts_any | sweep/de | 4 | 0.195 | 0.033 | 0.173 | 0.232 | 0.000 |  |  |
| fts_any | sweep/en | 4 | 0.631 | 0.155 | 0.613 | 0.868 | 0.000 |  |  |
| mentions | mention | 4 |  |  |  |  |  | 0.197 | 0.384 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 |
| reranked | fact | 20 | 0.668 | 0.379 | 0.797 | 0.797 | 0.000 |  |  |
| reranked | fact/de | 8 | 0.548 | 0.409 | 0.756 | 0.756 | 0.000 |  |  |
| reranked | fact/en | 12 | 0.748 | 0.359 | 0.823 | 0.823 | 0.000 |  |  |
| reranked | mention | 4 |  |  |  |  |  | 0.215 | 0.215 |
| reranked | mention/en | 4 |  |  |  |  |  | 0.215 | 0.215 |
| reranked | sweep | 8 | 0.893 | 0.174 | 0.640 | 0.640 | 0.000 |  |  |
| reranked | sweep/de | 4 | 0.823 | 0.171 | 0.606 | 0.606 | 0.000 |  |  |
| reranked | sweep/en | 4 | 0.963 | 0.177 | 0.674 | 0.674 | 0.000 |  |  |

## 2026-11-16 – suggest_spellings. mentions_spelled accepts the suggestions listed in the case's terms (perfect judge). Separately, a real LLM agent choosing from the suggestions of the distinctive word reached mention recall 0.99-1.00 in all 8 cases (goshawk 0.48->1.00, harris 0.79->0.99, caracara 0.71->1.00, peregrine 0.39->0.99, ferruginous 0.82->1.00, imprint 0.07->1.00), adding 238 passages outside the case term lists, mostly real variants missing from those lists

- code: `310dcb0`
- snapshot: `2026-11-16-full-v3.db` (10882 passages, created 2026-11-16T10:44:48+00:00)
- split: dev
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `1537d6354413`)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 |
|---|---|---|---|---|---|---|---|---|---|
| mentions | mention | 4 |  |  |  |  |  | 0.466 | 0.585 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.466 | 0.585 |
| mentions_spelled | mention | 4 |  |  |  |  |  | 0.474 | 0.659 |
| mentions_spelled | mention/en | 4 |  |  |  |  |  | 0.474 | 0.659 |

## 2026-11-16 – suggest_spellings. mentions_spelled accepts the suggestions listed in the case's terms (perfect judge). Separately, a real LLM agent choosing from the suggestions of the distinctive word reached mention recall 0.99-1.00 in all 8 cases (goshawk 0.48->1.00, harris 0.79->0.99, caracara 0.71->1.00, peregrine 0.39->0.99, ferruginous 0.82->1.00, imprint 0.07->1.00), adding 238 passages outside the case term lists, mostly real variants missing from those lists

- code: `310dcb0`
- snapshot: `2026-11-16-full-v3.db` (10882 passages, created 2026-11-16T10:44:48+00:00)
- split: test
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `1537d6354413`)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 |
|---|---|---|---|---|---|---|---|---|---|
| mentions | mention | 4 |  |  |  |  |  | 0.197 | 0.384 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 |
| mentions_spelled | mention | 4 |  |  |  |  |  | 0.197 | 0.384 |
| mentions_spelled | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 |

## 2026-11-16 – mention_R@all: completeness without the 200-hit cap. Test mention cases query a qualified name ('peregrine falcon', 'imprinted birds') that find_mentions takes literally; with the distinctive word, as the MCP instructions now advise, a real agent reached 0.99-1.00 (see previous entry)

- code: `d6dc80e` (uncommitted changes in src/)
- snapshot: `2026-11-16-full-v3.db` (10882 passages, created 2026-11-16T10:44:48+00:00)
- split: dev
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `1537d6354413`)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 | mention_R@all |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 21 | 0.675 | 0.316 | 0.730 | 0.909 | 0.000 |  |  |  |
| hybrid | fact/de | 7 | 0.579 | 0.274 | 0.615 | 0.901 | 0.000 |  |  |  |
| hybrid | fact/en | 14 | 0.724 | 0.337 | 0.788 | 0.913 | 0.000 |  |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.447 | 0.657 | 0.891 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.447 | 0.657 | 0.891 |
| hybrid | sweep | 8 | 0.829 | 0.155 | 0.652 | 0.881 | 0.000 |  |  |  |
| hybrid | sweep/en | 8 | 0.829 | 0.155 | 0.652 | 0.881 | 0.000 |  |  |  |
| mentions | mention | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.745 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.745 |
| mentions_spelled | mention | 4 |  |  |  |  |  | 0.474 | 0.659 | 0.952 |
| mentions_spelled | mention/en | 4 |  |  |  |  |  | 0.474 | 0.659 | 0.952 |

## 2026-11-16 – mention_R@all: completeness without the 200-hit cap. Test mention cases query a qualified name ('peregrine falcon', 'imprinted birds') that find_mentions takes literally; with the distinctive word, as the MCP instructions now advise, a real agent reached 0.99-1.00 (see previous entry)

- code: `d6dc80e` (uncommitted changes in src/)
- snapshot: `2026-11-16-full-v3.db` (10882 passages, created 2026-11-16T10:44:48+00:00)
- split: test
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `1537d6354413`)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 | mention_R@all |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 20 | 0.690 | 0.383 | 0.797 | 0.919 | 0.000 |  |  |  |
| hybrid | fact/de | 8 | 0.571 | 0.401 | 0.756 | 0.875 | 0.000 |  |  |  |
| hybrid | fact/en | 12 | 0.769 | 0.371 | 0.823 | 0.948 | 0.000 |  |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.215 | 0.525 | 0.842 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.215 | 0.525 | 0.842 |
| hybrid | sweep | 8 | 0.877 | 0.170 | 0.640 | 0.874 | 0.000 |  |  |  |
| hybrid | sweep/de | 4 | 0.823 | 0.171 | 0.606 | 0.836 | 0.000 |  |  |  |
| hybrid | sweep/en | 4 | 0.931 | 0.170 | 0.674 | 0.912 | 0.000 |  |  |  |
| mentions | mention | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.569 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.569 |
| mentions_spelled | mention | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.572 |
| mentions_spelled | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.572 |

## 2026-11-16 – Duplicate folding; metrics count repeated speech as one information unit (all numbers from here on). semantic = the previous ranking without folding

- code: `ac902e3`
- snapshot: `2026-11-16-full-v4.db` (10882 passages, created 2026-11-16T10:58:48+00:00)
- split: dev
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `1537d6354413`)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 | mention_R@all |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 21 | 0.685 | 0.333 | 0.743 | 0.917 | 0.000 |  |  |  |
| hybrid | fact/de | 7 | 0.595 | 0.281 | 0.617 | 0.920 | 0.000 |  |  |  |
| hybrid | fact/en | 14 | 0.730 | 0.359 | 0.805 | 0.915 | 0.000 |  |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.447 | 0.647 | 0.861 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.447 | 0.647 | 0.861 |
| hybrid | sweep | 8 | 0.820 | 0.167 | 0.671 | 0.890 | 0.000 |  |  |  |
| hybrid | sweep/en | 8 | 0.820 | 0.167 | 0.671 | 0.890 | 0.000 |  |  |  |
| semantic | fact | 21 | 0.674 | 0.328 | 0.731 | 0.907 | 0.000 |  |  |  |
| semantic | fact/de | 7 | 0.589 | 0.281 | 0.617 | 0.904 | 0.000 |  |  |  |
| semantic | fact/en | 14 | 0.717 | 0.352 | 0.788 | 0.908 | 0.000 |  |  |  |
| semantic | mention | 4 |  |  |  |  |  | 0.266 | 0.553 | 0.695 |
| semantic | mention/en | 4 |  |  |  |  |  | 0.266 | 0.553 | 0.695 |
| semantic | sweep | 8 | 0.773 | 0.156 | 0.641 | 0.879 | 0.000 |  |  |  |
| semantic | sweep/en | 8 | 0.773 | 0.156 | 0.641 | 0.879 | 0.000 |  |  |  |
| hybrid_kw | fact | 21 | 0.638 | 0.344 | 0.807 | 0.935 | 0.000 |  |  |  |
| hybrid_kw | fact/de | 7 | 0.664 | 0.377 | 0.822 | 0.992 | 0.000 |  |  |  |
| hybrid_kw | fact/en | 14 | 0.624 | 0.327 | 0.799 | 0.907 | 0.000 |  |  |  |
| hybrid_kw | sweep | 8 | 0.747 | 0.155 | 0.644 | 0.968 | 0.000 |  |  |  |
| hybrid_kw | sweep/en | 8 | 0.747 | 0.155 | 0.644 | 0.968 | 0.000 |  |  |  |
| mentions | mention | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.745 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.745 |
| mentions_spelled | mention | 4 |  |  |  |  |  | 0.474 | 0.659 | 0.952 |
| mentions_spelled | mention/en | 4 |  |  |  |  |  | 0.474 | 0.659 | 0.952 |

## 2026-11-16 – Duplicate folding; metrics count repeated speech as one information unit (all numbers from here on). semantic = the previous ranking without folding

- code: `ac902e3`
- snapshot: `2026-11-16-full-v4.db` (10882 passages, created 2026-11-16T10:58:48+00:00)
- split: test
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `1537d6354413`)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 | mention_R@all |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 20 | 0.709 | 0.431 | 0.806 | 0.920 | 0.000 |  |  |  |
| hybrid | fact/de | 8 | 0.575 | 0.440 | 0.770 | 0.877 | 0.000 |  |  |  |
| hybrid | fact/en | 12 | 0.799 | 0.424 | 0.830 | 0.948 | 0.000 |  |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.212 | 0.497 | 0.805 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.212 | 0.497 | 0.805 |
| hybrid | sweep | 8 | 0.879 | 0.193 | 0.649 | 0.893 | 0.000 |  |  |  |
| hybrid | sweep/de | 4 | 0.822 | 0.180 | 0.623 | 0.863 | 0.000 |  |  |  |
| hybrid | sweep/en | 4 | 0.936 | 0.206 | 0.675 | 0.923 | 0.000 |  |  |  |
| semantic | fact | 20 | 0.677 | 0.398 | 0.793 | 0.920 | 0.000 |  |  |  |
| semantic | fact/de | 8 | 0.544 | 0.395 | 0.766 | 0.880 | 0.000 |  |  |  |
| semantic | fact/en | 12 | 0.765 | 0.399 | 0.812 | 0.947 | 0.000 |  |  |  |
| semantic | mention | 4 |  |  |  |  |  | 0.190 | 0.412 | 0.610 |
| semantic | mention/en | 4 |  |  |  |  |  | 0.190 | 0.412 | 0.610 |
| semantic | sweep | 8 | 0.846 | 0.181 | 0.642 | 0.885 | 0.000 |  |  |  |
| semantic | sweep/de | 4 | 0.803 | 0.176 | 0.623 | 0.850 | 0.000 |  |  |  |
| semantic | sweep/en | 4 | 0.889 | 0.187 | 0.662 | 0.919 | 0.000 |  |  |  |
| hybrid_kw | fact | 20 | 0.748 | 0.468 | 0.898 | 0.958 | 0.000 |  |  |  |
| hybrid_kw | fact/de | 8 | 0.773 | 0.529 | 0.946 | 0.956 | 0.000 |  |  |  |
| hybrid_kw | fact/en | 12 | 0.732 | 0.427 | 0.866 | 0.959 | 0.000 |  |  |  |
| hybrid_kw | sweep | 8 | 0.898 | 0.207 | 0.768 | 0.988 | 0.000 |  |  |  |
| hybrid_kw | sweep/de | 4 | 0.920 | 0.208 | 0.795 | 0.996 | 0.000 |  |  |  |
| hybrid_kw | sweep/en | 4 | 0.876 | 0.206 | 0.742 | 0.980 | 0.000 |  |  |  |
| mentions | mention | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.569 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.569 |
| mentions_spelled | mention | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.572 |
| mentions_spelled | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.572 |

## 2026-11-16 – Final measurement of this round (schema 6): spelling suggestions, duplicate folding, date filter (no effect without a range). semantic = ranking before folding

- code: `94b2937`
- snapshot: `2026-11-16-full-v6.db` (10882 passages, created 2026-11-16T11:10:58+00:00)
- split: dev
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `299a49f421cc`)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 | mention_R@all |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 21 | 0.685 | 0.333 | 0.743 | 0.917 | 0.000 |  |  |  |
| hybrid | fact/de | 7 | 0.595 | 0.281 | 0.617 | 0.920 | 0.000 |  |  |  |
| hybrid | fact/en | 14 | 0.730 | 0.359 | 0.805 | 0.915 | 0.000 |  |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.447 | 0.647 | 0.861 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.447 | 0.647 | 0.861 |
| hybrid | sweep | 8 | 0.820 | 0.167 | 0.671 | 0.890 | 0.000 |  |  |  |
| hybrid | sweep/en | 8 | 0.820 | 0.167 | 0.671 | 0.890 | 0.000 |  |  |  |
| semantic | fact | 21 | 0.674 | 0.328 | 0.731 | 0.907 | 0.000 |  |  |  |
| semantic | fact/de | 7 | 0.589 | 0.281 | 0.617 | 0.904 | 0.000 |  |  |  |
| semantic | fact/en | 14 | 0.717 | 0.352 | 0.788 | 0.908 | 0.000 |  |  |  |
| semantic | mention | 4 |  |  |  |  |  | 0.266 | 0.553 | 0.695 |
| semantic | mention/en | 4 |  |  |  |  |  | 0.266 | 0.553 | 0.695 |
| semantic | sweep | 8 | 0.773 | 0.156 | 0.641 | 0.879 | 0.000 |  |  |  |
| semantic | sweep/en | 8 | 0.773 | 0.156 | 0.641 | 0.879 | 0.000 |  |  |  |
| hybrid_kw | fact | 21 | 0.638 | 0.344 | 0.807 | 0.935 | 0.000 |  |  |  |
| hybrid_kw | fact/de | 7 | 0.664 | 0.377 | 0.822 | 0.992 | 0.000 |  |  |  |
| hybrid_kw | fact/en | 14 | 0.624 | 0.327 | 0.799 | 0.907 | 0.000 |  |  |  |
| hybrid_kw | sweep | 8 | 0.747 | 0.155 | 0.644 | 0.968 | 0.000 |  |  |  |
| hybrid_kw | sweep/en | 8 | 0.747 | 0.155 | 0.644 | 0.968 | 0.000 |  |  |  |
| fts_any | fact | 21 | 0.314 | 0.206 | 0.430 | 0.585 | 0.000 |  |  |  |
| fts_any | fact/de | 7 | 0.010 | 0.012 | 0.083 | 0.172 | 0.000 |  |  |  |
| fts_any | fact/en | 14 | 0.466 | 0.303 | 0.604 | 0.791 | 0.000 |  |  |  |
| fts_any | mention | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.790 |
| fts_any | mention/en | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.790 |
| fts_any | sweep | 8 | 0.543 | 0.130 | 0.442 | 0.641 | 0.000 |  |  |  |
| fts_any | sweep/en | 8 | 0.543 | 0.130 | 0.442 | 0.641 | 0.000 |  |  |  |
| mentions | mention | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.745 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.745 |
| mentions_spelled | mention | 4 |  |  |  |  |  | 0.474 | 0.659 | 0.952 |
| mentions_spelled | mention/en | 4 |  |  |  |  |  | 0.474 | 0.659 | 0.952 |

## 2026-11-16 – Final measurement of this round (schema 6): spelling suggestions, duplicate folding, date filter (no effect without a range). semantic = ranking before folding

- code: `94b2937`
- snapshot: `2026-11-16-full-v6.db` (10882 passages, created 2026-11-16T11:10:58+00:00)
- split: test
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `299a49f421cc`)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 | mention_R@all |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 20 | 0.709 | 0.431 | 0.806 | 0.920 | 0.000 |  |  |  |
| hybrid | fact/de | 8 | 0.575 | 0.440 | 0.770 | 0.877 | 0.000 |  |  |  |
| hybrid | fact/en | 12 | 0.799 | 0.424 | 0.830 | 0.948 | 0.000 |  |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.212 | 0.497 | 0.805 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.212 | 0.497 | 0.805 |
| hybrid | sweep | 8 | 0.879 | 0.193 | 0.649 | 0.893 | 0.000 |  |  |  |
| hybrid | sweep/de | 4 | 0.822 | 0.180 | 0.623 | 0.863 | 0.000 |  |  |  |
| hybrid | sweep/en | 4 | 0.936 | 0.206 | 0.675 | 0.923 | 0.000 |  |  |  |
| semantic | fact | 20 | 0.677 | 0.398 | 0.793 | 0.920 | 0.000 |  |  |  |
| semantic | fact/de | 8 | 0.544 | 0.395 | 0.766 | 0.880 | 0.000 |  |  |  |
| semantic | fact/en | 12 | 0.765 | 0.399 | 0.812 | 0.947 | 0.000 |  |  |  |
| semantic | mention | 4 |  |  |  |  |  | 0.190 | 0.412 | 0.610 |
| semantic | mention/en | 4 |  |  |  |  |  | 0.190 | 0.412 | 0.610 |
| semantic | sweep | 8 | 0.846 | 0.181 | 0.642 | 0.885 | 0.000 |  |  |  |
| semantic | sweep/de | 4 | 0.803 | 0.176 | 0.623 | 0.850 | 0.000 |  |  |  |
| semantic | sweep/en | 4 | 0.889 | 0.187 | 0.662 | 0.919 | 0.000 |  |  |  |
| hybrid_kw | fact | 20 | 0.748 | 0.468 | 0.898 | 0.958 | 0.000 |  |  |  |
| hybrid_kw | fact/de | 8 | 0.773 | 0.529 | 0.946 | 0.956 | 0.000 |  |  |  |
| hybrid_kw | fact/en | 12 | 0.732 | 0.427 | 0.866 | 0.959 | 0.000 |  |  |  |
| hybrid_kw | sweep | 8 | 0.898 | 0.207 | 0.768 | 0.988 | 0.000 |  |  |  |
| hybrid_kw | sweep/de | 4 | 0.920 | 0.208 | 0.795 | 0.996 | 0.000 |  |  |  |
| hybrid_kw | sweep/en | 4 | 0.876 | 0.206 | 0.742 | 0.980 | 0.000 |  |  |  |
| fts_any | fact | 20 | 0.319 | 0.172 | 0.447 | 0.539 | 0.000 |  |  |  |
| fts_any | fact/de | 8 | 0.007 | 0.031 | 0.031 | 0.049 | 0.000 |  |  |  |
| fts_any | fact/en | 12 | 0.528 | 0.267 | 0.725 | 0.866 | 0.000 |  |  |  |
| fts_any | mention | 4 |  |  |  |  |  | 0.215 | 0.527 | 0.964 |
| fts_any | mention/en | 4 |  |  |  |  |  | 0.215 | 0.527 | 0.964 |
| fts_any | sweep | 8 | 0.384 | 0.097 | 0.399 | 0.554 | 0.000 |  |  |  |
| fts_any | sweep/de | 4 | 0.195 | 0.034 | 0.172 | 0.232 | 0.000 |  |  |  |
| fts_any | sweep/en | 4 | 0.574 | 0.161 | 0.627 | 0.875 | 0.000 |  |  |  |
| mentions | mention | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.569 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.569 |
| mentions_spelled | mention | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.572 |
| mentions_spelled | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.572 |

## 2026-11-16 – Notes: experiments measured outside `evaluate`

These ran as one-off scripts on the snapshots named below; the numbers are recorded here
so that dropped ideas stay documented.

**Weighted keyword fusion** (dev, `2026-11-16-full-v3`, span metric). Adding an any-term
full-text list to the semantic ranking at weight w, or the case's keyword query:

| configuration | fact nDCG@10 | fact R@200 | sweep nDCG@10 | sweep R@200 |
|---|---|---|---|---|
| semantic only (= hybrid for questions) | 0.675 | 0.909 | 0.840 | 0.880 |
| + any-term text, w = 0.25 | 0.650 | 0.935 | 0.808 | 0.925 |
| + any-term text, w = 0.5 | 0.633 | 0.970 | 0.763 | 0.962 |
| + any-term text, w = 1 | 0.533 | 0.967 | 0.705 | 0.964 |
| + keyword query (semantic and text, w = 0.5) | 0.646 | 0.938 | 0.791 | 0.957 |

Every mix trades the first ten hits for depth on dev; dropped. The keyword query is
left to the agent (MCP instructions), since it raises R@200 on both splits.

**Duplicate folding** (dev, `2026-11-16-full-v3`). Fold threshold = share of shared word
5-grams; the metric counted repeated speech as one unit at the unit threshold given.

| unit threshold | folding | fact nDCG@10 | fact R@50 | sweep nDCG@10 | sweep R@50 |
|---|---|---|---|---|---|
| (spans counted separately) | none | 0.675 | 0.730 | 0.829 | 0.652 |
| (spans counted separately) | 0.5 | 0.656 | 0.751 | 0.820 | 0.682 |
| 0.5 | none | 0.674 | 0.731 | 0.768 | 0.641 |
| 0.5 | 0.5 | 0.685 | 0.743 | 0.820 | 0.671 |
| 0.8 | none | 0.672 | 0.727 | 0.803 | 0.650 |
| 0.8 | 0.5 | 0.670 | 0.746 | 0.820 | 0.680 |
| 0.8 | 0.8 | 0.675 | 0.728 | 0.826 | 0.655 |

The gain depends on counting repeated speech once, which the benchmark adopted together
with folding at the same 0.5 threshold; under the stricter 0.8 units, fact nDCG@10 is
unchanged and recall still rises. Per case on `2026-11-16-full-v6` (unit metric),
folding never made a case worse: nDCG@10 better/same/worse = 5/16/0 (dev facts),
3/5/0 (dev sweeps), 9/11/0 (test facts), 3/5/0 (test sweeps).

**Spelling suggestions, effect separated from word choice** (`2026-11-16-full-v6`,
share of mentions found by `find_mentions`):

| case | as asked | distinctive word | + spellings an agent chose |
|---|---|---|---|
| goshawk | 0.48 | 0.48 | 1.00 |
| Harris hawk | 0.79 | 0.98 | 0.99 |
| caracara | 0.71 | 0.71 | 1.00 |
| peregrine falcon | 0.39 | 0.98 | 0.99 |
| kestrel | 0.99 | 0.99 | 1.00 |
| ferruginous hawk | 0.82 | 0.89 | 1.00 |
| barn owl | 1.00 | 1.00 | 1.00 |
| imprinted birds | 0.07 | 1.00 | 1.00 |

The agent's choices added 238 passages outside the cases' term lists: mostly real
variants missing from those lists ("paragrin", "fruginous"), some sound-alikes
("burnout", "banal" for barn owl). Precision is not measured.

**Chapters, descriptions, shorts** (`2026-11-16-full-v6`, unit metric, hybrid as
recorded above = baseline):

| idea | split | fact nDCG@10 | fact R@200 | sweep nDCG@10 | sweep R@200 |
|---|---|---|---|---|---|
| baseline | dev | 0.685 | 0.917 | 0.820 | 0.890 |
| baseline | test | 0.709 | 0.920 | 0.879 | 0.893 |
| chapter title embedded with each passage | dev | 0.675 | 0.911 | 0.820 | 0.893 |
| chapter title embedded with each passage | test | 0.692 | 0.923 | 0.884 | 0.883 |
| video description as a ranking (videos by description similarity) | dev | 0.534 | 0.872 | 0.804 | 0.840 |
| video description as a ranking | test | 0.472 | 0.888 | 0.850 | 0.866 |
| shorts (≤ 60 s) removed | dev | 0.672 | 0.902 | 0.820 | 0.875 |
| shorts (≤ 60 s) removed | test | 0.705 | 0.915 | 0.887 | 0.884 |

- Chapters: fetched from YouTube for all 909 videos; 537 have chapters (mostly automatic
  ones), covering 9,152 passages, which were re-embedded as "video title – chapter
  title" + text. 1 % of the resulting top 10 were unjudged (counted as not relevant).
  No gain; not pursued.
- Descriptions: a third ranking per query ordering the semantic candidates by their
  video's description similarity. Clearly worse; descriptions are mostly links and
  sponsor text.
- Shorts: 224 of 909 videos, 229 passages. Removing them loses relevant passages and
  does not lift the first hits; a filter by video type is therefore not offered.

## 2026-12-05 – Reranking of the first 100 hits (hybrid_rerank, hybrid_kw_rerank); baseline re-recorded after 442 new judgments

- code: `f6f3efb`
- snapshot: `2026-11-16-full-v6.db` (10882 passages, created 2026-11-16T11:10:58+00:00)
- split: dev
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `b627a85b9667`)
- reranker: `typesafe/jev-1.13-20260917` (scores cached next to the snapshot)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 | mention_R@all |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 21 | 0.667 | 0.299 | 0.704 | 0.920 | 0.000 |  |  |  |
| hybrid | fact/de | 7 | 0.575 | 0.269 | 0.596 | 0.911 | 0.000 |  |  |  |
| hybrid | fact/en | 14 | 0.713 | 0.314 | 0.758 | 0.924 | 0.000 |  |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.447 | 0.647 | 0.861 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.447 | 0.647 | 0.861 |
| hybrid | sweep | 8 | 0.820 | 0.141 | 0.581 | 0.893 | 0.000 |  |  |  |
| hybrid | sweep/en | 8 | 0.820 | 0.141 | 0.581 | 0.893 | 0.000 |  |  |  |
| hybrid_rerank | fact | 21 | 0.831 | 0.415 | 0.780 | 0.920 | 0.000 |  |  |  |
| hybrid_rerank | fact/de | 7 | 0.843 | 0.490 | 0.822 | 0.911 | 0.000 |  |  |  |
| hybrid_rerank | fact/en | 14 | 0.825 | 0.377 | 0.758 | 0.924 | 0.000 |  |  |  |
| hybrid_rerank | sweep | 8 | 0.929 | 0.140 | 0.595 | 0.893 | 0.000 |  |  |  |
| hybrid_rerank | sweep/en | 8 | 0.929 | 0.140 | 0.595 | 0.893 | 0.000 |  |  |  |
| hybrid_kw | fact | 21 | 0.619 | 0.309 | 0.764 | 0.944 | 0.000 |  |  |  |
| hybrid_kw | fact/de | 7 | 0.641 | 0.361 | 0.810 | 0.992 | 0.000 |  |  |  |
| hybrid_kw | fact/en | 14 | 0.609 | 0.283 | 0.740 | 0.920 | 0.000 |  |  |  |
| hybrid_kw | sweep | 8 | 0.747 | 0.131 | 0.555 | 0.960 | 0.000 |  |  |  |
| hybrid_kw | sweep/en | 8 | 0.747 | 0.131 | 0.555 | 0.960 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact | 21 | 0.847 | 0.406 | 0.805 | 0.944 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact/de | 7 | 0.884 | 0.496 | 0.947 | 0.992 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact/en | 14 | 0.828 | 0.361 | 0.734 | 0.920 | 0.000 |  |  |  |
| hybrid_kw_rerank | sweep | 8 | 0.946 | 0.146 | 0.638 | 0.960 | 0.000 |  |  |  |
| hybrid_kw_rerank | sweep/en | 8 | 0.946 | 0.146 | 0.638 | 0.960 | 0.000 |  |  |  |
| semantic | fact | 21 | 0.657 | 0.294 | 0.691 | 0.910 | 0.000 |  |  |  |
| semantic | fact/de | 7 | 0.569 | 0.269 | 0.590 | 0.896 | 0.000 |  |  |  |
| semantic | fact/en | 14 | 0.700 | 0.307 | 0.742 | 0.918 | 0.000 |  |  |  |
| semantic | mention | 4 |  |  |  |  |  | 0.266 | 0.553 | 0.695 |
| semantic | mention/en | 4 |  |  |  |  |  | 0.266 | 0.553 | 0.695 |
| semantic | sweep | 8 | 0.773 | 0.133 | 0.536 | 0.884 | 0.000 |  |  |  |
| semantic | sweep/en | 8 | 0.773 | 0.133 | 0.536 | 0.884 | 0.000 |  |  |  |
| fts_any | fact | 21 | 0.303 | 0.173 | 0.387 | 0.559 | 0.000 |  |  |  |
| fts_any | fact/de | 7 | 0.009 | 0.010 | 0.070 | 0.154 | 0.000 |  |  |  |
| fts_any | fact/en | 14 | 0.450 | 0.255 | 0.546 | 0.761 | 0.000 |  |  |  |
| fts_any | mention | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.790 |
| fts_any | mention/en | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.790 |
| fts_any | sweep | 8 | 0.543 | 0.110 | 0.367 | 0.576 | 0.000 |  |  |  |
| fts_any | sweep/en | 8 | 0.543 | 0.110 | 0.367 | 0.576 | 0.000 |  |  |  |
| mentions | mention | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.745 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.466 | 0.585 | 0.745 |
| mentions_spelled | mention | 4 |  |  |  |  |  | 0.474 | 0.659 | 0.952 |
| mentions_spelled | mention/en | 4 |  |  |  |  |  | 0.474 | 0.659 | 0.952 |

## 2026-12-05 – Reranking of the first 100 hits (hybrid_rerank, hybrid_kw_rerank); baseline re-recorded after 442 new judgments

- code: `f6f3efb`
- snapshot: `2026-11-16-full-v6.db` (10882 passages, created 2026-11-16T11:10:58+00:00)
- split: test
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `b627a85b9667`)
- reranker: `typesafe/jev-1.13-20260917` (scores cached next to the snapshot)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 | mention_R@all |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 20 | 0.689 | 0.396 | 0.783 | 0.921 | 0.000 |  |  |  |
| hybrid | fact/de | 8 | 0.570 | 0.407 | 0.742 | 0.873 | 0.000 |  |  |  |
| hybrid | fact/en | 12 | 0.768 | 0.388 | 0.811 | 0.953 | 0.000 |  |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.212 | 0.497 | 0.805 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.212 | 0.497 | 0.805 |
| hybrid | sweep | 8 | 0.879 | 0.162 | 0.553 | 0.893 | 0.000 |  |  |  |
| hybrid | sweep/de | 4 | 0.822 | 0.146 | 0.499 | 0.860 | 0.000 |  |  |  |
| hybrid | sweep/en | 4 | 0.936 | 0.178 | 0.607 | 0.926 | 0.000 |  |  |  |
| hybrid_rerank | fact | 20 | 0.819 | 0.425 | 0.793 | 0.921 | 0.000 |  |  |  |
| hybrid_rerank | fact/de | 8 | 0.748 | 0.465 | 0.746 | 0.873 | 0.000 |  |  |  |
| hybrid_rerank | fact/en | 12 | 0.867 | 0.398 | 0.825 | 0.953 | 0.000 |  |  |  |
| hybrid_rerank | sweep | 8 | 0.989 | 0.175 | 0.635 | 0.893 | 0.000 |  |  |  |
| hybrid_rerank | sweep/de | 4 | 0.988 | 0.169 | 0.593 | 0.860 | 0.000 |  |  |  |
| hybrid_rerank | sweep/en | 4 | 0.989 | 0.182 | 0.677 | 0.926 | 0.000 |  |  |  |
| hybrid_kw | fact | 20 | 0.731 | 0.430 | 0.852 | 0.961 | 0.000 |  |  |  |
| hybrid_kw | fact/de | 8 | 0.766 | 0.493 | 0.899 | 0.958 | 0.000 |  |  |  |
| hybrid_kw | fact/en | 12 | 0.707 | 0.389 | 0.821 | 0.963 | 0.000 |  |  |  |
| hybrid_kw | sweep | 8 | 0.898 | 0.174 | 0.641 | 0.991 | 0.000 |  |  |  |
| hybrid_kw | sweep/de | 4 | 0.920 | 0.169 | 0.645 | 0.997 | 0.000 |  |  |  |
| hybrid_kw | sweep/en | 4 | 0.876 | 0.178 | 0.637 | 0.985 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact | 20 | 0.874 | 0.459 | 0.853 | 0.961 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact/de | 8 | 0.870 | 0.520 | 0.880 | 0.958 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact/en | 12 | 0.877 | 0.418 | 0.835 | 0.963 | 0.000 |  |  |  |
| hybrid_kw_rerank | sweep | 8 | 0.989 | 0.175 | 0.705 | 0.991 | 0.000 |  |  |  |
| hybrid_kw_rerank | sweep/de | 4 | 0.989 | 0.169 | 0.690 | 0.997 | 0.000 |  |  |  |
| hybrid_kw_rerank | sweep/en | 4 | 0.989 | 0.182 | 0.719 | 0.985 | 0.000 |  |  |  |
| semantic | fact | 20 | 0.657 | 0.365 | 0.767 | 0.920 | 0.000 |  |  |  |
| semantic | fact/de | 8 | 0.540 | 0.366 | 0.735 | 0.873 | 0.000 |  |  |  |
| semantic | fact/en | 12 | 0.735 | 0.364 | 0.789 | 0.951 | 0.000 |  |  |  |
| semantic | mention | 4 |  |  |  |  |  | 0.190 | 0.412 | 0.610 |
| semantic | mention/en | 4 |  |  |  |  |  | 0.190 | 0.412 | 0.610 |
| semantic | sweep | 8 | 0.846 | 0.152 | 0.530 | 0.886 | 0.000 |  |  |  |
| semantic | sweep/de | 4 | 0.803 | 0.143 | 0.499 | 0.849 | 0.000 |  |  |  |
| semantic | sweep/en | 4 | 0.889 | 0.162 | 0.560 | 0.923 | 0.000 |  |  |  |
| fts_any | fact | 20 | 0.307 | 0.160 | 0.420 | 0.532 | 0.000 |  |  |  |
| fts_any | fact/de | 8 | 0.007 | 0.031 | 0.031 | 0.047 | 0.000 |  |  |  |
| fts_any | fact/en | 12 | 0.508 | 0.247 | 0.679 | 0.856 | 0.000 |  |  |  |
| fts_any | mention | 4 |  |  |  |  |  | 0.215 | 0.527 | 0.964 |
| fts_any | mention/en | 4 |  |  |  |  |  | 0.215 | 0.527 | 0.964 |
| fts_any | sweep | 8 | 0.384 | 0.084 | 0.336 | 0.513 | 0.000 |  |  |  |
| fts_any | sweep/de | 4 | 0.195 | 0.028 | 0.142 | 0.219 | 0.000 |  |  |  |
| fts_any | sweep/en | 4 | 0.574 | 0.140 | 0.530 | 0.808 | 0.000 |  |  |  |
| mentions | mention | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.569 |
| mentions | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.569 |
| mentions_spelled | mention | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.572 |
| mentions_spelled | mention/en | 4 |  |  |  |  |  | 0.197 | 0.384 | 0.572 |

## 2026-12-05 – Notes: BGE-M3 embeddings and reranking, measured outside `evaluate`

One-off scripts on `2026-11-16-full-v6`. Figures marked "before the new judgments"
used the judgments of fingerprint `299a49f421cc`; unjudged hits count as not relevant.

**BGE-M3 embeddings instead of embeddinggemma-300m** (before the new judgments). A copy
of the snapshot with all 10,882 passages embedded by `BAAI/bge-m3` (hosted, 1024
dimensions, document = video title + text, no instruction prefixes; duplicate links
recomputed), `semantic` variant:

| split | group | cases | nDCG@10 gemma | nDCG@10 bge-m3 | R@200 gemma | R@200 bge-m3 | unjudged@10 bge-m3 |
|---|---|---|---|---|---|---|---|
| dev | fact/de | 7 | 0.589 | 0.400 | 0.904 | 0.815 | 0.357 |
| dev | fact/en | 14 | 0.717 | 0.559 | 0.908 | 0.847 | 0.164 |
| dev | sweep/en | 8 | 0.773 | 0.575 | 0.879 | 0.731 | 0.163 |
| test | fact/de | 8 | 0.544 | 0.381 | 0.880 | 0.790 | 0.388 |
| test | fact/en | 12 | 0.765 | 0.698 | 0.947 | 0.907 | 0.100 |
| test | sweep/de | 4 | 0.803 | 0.442 | 0.850 | 0.668 | 0.375 |
| test | sweep/en | 4 | 0.889 | 0.725 | 0.919 | 0.860 | 0.025 |

No sign of an improvement, but not a verdict either: the judgments were pooled from
rankings of the current model, and up to 39 % of BGE-M3's first ten hits are unjudged (German cases most).
With unjudged hits removed from the rankings it still scored lower in every group
(e.g. test fact/de 0.484 against 0.544), and it reached fewer of the known relevant
passages within 200 hits everywhere. Its hits were not judged; other document formats
were not tried. Not pursued, since a change of model means a schema step and
re-embedding everything.

**Reranking with typesafe/jev-1.13: choices behind `hybrid_rerank`.**

- Instructions (dev, first 50 hybrid hits reranked, before the new judgments; hybrid
  itself: fact 0.685, sweep 0.820). The instructions that became `rerank.py` (a 0–2
  scale worded like the judging rubric) gave fact 0.775 / sweep 0.928 with 11 % / 4 %
  of the first ten hits unjudged; a plain five-step "how useful is this result" scale
  0.728 / 0.845; a yes/no question 0.733 / 0.873; the rubric scale without the video
  title 0.765 / 0.869. All beat the plain ranking; the gain of the shipped
  instructions over the others may partly be agreement with the judges' rubric.
- Several queries (dev, `hybrid_kw` candidates): grading against the question alone
  and against question plus keyword query listed as one request gave the same result
  within noise (fact 0.802 / 0.789, sweep 0.961 / 0.962). The request therefore lists
  all queries.
- Mixing the model score with the original rank (weights 0.2 and 0.4) changed fact
  nDCG@10 by 0.01–0.03 and was not adopted.
- Depth (dev, after the first judging round covered the first ten hits of every
  depth, so unjudged@10 = 0):

  | reranked hits | fact nDCG@10 | fact/de nDCG@10 | sweep nDCG@10 |
  |---|---|---|---|
  | none (hybrid) | 0.667 | 0.575 | 0.820 |
  | 30 | 0.770 | 0.710 | 0.952 |
  | 50 | 0.755 | 0.686 | 0.938 |
  | 100 | 0.831 | 0.843 | 0.929 |

  100 was chosen for the fact cases (better than 50 in 10 of 21, worse in 4); for
  sweeps the depths do not differ beyond noise. The depth was chosen on dev only. An
  exploratory run before the new judgments had looked at test for depths 50 and 200
  (lower bounds with 9 % and 23 % of the first ten hits unjudged; 50 was better than
  the plain ranking in every group); test at depth 100 was measured once, after the
  choice.
- Repeatability: the same 100 requests sent twice differed in 87 scores, by at most
  0.14 of 2. Recorded runs use the score cache, so they repeat exactly; a run with an
  empty cache will differ slightly.
- Per case, nDCG@10 of `hybrid_rerank` against `hybrid` (better/same/worse): dev fact
  15/1/5, dev sweep 6/1/1, test fact 14/1/5, test sweep 7/1/0. Fact R@50 of the
  reranked variants is a lower bound: 37–39 % of their first 50 hits are unjudged
  (sweeps: none).
- Judging: 442 new judgments in two rounds by Claude Opus 5.5 agents, the model of the
  earlier rounds. Controls 4/4; spans graded twice agreed in 43 of 49 and 12 of 15;
  of 100 already judged spans mixed in blind, 85 got the stored grade, 9 a higher and
  6 a lower one, none two grades apart.

## 2026-12-05 – After 56 more judgments (first ten hits of the generated-headings experiment, see notes); search unchanged

- code: `dcf970d` (uncommitted changes in src/)
- snapshot: `2026-11-16-full-v6.db` (10882 passages, created 2026-11-16T11:10:58+00:00)
- split: dev
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `5af9a71c1032`)
- reranker: `typesafe/jev-1.13-20260917` (scores cached next to the snapshot)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 | mention_R@all |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 21 | 0.664 | 0.292 | 0.691 | 0.918 | 0.000 |  |  |  |
| hybrid | fact/de | 7 | 0.575 | 0.267 | 0.591 | 0.912 | 0.000 |  |  |  |
| hybrid | fact/en | 14 | 0.708 | 0.305 | 0.740 | 0.921 | 0.000 |  |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.447 | 0.647 | 0.861 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.447 | 0.647 | 0.861 |
| hybrid | sweep | 8 | 0.820 | 0.140 | 0.578 | 0.894 | 0.000 |  |  |  |
| hybrid | sweep/en | 8 | 0.820 | 0.140 | 0.578 | 0.894 | 0.000 |  |  |  |
| hybrid_kw | fact | 21 | 0.616 | 0.302 | 0.751 | 0.935 | 0.000 |  |  |  |
| hybrid_kw | fact/de | 7 | 0.641 | 0.357 | 0.803 | 0.992 | 0.000 |  |  |  |
| hybrid_kw | fact/en | 14 | 0.603 | 0.275 | 0.725 | 0.906 | 0.000 |  |  |  |
| hybrid_kw | sweep | 8 | 0.747 | 0.131 | 0.554 | 0.958 | 0.000 |  |  |  |
| hybrid_kw | sweep/en | 8 | 0.747 | 0.131 | 0.554 | 0.958 | 0.000 |  |  |  |
| hybrid_rerank | fact | 21 | 0.827 | 0.405 | 0.766 | 0.918 | 0.000 |  |  |  |
| hybrid_rerank | fact/de | 7 | 0.843 | 0.487 | 0.817 | 0.912 | 0.000 |  |  |  |
| hybrid_rerank | fact/en | 14 | 0.820 | 0.364 | 0.740 | 0.921 | 0.000 |  |  |  |
| hybrid_rerank | sweep | 8 | 0.929 | 0.139 | 0.593 | 0.894 | 0.000 |  |  |  |
| hybrid_rerank | sweep/en | 8 | 0.929 | 0.139 | 0.593 | 0.894 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact | 21 | 0.843 | 0.399 | 0.795 | 0.935 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact/de | 7 | 0.884 | 0.493 | 0.947 | 0.992 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact/en | 14 | 0.823 | 0.352 | 0.719 | 0.906 | 0.000 |  |  |  |
| hybrid_kw_rerank | sweep | 8 | 0.946 | 0.145 | 0.636 | 0.958 | 0.000 |  |  |  |
| hybrid_kw_rerank | sweep/en | 8 | 0.946 | 0.145 | 0.636 | 0.958 | 0.000 |  |  |  |
| semantic | fact | 21 | 0.653 | 0.288 | 0.678 | 0.908 | 0.000 |  |  |  |
| semantic | fact/de | 7 | 0.569 | 0.267 | 0.585 | 0.897 | 0.000 |  |  |  |
| semantic | fact/en | 14 | 0.695 | 0.298 | 0.724 | 0.914 | 0.000 |  |  |  |
| semantic | mention | 4 |  |  |  |  |  | 0.266 | 0.553 | 0.695 |
| semantic | mention/en | 4 |  |  |  |  |  | 0.266 | 0.553 | 0.695 |
| semantic | sweep | 8 | 0.773 | 0.132 | 0.534 | 0.884 | 0.000 |  |  |  |
| semantic | sweep/en | 8 | 0.773 | 0.132 | 0.534 | 0.884 | 0.000 |  |  |  |

## 2026-12-05 – After 56 more judgments (first ten hits of the generated-headings experiment, see notes); search unchanged

- code: `dcf970d` (uncommitted changes in src/)
- snapshot: `2026-11-16-full-v6.db` (10882 passages, created 2026-11-16T11:10:58+00:00)
- split: test
- cases: `benchmark/cases.json`, judgments: `benchmark/judgments.json` (fingerprint `5af9a71c1032`)
- reranker: `typesafe/jev-1.13-20260917` (scores cached next to the snapshot)
- All cases judged.

| variant | group | cases | nDCG@10 | R@10 | R@50 | R@200 | unjudged@10 | mention_R@50 | mention_R@200 | mention_R@all |
|---|---|---|---|---|---|---|---|---|---|---|
| hybrid | fact | 20 | 0.686 | 0.383 | 0.762 | 0.907 | 0.000 |  |  |  |
| hybrid | fact/de | 8 | 0.566 | 0.392 | 0.724 | 0.861 | 0.000 |  |  |  |
| hybrid | fact/en | 12 | 0.766 | 0.377 | 0.788 | 0.937 | 0.000 |  |  |  |
| hybrid | mention | 4 |  |  |  |  |  | 0.212 | 0.497 | 0.805 |
| hybrid | mention/en | 4 |  |  |  |  |  | 0.212 | 0.497 | 0.805 |
| hybrid | sweep | 8 | 0.879 | 0.162 | 0.554 | 0.893 | 0.000 |  |  |  |
| hybrid | sweep/de | 4 | 0.822 | 0.146 | 0.499 | 0.860 | 0.000 |  |  |  |
| hybrid | sweep/en | 4 | 0.936 | 0.177 | 0.608 | 0.926 | 0.000 |  |  |  |
| hybrid_kw | fact | 20 | 0.728 | 0.417 | 0.829 | 0.942 | 0.000 |  |  |  |
| hybrid_kw | fact/de | 8 | 0.762 | 0.478 | 0.872 | 0.937 | 0.000 |  |  |  |
| hybrid_kw | fact/en | 12 | 0.705 | 0.377 | 0.800 | 0.946 | 0.000 |  |  |  |
| hybrid_kw | sweep | 8 | 0.898 | 0.173 | 0.640 | 0.991 | 0.000 |  |  |  |
| hybrid_kw | sweep/de | 4 | 0.920 | 0.169 | 0.645 | 0.997 | 0.000 |  |  |  |
| hybrid_kw | sweep/en | 4 | 0.876 | 0.177 | 0.636 | 0.985 | 0.000 |  |  |  |
| hybrid_rerank | fact | 20 | 0.816 | 0.409 | 0.774 | 0.907 | 0.000 |  |  |  |
| hybrid_rerank | fact/de | 8 | 0.744 | 0.446 | 0.728 | 0.861 | 0.000 |  |  |  |
| hybrid_rerank | fact/en | 12 | 0.864 | 0.385 | 0.804 | 0.937 | 0.000 |  |  |  |
| hybrid_rerank | sweep | 8 | 0.989 | 0.175 | 0.634 | 0.893 | 0.000 |  |  |  |
| hybrid_rerank | sweep/de | 4 | 0.988 | 0.169 | 0.593 | 0.860 | 0.000 |  |  |  |
| hybrid_rerank | sweep/en | 4 | 0.989 | 0.181 | 0.675 | 0.926 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact | 20 | 0.871 | 0.443 | 0.833 | 0.942 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact/de | 8 | 0.866 | 0.503 | 0.863 | 0.937 | 0.000 |  |  |  |
| hybrid_kw_rerank | fact/en | 12 | 0.874 | 0.403 | 0.813 | 0.946 | 0.000 |  |  |  |
| hybrid_kw_rerank | sweep | 8 | 0.989 | 0.175 | 0.704 | 0.991 | 0.000 |  |  |  |
| hybrid_kw_rerank | sweep/de | 4 | 0.989 | 0.169 | 0.690 | 0.997 | 0.000 |  |  |  |
| hybrid_kw_rerank | sweep/en | 4 | 0.989 | 0.181 | 0.717 | 0.985 | 0.000 |  |  |  |
| semantic | fact | 20 | 0.655 | 0.354 | 0.746 | 0.907 | 0.000 |  |  |  |
| semantic | fact/de | 8 | 0.536 | 0.353 | 0.714 | 0.861 | 0.000 |  |  |  |
| semantic | fact/en | 12 | 0.733 | 0.354 | 0.767 | 0.938 | 0.000 |  |  |  |
| semantic | mention | 4 |  |  |  |  |  | 0.190 | 0.412 | 0.610 |
| semantic | mention/en | 4 |  |  |  |  |  | 0.190 | 0.412 | 0.610 |
| semantic | sweep | 8 | 0.846 | 0.152 | 0.529 | 0.886 | 0.000 |  |  |  |
| semantic | sweep/de | 4 | 0.803 | 0.143 | 0.499 | 0.849 | 0.000 |  |  |  |
| semantic | sweep/en | 4 | 0.889 | 0.161 | 0.559 | 0.923 | 0.000 |  |  |  |

## 2026-12-05 – Notes: librarian, similar passages and generated headings, measured outside `evaluate`

One-off scripts on `2026-11-16-full-v6`. The librarian and similar-passage figures use
the judgments before the 56 added for the headings experiment.

**The librarian (`channeltrans ask`).** Each fact and sweep case's first query was put
to the librarian as its question. Its findings cite passages; these were compared with
the judgments, and with what an agent gets from the first 20 hits of the plain search
for the same query. "R2" is the share of the information units judged 2 that are cited
(or are among the 20 hits); "relevant" the share of the judged cited passages with
grade 1 or 2; "size" the report's JSON in characters against the JSON of the 20 hits.

| split | setup | group | cases | findings | discarded | unjudged | relevant | R2 librarian | R2 first 20 hits | size | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | Haiku 5.5, effort low | fact | 21 | 5.9 | 0.2 | 0.07 | 0.99 | 0.66 | 0.70 | 18 % | 12 |
| dev | Haiku 5.5, effort low | sweep | 8 | 20.8 | 0.6 | 0.08 | 0.99 | 0.38 | 0.35 | 49 % | 26 |
| dev | Sonnet 5.5, effort low | fact | 20 | 4.5 | 0.1 | 0.05 | 1.00 | 0.65 | 0.69 | 13 % | 11 |
| dev | Sonnet 5.5, effort low | sweep | 8 | 9.9 | 0.3 | 0.06 | 1.00 | 0.18 | 0.35 | 25 % | 19 |
| dev | Haiku 5.5, effort medium | fact | 21 | 7.1 | 0.1 | 0.06 | 0.98 | 0.76 | 0.70 | 21 % | 16 |
| dev | Haiku 5.5, effort medium | sweep | 8 | 29.5 | 0.6 | 0.10 | 0.97 | 0.46 | 0.35 | 67 % | 43 |
| test | Haiku 5.5, effort medium | fact | 20 | 8.3 | 0.1 | 0.03 | 0.93 | 0.77 | 0.74 | 23 % | 16 |
| test | Haiku 5.5, effort medium | sweep | 8 | 20.5 | 0.3 | 0.08 | 1.00 | 0.36 | 0.34 | 50 % | 34 |

- Model and effort were chosen on dev; test was run once, with the shipped setting.
  Sonnet 5.5 reported fewer findings and so cited less. One of its fact cases failed
  (answer cut off at the then limit of 16,000 tokens; the limit is now 32,000).
- An earlier wording of the instructions without the paragraph on breadth and without
  `find_similar_passages` gave, with Haiku at low effort, fact 0.72 and sweep 0.34 on
  dev. Runs are not repeatable (the model's searches differ from run to run), so
  differences of a few points between settings are within noise; the cases are few.
- "discarded" are findings dropped because their quote was not in the cited passage:
  about one in 60.
- After these runs two things changed without a new measurement: a request to the
  model is now cut off when the time for searching is up (with one retry instead of
  two), and the instructions gained a line (report in the language of the question)
  and a more exact description of `find_similar_passages`.
- Not measured: whether statements and summaries are faithful to their quotes, and the
  librarian with `--rerank`.

**Similar passages (`find_similar_passages`), dev** (with the 56 later judgments). For
the hybrid hits judged 2 among the first ten of each case (at most five),
`search.similar_passages` with its default of ten results:

| group | cases | similar passages | from the hit's own video | judged | relevant among the judged: own video | other videos |
|---|---|---|---|---|---|---|
| fact | 20 | 530 | 184 | 393 | 110 of 126 (87 %) | 211 of 267 (79 %) |
| sweep | 8 | 380 | 141 | 314 | 114 of 117 (97 %) | 196 of 197 (99 %) |

Adding them to the first 50 hybrid hits raised R@50 from 0.725 to 0.752 (fact) and from
0.578 to 0.608 (sweep), a lower bound since most of the added passages are unjudged. A
nearest-neighbour query took 12 ms (median), so nothing is stored.

**Generated headings for passages: measured, not adopted.** Claude Haiku 5.5 wrote a
heading of at most 20 words per passage ("Declining magpie and raven numbers in Utah;
West Nile virus and avian flu outbreaks thought to be cutting bird populations"), with
the intended spelling of garbled names.

- Built into the ingestion as it would ship (one request per passage with the video
  title and the passages before and after it; vector computed from title, heading and
  text; duplicate links recomputed), on a copy of the snapshot: 57 minutes for 10,882
  passages. The first ten hits of `hybrid` and `hybrid_rerank` on that copy were judged
  (56 new judgments, one package, controls 2/2), so unjudged@10 = 0 everywhere:

  | split | variant | group | nDCG@10 without | nDCG@10 with headings | R@50 without | R@50 with |
  |---|---|---|---|---|---|---|
  | dev | hybrid | fact | 0.664 | 0.677 | 0.691 | 0.742 |
  | dev | hybrid | sweep | 0.820 | 0.807 | 0.578 | 0.545 |
  | dev | hybrid_rerank | fact | 0.819 | 0.817 | 0.760 | 0.775 |
  | dev | hybrid_rerank | sweep | 0.924 | 0.941 | 0.587 | 0.558 |
  | test | hybrid | fact | 0.686 | 0.683 | 0.762 | 0.768 |
  | test | hybrid | sweep | 0.879 | 0.868 | 0.554 | 0.520 |
  | test | hybrid_rerank | fact | 0.810 | 0.817 | 0.774 | 0.805 |
  | test | hybrid_rerank | sweep | 0.988 | 0.995 | 0.631 | 0.594 |

  No gain beyond noise in the first ten hits, in either direction. R@50 with headings
  is a lower bound (hits beyond the tenth were not judged); for sweeps it fell.
  (`hybrid_rerank` here was scored without the recorded score cache, hence the small
  differences to the recorded runs.)
- A first run that asked for the headings of twelve consecutive passages per request
  had looked better on dev (sweep 0.867, fact 0.679, before the new judgments). In 3 of
  931 requests it returned one heading too many – a passage on two topics got two –
  which would shift headings onto the wrong passages, so that form was not usable; the
  difference between the two runs shows how little 8 sweep cases can resolve.
- Also on dev, with the first run's headings: the heading in the title field of the
  embedding instead of before the text made no difference (fact 0.674, sweep 0.855);
  headings added to the full-text index changed nothing (fact 0.667, sweep 0.804).
- Not tried: showing headings to the reranker or to the librarian, or to agents as a
  label of each hit.
- Kept as an option that is off by default (`channeltrans reindex --headings on`, schema
  7): it makes `sync` depend on a hosted model and sends every transcript there, for no
  measured gain in retrieval.
