# T03: GE · price tool (HQ#70)

> **Status: READY FOR CODEX (Claude, 2026-12-05; revised the same day after Gemini's review, all 10 findings addressed).** Leo lifted the hold on 2026-12-05 once PR #5 (Chris's D4) was merged (`a2916a5`). T03 doesn't read D4: D4's `price_records` holds the same 500 source sentences, and T03 tests on raw `data/stock_price_details.csv`, which is still on `main` and byte-identical to `data/source/`. The details that `ARCHITECTURE.md` v1.16 and the interface leave open were question 29. **Leo accepted all fourteen answers on 2026-12-05.** Each rule that rests on one says "(Q29…)".

Goal: build `get_prices` as a sub-workflow tool that reads only the active verified price load and returns the interface's JSON from deterministic code, then prove each rule with fixture loads and values checked by hand.

Architecture section: `docs/ARCHITECTURE.md#54-tool-3-get_prices-ge--price-tool-hq70` (v1.16), with §3.3 Tables 1, 4 and 5, §3.4, §4.4 (what makes a load active), §6.4 (tool description) and §6.5 step 2c (how answers are checked against price dates). Gate: Phase 2, price part. Interface: `docs/component-interfaces-draft.md` §3 and Shared rules.

Input:

Tool-call arguments (interface §3):

```json
{ "operation": "pct_change", "tickers": ["AAPL"], "date_from": "2026-01-02", "date_to": "2026-03-31" }
```

`operation` is one of `lookup`, `pct_change`, `latest_n` and `range_summary`. `tickers` is an array of strings. `date_from` and `date_to` are optional ISO dates. A missing, `null` or blank date means the date was left out; callers send `""` for an omitted argument (T01 did). There is no other argument, so `latest_n` always returns 5 rows (Q29a).

Output:

One item per call. These are the expected values for test P10 below, not mock values:

```json
{
  "status": "ok",
  "tool": "get_prices",
  "results": [
    {
      "ticker": "AAPL",
      "operation": "pct_change",
      "value": -6.820024804017743,
      "unit": "percent",
      "formula": "(close_end - close_start) / close_start * 100",
      "start": { "date": "2026-01-05", "close": 267.0101623535156 },
      "end": { "date": "2026-03-27", "close": 248.8000030517578 },
      "observations_used": 14,
      "days_stale": 4,
      "available_from": "2025-10-24",
      "available_to": "2026-04-20",
      "is_sample": true
    }
  ]
}
```

The `lookup`, `unsupported` and mixed-ticker shapes are the ones in interface §3 and architecture §5.4. Every reply carries `status` and `tool: "get_prices"`. A reply with `status` `error`, `unsupported` or `insufficient_evidence` carries a `message`. `ok` replies have no `message`.

Nodes expected:

One workflow, `GE · price tool (HQ#70)`, exported to `n8n/ge-price-tool.json`, laid out left to right:

| Node | Type | Settings |
|---|---|---|
| `When Called by Agent` | executeWorkflowTrigger 1.1 | Inputs `operation` (string), `tickers` (array), `date_from` (string), `date_to` (string) |
| `Read Maintenance Lock` | dataTable get, `ge_maintenance_lock` | `active` is true, Return All, execute once, **Always Output Data on**, Retry On Fail 3 tries, 200 ms |
| `Check Lock` | code | One item out: `locked` is true if any row has `active === true` and `now < expires_at` |
| `Lock Active?` | if | True → `Maintenance Error`; false → `Read Active Price Load` |
| `Maintenance Error` | set or code | Returns the maintenance error below. Ends the run |
| `Read Active Price Load` | dataTable get, `ge_ingestion_log` | `ingestion_ok` is true and `state` is `verified`, **Return All**, execute once, **Always Output Data on**, Retry as above. No sort needed |
| `Select Active Load` | code | Picks the row with the highest `id` and emits one item: `{ found, prices_load_id, prices_rows_resident, prices_tickers_resident }`. `found` is false if there is no such row |
| `Active Load Exists?` | if | `found`. True → `Read ge_prices Table`; false → `Missing Load Error` |
| `Missing Load Error` | set or code | Returns the missing-or-incomplete error below. Ends the run |
| `Read ge_prices Table` | dataTable get, `ge_prices` | `load_id` equals `Select Active Load`'s `prices_load_id`, **Return All**, execute once, **Always Output Data on**, Retry as above |
| `Compute Deterministic Price Metrics` | code, run once for all items | Every rule below. Reads the counts from `Select Active Load`. Returns exactly one item |

Plus one sticky note at top left: purpose, input, output, HQ#70, the three tables read, and the date. No AI nodes, no credentials, no HTTP calls and no writes. Every path ends at exactly one of `Maintenance Error`, `Missing Load Error` or `Compute Deterministic Price Metrics`, and that node returns one item.

**Load rules (§5.4 complete-load guard, §3.3)**

1. If an active unexpired lock exists, return `{ "status": "error", "tool": "get_prices", "message": "Price snapshot maintenance is in progress. Please retry shortly.", "results": [] }` without reading `ge_ingestion_log` or `ge_prices`.
2. The active load is `prices_load_id` on the `ge_ingestion_log` row with the highest `id` among rows with `state === "verified"` and `ingestion_ok === true` (interface §3). Rows with `state` `in_progress`, `failed` or `aborted` never count.
3. Ignore a single empty `{}` placeholder from Always Output Data. If there is no active load, or the rows read don't match that log row's `prices_rows_resident` and its number of distinct tickers doesn't match `prices_tickers_resident`, return `{ "status": "error", "tool": "get_prices", "message": "Price snapshot is missing or incomplete. Re-run GE · ingestion.", "results": [] }`. A short or missing load is never `insufficient_evidence`.
4. **Arguments (Q29h).**
   - Treat a missing, `null` or whitespace-only `date_from` or `date_to` as omitted. Drop blank entries from `tickers` before anything else.
   - Return `status: "error"` with a `message` naming the argument for any of these:
     - an unknown `operation`;
     - `tickers` empty after blanks are dropped;
     - a date that isn't a real calendar date in `YYYY-MM-DD` form. Check that it parses and formats back to the same string in UTC, so `2026-02-30` fails rather than rolling over to March 2;
     - `date_from` later than `date_to`.

**Ticker rules (§3.4, §5.4)**

1. Trim and upper-case each ticker (Q29i), then map aliases: `GOOG` → `GOOGL`, `BTC` → `BTC-USD`, `ETH` → `ETH-USD`, `GOLD` → `GC=F`, `OIL` → `CL=F`. Drop repeats. Results keep the request order after mapping (Q29l).
2. A ticker is known if the active load has rows for it. `supported_tickers` is the 23 tickers in §5.4's order, written exactly as the file writes them (`0700.HK`, `EURUSD=X`, `CL=F`).
3. If no requested ticker is known, return `status: "unsupported"` with `message: "Ticker(s) not in the 23 tracked price instruments: <list>."`, `unsupported_tickers`, `supported_tickers` and `results: []`. In `<list>`, tickers are joined by `, ` (a comma and a space).
4. If the call mixes known and unknown tickers, compute the known ones. Attach `unsupported_tickers` and `supported_tickers` whatever the `status`. When every ticker is known, leave both fields out. Leave `insufficient_tickers` out when it would be empty (Q29k).
5. `status` is `ok` if at least one known ticker gave a result, otherwise `insufficient_evidence`. Each known ticker without enough rows gets an entry in `insufficient_tickers`: `{ ticker, observations_used, available_from, available_to, nearest_prior_date }`. Copy those four fields to the top level only when `status` is `insufficient_evidence` and there is exactly one entry (Q29m). An `ok` reply never carries them at the top level.
6. The message on `insufficient_evidence` is `Insufficient price observations for <T> (data <from> to <to>)`, with further tickers joined by `, `, then `; ticker(s) not in the 23 tracked price instruments: <list>` if any were unknown, then `.` (Q29j). For example, test P07's message is exactly `Insufficient price observations for AAPL (data 2025-10-24 to 2026-04-20); ticker(s) not in the 23 tracked price instruments: NFLX.`

**Operation rules (§5.4)**

Use only real rows of the active load, never an interpolated or estimated value. The covered range is `2025-10-23` to `2026-04-23`. The anchor date is `2026-04-22`. Count days as UTC calendar days. `days_stale = max(0, ref_date - actual_date)`.

| Operation | Rows used | `ref_date` | Too few rows |
|---|---|---|---|
| `lookup` | `requested_date = date_to \|\| date_from \|\| null`. Dated: the last row on or before `requested_date`. Undated: the ticker's last row | `requested_date` when dated, else the anchor | Dated, and `requested_date` outside the covered range or before the ticker's first row: `observations_used: 0` |
| `pct_change` | Rows with `date_from <= date <= date_to`. Without `date_to`, no upper bound. Without `date_from`, start at the ticker's first row (Q29g) | `date_to` or the anchor | Fewer than 2 rows |
| `range_summary` | As `pct_change` | As `pct_change` | 0 rows |
| `latest_n` | The last 5 rows with `date <= date_to`, or the last 5 rows if `date_to` is absent | As `pct_change` | 0 rows |

- **`lookup` result:** `ticker`, `operation`, `requested_date` (`null` when undated), `date` and `actual_date` (the same date), `days_stale`, `exact_match`, `open`, `high`, `low`, `close`, `volume`, `available_from`, `available_to`, `is_sample`. `exact_match` is `actual_date === requested_date` when dated. When undated it is `days_stale === 0` (Q29d), which gives §5.4's `true` for `0700.HK`.
- **`pct_change` result:** as in Output. `observations_used` is the number of rows in the window, not 2 (Q29c). `days_stale` uses `end.date`.
- **`range_summary` result:** `ticker`, `operation`, `min_close`, `max_close`, `start`, `end`, `pct_change`, `unit: "percent"`, `formula`, `observations_used`, `days_stale`, `available_from`, `available_to`, `is_sample` (Q29b). With exactly 1 row, `pct_change` is `null`, never `0`. A one-row window shows no move (Q29n).
- **`latest_n` result:** `ticker`, `operation`, `observations` (oldest first, each `{ date, open, high, low, close, volume }`), `start` and `end` (`{ date, close }` of the first and last of those rows), `observations_used`, `days_stale` (from `end.date`), `available_from`, `available_to`, `is_sample` (Q29a). `start` and `end` let §6.5 step 2c check a `latest_n` answer the same way as a range answer.
- **`nearest_prior_date`:** the ticker's last row dated before the window's start. The start is `date_from` for `pct_change` and `range_summary`, and `requested_date` for `lookup`. It is `null` if there is none, and always `null` for `latest_n` (Q29e).
- **Caveats:** every `SPY` result carries `instrument_note: "S&P 500 ETF (not the S&P 500 index)"`. A result carries `data_quality_warning: "Source row has high below open or close, or low above them; values shown as recorded."` if any row it is built from has `ohlc_anomaly === true` (Q29f). That means the returned row for `lookup`, the window for `pct_change` and `range_summary`, and the 5 rows for `latest_n`. Raw values are never changed.
- `available_from` and `available_to` are the ticker's first and last dates in the active load. `is_sample` comes from the rows.

**Build notes**

- Data Table Get returns **50 rows** unless Return All is on. `Read ge_prices Table` must reach 500, and `Read Active Price Load` must see every verified row.
- `tickers`: if the trigger rejects a string for an `array` input, set that input to accept any type, and parse JSON text or a comma-separated string in `Compute Deterministic Price Metrics`. Record the type you received on each path. Phase 3 sends `tickers` through `Call n8n Sub-Workflow Tool`, which T01 never tested with an array.
- Three things are unverified on n8n `3.4.0`: Data Table filters on two columns, an `any` trigger input, and a sub-workflow returning from separate end nodes behind IF branches. G1, G3, G4 and P32 exercise them. Record what you saw.
- Publish the workflow if n8n `3.4` requires it for sub-workflow calls, as T01 did for its probe.
- Build through MCP. List any CLI or owner-session step in the handoff, as for T01.

Test data:

The tables `ge_prices`, `ge_ingestion_log` and `ge_maintenance_lock`, with the §3.3 columns and types, created with create-if-not-exists, as T02 will create them. Use only fixture rows, from `data/stock_price_details.csv` (all `is_sample: true`), parsed with §4.4's regex. Build a temporary harness, `GE · price tool tests (HQ#70, temporary)`, exported to `n8n/ge-price-tool-tests.json`. It calls `GE · price tool` through Execute Workflow, once per case, and compares each reply with the constants below. Never compare against values computed by the tool's own code.

Fixture ids start with `t03-fixture-`. They appear in `ge_prices.load_id`, in `ge_ingestion_log.execution_id` and `prices_load_id`, and in `ge_maintenance_lock.prune_execution_id`. The harness runs these stages in order:

0. **Pre-flight:**
   - Read all three tables with Return All and **Always Output Data on**, and check every id column above.
   - If any row is not a fixture row, stop with nothing written, so a real T02 load is never touched.
   - If fixture rows remain from an earlier run, delete them by their exact ids, then read back and show 0 fixture rows before stage 1.
1. **Empty:** no log rows. Run G1.
2. **Bad loads:**
   - Add `t03-fixture-short`: 499 rows (all but AAPL 2026-04-09), with a log row `state: "verified"`, `ingestion_ok: true`, `prices_rows_resident: 500` and `prices_tickers_resident: 23`. Run G2a, then delete the load and its log row.
   - Add `t03-fixture-tickers`: all 500 rows, with a verified log row that says `prices_tickers_resident: 24`. Run G2b, then delete it the same way.
3. **Main state:** add these loads in this order, so they get rising log `id`s. Run P01–P35 and G3.
   - `t03-fixture-old-verified`: 500 rows, verified, AAPL 2026-04-09 close set to `999.0`.
   - `t03-fixture-good`: 500 rows, verified, unchanged. This is the active load.
   - `t03-fixture-in-progress`: 500 rows, `state: "in_progress"`, `ingestion_ok: false`, the same altered close.
   - `t03-fixture-failed`: as the one above, with `state: "failed"`.
   - `t03-fixture-aborted`: as the one above, with `state: "aborted"`.
4. **Locks:** run G4–G6.
5. **Clean-up, always:**
   - Each test call has **On Error: Continue**, and a failed or erroring case is recorded, never fatal, so this stage runs even after a failure.
   - Delete every fixture row by its exact id: the five main-state loads and their log rows, plus both lock rows.
   - Read all three tables back with Return All and show 0 fixture rows, then emit the pass/fail report.

The expected values were **computed by Claude on 2026-12-05 with a throwaway Python version of these rules** over `data/stock_price_details.csv`. P30–P35 were added the same way after Gemini's review. No n8n run was involved. Closes are the file's numbers, unrounded. Compare dates and closes exactly, and percentages within `1e-9`. If a build that follows the rules gives a different value, report it. Don't change a rule to match.

Acceptance criteria:

All checks make 0 paid calls.

- [ ] **Value cases** on the main state. Each listed `status` and field must match:

| # | Call | Expected |
|---|---|---|
| P01 | `lookup` `["AAPL"]`, `date_from: "2026-04-09"` | `ok`; `requested_date` and `actual_date` 2026-04-09, `exact_match: true`, `days_stale: 0`, close 260.489990234375 (never 999.0) |
| P02 | `lookup` `["TSLA"]`, `date_from: "2026-04-08"` | `ok`; `actual_date` 2026-04-06, `exact_match: false`, `days_stale: 2`, close 352.82000732421875 |
| P03 | `lookup` `["0700.HK"]`, no dates | `ok`; `requested_date: null`, `actual_date` 2026-04-23, `days_stale: 0`, `exact_match: true`, close 495.2000122070313 |
| P04 | `lookup` `["0700.HK"]`, `date_to: "2026-04-22"` | `ok`; `actual_date` 2026-04-10, `days_stale: 12`, `exact_match: false`, close 504.5 |
| P05 | `lookup` `["0700.HK"]`, `date_to: "2026-04-23"` | `ok`; `actual_date` 2026-04-23, `days_stale: 0`, `exact_match: true` |
| P06 | `lookup` `["NFLX"]` | `unsupported`; message `Ticker(s) not in the 23 tracked price instruments: NFLX.`, `unsupported_tickers: ["NFLX"]`, `supported_tickers` the 23 in §5.4's order, `results: []` |
| P07 | `lookup` `["AAPL", "NFLX"]`, `date_to: "2025-10-23"` | `insufficient_evidence`; the exact message in ticker rule 6; `insufficient_tickers: [{ "ticker": "AAPL", "observations_used": 0, "available_from": "2025-10-24", "available_to": "2026-04-20", "nearest_prior_date": null }]`, the same four fields at the top level, `unsupported_tickers: ["NFLX"]`, 23 `supported_tickers`, `results: []` |
| P08 | `lookup` `["AAPL", "NFLX"]`, `date_to: "2026-04-09"` | `ok`, no `message`; AAPL 2026-04-09 close 260.489990234375; `unsupported_tickers: ["NFLX"]`, 23 `supported_tickers`, no `insufficient_tickers` (Phase 3's v1.16 case) |
| P09 | `lookup` `["AAPL", "MSFT"]`, `date_to: "2026-04-17"` | `ok`; both `exact_match: true`; AAPL close 270.2300109863281, MSFT close 422.7900085449219; no `unsupported_tickers` or `insufficient_tickers` (Phase 3's no-line case) |
| P10 | `pct_change` `["AAPL"]`, 2026-01-02 to 2026-03-31 | The Output example: −6.820024804017743, start 2026-01-05, end 2026-03-27, 14 rows, `days_stale: 4` |
| P11 | `pct_change` `["AMZN"]`, 2026-04-20 to 2026-04-22 | `insufficient_evidence`; one entry: `observations_used: 1`, `available_from` 2025-10-31, `available_to` 2026-04-22, `nearest_prior_date` 2026-04-13; the same at the top level; the message starts `Insufficient price observations for AMZN` (Q01's narrow window) |
| P12 | `pct_change` `["AMZN"]`, `date_from: "2026-04-13"` | `ok`; 6.448789553571821, start 2026-04-13 close 239.88999938964844, end 2026-04-22 close 255.3600006103516, 2 rows, `days_stale: 0` |
| P13 | `pct_change` `["AMZN", "SAP"]`, 2026-04-20 to 2026-04-22 | `insufficient_evidence`; two entries (SAP: 1 row, 2025-10-27 to 2026-04-22, `nearest_prior_date` 2026-04-13); no top-level copy |
| P14 | `range_summary` `["GC=F"]`, 2026-01-01 to 2026-03-31 | `ok`; `min_close` 4399.2998046875, `max_close` 5001.0, start 2026-01-05 close 4436.89990234375, end 2026-03-30 close 4526.0, `pct_change` 2.0081610948487643, 10 rows, `days_stale: 1` |
| P15 | `range_summary` `["TSLA"]`, 2026-04-13 to 2026-04-22 | `insufficient_evidence`; `observations_used: 0`, 2025-11-13 to 2026-04-10, `nearest_prior_date` 2026-04-10 |
| P16 | `latest_n` `["BTC-USD"]`, no dates | `ok`; dates 2026-02-26, 03-07, 03-18, 04-02, 04-09; `start` 2026-02-26 close 67453.7734375, `end` 2026-04-09 close 71767.828125; `days_stale: 13` (Q03) |
| P17 | `latest_n` `["MSFT"]`, `date_to: "2026-03-31"` | `ok`; dates 2026-02-09, 03-02, 03-10, 03-17, 03-30; `start` close 412.65814208984375, `end` close 358.9599914550781; `days_stale: 1` |
| P18 | `lookup` `["GOOG"]`, `date_to: "2026-04-06"` | `ok`; `ticker: "GOOGL"`, `exact_match: true`, close 299.989990234375 |
| P19 | `lookup` `["BTC", "GOLD", "OIL"]`, `date_to: "2026-03-25"` | `ok`, in this order: BTC-USD 2026-03-18 (`days_stale: 7`, close 71245.578125), GC=F 2026-03-24 (`days_stale: 1`, close 4399.2998046875), CL=F 2026-03-25 (`exact_match: true`, close 90.31999969482422) |
| P20 | `lookup` `["SPY"]`, `date_to: "2026-04-01"` | `ok`; close 655.239990234375; `instrument_note` present |
| P21 | `lookup` `["USDJPY=X"]`, `date_to: "2026-02-04"` | `ok`; close 155.7989959716797, volume 0; `data_quality_warning` present. A non-anomaly row (P01) has none |
| P22 | `lookup` `["AAPL"]`, `date_to: "2026-12-31"` | `insufficient_evidence` (outside the covered range); `observations_used: 0`, `nearest_prior_date` 2026-04-20 |
| P23 | `lookup` `["AAPL"]`, `date_to: "2025-06-30"` | `insufficient_evidence`; `observations_used: 0`, `nearest_prior_date: null` |
| P24 | `pct_change` `["AAPL"]`, `date_from: "2026-01-01"` | `ok`; 2.2620208108246187, start 2026-01-05, end 2026-04-20 close 273.04998779296875, 18 rows, `days_stale: 2` ("this year") |
| P25 | `lookup` `["SPY"]`, no dates | `ok`; `actual_date` 2026-04-01, `days_stale: 21`, `exact_match: false` (Q04) |
| P26 | `lookup` `[" aapl "]`, `date_to: "2026-04-09"` | As P01, `ticker: "AAPL"` |
| P27 | `operation: "forecast"`, `["AAPL"]` | `error`; the message names `operation` |
| P28 | `lookup` `["AAPL"]`, `date_to: "April 9"` | `error`; the message names `date_to` |
| P29 | `pct_change` `["AAPL"]`, `date_from: "2026-03-31"`, `date_to: "2026-01-02"` | `error`; the message names both dates |
| P30 | `pct_change` `["AMZN", "TSLA"]`, 2026-04-13 to 2026-04-22 | `ok`, no `message`; AMZN as P12; `insufficient_tickers: [{ "ticker": "TSLA", "observations_used": 0, "available_from": "2025-11-13", "available_to": "2026-04-10", "nearest_prior_date": "2026-04-10" }]`; no top-level copy (the v1.16 `ok` line for TSLA comes from this) |
| P31 | `range_summary` `["AMZN"]`, 2026-04-20 to 2026-04-22 | `ok`; 1 row; `min_close` and `max_close` 255.3600006103516; `start` and `end` 2026-04-22; `pct_change: null` |
| P32 | `lookup` with `tickers` sent as the string `"AAPL, NFLX"`, `date_to: "2026-04-09"` | As P08 |
| P33 | `lookup` `["0700.HK"]`, `date_from: ""`, `date_to: ""` | As P03 |
| P34 | `lookup` `["AAPL"]`, `date_to: "2026-02-30"` | `error`; the message names `date_to` |
| P35 | `range_summary` `["USDJPY=X"]`, 2026-01-01 to 2026-03-31 | `ok`; 11 rows, start 2026-01-07, end 2026-03-30; `data_quality_warning` present (the window holds 2026-02-04 and 2026-03-30) |

- [ ] **Guard cases:**
  - G1 (empty): P01 returns the missing-or-incomplete error with `results: []`, from `Missing Load Error`.
  - G2a (short): P01 returns the same error, though the log row says verified.
  - G2b (ticker count): P01 returns the same error; the load has 500 rows but 23 tickers, not 24.
  - G3 (main state): P01 returns 260.489990234375, so neither the older verified load nor the in-progress, failed or aborted loads is read. The execution shows `Read ge_prices Table` filtered on `t03-fixture-good`.
  - G4: with a lock row `active: true`, `expires_at` 10 minutes ahead, P01 returns the maintenance error, and the execution shows neither `Read Active Price Load` nor `Read ge_prices Table` ran.
  - G5: the same row updated to `active: false` gives P01's normal result.
  - G6: a second row, `active: true` with `expires_at` 1 minute in the past, gives P01's normal result.
- [ ] **Messages:** every `error`, `unsupported` and `insufficient_evidence` reply has a non-empty `message`. No `ok` reply has one.
- [ ] **No math in the model:** every number comes from the Code node. Every percentage carries `formula`.
- [ ] **Clean-up:** after every harness run, including one where a case failed, the three tables hold 0 fixture rows (read back and shown). Any table the harness created stays, empty, for T02.
- [ ] **Latency:** wall time of each price tool execution in G3 and P01–P35, recorded with the median and maximum.
- [ ] **Benchmarks:** `docs/benchmarks.md` gets a T03 section: one row per harness execution, the case table with pass or fail, `n8n 3.4.0`, 0 paid calls, and the build-note observations (trigger input type, two-column filter, branch returns).
- [ ] **Canvas:** screenshots of `GE · price tool` and the harness, readable at slide size, with no crossing wires and nodes named as above. Both exports match the instance. No keys in any file.

Out of scope:

- `GE · ingestion` (T02), `Prune Old Price Loads` and the lock's prune side. The tests insert lock rows by hand.
- The agent, the tool description in §6.4, the `Call n8n Sub-Workflow Tool` wiring, and `Build Answer Record` reading `latest_n`'s `start` and `end` (Phase 3, T-number to come).
- The search tools (T04, T05), E8 and E2.
- Chris's D4 files, `data/entity_master.csv`, `docs/ARCHITECTURE.md`, `docs/component-interfaces-draft.md`, credentials, commits and pushes.
- T01's workflows and its `ge_phase0_*` tables and keys.
