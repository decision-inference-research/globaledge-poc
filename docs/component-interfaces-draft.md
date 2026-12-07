# Component interfaces, draft (HQ#74)

Dates: 2026-11-17, rewritten 2026-11-23 for the Agentic RAG design and Adam's lab findings, updated 2026-11-24 to align runtime/ingestion notes with Leo's local-only n8n setup (`docs/ARCHITECTURE.md` v1.4), and synced 2026-12-01 (authorized by Leo following Tristan's and Richard's PR #4 reviews) to match `docs/ARCHITECTURE.md` v1.6 on retrieval `status` (`ok | unsupported | error`), `get_prices` nearest-earlier-row & staleness fields, and mixed-source answer-status precedence. Synced again 2026-12-01 to v1.10–v1.13 (Leo's authorization, Richard's second & third PR #4 reviews, Adam's `criteria-v0.3` §6 comment, and the Gemini and Claude checks), and 2026-12-02 to **v1.14–v1.15** (Leo's authorization, Richard's fourth PR #4 review at `c9c5225`, and Adam's PR #4 §5 & §7.3 check `7358535765` at `017d831`): what was observed is separated from what is only planned, and existing `status` enums and `ok`/`found` envelopes are unchanged. **More than wording:** §2.4 adds the search envelope's `message` row (on `error`, `unsupported` and `evidence_status: "none"`), §3 adds named `unsupported_tickers`, `supported_tickers`, and `insufficient_tickers` fields on `get_prices`'s `status: "unsupported"` / mixed responses and a `message` on `insufficient_evidence` (for Adam, HQ#76) plus the `ge_maintenance_lock` maintenance-prune interlock, §4 states what happens when no tool runs, specifies fixed text for refusals (disclosing both insufficient-observations and populated `unsupported_tickers` on mixed calls) and `ambiguous` replies (for Tristan, HQ#69), and §5 documents search envelopes / refusal coverage metadata for `Build Judge Input`, notes that both `error` and `ambiguous` runs skip the judge, and names answer `status`, `agent_draft`, `error_detail`, and per-call `message` (on failed, `unsupported`, `insufficient_evidence`, and `none` replies) in the audit list (for Adam, HQ#76). **Synced 2026-12-05 to v1.17 (approved by Leo as owner of the n8n side, `STATUS.md` #12b, #27, #29, #32):** changes the `chunk_id` value format in §2.4, §2.5 header examples, and §4 `citations` example to Chris's D4 record IDs (`N0495` for news, `TSLA-p125-c02` for filings), updates §2.5 ingestion rules to D4 (`data/out/`, pointing to `ARCHITECTURE.md` §4 while keeping store hygiene), and adds additive `get_prices` result fields and `T03` behavior notes in §3 (question 29, accepted by Leo); no field names, `status` values, or envelopes changed. Status: **proposal by Leo, not yet agreed** with Tristan, Adam or Chris. The architecture choice (Agentic RAG) is the team's. The field-level shapes below are still Leo's proposal. All JSON examples are mock values, not real data.

How design C behaves, its difficulties, build phases, experiments and fallbacks: `design-c-agentic-rag.md`. This file holds only the interfaces.

Sources: the Sprint 1 Architecture Research Guide (Nov 8, "Agentic RAG in detail"); Leo's local checks in `lab-feasibility.md`; Adam's retrieval output proposal v0.4 and M1 config v0.3 ([PR #2](https://github.com/decision-inference-research/globaledge-poc/pull/2), [PR #1](https://github.com/decision-inference-research/globaledge-poc/pull/1)). Adam's lab results are **sample** runs on the raw supplied files, author-reported. Leo's results are from his local n8n, not the lab. Earlier source-code notes below cite the `n8n@1.123.0` tag (originally observed on local `1.123.92`); Phase 0 checks and v1.10/v1.11 source reads use local n8n `3.4.0` (see Runtime boundary).

## Architecture: Agentic RAG

An AI Agent node runs the loop. It reads the broker's question, its system prompt and three tool descriptions, then decides which tools to call and with what arguments. It stops calling tools when it has enough evidence and writes a cited answer. The exchange is logged.

| Tool | Owner | Store | Section |
|---|---|---|---|
| `search_news` | Adam (HQ#63) | Simple Vector Store, news key | 2 |
| `search_filings` | Adam (HQ#63) | Simple Vector Store, filings key | 2 |
| `get_prices` | Leo (HQ#70) | Data table, never the vector store | 3 |

What this changes from the 17 Nov draft:

- **No separate router component.** Tool selection, query rewriting and company-to-ticker mapping happen inside the agent, through its system prompt and tool descriptions (Tristan, HQ#66 and HQ#67). The router fields from the old draft (`route`, `retrieval_query`, `ticker`, dates) are now the agent's tool-call arguments.
- **Design C, not A or B** (section 2.1). The judge reads the agent's intermediate steps.
- **One store per source.** The tools are separate and the Simple Vector Store has no metadata filters, so news and filings live under separate memory keys.
- **Price rows leave the vector store.** `get_prices` serves them.

## Shared rules

- Every response carries `status`: `ok`, `insufficient_evidence`, `unsupported`, `ambiguous` or `error`.
- A failed call returns `status: "error"` plus `message`. It never returns a bare empty list.
- Anything built from sample inputs carries `is_sample: true`.
- Field names use `snake_case`, defer to Chris's D4 schema wherever D4 names a field, and dates are ISO 8601.

## 1. Agent (Tristan, HQ#66, HQ#67, HQ#69)

Input: the broker's question (`chatInput` from the chat trigger).

Settings to agree:

| Setting | Proposal | Why |
|---|---|---|
| Chat model | OpenAI **`gpt-6-luna`** (agent/generation) and **`gpt-6.2-astra`** (judge) via n8n `3.4` credential **`OpenAI account`** (locked 2026-12-01; local Ollama `qwen2.5:7b` retired). Must support tool calling | Matches Adam's Run 4 / Research Guide production stack; small local models pick tools less reliably |
| System prompt | As-of date (the data ends about 22 April 2026); answer only from tool results; cite every claim by `chunk_id`; distinguish finite-catalog absence on `unsupported` calls from *"no matching news/filing excerpts were retrieved"* on retrieval `none` (`ARCHITECTURE.md` §6.3 Rule 4); no buy, sell or timing advice; cite a 10-Q by quarter end only and say its filing date is not in the data (HQ#72, `ARCHITECTURE.md` §6.3 Rule 1) | Guide, compliance constraints |
| Tool descriptions | Say what each tool holds and its limits, for example "prices are sparse weekly samples; always quote the date" and "filings cover Alphabet, Amazon, Apple and Tesla only, quarter ended March 2026" | The agent chooses from these |
| Max iterations | 5 | Guide. Each tool call is another model round trip, which counts against the 10-second target |
| Return Intermediate Steps | **On** | The judge and the audit log need every tool input and every chunk the agent saw (verified locally, `lab-feasibility.md`) |
| Memory | Off for the five-question runs | Keeps runs independent; follow-ups are optional |
| On Error | Continue, with the error output writing an `error` answer record | From Agent version 3, reaching Max Iterations throws an error instead of returning a partial answer (n8n source) |

Output: the agent's answer text plus `intermediateSteps`. A Code node after the agent builds the answer record in section 4.

## 2. Retrieval tools (Adam, HQ#63)

### 2.1 Why design C

| Design | What the answer model sees | What reaches the judge | Same chunks for both? |
|---|---|---|---|
| A. Template: Question and Answer chain plus a separate Retrieve Chunks for the judge | Chunk text only, no metadata (local run). The node returns only `response` (Adam, lab, sample) | Retrieve Chunks output | Only while query text, memory key, embeddings and top-K stay identical. The agent always rewrites the query, so A cannot work with an agent |
| B. Retrieve once, feed the same formatted chunks to a plain LLM chain and the judge | Chunk text with header | The same items | Yes, by construction, but no tool choice: it is fixed routing |
| **C. Agent with search tools, Return Intermediate Steps on** | Chunk text plus metadata | `intermediateSteps`: each tool input and every chunk returned | **Yes, if the judge reads `intermediateSteps`** |

C is the design the guide describes and the only one of the three that lets the model choose tools. It also closes two of Adam's open points: #4 (two searches or retrieve once: neither) and #9 (whether routing rewrites the question: it always does, and the judge no longer depends on it).

Evidence caveat, added 2026-11-23: the local comparison in `lab-feasibility.md` ("4 of 4 chunks matched; 2 of 4 after the agent rewrote") ran on stores inserted with Clear Store on. n8n clears the store before each embedding batch of 200 (section 2.5), so those stores probably held only the last batch of the PDF (chunks 401 to 468, late Tesla pages). The node-behaviour findings stand. The retrieval observations need a re-run with Clear Store off before anyone cites them.

### 2.2 How each tool is built

| Option | Score returned? | Filters (ticker, date, section) | Citation header | Effort |
|---|---|---|---|---|
| Vector Store node in "retrieve as tool" mode | **No**: the tool returns `pageContent` plus metadata (verified locally). n8n computes the scores and then drops them when it formats the tool output (`retrieveAsToolOperation.ts`) | None. The Simple Vector Store has no filter option | Only if it is in the chunk text at ingestion | Smallest |
| **Call n8n Sub-Workflow Tool**: a sub-workflow runs Retrieve Chunks in load mode, then a Code node | **Yes**: load mode returns `score` per chunk (Adam, lab) | The Code node filters on metadata after retrieval, which can return fewer than `top_k` items | The Code node adds it | One sub-workflow per tool |

**Locked by Leo (2026-12-01): the sub-workflow tool.** Without scores, the `weak` and `none` evidence rule (Tristan, HQ#68) and Adam's known-empty comparison (Netflix) have nothing to work from. The sub-workflow also gives the agent the guide's tool signatures, and its Code node is the derivation node Adam asks about in his open point #6.

**What Phase 0 observed, and what is still only planned.** T01 ran on n8n `3.4.0` (AI Agent 3.1, `toolWorkflow` 2.2, `vectorStoreInMemory` 1.4) with a throwaway **filings** probe on 472 sample chunks loaded through Split Pages. The production tools are not built.

| Behaviour | State | Evidence or where it is planned |
|---|---|---|
| Agent calls a sub-workflow tool, and the envelope and numeric scores reach `intermediateSteps` | Observed | `docs/benchmarks.md` T01, executions 7, 11, 13–18 |
| A store filled by one workflow is read by another through the same memory key | Observed | T01, executions 7–10 |
| `ticker` filter on filings, from the PDF page map, reported as `filters_applied: ["ticker"]` | Observed | T01, executions 11, 13–18 |
| A `section` argument that can't be applied is ignored and left out of `filters_applied` | Observed | T01, execution 11 |
| A 15-chunk pool can lose every chunk of the requested company (`ok` / `none`, 0 items) | Observed | T01, execution 18 |
| Whole-store filings search when `ticker` is given (the fix for execution 18) | Planned | `ARCHITECTURE.md` §5.3, Phase 2 |
| `search_news`: `since` / `until`, `matched_tickers` filter and its fallback | Planned | §4.2, §5.2, Phases 1 and 2 |
| `section` tags at ingestion and the `section` filter | Planned | §4.3, §5.3, Phases 1 and 2 |
| `unsupported` for an uncovered ticker, and `error` for an empty store | Planned; in the probe's code, but no execution took either path | §5.3, Phase 2 |
| `found` / `weak` / `none` from score cutoffs | Planned; the probe only reported whether items remained | §5.2, §5.3, E8 |

### 2.3 Request (the agent's tool-call arguments)

```json
{ "query": "Tesla shares fall", "ticker": "TSLA", "since": "2026-04-15" }
```

```json
{ "query": "demand and pricing risks", "ticker": "TSLA", "section": "Risk Factors" }
```

| Field | Tool | Type | Notes |
|---|---|---|---|
| `query` | both | string | Written by the agent. Recorded in `intermediateSteps` |
| `ticker` | both | string, optional | Filings: filters on the company from the PDF page map (observed in T01). News: the CSV has no ticker column, so ingestion tags `matched_tickers` from the text and the tool filters on that (planned, 2.5) |
| `since`, `until` | `search_news` | ISO date, optional | Filters on `published_at`. All news falls between 17 and 22 April 2026 |
| `section` | `search_filings` | string, optional | Filters only on chunks that carry a section tag. Ingestion tags sections from the Item headings (planned; open question 8 covers live data). T01's chunks had no tag, and the probe ignored the argument |

`top_k` is fixed inside the tool, not chosen by the agent. Filters run after the similarity search, so the tool searches a larger pool first: 3 × `top_k`, except that both tools search the whole store when `ticker` is given, because a 15-chunk pool lost every Tesla chunk in T01 execution 18 (filings) and three of the four Amazon articles in T04 execution 117 (news; Leo, 2026-12-06, question 36) (planned; `ARCHITECTURE.md` §5.2, §5.3). `filters_applied` lists only the filters that really ran. A filter that could not be applied (no tag on the chunks, or the news `ticker` fallback, which keeps the date-filtered results when no article matches) is left out of the list, so the agent never assumes a filter it did not get.

### 2.4 Response

Envelope, once per call:

| Field | Values | Meaning |
|---|---|---|
| `status` | `ok` \| `unsupported` \| `error` | `ok` for normal search responses; `unsupported` when `search_filings` receives an out-of-scope ticker outside the four covered 10-Q companies (`GOOGL`, `AMZN`, `AAPL`, `TSLA`) (matches Shared rules and `get_prices`); `error` when the store is empty (restart wiped it, or ingest never ran). An empty store is a pipeline fault, not "no evidence" |
| `evidence_status` | `found` \| `weak` \| `none` | Similarity search always returns `top_k` items, even for Netflix, so relevance is judged here, not by an empty list. Rule TBD with Tristan (HQ#68) after Adam's Netflix scores. No cutoff proposed. News and filing scores come from separate stores and are not assumed comparable |
| `filters_applied` | list | The arguments that actually filtered, for example `["since"]` |
| `message` | string or null | Why the call returned what it did. Set on `error` and `unsupported`, and on `evidence_status: "none"` (for example "No matching news articles were retrieved within the requested date filter."); omitted or null on `found` and `weak`. Recorded in the audit log and passed to the judge (§5; planned, `ARCHITECTURE.md` §5.2, §5.3) |

Items, one per chunk in rank order:

| Field | Type | News | Filings |
|---|---|---|---|
| `chunk_id` | string | D4 `news_id` from `data/out/news_records.jsonl` (e.g., `N0495`) | D4 `chunk_id` from `data/out/filing_chunks.jsonl` (e.g., `TSLA-p125-c02`) |
| `chunk_text` | string | Chunk text, starting with a citation header (2.5) | Same |
| `score` | number or null | Similarity, not a probability. Null only if the built-in tool is chosen (2.2) | Same |
| `source_type` | `news` \| `filing` | Set once per loader in metadata | Same |
| `company` | string or null | Null unless tagged; never guessed | From the PDF page map (2.5) |
| `ticker` | string or null | Null unless the text matches exactly one ticker (planned, 2.5) | From the page map |
| `title` | string | `title` column | Company name plus "Form 10-Q" |
| `outlet` | string or null | The CSV `source` column. Not called `source`, because the Default Data Loader writes its own `source: "blob"` | Null |
| `published_at` | ISO 8601 or null | `published_at` column | Null |
| `filing_period_end` | date or null | Null | 2026-03-31; Apple 2026-03-28. Period end, not filing date. The data holds no filing date (HQ#72) |
| `filing_page_pdf` | integer or null | Null | The page number of the per-page extraction, or `metadata.loc.pageNumber` on the Split Pages fallback (2.5). PDF page, not printed page |
| `url` | string or null | `url` column | Null |
| `is_sample` | boolean | | |

`loc.lines` is never cited. For CSV chunks it counts lines within one record. For PDF chunks it counts lines across the whole document, or within a page when pages are split (Adam, v0.4 correction).

### 2.5 Ingestion and store rules

**Store hygiene (Adam's lab findings, confirmed against n8n source):**

- **Clear Store stays off.** From node version 1.1 the Vector Store insert embeds documents in batches (`embeddingBatchSize`, default 200), and the in-memory store deletes the key's contents at the start of every batch when Clear Store is on (`insertOperation.ts`, `MemoryVectorStoreManager.addDocuments`). Only the last batch survives. Adam's sample run 2 kept 53 of 1,253 items.
- **A fresh memory key for every ingest**, starting at `ge_poc_news_v1` and `ge_poc_filings_v1` (`ge_poc_news_v<N>` / `ge_poc_filings_v<N>`). With Clear Store off, a second ingest into the same key duplicates every chunk. Change the key on the insert node and on every search node that reads it, log it per run, and never reuse a retired key.
- **Locked team key prefix (`ge_poc_`):** Do not use the guide's `financial_rag_store` or Adam's sample keys (`globaledge_adam_v1`–`_v3`). Confirmed by Leo (2026-11-24).
- **Item count is not proof of a load.** The insert node counts items processed, not items in the store. After each ingest, run one probe per store and check that it returns the expected source **with zero duplicate `chunk_id`s** (hardened per Adam's Nov 24 Run 4 finding on `_v2`).

**D4 ingestion (`data/out/`, PR #5 `a2916a5`; full rules in `docs/ARCHITECTURE.md` §4):**

- **News (`data/out/news_records.jsonl`, `ARCHITECTURE.md` §4.2):** Load one row per item for `retrievable == true` (**489** rows; D4 already excluded the 5 consent pages and 6 duplicates, while Leo kept the 7 same-title syndicated copy groups with `story_group_id` in metadata; `is_sample: false`). Rename D4's `source` to `outlet` (Default Data Loader overwrites `source`), keep deterministic regex multi-entity tagging (`matched_tickers`, single-match `ticker`/`company`), prepend the citation header to D4's `embed_text` (e.g., `[N0000 | DW (English) | "Apple switches CEO: What it means for the iPhone maker" | 2026-04-21T11:17:00Z | url]`), and load through a 2,000-char no-split splitter (longest kept `embed_text` is 691 chars).
- **Filings (`data/out/filing_chunks.jsonl`, `ARCHITECTURE.md` §4.3):** Load pre-chunked D4 passages filtered to `page_kind == "body"` (**345** chunks: GOOGL 61, AMZN 95, AAPL 73, TSLA 116; 16 `cover`/`toc` chunks dropped; `is_sample: false`; supersedes the raw PDF `joinPages: false` and `Split Pages` paths). Map `filing_period_end` ← `period_end`, `filing_page_pdf` ← `pdf_page`, `title` = `<company> Form 10-Q`, keep D4's `section` names verbatim (e.g., `Part II, Item 1A: Risk Factors`), prepend the citation header to D4's `embed_text` (e.g., `[TSLA-p125-c02 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 125]`), and load through a 2,500-char passthrough splitter (longest kept chunk is 1,560 chars).
- **Both stores (`ARCHITECTURE.md` §4.1, §4.5):** Pin consistent embeddings across ingestion and both search sub-workflows — OpenAI **`text-embedding-3-small`** at **`512` dimensions** via n8n `3.4` credential **`OpenAI account`** (locked 2026-12-01; changing model or dimensions requires a fresh `_vN` re-ingest and E8 recalibration) — and read local `data/out/` files directly via `Manual Trigger` + `Read/Write Files from Disk` (`/home/node/.n8n-files/data/out`). Verify each 200-item insert batch with per-batch D4 sentinel E0 probes.

## 3. Price tool (Leo, HQ#70): `get_prices`

Exposed to the agent as a tool. Reads a data table loaded once from the parsed price rows. Prices never enter the vector store.

Input:

```json
{ "operation": "pct_change", "tickers": ["AAPL"], "date_from": "2026-01-02", "date_to": "2026-03-31" }
```

Output (example `pct_change` and exact-date `lookup`):

```json
{
  "status": "ok",
  "tool": "get_prices",
  "results": [
    {
      "ticker": "AAPL",
      "operation": "pct_change",
      "value": 4.2,
      "unit": "percent",
      "formula": "(close_end - close_start) / close_start * 100",
      "start": { "date": "2026-01-05", "close": 100.0 },
      "end": { "date": "2026-03-27", "close": 104.2 },
      "observations_used": 2,
      "days_stale": 4,
      "available_from": "2025-10-24",
      "available_to": "2026-04-20",
      "is_sample": true
    }
  ]
}
```

```json
{
  "status": "ok",
  "tool": "get_prices",
  "results": [
    {
      "ticker": "TSLA",
      "operation": "lookup",
      "requested_date": "2026-04-22",
      "date": "2026-04-10",
      "actual_date": "2026-04-10",
      "days_stale": 12,
      "exact_match": false,
      "open": 250.0,
      "high": 255.0,
      "low": 248.0,
      "close": 252.4,
      "volume": 82000000,
      "available_from": "2025-11-13",
      "available_to": "2026-04-10",
      "is_sample": true
    }
  ]
}
```

Output (example unknown ticker — `status: "unsupported"`, proposed additive fields for Adam's `judge-prompt-v0.3`, `ARCHITECTURE.md` §5.4):

```json
{
  "status": "unsupported",
  "tool": "get_prices",
  "message": "Ticker(s) not in the 23 tracked price instruments: NFLX.",
  "unsupported_tickers": ["NFLX"],
  "supported_tickers": ["AAPL", "AMZN", "GOOGL", "TSLA", "MSFT", "JPM", "SAP", "0700.HK", "7203.T", "9984.T", "AZN.L", "BHP.AX", "SHEL.L", "SPY", "QQQ", "BTC-USD", "ETH-USD", "CL=F", "GC=F", "SI=F", "EURUSD=X", "GBPUSD=X", "USDJPY=X"],
  "results": []
}
```

- Calculations are deterministic code, never model output. Zero synthetic or interpolated prices.
- **Active load & maintenance interlock (`ARCHITECTURE.md` §4.4, §5.4; `T03`):** The tool checks `ge_maintenance_lock` first (routing to a separate `Maintenance Error` end node with `status: "error"` while an active unexpired `Prune Old Price Loads` interlock is held), then `Read Active Price Load` filters `ge_ingestion_log` for `state = "verified"` and `ingestion_ok = true`, followed by `Select Active Load` (picking the highest `id` in code) and a separate `Missing Load Error` end node when no verified load exists. `GE · ingestion` is strictly append-only on `ge_prices` (old loads are pruned separately via an interlocked manual maintenance step). With no verified load, or one whose row/ticker count disagrees with the log row, it returns `status: "error"` with `message`, never results from a partial load.
- **Arguments & validation (`T03`, question 29h):** Missing, `null`, or blank (`""`/whitespace-only) `date_from`/`date_to` mean omitted; blank entries in `tickers` are dropped first. Dates are checked as real calendar dates in `YYYY-MM-DD` form (UTC round-trip check, rejecting e.g. `2026-02-30`). Malformed arguments (unknown `operation`, empty `tickers` after dropping blanks, non-calendar/non-ISO date, or `date_from > date_to`) return `status: "error"` with `message` naming the argument(s).
- **Missing requested date (`lookup`):** `lookup` resolves `requested_date = date_to || date_from || null`. If `requested_date` falls within the covered price dataset (`2025-10-23` to `2026-04-23`) and a real observation exists on or before that date, return the **nearest earlier real observation** with `requested_date`, `actual_date` (also echoed as `date`), `days_stale` (`max(0, calendar_days_utc(ref_date - actual_date))`, where `ref_date` is `requested_date` for explicit `lookup`s—including `date_from`-only calls—and `2026-04-22` only when undated), and `exact_match` (`actual_date === requested_date` when dated; **`days_stale === 0` when undated**, question 29d). If **no prior row exists** (before `available_from`) or `requested_date` falls outside `2025-10-23` to `2026-04-23`, return `status: "insufficient_evidence"` with `observations_used: 0`, `available_from`, `available_to`, `nearest_prior_date` (last row strictly before `requested_date`, or `null` if none, question 29e), per-ticker `insufficient_tickers` detail, and a `message`.
- **Range & multi-row operations (`pct_change`, `range_summary`, `latest_n`; additive result fields accepted by Leo, question 29):**
  - `pct_change` and `range_summary` compute strictly over real observations inside `[date_from, date_to]` (omitting `date_from` starts at the ticker's first row; omitting `date_to` has no upper bound; `days_stale` `ref_date = date_to || "2026-04-22"`). **`observations_used` counts all real rows in the window** (e.g., `14` for `AAPL` `2026-01-02..2026-03-31`, not `2`, question 29c). Too few rows (`< 2` for `pct_change`, `0` for `range_summary` or `latest_n`) produces an `insufficient_tickers` entry with `observations_used`, `available_from`, `available_to`, and `nearest_prior_date` (last row strictly before `date_from` for `pct_change`/`range_summary`, or `null` if none; always `null` for `latest_n`, question 29e).
  - **`range_summary` result fields (additive, question 29b, 29n):** `{ ticker, operation, min_close, max_close, start, end, pct_change, unit: "percent", formula, observations_used, days_stale, available_from, available_to, is_sample }`, with **`pct_change: null` on a 1-row window** (never `0`).
  - **`latest_n` result fields (additive, fixed `N = 5`, no `n` argument, question 29a):** `{ ticker, operation, observations: [{ date, open, high, low, close, volume }], start, end, observations_used, days_stale, available_from, available_to, is_sample }`, where `observations` is oldest first, `start` and `end` are `{ date, close }` of the first and last returned rows, and `days_stale` uses `end.date`.
  - **Caveat result fields (additive, question 29f):** every `SPY` result carries `instrument_note: "S&P 500 ETF (not the S&P 500 index)"`; any result built from ≥1 row with `ohlc_anomaly === true` carries `data_quality_warning: "Source row has high below open or close, or low above them; values shown as recorded."`.
- **Exchange-local trading dates & undated queries:** The price file uses exchange-local trading dates (`2026-04-22` US/EU, `2026-04-23` for `0700.HK` HKEX). Undated `lookup` / `latest_n` and open-ended relative windows (`"right now"`, `"this week"`, `"this year"`) omit `date_to` to return through each ticker's latest real row with `days_stale` clamped `≥ 0` (so `0700.HK` `2026-04-23` reports `days_stale: 0`, `exact_match: true`, never `-1`); explicit `date_to` strictly filters `date <= date_to`.
- **Tickers, request order, empty lists, top-level copy & message formats (`T03`, question 29i–m):** Tickers are trimmed, upper-cased, alias-mapped, and deduplicated; results preserve **request order** after mapping. When all requested tickers are unknown (e.g., `NFLX`), `get_prices` returns `status: "unsupported"`, `message: "Ticker(s) not in the 23 tracked price instruments: <list>."` (`, `-joined), `unsupported_tickers`, `supported_tickers` (all 23 tickers), and `results: []`. On mixed known+unknown calls, known tickers are computed (`status: "ok"` if ≥1 known ticker produced results, else `"insufficient_evidence"`), and `unsupported_tickers` + `supported_tickers` are attached. **Empty lists are omitted:** omit `unsupported_tickers`/`supported_tickers` when all tickers are known, and omit `insufficient_tickers` when empty. Copy the single `insufficient_tickers` entry's four fields (`observations_used`, `available_from`, `available_to`, `nearest_prior_date`) to the top level **only when `status === "insufficient_evidence"` and `insufficient_tickers.length === 1`** (never on `ok`, question 29m). `ok` replies carry **no `message`**; `insufficient_evidence` replies carry `"Insufficient price observations for <T> (data <from> to <to>)"` (`, `-joined for multiple tickers, followed by `"; ticker(s) not in the 23 tracked price instruments: <list>"` if any were unknown, ending with `"."`). `start.date` / `end.date` / `actual_date` always report the rows actually used.
- Tickers are the file's own symbols, including `BTC-USD`, `EURUSD=X` and `GC=F`. `SPY` is the S&P 500 ETF, not the index; answers must say so (carried via `instrument_note`).
- Data tables worked locally (create, insert, read, delete; 50 MB limit). Confirmed on n8n `3.4.0` in Phase 0 (T01 execution 7).

## 4. Answer record (Tristan, HQ#69)

Built by a Code node from the agent's answer and `intermediateSteps`:

```json
{
  "status": "ok",
  "answer": "(mock answer text)",
  "citations": ["TSLA-p125-c02"],
  "calculations": [{ "ticker": "AAPL", "operation": "pct_change", "value": 4.2, "unit": "percent" }],
  "tools_called": ["search_filings", "get_prices"],
  "evidence_status": "found"
}
```

- `citations` are `chunk_id` values that appear in `intermediateSteps`. A cited id that no tool returned, or a citation marker that is not a well-formed id (such as `[news:abc]` or `[filing:112]`), is a compliance fault (`citation_check_passed: false` in `ge_audit_log`), even next to valid citations: it is stripped from `citations`, the unverified draft is archived in `ge_audit_log`, and the Answer Record returns `status: "error"` with a compliance-safe fallback message instead of returning the fabricated citation text to the broker. For valid price-only answers (`calculations` populated, no document chunks used), citation verification passes when each referenced ticker and exact date appears in `answer`.
- **Mixed-source status precedence:** If any tool returned `status: "error"` (or citation verification failed), `status` is `"error"`. If **at least one** source returned usable evidence (any search returned `found` or `weak`, **or** `get_prices` returned `status: "ok"` with data), `status` is `"ok"` (`evidence_status` = `"found"` if any search is `"found"` or `get_prices` returned `"ok"`, else `"weak"`), and `answer` explicitly discloses any missing/insufficient second source (e.g., `AMZN` having only 1 price row in Apr 20–22, or valid prices when news returns `none`). When **no tool runs** (a clarifying question, or a question the data can't cover at all), `evidence_status` is `"none"` and `status` is `ambiguous`, `unsupported` or `insufficient_evidence`, as tagged by the agent (default `insufficient_evidence`; planned, `ARCHITECTURE.md` §6.5). The tag is ignored once any tool has run. When ≥1 tool runs and **zero** tools return usable evidence, `evidence_status` is `"none"`, and `status` is `"unsupported"` strictly when *every* called tool returned `"unsupported"` (no `search_news` ran), or `"insufficient_evidence"` in all remaining zero-usable-evidence cases (including filings-only `ok`/`none`, news-only `ok`/`none`, price `insufficient_evidence`, and Q05).
- **Refusal and clarifying answers:** `insufficient_evidence` and `unsupported` show fixed refusal text built from the tool results (plus the coverage line), evaluating `get_prices` insufficient-observations lines and populated `unsupported_tickers` lines independently so mixed calls disclose both; `ambiguous` shows fixed clarification text with no agent-authored text or factual premises. All three go with `evidence_status: "none"`. Only `ok` shows the agent's own answer (planned, `ARCHITECTURE.md` §6.5 step 4).
- **Error answers:** when a tool fails, the agent fails or the audit row can't be written, the record has `status: "error"` and a fixed `answer` text with the execution id. The agent's draft, partial answers and provider messages are never shown. The answer is returned only after its audit row is written; if that write fails, the broker gets the fixed error and no answer (planned, `ARCHITECTURE.md` §6.5 step 4, §7.1).

## 5. Evaluation and audit inputs (Adam, HQ#76; Leo, HQ#75)

**Judge inputs under design C** (replaces the template's Combine Chunks path in Adam's V1 criteria, section 6):

| Input | Source |
|---|---|
| Question | `chatInput`, the broker's question. The agent's rewritten queries appear inside each tool call's evidence header |
| Chunks | Every search call's structured header/envelope (`tool`, `input`, `status`, `evidence_status`, `filters_applied`, `message`, `returned_count`) plus every returned chunk formatted with its citation header—still emitting the `[tool_result: <tool>]` envelope block when `items` is empty (`unsupported` or `none`). Every `get_prices` JSON output (including `unsupported_tickers` and `supported_tickers` on unknown tickers). `[no_tools_called]` on 0-tool judged refusals. On refusal runs (`insufficient_evidence` / `unsupported`) only, one labelled `[system_metadata: dataset_coverage]` block grounding the fixed coverage line (omitted on `ok` runs). Blocks separated by `---` (planned, `ARCHITECTURE.md` §7.2) |
| Answer | The broker-facing answer text (checked agent text on `ok`; fixed refusal text on `insufficient_evidence` and `unsupported`; `error` and `ambiguous` runs skip the judge) |

`context_precision` is then judged over all returned items from all calls, not one top-K list.

**Audit log** (guide: every exchange kept, SEC 17a-4). Proposal: one data table row per question with timestamp, question, `status`, answer, `agent_draft` (on non-`ok` non-error replies showing fixed text), each tool call (name, input, per-call `status`, `evidence_status`, `filters_applied`, `returned_count`, and `message` on failed, `unsupported`, `insufficient_evidence`, and `none` replies), the `chunk_id` values returned, `citation_check_passed`, `citation_fault_detail`, `error_detail`, model id, memory keys and run configuration. Separate from the evaluation table.

## Runtime boundary

- **Inside local n8n (`2.49` / parallel `3.4`, loopback only):** the agent, the two search sub-workflows, `get_prices`, two Simple Vector Store keys (`ge_poc_news_vN` / `ge_poc_filings_vN`), the `ge_prices` data table, Code nodes for headers, filters and calculations, plus `ge_audit_log`, `ge_evaluations`, and `ge_ingestion_log`. Course-lab portability is out of scope; teammates reproduce via committed `n8n/*.json` exports.
- **Outside n8n:** OpenAI production models via n8n `3.4` credential **`OpenAI account`** (`gpt-6-luna` chat, `text-embedding-3-small` at `512` dims, `gpt-6.2-astra` judge; local `.env` / key files verified gitignored via `.gitignore`, referred to by credential name only). Local Ollama (`qwen2.5:7b` / `nomic-embed-text`) is retired.
- The Simple Vector Store is lost on every n8n restart. Re-ingest under fresh `_vN` keys after every restart, run E0 probes, and log it.

## Adam's open points (v0.4, section 10) under this draft

| # | Adam's open point | Under this draft | Still to do |
|---|---|---|---|
| 1 | Ingestion route | `Manual Trigger` + `Read/Write Files from Disk` (`data/`) for local-only runtime | None (confirmed 2026-11-24) |
| 2 | Team memory key | `ge_poc_news_v1` / `ge_poc_filings_v1` (`Clear Store: OFF`, bump `_vN` per ingest) | None (confirmed 2026-11-24) |
| 3 | One store or one per source | One per source (`ge_poc_news_vN`, `ge_poc_filings_vN`) | None, if the team accepts this draft |
| 4 | Two searches or retrieve once | Neither: agent with `Return Intermediate Steps: ON` | None, if accepted |
| 5 | Price rows in the store | Out (served by `get_prices` over `ge_prices`) | None, if accepted |
| 6 | Derivation node | Code nodes in ingestion and each search sub-workflow | Sub-workflow tool verified in Phase 0 (T01); the production tools are not built |
| 7 | 10-Q labels from Chris | Unblocked locally via PDF page splitting + page map + Tesla cleanup (`is_sample: true`) | Page split verified in Phase 0 (T01); D4 (PR #5) awaits review before any swap to `is_sample: false` |
| 8 | `weak` evidence rule | Needs scores, so needs the sub-workflow tool | Tristan, after E8 score calibration (including Netflix) |
| 9 | Does routing rewrite the question | Yes, always; the judge reads `intermediateSteps` | None |

## Mapping needed from Chris

Chris to confirm for the validated handoff:

- whether news rows will carry a ticker or company tag, and who adds it;
- whether the 10-Q arrives pre-split into company-and-page-headed pieces, or ingestion applies Split Pages and the page map (2.5);
- whether Tesla whitespace normalisation and news de-duplication happen in D2/D3 or at ingestion;
- whether prices arrive as parsed columns or as the original `price_summary` sentences (a regex parsed 500 of 500 sample rows).

## Open questions (status as of 2026-12-01)

1. ~~Search tools: sub-workflow or built-in retrieve-as-tool?~~ **Resolved in `ARCHITECTURE.md` v1.2:** `Call n8n Sub-Workflow Tool` primary (verified in Phase 0 T01 and locked 2026-12-01), built-in as fallback.
2. ~~Ambiguous question: clarify or best guess?~~ **Resolved in `ARCHITECTURE.md` v1.2:** Option 1 — answer broad queries with stated assumptions; reserve `ambiguous` for unresolvable prompts.
3. ~~Company names to tickers mapping?~~ **Resolved in `ARCHITECTURE.md` v1.2:** Deterministic regex/keyword lookup table in code (Section 3.4) + tool descriptions.
4. **Open:** Rule for `evidence_status` `weak` and `none`, from real scores via Experiment E8. (Tristan, HQ#68; Adam)
5. ~~Which price operations beyond lookup and percent change?~~ **Resolved in `ARCHITECTURE.md` v1.2:** 4 ops (`lookup`, `pct_change`, `latest_n`, `range_summary`).
6. ~~Rule when a requested price date has no row?~~ **Resolved in `ARCHITECTURE.md` v1.5/v1.6:** Nearest earlier real observation on or before `requested_date` (zero synthetic values), returning `requested_date`, `actual_date`, `days_stale` (clamped `≥ 0`), and `exact_match`; returns `insufficient_evidence` (`observations_used: 0`, `available_from`, `available_to`) only when no prior row exists or the requested period is outside `2025-10-23` to `2026-04-23`.
7. ~~News vs. earlier price end-date gap?~~ **Resolved in `ARCHITECTURE.md` v1.2:** Always surface `available_to` and explicitly disclose the date gap.
8. **Open (D4 swap):** Who tags filing sections (e.g., Item 1A Risk Factors) for live data? Ingestion is planned to tag them with a deterministic SEC Item regex (`is_sample: true`; not built) until Chris's D4 is reviewed.
9. ~~Which chat model calls tools reliably?~~ **Resolved (2026-12-01):** OpenAI **`gpt-6-luna`** (agent/chat) + **`text-embedding-3-small`** (`512` dims) + **`gpt-6.2-astra`** (judge) via n8n `3.4` credential **`OpenAI account`** (local Ollama retired). `gpt-6-luna` and the embeddings ran live in Phase 0 (T01 execution 7, temperature omitted); `gpt-6.2-astra` is not yet run on this endpoint. Measure tool-choice accuracy in E3.
10. ~~Is a feed-everything baseline in scope?~~ **Resolved in `ARCHITECTURE.md` v1.2:** Yes — E6 benchmarks Basic RAG, Agentic RAG, and Feed Everything (using OpenAI API key).
11. ~~The five required questions (`Q01–Q05`)?~~ **Resolved (2026-11-24):** Exact wording confirmed by Adam on PR #4 (along with `snake_case` `ge_evaluations` columns) and recorded in `docs/ARCHITECTURE.md` §7.4.
