# T02c: GE · prune price loads (HQ#63)

> **Status: APPROVED by Leo (2026-12-06). Active** (Claude, 2026-12-06). This is the last Phase 1 task: §9's Phase 1 gate includes the prune tests, and T02 and T02b are already approved.
> - **Database rule:** Leo's question 37 applies (2026-12-06). Agents may read n8n's database for aggregates only. **Every write, including test fixtures, goes through n8n** (Data Table nodes or MCP), never SQLite.
> - **Ingestion-side lock checks:** these were already proved and aren't repeated here. An active lock blocks `GE · ingestion` (T02b execution 163) and makes `get_prices` return `error` (T03 G4, child 67).

Goal: build `Prune Old Price Loads` as a manual maintenance workflow that deletes old price loads by exact `load_id` while it holds the maintenance lock, and never deletes the active load, a recent load or anything while an ingestion is in flight. Then prove each protection on test tables, and run it once for real.

Architecture section: `docs/ARCHITECTURE.md#44-branch-c--prices-dataoutprice_recordscsv---ge_prices` (v1.17), the "Interlocked manual prune" steps 1–5, with §3.3 Tables 1, 4 and 5 and §9's Phase 1 row (the prune criteria). Gate: Phase 1.

Input:

`Prune Config`, the only node an operator edits:

```json
{
  "prices_table": "ge_prices",
  "log_table": "ge_ingestion_log",
  "lock_table": "ge_maintenance_lock",
  "grace_minutes": 15,
  "lease_minutes": 10,
  "dry_run": true
}
```

`dry_run: true` does everything except delete: it takes and releases the lock, and reports what it would delete. The export keeps `dry_run: true`. An operator sets it to `false` for a real prune, then back.

Output:

One summary item. The values here are what the production run below should give:

```json
{
  "status": "ok",
  "prune_execution_id": "…",
  "prune_started_at": "…",
  "dry_run": false,
  "protected_load_ids": ["113"],
  "eligible_load_ids": ["112", "159", "160", "161", "165", "166", "167"],
  "deleted_load_ids": ["112", "159", "160", "161", "165", "166", "167"],
  "rows_deleted": 3499,
  "aborted": false,
  "reason": null,
  "lock_released": true
}
```

On an abort, `status` is `aborted`, `deleted_load_ids` lists only what was deleted before the abort, and `reason` names the check that failed (`another_lock`, `in_progress_ingestion`, `lease_expired`, `lock_not_sole`, `log_changed`, or `error: …`).

Nodes expected:

One workflow, `GE · prune price loads (HQ#63)`, exported to `n8n/ge-prune-price-loads.json`, laid out left to right:

| Lane | Nodes |
|---|---|
| Acquire | `Run Prune` (manualTrigger) → `Prune Config` (set) → `Read Locks` (dataTable get on `lock_table`, `active` true, Return All, **Always Output Data on**) → `Check No Active Lock` (code: abort with `another_lock` if any row has `active === true` and `now < expires_at`) → `Insert Prune Lock` (insert `{ prune_execution_id: $execution.id, active: true, started_at: now, expires_at: now + lease_minutes }`) → `Re-read Locks` → `Confirm Sole Lock` (code: exactly one active unexpired lock and it is this run's, else `lock_not_sole`; fixes `prune_started_at = started_at`) |
| Snapshot | `Read Prices` (get `prices_table`, **Return All**, **Always Output Data on**) **first**, then `Read Ingestion Log` (get `log_table`, Return All, Always Output Data on) **second** → `Compute Eligible Loads` (code, the rules below; also records `snapshot_max_log_id`) |
| Delete | `Delete or Dry Run?` (if: `dry_run` or no eligible load → `Release Prune Lock`) → `Loop Eligible Loads` (loop over items, one `load_id` at a time) → `Recheck Lock` and `Recheck Log` (dataTable gets) → `Pre-Delete Check` (code: the four conditions below) → `Safe to Delete?` (if) → `Delete Load Rows` (dataTable delete rows where `load_id` equals the target, **On Error: Continue**) → back to the loop; unsafe → `Release Prune Lock` |
| Release | `Release Prune Lock` (update `lock_table` where `prune_execution_id = $execution.id`: `active: false`) → `Prune Summary` (code) |

- **Releasing the lock:** every abort path and every error path ends at `Release Prune Lock`, so the lock is released whatever happens. Give the nodes from `Read Prices` to `Delete Load Rows` an error output wired to it.
- **Table names:** the table resource locators take their names from `Prune Config`. If n8n won't expand an expression there, use literal names, and make the test copy differ only in those names.
- Plus one sticky note: purpose, input, output, HQ#63, the three tables, `dry_run` and the date.

**Rules (§4.4 steps 1–5)**

1. **Acquire.** Abort before inserting anything if another active unexpired lock exists. After inserting this run's lock, re-read. If more than one active unexpired lock exists, release this run's lock and abort.
2. **Read order.** Read `prices_table` first, then `log_table`. Record `snapshot_max_log_id = max(id)` of the log.
3. **In-flight ingestion.** If any log row has `state === "in_progress"`, release and abort with 0 deletions (`in_progress_ingestion`). A crashed run's stale row is never assumed dead. The operator marks it `aborted` first, through n8n.
4. **Protected loads** are the union of:
   - (a) the `prices_load_id`s of the newest 2 log rows with `state = "verified"` and `ingestion_ok = true`, by `id` descending (fine with 0 or 1);
   - (b) every older verified `prices_load_id` whose superseding verified row's `timestamp` is within `grace_minutes` of `prune_started_at`;
   - (c) every `in_progress` load (none can remain after rule 3);
   - (d) every `load_id` in `prices_table` whose newest `loaded_at` is missing, unparseable, or `>= prune_started_at − grace_minutes`.

   Compare times only against the fixed `prune_started_at`, never a later `now`.
5. **Eligible loads** are the distinct `load_id`s in `prices_table` that aren't protected. If there are none, release and finish with `rows_deleted: 0`.
6. **Pre-delete check, before every single delete.** Re-read the lock and the log, and require all four:
   - (i) `now < expires_at`;
   - (ii) this run's lock is still the only active unexpired one;
   - (iii) no log row is `in_progress`;
   - (iv) `max(log id) === snapshot_max_log_id`.

   If any fails, abort at once, with no further deletions. Deletes already done stay done.
7. **Deletes** are always positive: `load_id = <target>`, one load at a time. Never use a `NOT IN` or "everything except" filter, and never delete log rows or other runs' lock rows.
8. **Release** sets only this run's lock row to `active: false`.

Test data:

- **Test tables:** `ge_t02c_prices`, `ge_t02c_ingestion_log` and `ge_t02c_maintenance_lock`, with the §3.3 columns, created through n8n.
- **Test copy:** `GE · prune price loads tests (HQ#63, temporary)`, exported to `n8n/ge-prune-price-loads-tests.json`. It's the production workflow with `Prune Config` pointing at the test tables, plus:
  - a `Seed Case` lane (Data Table nodes) that empties the three test tables through n8n, then inserts the case's fixture rows;
  - at most one `Fault: …` node per case, off unless the case needs it.
- **Fixtures:** each fixture load has 3 price rows. Times are relative to the run start: "old" is 2–4 hours ago, "recent" is 2–5 minutes ago. Fixture ids start `t02c-`.
- **Production:** `ge_prices` holds 3,999 rows in eight loads: `112` (500, log `aborted`), `113` (500, the only `verified`), `159` (499, `failed`), `160`, `161`, `166`, `167` (500 each, `failed`) and `165` (500, `aborted`). The log has 10 rows, none `in_progress`; the lock table has 0. Re-read this state before the production runs and report any difference.

Acceptance criteria:

All 0 paid calls (no embeddings, no chat). Each case runs on the test tables and shows the rows before and after, the summary, and the final state of the lock row.

- [ ] **C1, one verified load:** `V1` verified (old), `O1` unlogged (old), `F1` failed (old). Deletes `O1` and `F1`; keeps `V1`.
- [ ] **C2, newest two:** `V1`–`V4` verified, all old, in that order. Keeps `V3` and `V4`; deletes `V1` and `V2`.
- [ ] **C3, recently superseded:** `V1` and `V2` old; `V3` verified with its log `timestamp` 5 minutes ago; `V4` 2 minutes ago. Keeps `V2` (rule 4b), `V3` and `V4`; deletes `V1` only.
- [ ] **C4, recent and bad timestamps:** `V1` verified (old), plus unlogged loads `U1` (`loaded_at` 5 minutes ago), `U2` (2 hours ago), `U3` (`loaded_at` empty) and `U4` (`loaded_at: "not-a-date"`). Deletes `U2` only.
- [ ] **C5, ingestion in flight:** C1's rows plus an `in_progress` log row. Aborts with `in_progress_ingestion` and 0 deletions; its own lock ends `active: false`.
- [ ] **C6, another lock:** C1's rows plus another run's lock (`active: true`, `expires_at` 10 minutes ahead). Aborts with `another_lock` before inserting its own lock; the other row is unchanged.
- [ ] **C7, an overlapping ingestion publishes:** C2's rows, with `Fault: Publish After Snapshot`, which inserts a new verified log row and its 3 price rows (`N1`) just after `Compute Eligible Loads`. Aborts with `log_changed` and 0 deletions. `N1` is intact and is the newest verified load.
- [ ] **C8, lease expired:** C2's rows, with `Fault: Expire Lease`, which sets this run's `expires_at` in the past just before the loop. Aborts with `lease_expired` and 0 deletions.
- [ ] **C9, abort mid-loop:** C2's rows plus `F1` (old, failed), so there are three eligible loads. `Fault: Publish After First Delete` adds a log row after the first delete. Exactly one load is deleted, the other two stay, and the reason is `log_changed`.
- [ ] **C10, error path:** C1's rows, with `Fault: Throw In Compute` (throws inside `Compute Eligible Loads`). The run ends `error: …` with 0 deletions, and its lock ends `active: false`.
- [ ] **Dry run on production** (`dry_run: true`, real tables, at least 15 minutes after the newest load):
  - protected is `["113"]`;
  - eligible is `112`, `159`, `160`, `161`, `165`, `166`, `167` (3,499 rows);
  - 0 rows are deleted;
  - the lock is taken and released.
- [ ] **Real prune on production** (`dry_run: false`, once, right after a clean dry run, with no ingestion or benchmark running):
  - deletes those seven loads;
  - `ge_prices` goes from 3,999 to 500 rows, all `load_id = "113"`;
  - `ge_ingestion_log` is unchanged (10 rows);
  - one new lock row exists, `active: false`;
  - `GE · price tool` (`lookup` `["AAPL"]`, `date_from: "2026-04-09"`) still returns 260.489990234375 from load `113`.

  Set `dry_run` back to `true` and re-export.
- [ ] **No direct database writes:** the handoff lists every database read, and every write was made through n8n.
- [ ] **Benchmarks:** a T02c section in `docs/benchmarks.md`, one row per execution, with before and after counts.
- [ ] **Canvas:** a screenshot of the production workflow, readable at slide size, with no crossing wires.
- [ ] **Exports:** both workflows exported; the production export has `dry_run: true` and production table names; no keys.
- [ ] **Clean-up:** the test tables are emptied, then deleted or listed for deletion. The test copy is listed for deletion.

Out of scope:

- Changing `GE · ingestion`, `GE · price tool` or the search tools. If a case shows a defect in the prune design, stop and report it under Open questions.
- Scheduling the prune: it stays a manual operator step (§4.4).
- Phase 2's T06, Phase 3 and later. `docs/ARCHITECTURE.md`, `docs/component-interfaces-draft.md`, credentials, commits and pushes.
