# M1 retrieval baseline: config record v0.7

HQ #63. Acceptance: record model/store, embedding dimensions, chunking and retrieval settings **with rationale**. Preserve metadata and expose retrieval through the agreed I2 interface. Label sample-based work.

**Version:** v0.7 draft (2026-12-07). Author: Adam. Author-reported, not reviewed. Adam cannot accept his own work (hit-list 19). A later change goes into v0.8.
**Supersedes:** [`config-v0.6.md`](https://github.com/decision-inference-research/globaledge-poc/blob/7e6fc2b/docs/models-retrieval/M1/config-v0.6.md) (PR 7, `7e6fc2b`), which stays unchanged.
**Scope:** v0.7 adds one section (section 3) that records Leo's Design C as built by Leo on his local n8n instance, not the course lab template. Section 3 transcribes settings from Leo's files at `d4afe14`, the head of PR 10 (`leon/week-2-architectural-design`). Nothing in it is a retrieval quality measurement, and Adam ran none of it. The lab baseline (runs 1 to 7) stays as recorded in v0.6.
**Label:** the lab baseline keeps v0.6's labels (sample on the raw files for runs 1 to 6, sample on D4 for run 7). Leo's ingestion marks every Design C row `data_revision: "live"` and `is_sample: false`. D4 (PR 5) is merged into main at `a2916a5`. No Design C answer to Q01 to Q05 exists yet, so this file reports no Design C result of any label.
**Sources:** config v0.6 for the lab values. For Design C, Leo's files at `d4afe14`: `docs/ARCHITECTURE.md` (v1.17, frozen by Leo on 2026-12-06), `docs/component-interfaces-draft.md`, `docs/tasks/T02-ingestion.md`, `T02c-prune-price-loads.md`, `T03-price-tool.md`, `T04-search-news.md`, `T05-search-filings.md`, `STATUS.md`, and the n8n exports `n8n/ge-ingestion.json`, `ge-search-news.json`, `ge-search-filings.json` and `ge-price-tool.json`. The Source column in section 3 gives the file name and line at `d4afe14`.

## 1. Changes from v0.6

No lab setting changed and nothing was rerun. The rows below are the places where v0.6 deferred to "config v0.7".

| Where in v0.6 | v0.6 | v0.7 |
| --- | --- | --- |
| Header | "Leo's Design C configuration ... goes into `config-v0.7.md`" | **Section 3 added**, recording Design C as built at `d4afe14` |
| Section 2, row 3 (memory key, integrated workflow) | TBD, Leo. "Design C keys go in config v0.7" | `ge_poc_news_v1` and `ge_poc_filings_v1` (section 3, row 10) |
| Section 2, row 12 (10-Q input, final) | TBD, Chris (D3) | Design C loads D4's 345 body chunks and drops 16 cover and contents chunks (section 3, rows 5 and 6) |
| Section 2, row 13 (price rows) | TBD, Leo. "Design C serves prices from `ge_prices`" | Prices are 500 rows of Data Table `ge_prices`, active load `113`, read by `get_prices` (section 3, rows 4 and 16 to 18) |
| Section 2, row 14 (store layout) | "Final: Leo's Design C, config v0.7" | Two vector stores and one Data Table (section 3, row 10) |
| Section 2, row 17 (judge query mapping) | TBD | Still open. The judge (Phase 4) is not built (section 3, row 20) |
| Section 2, row 20 (score cutoff) | None in the lab, Leo's E8 to calibrate Design C | Design C's cutoff constants are `null`, so every non-empty search result counts as `found` until E8 (section 3, row 14) |
| Section 2, row 21 (ingestion route) | "Final: Leo's Design C ingestion, config v0.7" | Manual Trigger reading D4 from disk (section 3, row 2) |
| Run 7 evidence | Run note and score "in Adam's local workspace" | The run note and score are now on PR 9 (section 4). v0.6 is not edited |

## 2. Lab baseline settings

Sections 2 to 7 of [config v0.6](https://github.com/decision-inference-research/globaledge-poc/blob/7e6fc2b/docs/models-retrieval/M1/config-v0.6.md) (settings, observed results, expected counts, ingestion log, tuning ideas and the run 5 steps) describe the lab baseline and are carried into v0.7 unchanged. They are not repeated here. The rows in section 1 that pointed to this file are answered by section 3 for Design C only, and their lab values are unchanged.

## 3. Design C settings (architecture v1.17, PR 10 at d4afe14)

These are the settings recorded in Leo's files, not settings Adam observed. Where a value is not in the files it is marked "not stated in v1.17". File names are short: `ARCHITECTURE.md`, `component-interfaces-draft.md` and `STATUS.md` are at the repo root or in `docs/`, the `T0*` files are in `docs/tasks/`, and the `.json` files are in `n8n/`.

| # | Setting | Value | Source (file and line at `d4afe14`) |
| --- | --- | --- | --- |
| 1 | n8n version and host | n8n `3.4.0` in Docker on Leo's machine, loopback only at `http://127.0.0.1:5679`. STATUS.md calls this stack a release candidate. A secondary `2.49` instance on port 5678 exists. The course lab is not used | `ARCHITECTURE.md:86`, `STATUS.md:13`, `STATUS.md:61` |
| 2 | Input data and route | Chris's D4 `data/out/` at `a2916a5` (PR 5 merge on main): `news_records.jsonl`, `filing_chunks.jsonl` and `price_records.csv`, read from disk at `/home/node/.n8n-files/data/out` (the repo's `data/` bind-mounted read-only). Manual Trigger, then one `Ingestion Config` node with `key_prefix` `ge_poc`, `key_version` `v1`, `data_revision` `live` | `ARCHITECTURE.md:268` to `269`, `T02-ingestion.md:6`, `T02-ingestion.md:194`, `ge-ingestion.json:53` to `71` |
| 3 | Data labels | `data_revision: "live"` and `is_sample: false` on every news, filing and price row | `T02-ingestion.md:34`, `ge-ingestion.json:71` |
| 4 | Ingestion execution and load id | Execution **113** verified the D4 load. The price `load_id` is the run's execution id, so the active price load is **`113`**. Prune 182 later left `ge_prices` at 500 rows, all of load `113` | `STATUS.md:11`, `STATUS.md:22`, `T02-ingestion.md:68` |
| 5 | Item counts | News **489** of 500 (D4's `retrievable` flag drops 11: 5 consent pages, 3 exact duplicates, 3 same-outlet re-headlines). Filings **345** body chunks of 361 (GOOGL 61, AMZN 95, AAPL 73, TSLA 116). Prices **500** rows, 23 tickers | `STATUS.md:15`, `ARCHITECTURE.md:275`, `ARCHITECTURE.md:303`, `ARCHITECTURE.md:323`, `T02-ingestion.md:109` to `112` |
| 6 | Filing chunks dropped | **16** chunks with `page_kind` cover (12) or toc (4), on GOOGL pp. 1 to 3, AMZN pp. 30 to 31, AAPL pp. 62 to 64 and TSLA pp. 89 to 90. Five kept body chunks (`GOOGL-p004-c01` to `c03`, `TSLA-p091-c01` and `c02`) still carry the section "Cover / front matter" | `ARCHITECTURE.md:303`, `T02-ingestion.md:141` |
| 7 | News splitter | Recursive Character Text Splitter, chunk size **2,000**, overlap **0** (export node "News No-Split Text"), under a Default Data Loader in JSON mode with custom splitting. The longest rendered news text is 1,229 characters, so no article is split | `ge-ingestion.json:537` to `538`, `ARCHITECTURE.md:292`, `T02-ingestion.md:100`, `T02-ingestion.md:182` |
| 8 | Filings splitter | Recursive Character Text Splitter, chunk size **2,500**, overlap **0** (export node "Filings No-Split Text", called "Filings Passthrough Splitter" in the architecture). The longest rendered filing text is 1,638 characters, so D4's chunks pass through unsplit | `ge-ingestion.json:741` to `742`, `ARCHITECTURE.md:318` |
| 9 | Embedding model and dimensions | `text-embedding-3-small` at **512**, Embeddings OpenAI node 1.2 on credential `OpenAI account`, on both inserts, all probes and both search workflows. The ingestion embedding nodes also set the option `batchSize` 512 | `ge-ingestion.json:448` to `450`, `ge-ingestion.json:660` to `662`, `ge-search-news.json:113` to `115`, `ge-search-filings.json:156` to `158`, `ARCHITECTURE.md:143` |
| 10 | Vector store type and keys | Simple Vector Store (`vectorStoreInMemory` 1.4), two stores: **`ge_poc_news_v1`** and **`ge_poc_filings_v1`**, Clear Store off, insert batch size 200. Prices never enter a vector store. T04 execution 151 and T05 execution 149 confirmed the two keys | `ge-ingestion.json:421`, `ge-ingestion.json:433` to `434`, `ge-search-news.json:55`, `ge-search-filings.json:51`, `ARCHITECTURE.md:133` to `134`, `STATUS.md:15` |
| 11 | Search depth | Each tool returns `top_k` **5**. The pool searched before filtering is `pool_k` 15 when no ticker is given and `full_store_k` **1,000** (the whole store) when a ticker is given, in both `search_news` and `search_filings` | `ge-search-news.json:61` to `73`, `ge-search-news.json:98`, `ge-search-filings.json:57` to `69`, `ge-search-filings.json:141`, `ARCHITECTURE.md:374` to `378`, `ARCHITECTURE.md:399` to `400` |
| 12 | Post-filter, news | `since` and `until` filter inclusively on the date of `published_at`. A ticker (after the alias map) filters on `matched_tickers`, and if no candidate matches, the tool falls back to the date-filtered candidates and leaves `ticker` out of `filters_applied`. Then sort by score, drop repeated `chunk_id`, keep 5 | `ARCHITECTURE.md:383` to `386`, `ge-search-news.json:137` |
| 13 | Post-filter, filings | A ticker outside GOOGL, AMZN, AAPL and TSLA returns `unsupported` before retrieval. A covered ticker filters on metadata `ticker`. `section` matches D4's section names or the title after the colon, with one alias (`MD&A`). Then sort, drop repeated `chunk_id`, keep 5 | `ARCHITECTURE.md:397` to `408`, `ge-search-filings.json:89`, `ge-search-filings.json:195` |
| 14 | Score cutoff | `NEWS_SCORE_FOUND`, `NEWS_SCORE_WEAK`, `FILINGS_SCORE_FOUND` and `FILINGS_SCORE_WEAK` are `null`, so every non-empty result is `found` until E8 calibrates them | `ARCHITECTURE.md:390`, `ARCHITECTURE.md:412`, `ge-search-news.json:137`, `ge-search-filings.json:195` |
| 15 | Citation id format | D4 record ids are the `chunk_id`: news `N0000` to `N0499`, filings such as `TSLA-p125-c02`, accepted pattern `^(?:N\d{4}\|[A-Z]+-p\d{3}-c\d{2})$`. Each chunk's text starts with a header, `[<news_id> \| <outlet> \| "<title>" \| <published_at> \| <url>]` or `[<chunk_id> \| <company> \| 10-Q period ended <period_end> \| PDF page <pdf_page>]` | `ARCHITECTURE.md:3`, `ARCHITECTURE.md:280`, `ARCHITECTURE.md:307`, `ARCHITECTURE.md:607`, `T02-ingestion.md:119`, `T02-ingestion.md:143` |
| 16 | Price tool | `get_prices` sub-workflow. It reads the newest `verified` row of `ge_ingestion_log`, then that load's rows from `ge_prices`, and computes `lookup`, `pct_change`, `range_summary` and `latest_n` in JavaScript. A maintenance lock or an incomplete load returns `error` | `ARCHITECTURE.md:417` to `426`, `ge-price-tool.json:276` |
| 17 | Price lookup date rule | **Not exact-date only.** `lookup` returns the latest real row on or before the requested date, with `requested_date`, `actual_date`, `exact_match` and `days_stale`. `days_stale` is the non-negative day count from `actual_date` to the requested date, or to 2026-04-22 when no date is given. A requested date outside 2025-10-23 to 2026-04-23 returns `insufficient_evidence` | `ARCHITECTURE.md:429`, `ARCHITECTURE.md:452` to `455`, `ARCHITECTURE.md:458`, `ge-price-tool.json:276` |
| 18 | Price result fields | No currency field in any result shape. Every SPY result carries `instrument_note: "S&P 500 ETF (not the S&P 500 index)"`, and rows with `ohlc_anomaly` carry a `data_quality_warning` | `ARCHITECTURE.md:429` to `432`, `ARCHITECTURE.md:461`, `ge-price-tool.json:276` |
| 19 | Generator model and API settings | `gpt-6-luna` through `lmChatOpenAi` 1.3 on `OpenAI account`, Responses API on, **temperature omitted** (the endpoint rejects `temperature: 0` with HTTP 400), retries 0, no built-in tools. AI Agent node 3.1, Max Iterations 5, memory off for benchmark runs. Verified in Phase 0 (T01 executions 1 and 7), not yet in a Design C query workflow | `ARCHITECTURE.md:144`, `ARCHITECTURE.md:510` to `516`, `STATUS.md:14` |
| 20 | Judge | `gpt-6.2-astra` as the Phase 4 working target, temperature support still to be checked. Not built | `ARCHITECTURE.md:145`, `STATUS.md:14` |
| 21 | Paid calls for the load | T02 used 10 embedding calls and 0 chat calls | `STATUS.md:14`, `STATUS.md:143` |
| 22 | Known limits | The two in-memory stores are emptied by any n8n or container restart, after which ingestion must run again under the next `key_version` and both search workflows must point at the new keys. Phase 3 (T07 answer record, T08 agent query, T09 E3 tool choice) exists only as draft specs, so no Design C agent workflow has answered Q01 to Q05. T06 (E8 and E2) waits for HQ#68 | `ARCHITECTURE.md:135`, `STATUS.md:8`, `STATUS.md:12`, `STATUS.md:15`, `STATUS.md:127`, `T02-ingestion.md:239` |

**Phase 0 settings, superseded.** The Phase 0 filings probe (T01) is not part of the v1.17 build, and v1.17's text does not state its chunk size or overlap (not stated in v1.17). The Phase 0 export at `d4afe14` shows a "PDF Splitter (1000/100)" with chunk size 1,000 and overlap 100 on the raw PDF (`ge-phase-0-verification.json:161`), and a filings search with `topK` 15 whose output keeps the first 5 items (`ge-phase-0-search-probe.json:50` and `87`). The interface draft records that this 15-chunk pool lost every Tesla chunk in T01 execution 18 (`component-interfaces-draft.md:82`), which is why v1.17 searches the whole store when a ticker is given (row 11).

## 4. Lab keys

These facts come from config v0.6, sections 3 and 5, on this branch. The run note that holds the full record, `evidence/M2/2026-12-04_M2-lab-d4-v6_run-note.md`, is not on this branch. It lives on PR 9 (`adam/m3-retrieval-writeup`).

- **`globaledge_adam_v5`** (run 6, execution 1634, Dec 4) holds the raw source files, submitted by mistake. It is spent and was never queried.
- **`globaledge_adam_v6`** (run 7, ingest execution 1635, Dec 4, 1,350 items) is the Dec 4 D4 lab store used in M3.
- **`globaledge_adam_v7`** is the next lab key.

None of these keys is used by Design C, whose keys start with `ge_poc_` (`ARCHITECTURE.md:133`).

## 5. Design C vs lab

Factual comparison only. Lab values are from config v0.6 and refer to run 7 unless marked.

| Setting | Lab (config v0.6) | Design C (section 3) |
| --- | --- | --- |
| Runtime | Course lab, a copy of "Project-2 RAG [Template]_v_2". n8n version not stated in v0.6 | Leo's local n8n `3.4.0` in Docker |
| Input data | Raw files (runs 1 to 6). D4 at `5d1c580` as three CSV upload files (run 7) | D4 at `a2916a5`, JSONL for news and filings, CSV for prices. `data/out/` is identical at the two commits |
| Ingestion route | Form Trigger with three file uploads, one binary Default Data Loader | Manual Trigger reading from disk, JSON loader per row |
| Store layout | One shared vector store for news, prices and filings | Two vector stores (news, filings) and Data Table `ge_prices` |
| Memory keys | `globaledge_adam_v6` | `ge_poc_news_v1`, `ge_poc_filings_v1` |
| News items | 489 | 489 |
| Filing items | 361 (cover and contents chunks included) | 345 (16 cover and contents chunks dropped) |
| Price rows | 500, embedded as documents | 500, in `ge_prices`, not embedded |
| Items at ingest | 1,350 items processed | 834 vectors (489 + 345) and 500 table rows |
| Splitter | One Recursive Character Text Splitter, 2,000 and 100 | News 2,000 and 0, filings 2,500 and 0 |
| Embeddings | `text-embedding-3-small`, 512 | `text-embedding-3-small`, 512 |
| Results returned | 10 (Chunk Limit and Retreive Chunks) | 5 per tool call |
| Pool before filtering | No filtering | 15 without a ticker, 1,000 with a ticker |
| Metadata filters | None | Date (news), ticker (both), section (filings), applied in Code after retrieval |
| Score cutoff | None | `null` constants, every non-empty result `found` until E8 |
| Citation in chunk text | Each row's text starts with its D4 id (run 7) | Bracketed header with the D4 id and source fields |
| Price calculation | The generator reads retrieved price rows | `get_prices` computes in JavaScript |
| Generator | `gpt-6-luna` (run 7). API settings not recorded in v0.6 | `gpt-6-luna`, Responses API, temperature omitted |
| Judge evidence | A second search (Retreive Chunks) on the same question | The agent's tool results from `intermediateSteps` (`ARCHITECTURE.md:514`). Not built |
