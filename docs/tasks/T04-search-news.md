# T04: GE · search news (HQ#63)

> **Status: APPROVED by Leo (2026-12-06). Ready for Codex once T02 is accepted** (Claude, 2026-12-05; revised after Gemini's review, and on 2026-12-06 for D4 and `ARCHITECTURE.md` v1.17). It needs T02's accepted news store. The store holds D4's 489 news rows, with D4 ids (`N0000`–`N0499`) as `chunk_id` (questions 12b, 27, 32). The choices marked "(Q31)" were question 31; **Leo accepted all six on 2026-12-05**, and v1.17 §5.2 now says the same. **Revised 2026-12-06 after question 36 (Leo: "whole store"; `ARCHITECTURE.md` v1.17 Part G):** with a ticker, the tool now searches the whole store, as T05 does. Codex's first build (executions 115–133 and 150) passed every check but Q01; the rework re-runs only the ticker tests listed under acceptance.

Goal: build `search_news` as a sub-workflow tool that searches the news store, applies the date and ticker filters after retrieval, and returns the interface's envelope and items, with placeholder score cutoffs until E8.

Architecture section: `docs/ARCHITECTURE.md#52-tool-1-search_news-ge--search-news-hq63` (v1.17), with §3.1, §3.2, §4.2 (what the stored chunks hold) and §6.4. Gate: Phase 2, news part. Interface: `docs/component-interfaces-draft.md` §2.3–2.5 and Shared rules.

Input:

Tool-call arguments (interface §2.3):

```json
{ "query": "Amazon analyst upgrades and earnings sentiment", "ticker": "AMZN", "since": "2026-04-20" }
```

`query` is required. `ticker`, `since` and `until` are optional. A missing, `null` or blank value means the argument was left out; callers send `""` for an omitted argument (T01 did).

Output:

One item per call (interface §2.4; mock text and score):

```json
{
  "status": "ok",
  "evidence_status": "found",
  "filters_applied": ["since", "ticker"],
  "items": [
    {
      "chunk_id": "N0489",
      "chunk_text": "[N0489 | … | \"Amazon Gets a Double Upgrade From BofA and KeyBanc Ahead of Earnings: Is $325 the New Floor?\" | 2026-04-20T15:30:… | https://…]\nAmazon Gets a Double Upgrade From BofA and KeyBanc Ahead of Earnings: Is $325 the New Floor?\n\n…",
      "score": 0.61,
      "source_type": "news",
      "company": "Amazon",
      "ticker": "AMZN",
      "title": "Amazon Gets a Double Upgrade From BofA and KeyBanc Ahead of Earnings: Is $325 the New Floor?",
      "outlet": "…",
      "published_at": "2026-04-20T15:30:…",
      "filing_period_end": null,
      "filing_page_pdf": null,
      "url": "https://…",
      "is_sample": false
    }
  ]
}
```

An empty or unloaded store returns `{ "status": "error", "message": "News vector store is empty or key not loaded. Re-run GE · ingestion.", "items": [] }`. When `evidence_status` is `none`, the envelope carries a `message`. On `found` and `weak` it has none.

Nodes expected:

One workflow, `GE · search news (HQ#63)`, exported to `n8n/ge-search-news.json`, laid out left to right:

| Node | Type | Settings |
|---|---|---|
| `When Called by Agent` | executeWorkflowTrigger 1.1 | Inputs `query`, `ticker`, `since`, `until` (all strings) |
| `Search Config` | set | `memory_key` (the accepted T02 news key, e.g. `ge_poc_news_v1`), `top_k: 5`, `pool_k: 15`, `full_store_k: 1000`. The only node edited on a key bump |
| `Retrieve News Chunks` | vectorStoreInMemory ≥ 1.2 (1.4 in T01), `load` | Memory key resource locator from `Search Config`; prompt `={{ $('When Called by Agent').first().json.query }}`; `topK` = `full_store_k` when the trigger's `ticker` is non-blank, else `pool_k`; metadata on; **Always Output Data on** |
| `Embeddings (text-embedding-3-small, 512d)` | embeddingsOpenAi 1.2, sub-node | `OpenAI account`, **`dimensions: 512`**, as in T02 |
| `Filter, Score & Format News` | code, run once for all items | Every rule below. Constants `NEWS_SCORE_FOUND` and `NEWS_SCORE_WEAK` at the top, both `null` until T06. Returns exactly one item |

Plus one sticky note at top left: purpose, input, output, HQ#63, memory key, date. Start from the T01 probe's code (`n8n/ge-phase-0-search-probe.json`, `Format Probe Response`); it handled filings, so most of it changes.

**Rules (§5.2)**

**Pool (question 36, v1.17 Part G):** `topK` is `full_store_k` (1,000, above the 489 articles) whenever `ticker` is non-blank after trimming, whatever ticker it is, `NFLX` included. Otherwise it is `pool_k` (15). The rules below run on whichever set was retrieved.

1. **Empty store:** if `Retrieve News Chunks` gave no item with a `document` (0 items, or only `{}` placeholders), return the error above. It is never `evidence_status: "none"`.
2. **Dates:**
   - `since` and `until` compare with the first 10 characters of `metadata.published_at`, inclusive at both ends, so `until: "2026-04-21"` keeps 21 April 23:59 UTC.
   - A value that isn't a real calendar date in `YYYY-MM-DD` form (it must format back to the same string in UTC, so `2026-02-30` fails) is ignored and left out of `filters_applied` (Q31b).
   - A date filter that ran is listed as `"since"` or `"until"`.
   - **If the date filters leave no chunk, stop:** return the date-filter `none` in rule 5 without applying the ticker filter, and list only the date filters.
3. **Ticker:** trim, upper-case and map aliases as in T03 (`GOOG` → `GOOGL`, `BTC` → `BTC-USD`, `ETH` → `ETH-USD`, `GOLD` → `GC=F`, `OIL` → `CL=F`). Keep chunks whose `metadata.matched_tickers` contains the ticker. Accept it stored as a JSON string or as an array, whichever T02 recorded. If that leaves 0 chunks while date-filtered chunks remain, use the date-filtered chunks and leave `"ticker"` out of `filters_applied`. `search_news` never returns `unsupported`; an unknown ticker such as `NFLX` takes this fallback.
4. **Order:** dates first, then ticker, then highest `score` first. Drop a repeated `chunk_id`, keeping the first. Keep the first `top_k`.
5. **`evidence_status`:**
   - Nothing left after the date filters: `none`, `items: []`, and `message: "No matching news articles were retrieved within the requested date filter."`
   - Otherwise, using the highest score left (Q31a): `found` if it is at least `NEWS_SCORE_FOUND`; `weak` if it is at least `NEWS_SCORE_WEAK`; else `none`, with `message: "No matching news articles were retrieved above the evidence score cutoff."` and the items kept (Q31c).
   - While a constant is `null`, its test passes, so before E8 every non-empty result is `found`. Runs made before T06 are labelled pre-E8 and stay out of the deck.
6. **Items:** exactly the interface §2.4 fields, in that order: `chunk_id`, `chunk_text` (the stored `pageContent`, which starts with the `[<news_id> | …]` header), `score`, `source_type`, `company`, `ticker`, `title`, `outlet`, `published_at`, `filing_period_end: null`, `filing_page_pdf: null`, `url`, `is_sample` (a boolean even if stored as text). `company` and `ticker` are `null` when stored as `null`, `""` or `"null"`. `is_sample` is `false` for D4. No `matched_tickers`, `story_group_id` or `source` field.
7. Read-only: no writes, no HTTP calls, no chat model.

**Build notes**

- The memory key is a resource locator: `{ "__rl": true, "mode": "id", "value": "={{ … }}" }`. T01 only used a literal key, so an expression there is unverified on `3.4.0`. Confirm the resolved value in an execution. If the node doesn't expand the expression, put the literal key on `Retrieve News Chunks` and say in the sticky note that a key bump edits that node.
- `topK` is an expression too. It worked in the first build, so no fallback should be needed. If it ever fails, use T05's fallback: `Has Ticker?` (if) feeding `Retrieve News Chunks (whole store)` at a literal 1000 and `Retrieve News Chunks (pool of 15)` at a literal 15, sharing the one Embeddings node.
- A whole-store call returns up to 489 documents into the Code node. Read only the Code node's reply and, where asked, `chunk_id` and `score` from the retrieve output.
- Never hard-code the query. Adam's Run 3 lesson is that a fixed prompt returns the same chunks for every question.
- Logic-only tests may pin `Retrieve News Chunks` to output captured from a real execution (0 paid calls). Label pinned runs as pinned in `docs/benchmarks.md`, and remove the pin before export.
- Build through MCP. List any CLI or owner-session step in the handoff.

Test data:

The news store from T02's accepted run (its key is in `STATUS.md`, **Vector stores loaded**). A container restart empties it: re-run `GE · ingestion` with a bumped key, then update `Search Config`. Tagged rows on D4's 489 kept rows (T02's expected values, measured by Claude on 2026-12-06):

| Ticker | Kept rows | Multi-entity among them |
|---|---|---|
| `AMZN` | `N0269`, `N0424`, `N0433`, `N0489` (all 2026-04-20 or later) | `N0269`, `N0424`, `N0433` |
| `JPM` | `N0305`, `N0321`, `N0372` | `N0305` (`["JPM","SPY"]`) |
| `TSLA` | `N0269`, `N0337`, `N0424` | `N0269`, `N0424` |
| `AAPL` | `N0000`, `N0035`, `N0036`, `N0088`, `N0110`, `N0138`, `N0192`, `N0268`, `N0269`, `N0313`, `N0327`, `N0333`, `N0383`, `N0424`, `N0470`, `N0485` | `N0269`, `N0313`, `N0327`, `N0333`, `N0383`, `N0424`, `N0470`, `N0485` |

A paid call is one query embedding. A harness is optional; if you build one, name it `GE · search news tests (HQ#63, temporary)` and export it.

Acceptance criteria:

- [ ] **Query binding** (2 paid calls): `Apple CEO change Tim Cook John Ternus` and `Bitcoin price rally above 78,000` each return 5 items, with different top results and no repeated `chunk_id` within a call.
- [ ] **Q01** (1 paid call; rework): the Input example resolves `topK` to 1,000 and returns `filters_applied: ["since", "ticker"]` and **exactly the four AMZN rows** `N0489`, `N0433`, `N0269` and `N0424`, in score order. `N0269`, `N0424` and `N0433` have `ticker` and `company` `null`. Record their ranks in the whole-store scan.
- [ ] **Q04** (1 paid call): `J.P. Morgan S&P 500 year-end target 7,600` with `ticker: "JPM"` gives `["ticker"]` and exactly `N0305`, `N0321` and `N0372` (rework: re-run with `topK` 1,000).
- [ ] **Q02** (1 paid call): `S&P 500 eyes Apple's changing of the guard and AI tailwinds` with `ticker: "AAPL"` gives `["ticker"]` and only rows from the AAPL list. It includes `N0470` (tagged `["AAPL","SPY"]`) with `ticker` and `company` `null`, so a multi-entity Apple row survives the filter (rework: re-run with `topK` 1,000).
- [ ] **Alias** (1 paid call): `Bitcoin rally and ETF inflows` with `ticker: "BTC"` gives `["ticker"]`. Every item's stored `matched_tickers` includes `BTC-USD`; check this in `Retrieve News Chunks`' output (rework: re-run with `topK` 1,000).
- [ ] **Ticker fallback** (2 paid calls; rework). With the whole store searched, the fallback runs only when no article in the date window carries the ticker:
  - `Netflix subscriber growth and earnings` with `ticker: "NFLX"` gives `status: "ok"`, 5 items, `topK` 1,000 and `filters_applied: []`;
  - `Amazon earnings preview` with `ticker: "AMZN"` and `until: "2026-04-19"` (every AMZN row is dated 2026-04-20 or later) gives `ok`, items all dated 2026-04-19 or earlier, and `filters_applied: ["until"]` only.

  The old oil query with `TSLA` no longer falls back, because the whole store holds Tesla's three tagged rows.
- [ ] **No-ticker pool unchanged** (1 paid call; rework): re-run `Apple CEO change Tim Cook John Ternus` without a ticker. It resolves `topK` to 15 and returns the same five items as execution 115.
- [ ] **Date filters** (2 paid calls): `Federal Reserve interest rate outlook` with `since: "2026-04-22"`, then with `until: "2026-04-18"`. Each lists its filter, and every item's date is inside it.
- [ ] **Dates that empty the pool** (1 paid call, or pinned): `Apple CEO` with `ticker: "AAPL"` and `since: "2026-05-01"` gives `ok`, `none`, `items: []`, `["since"]` only, and the date-filter message.
- [ ] **Bad dates** (pinned): `since: "April 20"` and `until: "2026-02-30"` are each ignored and not listed. `since: ""` counts as omitted.
- [ ] **Cutoff logic** (pinned, constants changed for the test only): `FOUND = 2, WEAK = 2` gives `none` with the cutoff message and the items kept. `FOUND = 2, WEAK = -1` gives `weak` with no message. Both `null` gives `found`. Restore `null` before export.
- [ ] **Empty store** (0 or 1 paid call; record whether the load node called the embeddings API for an unloaded key): with `Search Config` pointed at a key never loaded (`ge_t04_empty_never_loaded`), the error envelope comes back with its exact message and `items: []`. Restore the key and re-export. Show both executions.
- [ ] **Items:** in every call above, each item has exactly the rule 6 fields with the right types. `chunk_text` starts with `[` + `chunk_id` + ` |`, every `chunk_id` matches `^N\d{4}$`, and no item has a `source` or `story_group_id` key.
- [ ] **Messages:** every `none` and `error` reply has a non-empty `message`. No `found` or `weak` reply has one (absent or `null`), as §9 Phase 2 requires.
- [ ] **Scores for E8:** every returned score is recorded per call, labelled pre-E8.
- [ ] **Latency:** wall time per execution, with the median and maximum.
- [ ] **Paid calls:** counted from execution data per execution; about 12 in the first build, plus about 7 for the rework (Q01, Q02, Q04, alias, two fallbacks, no-ticker); any difference explained.
- [ ] **Benchmarks:** a T04 section in `docs/benchmarks.md`, one row per execution, with the memory key, `top_k` 5 and the pool (15 or 1,000). Keep the first build's rows and label the rework rows. Report whole-store and 15-pool latency separately.
- [ ] **Canvas:** screenshot readable at slide size, no crossing wires. Export matches the instance, with the production key and no pin. No keys in any file.

Out of scope:

- Choosing the cutoffs (E8) and measuring recall against labelled evidence (E2): both in T06, after HQ#68's rule and question 15 (Adam's PR #6) are settled.
- Ingestion (T02), the filings and price tools (T05, T03), the agent and the tool description (Phase 3).
- `docs/ARCHITECTURE.md`, `docs/component-interfaces-draft.md`, credentials, commits and pushes; T01's workflows and keys.
