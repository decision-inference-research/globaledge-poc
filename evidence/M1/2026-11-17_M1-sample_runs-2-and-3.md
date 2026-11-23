# M1 lab session, runs 2 and 3 (Nov 17, 2026)

**Label:** sample. Live runs in the n8n lab on the **raw supplied files** (`source/` (Adam's local workspace)), not Chris's D4 handoff.
**Status:** author-reported by Adam from his own lab session. Not independently verified. Adam cannot accept this work himself (hit-list 19).
**Config record:** [`docs/models-retrieval/M1/config-v0.3.md`](../../docs/models-retrieval/M1/config-v0.3.md) (to be written from this file). Run 1, the practice run in the shared store, is recorded in [`2026-11-17_M1-sample_lab-checks.md`](2026-11-17_M1-sample_lab-checks.md) and is not repeated here.
**Workflow and ingestion route (confirmed by Adam):** Adam's own copy of the template, with files loaded through the Form Trigger upload, the same route as the practice run.

## Run summary

| Run | Memory key | Clear Store | Chunk size / overlap | Embeddings | Batch | Items reported by Vector Store | Usable |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 (practice) | `financial_rag_store` (shared) | Off | 2000 / 100 (reported) | text-embedding-3-small, 512 (reported) | 200 | 1,253 | No, see the lab-checks file |
| 2 | `globaledge_adam_v1` | **On** | 2000 / 100 | text-embedding-3-small, 512 | 200 | 1,253 | **No, store held only the last batch** |
| 3 | `globaledge_adam_v2` | **Off** | 2000 / 100 | text-embedding-3-small, 512 | 200 | **TBD, Adam** (count and screenshot to be added to `evidence/M1/`) | **Provisional** (see below) |

## Run 2: failed

**What was observed.** The Vector Store node reported 1,253 items processed. Four different queries were then run against the store ("Apple CEO", "Netflix", "Apple risk factors", "Tim Cook"). All 40 results (4 queries × 10) were price rows, and every `line` value fell between 453 and 499, which is the tail of the 500-row price CSV.

**Cause.** With Clear Store on, the store is cleared once per embedding batch rather than once per ingest, so each batch wipes the one inserted before it and only the last batch survives. This cause is inferred from the arithmetic below, not read from n8n documentation or the node's code.

**Batch arithmetic.**

| Step | Value |
| --- | --- |
| Items processed | 1,253 |
| Batch size | 200 |
| Batches | 7 (six of 200, then one of 53) |
| Load order (as Adam reports it) | news, then filings, then prices |
| Assumed split | 500 news (chunks 1 to 500), 253 filing pieces (501 to 753), 500 prices (754 to 1,253) |
| Last batch | chunks 1,201 to 1,253 |
| Which rows those are | price rows 448 to 500 (1,201 − 753 = 448) |
| Observed `line` values across 40 results | 453 to 499, all inside 448 to 500 |

The observed range sits entirely inside the predicted one, and no news or filing chunk appeared on any of the four queries, including the three where news or filings should have outranked prices. Two assumptions carry the arithmetic and should stay visible: the 500 / 253 / 500 split is inferred from the total (it was never observed per source), and the CSV `line` value is taken to equal the data-row number.

**What run 2 also shows.** The Vector Store node's item count is **items processed, not items resident**. Run 2 reported the same 1,253 as a full load while the store held 53 items. The count is therefore not evidence that the store is loaded, and every ingest needs a retrieval check that returns all three source types before it counts as valid.

**Store left behind.** The `globaledge_adam_v1` store now holds only the 53 price chunks (until the lab instance restarts). That key is retired and must not be reused.

## Run 3: provisional

Same settings as run 2 except memory key `globaledge_adam_v2` and Clear Store off.

**Why provisional, not usable.** Run 3 does not yet meet config v0.3's own validity standard (section 4): its item count is unlogged, and no price chunk has been observed in the `_v2` store. Every run 3 result so far was news or filings, so price rows are assumed present, not verified. The probes below show news and filings loaded correctly, and nothing more.

### Validation results

| # | Query | Result | Note |
| --- | --- | --- | --- |
| 1 | "Tim Cook steps down" | Correct: Cook steps down in September 2026, succeeded by John Ternus | |
| 2 | "What did Apple announce about its CEO?" | Same correct answer | Ranked top 10 below |
| 3 | "What risk factors does Apple disclose in its quarterly filing" | Real Apple 10-Q content: antitrust litigation, EU App Store investigations, cybersecurity, compliance risks | **Scores not captured** for this query |
| 4 | "How has Netflix stock performed this year?" | Correctly refuses | The judge is not running, so this is **not a V2 result**. The answer came from the test placeholder Generation Model (gpt-4o-mini) and Q&A prompt, which are Tristan's to set, so it says nothing yet about the final system's Q05 behavior |

Answers 1, 2 and 4 come from the Question and Answer Generation node. Result 3 describes the retrieved chunks.

### Ranked top 10, "What did Apple announce about its CEO?"

| Rank | Source | Outlet or document | `line` / `loc.lines` | Score |
| --- | --- | --- | --- | --- |
| 1 | news | DW | line 202 | 0.6884 |
| 2 | news | DW, near-duplicate of rank 1 | line 1 | 0.6791 |
| 3 | news | Yale | line 269 | 0.6586 |
| 4 | news | Road to VR | line 36 | 0.6247 |
| 5 | news | Mashable | line 111 | 0.5937 |
| 6 | news | Business Insider | line 37 | 0.5730 |
| 7 | news | CNBC | line 139 | 0.5607 |
| 8 | filing | Apple 10-Q | lines 3245 to 3266 | 0.5496 |
| 9 | news | Yahoo (cookie-consent page, finding c) | line 396 | 0.5282 |
| 10 | filing | Apple 10-Q | lines 2887 to 2904 | 0.5202 |

Eight news, two filings, zero price rows. This is the known-good score spread for one query in a store holding only this run's data: 0.6884 at rank 1 down to 0.5202 at rank 10.

### Known-empty contrast: TBD

**TBD, Adam:** the ranked top 10 with scores for the Netflix query on `globaledge_adam_v2`. It is the known-empty contrast to the spread above (0.688 to 0.520). Until it is captured, no relevance cutoff can be discussed, and none is proposed (hit-list 8 and 15).

## Findings

**(a) No page number or company on PDF chunks.** Filing chunks carry `loc.lines`, `pdf.info` and `totalPages: 126`, but **no `loc.pageNumber` and no company field**. Page-level citation is impossible from the loader alone, so Chris's D3 labeling is a hard dependency rather than optional. Both filing chunks in the top 10 name Apple in their own text, which matches the data profile (Apple is the one company whose 10-Q pages identify themselves). That says nothing about Amazon, Alphabet or Tesla.

**(b) Duplicates consume top-K slots.** Ranks 1 and 2 are the same DW article under two titles, with the same date and the same article ID. Their truncation markers give full lengths of 6,357 and 6,336 characters. The effective top 10 is a top 9 on this query: the duplicate consumes a top-K slot that could have held other evidence. That cost is invisible to the judge, because the judge only sees what came back and cannot know what the slot displaced. It is therefore an M2 manual check (count duplicate slots per query), not something any judge score measures, and it is not attributed to `context_precision` or `context_recall`. A duplicate check by title would not catch this pair. *(Corrected Nov 17: an earlier wording said the duplicate would depress `context_precision`. Under the V1 rubric a relevant duplicate still counts as relevant, so that was wrong.)*

**(c) Junk content is retrievable.** Rank 9 is a Yahoo cookie-consent page, not an article. Its body is about the IAB Transparency and Consent Framework. It is a data-quality item for Chris's D2, locatable at news line 396.

**(d) `loc.lines` means different things per source.** For CSV sources it counts lines within one record (1 to 8). For PDF chunks it is a document-wide offset (for example 2887 to 3266). Anything that parses `loc.lines` as one field will be wrong for one of the two source types.

**(e) The practice run's top score reconciles.** Run 1's 0.688 on the DW article matches run 3's 0.6884 on the same article. Run 1 stays non-citable because its store was shared.

**(f) Price-crowding concern withdrawn.** The concern Adam raised earlier on Nov 17, that price rows would crowd news out of top-K, is withdrawn on the strength of the ranked list above (zero price rows in the top 10). Scope: this is one query on an Apple topic. Q03 (Bitcoin), where price sentences and news share the most vocabulary, has not been checked and falls to M2.

## Other lab answers from this session

**R1, confirmed.** The Embeddings OpenAI dropdown lists `text-embedding-3-large`, `text-embedding-3-small` and `text-embedding-ada-002`. Per the living doc's R1 research, only the two text-embedding-3 models support the `dimensions` parameter, so ada-002 is listed but does not fit the 512 setting.

**R2, partial.** The chat model dropdown exposes a long list, including gpt-6.1 and gpt-6.2 variants that postdate Adam's C4 hallucination research. There is no evidence yet for any of them. The candidate-by-candidate check is still pending (Adam).

## Still to attach

- Run 3 ingest item count, read from the Executions tab, with a screenshot (Adam). Needed before run 3 can move from provisional to usable.
- A price probe on `globaledge_adam_v2` ("AAPL closing price") that returns a price chunk, with screenshot (Adam). Needed before run 3 can move from provisional to usable.
- Screenshots of run 3's settings: splitter, embeddings, memory key on all three nodes, Clear Store off, both top-K values (Adam).
- Netflix ranked scores on `globaledge_adam_v2` (Adam, above).
- Risk-factors query scores were not captured. Re-run and record them if M2 needs them (Adam).

## Conflicts with `context/living-doc.md` (Adam's local workspace) (Nov 13 snapshot, not edited)

- Hit-list 2 and the template map name `financial_rag_store` as the memory key. Superseded twice: by `globaledge_adam_v1` in config v0.2, then by `globaledge_adam_v2` here.
- Gotcha 4 says to run Part A once per session but does not mention Clear Store. Nothing in the living doc warns that Clear Store fires per batch.
- Data facts list "10 duplicate titles" in the news file. The DW pair in finding (b) has two different titles, so a title count misses it. The real duplicate count is unknown.
- Research table R1 says "Lab check pending" and R2 is blank. Both now have lab answers (above).
