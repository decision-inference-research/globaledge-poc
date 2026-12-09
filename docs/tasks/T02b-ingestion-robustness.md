# T02b: GE · ingestion robustness tests (HQ#63)

> **Status: APPROVED by Leo (2026-12-06), ACTIVE (Leo started it on 2026-12-06; T02's core was accepted the same day).** Split out of T02 on Leo's instruction (2026-12-06), so the core build fits the current Codex budget.
> - **Start:** any time after T02 is accepted. It doesn't block T04 or T05. Run it when Codex usage allows, and not during a benchmark.
> - **Approval:** Leo approved these four tests as part of T02, and the method below (a temporary copy with named fault nodes) on 2026-12-06.
> - **Phase 1:** §9's Phase 1 gate closes only when T02, T02b and the prune task all pass (the prune tests are part of the gate). Until T02b passes, the deck mustn't claim the failure handling is tested.

Goal: prove that `GE · ingestion` keeps the previous verified price load active and unmutated when a run fails, is cut short or meets a maintenance lock, that it refuses a reused key, and that E0 catches a store missing an insert batch.

Architecture section: `docs/ARCHITECTURE.md#44-branch-c--prices-dataoutprice_recordscsv---ge_prices` (v1.17; the two-phase load and the ingestion side of the lock) and §4.5 (E0), with §3.3 Tables 1, 4 and 5 and §9's Phase 1 row. Gate: Phase 1 (E0 plus the failed-reload, skew and lock tests).

Input:

- T02's accepted run (execution 113; active price load `113`; keys `ge_poc_news_v1` and `ge_poc_filings_v1`): its `prices_load_id` is the active load, and its keys are named in `STATUS.md` under **Vector stores loaded**.
- A temporary copy of `GE · ingestion`, named `GE · ingestion tests (HQ#63, temporary)` and exported to `n8n/ge-ingestion-tests.json`. Its `Ingestion Config` uses `key_prefix: "ge_t02b"` and a new `key_version` per run, so it never touches a `ge_poc_` key.

Output:

For each test: the run's `ge_ingestion_log` row (`state`, `ingestion_ok`, the probe flags), the row counts of `ge_prices` before and after, and the active load before and after (the newest `state = "verified"`, `ingestion_ok = true` row). Then one `GE · price tool` call showing the active load is still T02's.

Nodes expected:

- **Production workflow:** `GE · ingestion` is not edited. The only test that runs it is the repeated-key guard.
- **The copy:** identical to `GE · ingestion`, plus at most one fault node per test, each named `Fault: <what it does>` and switched on only for its test:
  - `Fault: Fail Price Insert`: points `Insert Price Rows` at a table that doesn't exist, or throws just before it;
  - `Fault: Drop One Price Row`: removes one row after `Check Price Rows`, so 499 are inserted;
  - `Fault: Hide Sentinel`: edits a pinned probe output to drop one sentinel;
  - `Fault: Lock After Register`: inserts an active lock row just after `Register Ingestion`;
  - `Fault: Lock Before Publish`: inserts an active lock row just before `Recheck Lock Before Publish`;
  - `Fault: Skip Batch`: feeds only part of a lane to its Insert node, for the missing-batch test.
- **Pins:** to save paid calls, the copy may disable both Inserts and pin both probe nodes to output captured from T02's accepted run. The missing-batch test is the exception: it needs real inserts.
- **Sticky note:** says this is a test copy and lists the fault nodes.

Test data:

- **Lock rows:** inserted by hand or by a fault node, with `prune_execution_id` starting `t02b-fixture-`. Delete them afterwards.
- **Price loads:** loads the tests insert (`failed`, `aborted` or short) stay in `ge_prices`, unreferenced. `GE · ingestion` never deletes, and the prune task needs old loads to test against. List their `load_id`s in the handoff.
- **Reads:** never read a whole live execution back. Read only the summary, check and probe items, without vector fields, as in T02.

Acceptance criteria:

- [ ] **Missing batch** (paid; count the calls). One run of the copy with `Fault: Skip Batch`:
  - the news Insert gets only batches 2 and 3 (positions 200–488);
  - the filings Insert gets only batch 2 (positions 200–344);
  - E0 fails, with `probe_news_sample_ok: false` (the `N0000` probe) and `probe_filings_sample_ok: false` (the `GOOGL-p029-c01` probe), `state: "failed"` and `ingestion_ok: false`;
  - about 8 embedding calls. Two separate runs, one per store, are fine if you prefer;
  - retire both `ge_t02b_*` keys.
- [ ] **Failed reload and skew** (0 paid calls where possible: probes pinned; a new `key_version` per run). Run three forced failures:
  - (a) `Fault: Fail Price Insert`: the run errors after `Register Ingestion`, and its row stays `in_progress`. Then, having checked that no execution is running, mark that row `aborted` by hand, as §4.4 tells the operator to;
  - (b) `Fault: Drop One Price Row`: 499 rows are inserted, and E0 prices fails, so `state: "failed"`;
  - (c) `Fault: Hide Sentinel`: prices pass with 500 rows, a probe fails, so `state: "failed"`.

  After each, T02's load is still the active load, its 500 rows are unchanged (same count; spot-check AAPL 2026-04-09 close 260.489990234375), and `ge_prices` grew by exactly the rows that run inserted (0, 499, 500). Show the reads.
- [ ] **Repeated-key guard** (0 paid calls): run the production `GE · ingestion` unchanged, with the accepted `key_version`. It stops at `Check Fresh Keys and Lock` before any file is read, and none of the three tables changes (counts before and after).
- [ ] **Maintenance lock** (0 paid calls; probes pinned or disabled):
  - (a) with an active unexpired lock row present, the copy stops at `Check Fresh Keys and Lock` before any file is read;
  - (b) with `Fault: Lock After Register`, the run marks its row `aborted` and inserts no price row;
  - (c) with `Fault: Lock Before Publish`, the row ends `aborted` with `ingestion_ok: false`, its 500 rows sit unreferenced, and T02's load stays active;
  - (d) with only an expired lock row (`expires_at` in the past), nothing is blocked: a run with Inserts disabled and probes pinned reaches `Finalize Ingestion Log`.

  Show each run's `state`. Delete every `t02b-fixture-` lock row afterwards and read the table back.
- [ ] **Active load unchanged** (0 paid calls): after all tests, `GE · price tool` with `lookup` `["AAPL"]`, `date_from: "2026-04-09"` returns close 260.489990234375 from T02's `load_id`.
- [ ] **Paid calls:** counted per execution, about 8 in all; any difference explained.
- [ ] **Benchmarks:** a T02b section in `docs/benchmarks.md`, one row per execution, with each run's `state` and the `ge_prices` counts, plus the `load_id`s left for the prune task.
- [ ] **Export and clean-up:** the copy is exported; `GE · ingestion` and its export are unchanged (show the export's checksum before and after); no keys in any file. List the copy for deletion after acceptance.

Out of scope:

- `Prune Old Price Loads` and its own tests (the delayed-prune and overlapping-ingestion cases): a separate task.
- Changing `GE · ingestion` itself. If a test shows a defect, stop and report it under Open questions; the fix goes back to T02.
- The search tools (T04, T05), E8 and E2. `docs/ARCHITECTURE.md`, `docs/component-interfaces-draft.md`, credentials, commits and pushes.
