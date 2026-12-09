# T05: GE · search filings (HQ#63)

> **Status: APPROVED by Leo (2026-12-06). Ready for Codex once T02 is accepted** (Claude, 2026-12-05; revised after Gemini's review, and on 2026-12-06 for D4 and `ARCHITECTURE.md` v1.17). It needs T02's accepted filings store. The store holds D4's 345 body chunks, with D4 ids (e.g. `TSLA-p125-c02`) as `chunk_id` and D4's section names (questions 12b, 27, 32). The choices marked "(Q31)" were question 31; **Leo accepted all six on 2026-12-05**, and v1.17 §5.3 now says the same, including the pre-retrieval ticker check. §5.3 also has one `section` alias, `MD&A` (question 33b, Leo 2026-12-06).

Goal: build `search_filings` as a sub-workflow tool that refuses tickers outside the four 10-Q companies before searching, scans the whole store when a ticker is given, and returns the interface's envelope and items, with placeholder score cutoffs until E8.

Architecture section: `docs/ARCHITECTURE.md#53-tool-2-search_filings-ge--search-filings-hq63` (v1.17), with §3.1, §3.2, §4.3 (what the stored chunks hold) and §6.4. Gate: Phase 2, filings part. Interface: `docs/component-interfaces-draft.md` §2.3–2.5 and Shared rules.

Input:

Tool-call arguments (interface §2.3):

```json
{ "query": "demand and pricing risks", "ticker": "TSLA", "section": "Risk Factors" }
```

`query` is required. `ticker` and `section` are optional. A missing, `null` or blank value means the argument was left out; callers send `""` for an omitted argument (T01 did).

Output:

One item per call (interface §2.4; mock text and score):

```json
{
  "status": "ok",
  "evidence_status": "found",
  "filters_applied": ["ticker", "section"],
  "items": [
    {
      "chunk_id": "TSLA-p125-c02",
      "chunk_text": "[TSLA-p125-c02 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 125]\nITEM 1A. RISK FACTORS\n\n…",
      "score": 0.55,
      "source_type": "filing",
      "company": "Tesla, Inc.",
      "ticker": "TSLA",
      "title": "Tesla, Inc. Form 10-Q",
      "outlet": null,
      "published_at": null,
      "filing_period_end": "2026-03-31",
      "filing_page_pdf": 125,
      "url": null,
      "is_sample": false
    }
  ]
}
```

A ticker outside the four companies returns, exactly, `{ "status": "unsupported", "evidence_status": "none", "filters_applied": ["ticker"], "message": "10-Q filings only cover Alphabet (GOOGL), Amazon (AMZN), Apple (AAPL), and Tesla (TSLA).", "items": [] }`. An empty or unloaded store returns `{ "status": "error", "message": "Filings vector store is empty or key not loaded. Re-run GE · ingestion.", "items": [] }`. When `evidence_status` is `none` for any other reason, the envelope carries a `message`. On `found` and `weak` it has none.

Nodes expected:

One workflow, `GE · search filings (HQ#63)`, exported to `n8n/ge-search-filings.json`, laid out left to right:

| Node | Type | Settings |
|---|---|---|
| `When Called by Agent` | executeWorkflowTrigger 1.1 | Inputs `query`, `ticker`, `section` (all strings) |
| `Search Config` | set | `memory_key` (the accepted T02 filings key, e.g. `ge_poc_filings_v1`), `top_k: 5`, `pool_k: 15`, `full_store_k: 1000` |
| `Check Ticker` | code | Normalizes `ticker`; one item out with `ticker` (or empty), `covered` and the `topK` to use |
| `Ticker Covered?` | if | False → `Unsupported Ticker` (returns the `unsupported` envelope and ends, before any embedding call). True → `Retrieve Filing Chunks` |
| `Retrieve Filing Chunks` | vectorStoreInMemory ≥ 1.2 (1.4 in T01), `load` | Memory key from `Search Config`; prompt bound to the trigger's `query`; `topK` from `Check Ticker` (`full_store_k` when a ticker is given, else `pool_k`); metadata on; **Always Output Data on** |
| `Embeddings (text-embedding-3-small, 512d)` | embeddingsOpenAi 1.2, sub-node | `OpenAI account`, **`dimensions: 512`** |
| `Attribute, Filter & Format Filings` | code, run once for all items | Every rule below. Constants `FILINGS_SCORE_FOUND` and `FILINGS_SCORE_WEAK` at the top, both `null` until T06. Returns exactly one item |

Plus one sticky note at top left: purpose, input, output, HQ#63, memory key, date. Start from the T01 probe (`n8n/ge-phase-0-search-probe.json`). Its `unsupported` reply left out `message` and returned `filters_applied: []`, and its `error` reply had no `message`; both are wrong here.

The ticker check before retrieval is §5.3's flow since v1.17 (Q31f). It saves one paid call and some latency on every refusal. An out-of-scope ticker gets `unsupported` even when the store is empty, which is right, because refusing NFLX needs no data.

**Rules (§5.3)**

1. **Ticker:** trim, upper-case, and map `GOOG` → `GOOGL` (the other T03 aliases name no 10-Q company). Covered tickers: `GOOGL`, `AMZN`, `AAPL`, `TSLA`. Any other non-empty ticker returns the `unsupported` envelope.
2. **Pool:** `topK` is `full_store_k` (1,000, above the 345 chunks) when a covered ticker is given, else `pool_k` (15). This is the fix for T01 execution 18, where a 15-chunk pool held no Tesla chunk.
3. **Empty store:** no item with a `document` means the `error` envelope, never `none`.
4. **Attribution:** read `chunk_id`, `company`, `ticker`, `filing_period_end`, `filing_page_pdf` and `section` from metadata, as T02 stores them. There is no page-map or Split Pages fallback any more (v1.17). A chunk without a `chunk_id` in its metadata is dropped, and the drop is counted.
5. **Filters:**
   - With a ticker, keep only that company's chunks and list `"ticker"`.
   - With a `section`, compare it case-insensitively with each chunk's D4 `section`. It matches either the full name or the title after the colon (§5.3), so `Risk Factors` and `Part II, Item 1A: Risk Factors` both match. The names in the store are:
     - `Cover / front matter` (no colon, so only the full name);
     - `Part I, Item 1: Financial Statements`;
     - `Part I, Item 2: Management's Discussion and Analysis of Financial Condition and Results of Operations`;
     - `Part I, Item 3: Quantitative and Qualitative Disclosures About Market Risk`;
     - `Part I, Item 4: Controls and Procedures`;
     - `Part II, Item 1: Legal Proceedings`;
     - `Part II, Item 1A: Risk Factors`;
     - `Part II, Item 2: Unregistered Sales of Equity Securities and Use of Proceeds`;
     - `Part II, Item 3: Defaults Upon Senior Securities`;
     - `Part II, Item 4: Mine Safety Disclosures`;
     - `Part II, Item 5: Other Information`.
   - How the `section` filter applies:
     - if no chunk in the pool carries a non-null `section`, ignore it and leave it out of `filters_applied`;
     - one alias: `MD&A` (any case) matches `Part I, Item 2: Management's Discussion and Analysis of Financial Condition and Results of Operations` (§5.3, question 33b);
     - if the value matches none of those names, titles or the alias, ignore it and leave it out (Q31e);
     - otherwise keep chunks with that section and list `"section"`, even if none remain.
6. **Order:** highest `score` first, drop a repeated `chunk_id`, keep the first `top_k`.
7. **`evidence_status`:**
   - Nothing left after the filters: `none`, `items: []`, and `message: "No matching 10-Q filing excerpts were retrieved for the requested filters."`
   - Otherwise, using the highest score left (Q31a): `found` if it is at least `FILINGS_SCORE_FOUND`; `weak` if it is at least `FILINGS_SCORE_WEAK`; else `none`, with `message: "No matching 10-Q filing excerpts were retrieved above the evidence score cutoff."` and the items kept (Q31c).
   - A `null` constant passes, so before E8 every non-empty result is `found`. Runs made before T06 are labelled pre-E8.
8. **Items:** exactly the interface §2.4 fields, in order: `chunk_id`, `chunk_text` (with its header), `score`, `source_type: "filing"`, `company`, `ticker`, `title` (`"<company> Form 10-Q"`), `outlet: null`, `published_at: null`, `filing_period_end`, `filing_page_pdf` (an integer), `url: null`, `is_sample` (`false` for D4). No `section` or `loc` field.
9. Read-only: no writes, no HTTP calls, no chat model.

**Build notes**

- The memory key and the dynamic `topK` are expressions. T01 used literals for both, so neither is verified on `3.4.0`. Confirm both resolved values in an execution. Fallbacks if the node won't take them:
  - `topK`: replace the one retrieve node with `Has Ticker?` (if) feeding two retrieve nodes, `Retrieve Filing Chunks (whole store)` with literal `topK: 1000` and `Retrieve Filing Chunks (pool of 15)` with literal 15. They share the one Embeddings node, and both feed `Attribute, Filter & Format Filings`.
  - Memory key: put the literal key on each retrieve node, and say in the sticky note that a key bump edits them.
- The run ends at `Unsupported Ticker` or at `Attribute, Filter & Format Filings`. Check that the caller gets one item from each (the Unsupported and regression tests).
- A 1,000-chunk load returns up to 1,000 items into the Code node. Record the execution size and the Code node's time on the full-store calls.
- Logic-only tests may pin `Retrieve Filing Chunks` to output captured from a real execution (0 paid calls). Label pinned runs and remove the pin before export.
- Build through MCP. List any CLI or owner-session step in the handoff.

Test data:

The filings store from T02's accepted run (its key is in `STATUS.md`, **Vector stores loaded**). A restart empties it: re-run `GE · ingestion` with a bumped key, then update `Search Config`. Expected structure, from T02's measurement of D4 (Claude, 2026-12-06):

- 345 chunks: GOOGL 61 (pp. 4–29), AMZN 95 (pp. 32–61), AAPL 73 (pp. 65–88), TSLA 116 (pp. 91–126);
- Apple's Risk Factors are 20 chunks on pp. 85–88 (`AAPL-p085-c01` to `AAPL-p088-c03`);
- Tesla's Risk Factors is the single chunk `TSLA-p125-c02`;
- Alphabet has only `Financial Statements` and front matter, so no Risk Factors.

For T01 execution 18's query, use the exact `query` from that execution's tool input; T01's executions are kept on the instance until Leo approves clean-up. If it's gone, use `cybersecurity and data privacy risks`, and say so.

A paid call is one query embedding. A harness is optional; if you build one, name it `GE · search filings tests (HQ#63, temporary)` and export it.

Acceptance criteria:

- [ ] **Query binding** (2 paid calls): `Apple share repurchase program` and `Tesla vehicle deliveries and production` with no ticker each return 5 items from a 15-chunk pool, with different top results and no repeated `chunk_id` within a call.
- [ ] **T01 execution 18 regression** (1 paid call): the execution 18 query with `ticker: "TSLA"` returns at least one item, all TSLA, with `["ticker"]` and a resolved `topK` of 1,000.
- [ ] **Unsupported** (0 paid calls): `ticker: "NFLX"` returns the exact `unsupported` envelope, and the execution shows `Retrieve Filing Chunks` didn't run. `ticker: "MSFT"` (it has prices but no 10-Q) gives the same.
- [ ] **Alias** (1 paid call): `Alphabet revenue by segment` with `ticker: "GOOG"` returns only `GOOGL` items, pp. 4–29, with `["ticker"]`.
- [ ] **Section** (2 paid calls):
  - `risks to demand and supply chain` with `ticker: "AAPL"`, `section: "risk factors"` gives `["ticker", "section"]` and only Apple Risk Factors chunks (pp. 85–88);
  - `Tesla risk factors` with `ticker: "TSLA"`, `section: "Part II, Item 1A: Risk Factors"` (the full D4 name) returns `TSLA-p125-c02` as its only item.
- [ ] **Section with no match** (1 paid call): `risk factors` with `ticker: "GOOGL"`, `section: "Risk Factors"` gives `ok`, `none`, `items: []`, `["ticker", "section"]` and the filters message.
- [ ] **MD&A alias** (1 paid call): `drivers of revenue growth` with `ticker: "AMZN"`, `section: "md&a"` gives `["ticker", "section"]` and only AMZN MD&A chunks (D4 has 33).
- [ ] **Unknown section** (pinned): `section: "Liquidity"` is ignored and not listed.
- [ ] **Cutoff logic** (pinned, constants changed for the test only): `FOUND = 2, WEAK = 2` gives `none` with the cutoff message and the items kept. `FOUND = 2, WEAK = -1` gives `weak` with no message. Both `null` gives `found`. Restore `null` before export.
- [ ] **Empty store** (0 or 1 paid call; record whether the load node called the embeddings API for an unloaded key): with `Search Config` pointed at a key never loaded (`ge_t05_empty_never_loaded`) and `ticker: "AAPL"`, the error envelope comes back with its exact message and `items: []`. Restore the key and re-export. Show both executions.
- [ ] **Items:** in every call above, each item has exactly the rule 8 fields with the right types. `chunk_text` starts with `[` + `chunk_id` + ` |`, and every `chunk_id` matches `^[A-Z]+-p\d{3}-c\d{2}$`. AAPL items have `filing_period_end` 2026-03-28 and the others 2026-03-31. Every `filing_page_pdf` is inside its company's page range above.
- [ ] **Messages:** every `unsupported`, `error` and `none` reply has a non-empty `message`. No `found` or `weak` reply has one (absent or `null`), as §9 Phase 2 requires.
- [ ] **Blank arguments** (pinned): `ticker: ""` and `section: ""` count as omitted: a 15-chunk pool, `filters_applied: []`.
- [ ] **Scores for E8:** every returned score recorded per call, labelled pre-E8.
- [ ] **Latency:** wall time per execution, with full-store and 15-pool calls reported separately (median and maximum).
- [ ] **Paid calls:** counted per execution, about 9 in all; any difference explained.
- [ ] **Benchmarks:** a T05 section in `docs/benchmarks.md`, one row per execution, with the memory key, `top_k` 5, and the pool (15 or 1,000).
- [ ] **Canvas:** screenshot readable at slide size, no crossing wires. Export matches the instance, with the production key and no pin. No keys in any file.

Out of scope:

- Choosing the cutoffs (E8) and recall against labelled evidence (E2): T06.
- Changing D4's chunks, ids or section names, and adding section aliases other than `MD&A` (a design change, if wanted).
- Ingestion (T02), the news and price tools (T04, T03), the agent and the tool description (Phase 3).
- `docs/ARCHITECTURE.md`, `docs/component-interfaces-draft.md`, credentials, commits and pushes; T01's workflows and keys.
