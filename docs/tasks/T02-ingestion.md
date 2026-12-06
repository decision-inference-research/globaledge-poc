# T02: GE · ingestion (HQ#63)

> **Status: APPROVED by Leo (2026-12-06). Ready for Codex once T03 is accepted** (Claude, 2026-12-06; rewritten for D4 after `ARCHITECTURE.md` v1.17). Leo's decisions, all 2026-12-05 unless dated:
> - ingest Chris's D4 (`data/out/`, PR #5 `a2916a5`), not the raw files (question 12b);
> - keep D4's 489 news rows (27b);
> - drop its 16 cover and contents filing chunks (27);
> - use D4's record ids as `chunk_id` (27a, 32);
> - run locally only (13);
> - prices from D4's `price_records.csv` (33a, 2026-12-06).
>
> Two things must happen before the first live run:
> 1. **Merge `origin/main` into `leon/week-2-architectural-design`**, so `data/out/` exists at `/home/node/.n8n-files/data/out` and the specs stay in the working copy. Don't just check out `main`: until this branch is merged, `main` has v1.16 and none of the T02–T05 specs. Getting this branch onto `main` through a PR first works too.
> 2. **Let T03 finish first.** T03's test harness refuses to run once a real price load exists, so this run must come after T03's tests have passed and cleaned up.

Goal: load D4's news, 10-Q chunks and prices from `data/out/` into two fresh vector stores and the `ge_prices` table on n8n `3.4`, with citation headers and tags attached before embedding, and prove the load with E0 before anything reads it.

Architecture section: `docs/ARCHITECTURE.md#4-ingestion-pipeline-ge--ingestion-hq63` (v1.17), with §2, §3.1–3.4 and §8.2. Gate: E0. Interface: `docs/component-interfaces-draft.md` §2.4–2.5 (D4 `chunk_id`s).

Input:

`Ingestion Config`, the only node a teammate edits:

```json
{
  "data_dir": "/home/node/.n8n-files/data/out",
  "key_prefix": "ge_poc",
  "key_version": "v1",
  "data_revision": "live"
}
```

`is_sample` is `false` because `data_revision` is `live` (D4). Both memory keys are built from this node (`ge_poc_news_v1`, `ge_poc_filings_v1`), so a version bump is one edit. No run has used either key yet.

Output:

Run summary, one item. Ids and times are mock; counts are the expected values:

```json
{
  "status": "ok",
  "state": "verified",
  "execution_id": "…",
  "data_revision": "live",
  "is_sample": false,
  "news_key": "ge_poc_news_v1",
  "filings_key": "ge_poc_filings_v1",
  "news_rows_processed": 489,
  "news_rows_dropped": 11,
  "filings_chunks_processed": 345,
  "prices_load_id": "…",
  "prices_rows_resident": 500,
  "prices_tickers_resident": 23,
  "probe_news_sample_ok": true,
  "probe_filings_sample_ok": true,
  "probe_prices_exact_ok": true,
  "ingestion_ok": true
}
```

The run registers its `ge_ingestion_log` row as `state: "in_progress"` (with `ingestion_ok: false`) just before the price insert, and finalizes that same row at the end:

- `verified`;
- `failed`: an E0 check failed; `status` is `error`, with a `message` naming the check;
- `aborted`: a prune lock appeared.

`*_processed` counts items sent to Insert, never records in the store. `prices_load_id` is this run's `$execution.id`, and every price row of this run carries it with one `loaded_at` (ISO 8601 UTC). The two resident counts are for that load only. `ingestion_ok` is `true` only if all three probes passed, and it is what makes the price load active.

One stored news chunk and one stored filing chunk (interface §2.4–2.5; the text after each header is D4's `embed_text`, unchanged):

```json
{
  "pageContent": "[N0305 | BusinessLine | \"J.P. Morgan lifts S&P 500 year-end target to 7,600 on AI-driven earnings\" | 2026-04-21T07:23:40Z | https://…]\nJ.P. Morgan lifts S&P 500 year-end target to 7,600 on AI-driven earnings\n\n…",
  "metadata": { "source_type": "news", "chunk_id": "N0305", "title": "…", "outlet": "BusinessLine", "url": "https://…", "published_at": "2026-04-21T07:23:40Z", "company": null, "ticker": null, "matched_tickers": "[\"JPM\",\"SPY\"]", "story_group_id": "N0305", "is_sample": false }
}
```

```json
{
  "pageContent": "[TSLA-p125-c02 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 125]\nITEM 1A. RISK FACTORS\n\n…",
  "metadata": { "source_type": "filing", "chunk_id": "TSLA-p125-c02", "company": "Tesla, Inc.", "ticker": "TSLA", "title": "Tesla, Inc. Form 10-Q", "filing_period_end": "2026-03-31", "filing_page_pdf": 125, "section": "Part II, Item 1A: Risk Factors", "is_sample": false }
}
```

Nodes expected:

One workflow, `GE · ingestion (HQ#63)`, exported to `n8n/ge-ingestion.json`. Three lanes, then one serial E0 lane:

| Lane | Nodes, left to right |
|---|---|
| Start | `Run Ingestion` (manualTrigger) → `Ingestion Config` (set) → `Create ge_prices`, `Create ge_ingestion_log` and `Create ge_maintenance_lock` (dataTable create, `createIfNotExists`; T03 may have created them already, with the same §3.3 columns) → `Read Ingestion Log` (dataTable get, Return All, execute once, **Always Output Data on**, because the first run finds no rows) → `Read Maintenance Lock` (dataTable get, `active` true, **Always Output Data on**) → `Check Fresh Keys and Lock` (code: stops the run if a key was used before, or if any lock row has `active` true and `expires_at` in the future; one item out, feeds all three lanes) |
| News | `Read News JSONL` → `Extract News JSONL` (`text`) → `Filter, Tag & Format News` (code) → `Check News Rows` (code) → `Insert News Store` → `Summarise News` (code, one item) |
| Filings | `Read Filing Chunks JSONL` → `Extract Filings JSONL` (`text`) → `Filter & Format Filings` (code) → `Check Filing Chunks` (code) → `Insert Filings Store` → `Summarise Filings` (code, one item) |
| Prices | `Read Price CSV` → `Extract Price CSV` (`csv`) → `Normalize & Validate D4 Prices` (code) → `Check Price Rows` (code, adds `load_id` = `$execution.id` and one `loaded_at` to every row) → `Register Ingestion` (dataTable insert into `ge_ingestion_log`: `execution_id`, `prices_load_id`, both keys, `data_revision`, `state: "in_progress"`, `ingestion_ok: false`; execute once) → `Recheck Lock Before Insert` (dataTable get on `ge_maintenance_lock`, **Always Output Data on**) → `Lock Clear?` (if; an active unexpired lock goes to `Mark Aborted`, which updates the row to `aborted` and stops with an error) → `Insert Price Rows` (dataTable, optimise bulk, **Retry On Fail off**) → `Summarise Prices` (code, one item). Nothing is cleared or deleted |
| E0 | `Wait for All Branches` (merge, append, 3 inputs) → `News Probe Queries` (code) → `Probe News Store` → `Filing Probe Queries` (code) → `Probe Filings Store` → `Read ge_prices` (dataTable get, `load_id` = this run, Return All, execute once, **Always Output Data on**) → `Check E0` (code) → `Recheck Lock Before Publish` (dataTable get on `ge_maintenance_lock`, **Always Output Data on**) → `Finalize Ingestion Log` (dataTable update of this run's row, matched on `execution_id`: counts, probe flags, `state` and `ingestion_ok`; `aborted` if an active unexpired lock is found; `verified` with `ingestion_ok: true` makes the price load active) → `Ingestion Summary` (code) |

Sub-nodes:

- **Loaders:** each Insert has a `documentDefaultDataLoader` 1.1 (`json`, `expressionData`, **`textSplittingMode: custom`**) with its own splitter: news 2000/0, filings 2500/0.
- **Embeddings:** each Insert and each Probe has an `embeddingsOpenAi` 1.2 on `OpenAI account`, `text-embedding-3-small`, **`dimensions: 512`**. One Embeddings node feeding all four is fine and reads better.
- **Vector stores:** `vectorStoreInMemory` ≥ 1.2, `clearStore: false`, batch size 200. Probes use `load`, `topK` 5, metadata on, **Always Output Data on**.
- No chat model.

Plus one sticky note: purpose, input, output, HQ#63, keys, tables, date.

**News rules (§4.2)**

1. Parse each non-empty line of `news_records.jsonl` as JSON (500 lines). Keep only `retrievable === true` (489). The 11 dropped are D4's exclusions:
   - consent pages `N0171`, `N0382`, `N0395`, `N0416`, `N0422`;
   - exact duplicates `N0211`, `N0230`, `N0246`;
   - same-outlet re-headlines `N0201`, `N0329`, `N0355`.

   Do no consent filtering or de-duplication of your own.
2. `chunk_id` is `news_id`, unchanged (`N0000` … `N0499`).
3. `outlet` is D4's `source`. No metadata field is called `source`.
4. Decode `&amp;` to `&` in `url` (9 kept rows). Don't change any other D4 text.
5. Tag `title + " " + description` with the table below. `matched_tickers` is a JSON string of all matches, in §3.4's row order. `ticker` and `company` are set only when there is exactly one match. `company` is §3.4's Instrument Name up to any ` (`, so `Apple`, `S&P 500 ETF`.
6. Text is the header line `[<news_id> | <outlet> | "<title>" | <published_at> | <url>]`, a newline, then D4's `embed_text` as it is. Use D4's `published_at` (e.g. `2026-04-21T07:23:40Z`).
7. Metadata: `source_type: "news"`, `chunk_id`, `title`, `outlet`, `url`, `published_at`, `company`, `ticker`, `matched_tickers`, `story_group_id`, `is_sample: false`. D4's `query` column never appears in the text or the metadata.

Tag patterns, whole words, case-insensitive unless marked *exact case*:

| Ticker | Pattern | Ticker | Pattern |
|---|---|---|---|
| `AAPL` | `AAPL`, `Apple`, `Tim Cook`, `John Ternus` | `SHEL.L` | `SHEL.L`, `SHEL`, `Shell` *exact case* |
| `AMZN` | `AMZN`, `Amazon`, `AWS` | `SPY` | `SPY`, `S&P 500` |
| `GOOGL` | `GOOGL`, `GOOG`, `Alphabet`, `Google` | `QQQ` | `QQQ`, `Nasdaq 100`, `Nasdaq-100` |
| `TSLA` | `TSLA`, `Tesla` | `BTC-USD` | `BTC`, `Bitcoin` |
| `MSFT` | `MSFT`, `Microsoft` | `ETH-USD` | `ETH`, `Ethereum` |
| `JPM` | `JPM`, `JPMorgan`, `JP Morgan`, `J.P. Morgan`, `J. P. Morgan` | `CL=F` | `WTI`, `crude oil` |
| `SAP` | `SAP` *exact case* | `GC=F` | `gold` |
| `0700.HK` | `0700.HK`, `Tencent` | `SI=F` | `silver` |
| `7203.T` | `7203.T`, `Toyota` | `EURUSD=X` | `EUR/USD`, `EURUSD` |
| `9984.T` | `9984.T`, `SoftBank` | `GBPUSD=X` | `GBP/USD`, `GBPUSD`, `British pound` |
| `AZN.L` | `AZN.L`, `AstraZeneca` | `USDJPY=X` | `USD/JPY`, `USDJPY` |
| `BHP.AX` | `BHP` *exact case* | | |

**Filing rules (§4.3)**

1. Parse each non-empty line of `filing_chunks.jsonl` as JSON (361 lines). Keep only `page_kind === "body"` (345). The 16 dropped are the cover and contents chunks on GOOGL pp. 1–3, AMZN pp. 30–31, AAPL pp. 62–64 and TSLA pp. 89–90.
2. `chunk_id` is D4's `chunk_id`, unchanged (e.g. `TSLA-p125-c02`).
3. Text is the header line `[<chunk_id> | <company> | 10-Q period ended <period_end> | PDF page <pdf_page>]`, a newline, then D4's `embed_text` as it is. No whitespace cleaning, page map or re-chunking: D4 did that.
4. Metadata:
   - `source_type: "filing"`, `chunk_id`, `company`, `ticker`;
   - `title` (`<company> Form 10-Q`);
   - `filing_period_end` ← `period_end`;
   - `filing_page_pdf` ← `pdf_page`, as an integer;
   - `section` ← D4's `section`, unchanged (e.g. `Part II, Item 1A: Risk Factors`);
   - `is_sample: false`.

**Price rules (§4.4)**

1. Read `price_records.csv`, not the `.jsonl`: the CSV keeps plain `YYYY-MM-DD` dates.
2. Take `date`, `ticker`, `name`, `open`, `high`, `low`, `close` and `volume`. Cast the five numbers with `Number()`. `ohlc_anomaly` is `true` when `ohlc_inconsistent` is the string `"True"`. Set `is_sample: false`.
3. Any row with a bad date or a non-finite number stops the run, naming its `price_id`.
4. The load order and the switch are §4.4 step 3: the previous verified load stays in `ge_prices` and stays active until this run's log row says `ingestion_ok: true`. `GE · ingestion` never deletes price rows, whether it passes or fails. Old loads are removed later by `Prune Old Price Loads`, a separate manual workflow (§4.4, out of scope here).

**E0 sentinels (§4.5)**

There is one sentinel per 200-item insert batch, in file order. Each probe's top 5 must contain its sentinel's `chunk_id`. A news probe's query is the sentinel's exact title. A filing probe's query is the first 200 characters of the sentinel's `embed_text`.

| Store | Batch (positions) | Sentinel (position) | Query |
|---|---|---|---|
| News | 1 (0–199, `N0000`–`N0200`) | `N0000` (0) | `Apple switches CEO: What it means for the iPhone maker` |
| News | 2 (200–399, `N0202`–`N0408`) | `N0305` (300) | `J.P. Morgan lifts S&P 500 year-end target to 7,600 on AI-driven earnings` |
| News | 3 (400–488, `N0409`–`N0499`) | `N0489` (478) | `Amazon Gets a Double Upgrade From BofA and KeyBanc Ahead of Earnings` |
| Filings | 1 (0–199, `GOOGL-p004-c01`–`AAPL-p083-c01`) | `GOOGL-p029-c01` (57) | its first 200 characters (the DOJ Search lawsuit paragraph) |
| Filings | 2 (200–344, `AAPL-p083-c02`–`TSLA-p126-c02`) | `TSLA-p125-c02` (336) | its first 200 characters (`ITEM 1A. RISK FACTORS` …) |

Positions count kept items only. If your insert order differs from file order, recompute the batches and say so. Don't reword a query to make a probe pass.

**Safety rules**

1. `Check Fresh Keys and Lock` stops the run before any file is read if `ge_ingestion_log` already has either key, or if a prune holds an active unexpired lock. A run that registered its row and then crashed leaves `state: "in_progress"`: it blocks every prune until the operator, having checked that no execution is running, marks it `aborted` (§4.4). Bump `key_version` after any run that fails.
2. The three `Check …` nodes throw before their lane's Insert. Structural rules (unique ids, required fields, lengths, parse) always apply. The exact counts below apply to D4 at `a2916a5`; if `data/out/` changes, they must be re-measured, not edited to match.
3. Build and pass every free check with both Insert nodes and the whole E0 lane disabled. Turn them on for the first paid run only then.

**Build notes**

- The Data Loader's default `simple` splitting cuts text at 1,000 characters. Without `textSplittingMode: custom` it would split long items and strip the header from their second half. The longest rendered texts are 1,229 characters (news, `N0488`) and 1,638 (filings, `GOOGL-p016-c03`).
- Extract From File in `text` mode returns the whole file as one string. Split it on newlines before parsing, and skip a trailing empty line.
- In the CSV, booleans arrive as the strings `"True"` and `"False"`.
- Data Table Get returns **50 rows** unless Return All is on. Without it, `Read ge_prices` can't reach 500.
- The memory key is a resource locator: `{ "__rl": true, "mode": "id", "value": "={{ … }}" }`. Confirm the resolved value in the execution. If the node won't expand the expression, put the literal key on each Insert and Probe node and say so in the sticky note.
- A load node runs once per query item and returns up to 5 items each. Group by `pairedItem`, not by position.
- The vectors are saved in the execution record. Expect several MB per run.
- `Summarise …` nodes and the Merge keep the E0 lane running once. Reorder nothing so that E0 can start before all three lanes end.
- Build through MCP. List any CLI or owner-session step in the handoff, as for T01. Don't touch `ge_phase0_*` or T03's fixtures.

Test data:

D4 at PR #5's merge (`a2916a5`), all `is_sample: false`: `data/out/news_records.jsonl`, `data/out/filing_chunks.jsonl`, `data/out/price_records.csv`.

The expected values were **measured by Claude on 2026-12-06 with a throwaway Python version of these rules** over those three files. No n8n run and no embeddings were involved. If a build that follows the rules gives a different number, report it. Don't change a rule to match.

Acceptance criteria:

Free checks, 0 paid calls (Inserts and E0 lane disabled; the price lane is free and runs for real):

- [ ] **News:** 489 kept, 11 dropped (the exact ids in news rule 1). Every `chunk_id` is unique and matches `^N\d{4}$`. 9 URLs decoded. The longest text is 1,229 characters (`N0488`). The 7 two-row story groups are present: `N0045`/`N0087`, `N0062`/`N0154`, `N0097`/`N0314`, `N0165`/`N0244`, `N0212`/`N0369`, `N0235`/`N0237`, `N0265`/`N0426`.
- [ ] **Tags** on the 489:
  - 371 with none, 95 with one, 23 with more;
  - totals: AAPL 16, AMZN 4, GOOGL 6, TSLA 3, JPM 3, SAP 1, SPY 22, BTC-USD 57, ETH-USD 7, CL=F 9, GC=F 13, SI=F 3, all others 0;
  - `N0269` is `["AAPL","AMZN","TSLA"]`, `N0305` is `["JPM","SPY"]` and `N0433` is `["AMZN","GOOGL"]`, all with `ticker` and `company` `null`;
  - `N0489` is `["AMZN"]`, with `ticker` `AMZN`;
  - the AMZN rows are `N0269`, `N0424`, `N0433`, `N0489`; the JPM rows are `N0305`, `N0321`, `N0372`; the TSLA rows are `N0269`, `N0337`, `N0424`;
  - the 8 multi-entity AAPL rows are `N0269`, `N0313`, `N0327`, `N0333`, `N0383`, `N0424`, `N0470`, `N0485`.
- [ ] **Filings:**
  - 345 kept: GOOGL 61 (pp. 4–29), AMZN 95 (pp. 32–61), AAPL 73 (pp. 65–88), TSLA 116 (pp. 91–126);
  - 16 dropped, on the pages in filing rule 1;
  - every `chunk_id` is unique and matches `^[A-Z]+-p\d{3}-c\d{2}$`;
  - `filing_period_end` is `2026-03-28` for all AAPL chunks and `2026-03-31` for the rest;
  - the longest text is 1,638 characters (`GOOGL-p016-c03`).
- [ ] **Sections:**
  - Risk Factors chunks are the 20 AAPL chunks on pp. 85–88 and `TSLA-p125-c02` alone;
  - GOOGL has only `Financial Statements` (58) and `Cover / front matter` (3);
  - AMZN has only `Financial Statements` (62) and MD&A (33);
  - five kept chunks still carry `Cover / front matter`: `GOOGL-p004-c01` to `c03`, and `TSLA-p091-c01` and `c02`.
- [ ] **Prices:**
  - 500 parsed, 23 tickers, no repeated ticker and date, AAPL 26 rows, 64 zero volumes as numbers;
  - `ohlc_anomaly` true only for `USDJPY=X` on 2026-02-04 and 2026-03-30;
  - strings such as `0700.HK` and `EURUSD=X` survive unchanged;
  - each run adds one load of 500 rows under its own `load_id` and changes no other row.

Live run (first paid run, then every later run logged):

- [ ] **Stores:** both Inserts emit exactly 489 and 345 items, so nothing was re-split. Every item's first line is its header, and it carries the metadata in Output. Record the stored type of `filing_page_pdf`, `is_sample` and `matched_tickers`.
- [ ] **E0 news:** each of the three queries returns 5 items. All are `source_type: "news"`, with `chunk_id`, `title`, `outlet`, `url`, `published_at` and `story_group_id`, `is_sample: false`, and no repeated `chunk_id`. Each top 5 holds its sentinel (`N0000`, `N0305`, `N0489`), and no excluded id (such as `N0201`) ever appears.
- [ ] **E0 filings:** each of the two queries returns 5 items, all `source_type: "filing"`, with valid `company`, `ticker`, `filing_period_end`, `filing_page_pdf` and `section`, and no repeated `chunk_id`. Each top 5 holds its sentinel (`GOOGL-p029-c01`, `TSLA-p125-c02`).
- [ ] **Removed batch** (paid; count the calls): a throwaway news key loaded with batches 2 and 3 only, and a throwaway filings key loaded with batch 2 only, each fail E0 with `ingestion_ok: false`. Retire both keys afterwards.
- [ ] **E0 prices:** for this run's `load_id`, exactly 500 rows and 23 tickers, AAPL 26, no repeated ticker and date, all `is_sample: false`.
- [ ] **Failed reload and skew** (0 paid calls where possible: probes may be pinned; a verified load already active, a throwaway `key_version` per run). Run three forced failures:
  - (a) a run whose price insert is forced to fail;
  - (b) a run forced to insert 499 rows;
  - (c) a run whose news or filings probe is forced to fail while prices pass.

  Each leaves the previous load's 500 rows unchanged and still the newest row with `ingestion_ok: true`. Show the reads. No run, passing or failing, deletes a price row: `ge_prices` grows by 500 rows per completed insert.
- [ ] **Vectors** have 512 numbers on insert and on probes.
- [ ] **Log:** one `ge_ingestion_log` row with every §3.3 Table 4 field, read back and shown.
- [ ] **Fresh-key guard:** a second run with the same `key_version` stops at `Check Fresh Keys and Lock` with 0 paid calls and no change to any of the three tables.
- [ ] **Maintenance lock** (0 paid calls; a test lock row inserted by hand, probes pinned or disabled):
  - (a) an active unexpired lock stops the run at `Check Fresh Keys and Lock` before any file is read;
  - (b) a lock inserted after `Register Ingestion` makes the run mark its row `aborted` and insert no price row;
  - (c) a lock inserted before `Finalize Ingestion Log` makes the row `aborted` with `ingestion_ok: false`, and the previous load stays active;
  - (d) an expired lock row (`expires_at` in the past) blocks nothing.

  Show the `state` of each run's row. The prune side and the delayed-prune test belong to the prune task.
- [ ] **Price tool reads it** (0 paid calls, if T03 is accepted): after the accepted run, `GE · price tool` with `lookup` `["AAPL"]`, `date_from: "2026-04-09"` returns close 260.489990234375 with `is_sample: false`, read from this run's `load_id`.
- [ ] **Paid calls**, counted from execution data as in T01, per execution, in the handoff and `docs/benchmarks.md`. One clean run should make 10 embedding calls (3 news batches, 2 filing batches, 5 probes) and 0 chat calls. Explain any difference.
- [ ] `docs/benchmarks.md` has one row per execution and one for the free checks, with ingest wall time per lane. Stubbed or disabled-node checks are labelled as such.
- [ ] Canvas screenshot with **no collapsed groups and no crossing wires**, readable at slide size. Export matches the instance. No keys in any file.
- [ ] The handoff and `STATUS.md` (**Vector stores loaded**) name the keys of the accepted run. A container restart empties the stores and needs a new version.

Out of scope:

- The search tools (T04, T05), `get_prices` (T03, except the read check above), the agent, the judge, score cutoffs (E8) and retrieval quality (E2).
- `Prune Old Price Loads` (`ARCHITECTURE.md` §4.4): a separate manual workflow with its own task, after T02.
- The raw `data/*.csv` and PDF path (retired in v1.17), choosing chunk size or overlap (E9), and changing D4's files.
- Deleting T01's workflows or keys, changing container settings, and creating or editing credentials (Leo).
- `2.49`, `docs/ARCHITECTURE.md`, `docs/component-interfaces-draft.md`, commits and pushes.
