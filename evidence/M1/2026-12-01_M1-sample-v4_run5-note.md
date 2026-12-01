# Run 5: re-ingest into `globaledge_adam_v4` (Dec 1, 2026)

**Label:** sample, Adam's lab copy, raw supplied files in `source/` (Adam's local workspace) (byte-identical to `data/source/` on Chris's D4 branch at `1d86da7`, SHA-256 checked on Dec 1). Not D4's prepared outputs. Author-reported by Adam, not independently verified. Adam cannot accept his own work (hit-list 19, Adam's local workspace).
**Why it happened:** the store check in model comparison plan v0.3 (section 5) failed on `globaledge_adam_v3`, so the plan's failure path ran: one re-ingest into `globaledge_adam_v4` under [config v0.5](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/docs/models-retrieval/M1/config-v0.5.md) row 4a.
**Files:** 39 to 44 in this folder, and [`evidence/model-comparison/2026-12-01_MC-sample-v3_00c_aapl-probe-retreive-chunks-table.txt`](../model-comparison/2026-12-01_MC-sample-v3_00c_aapl-probe-retreive-chunks-table.txt) for the failed `_v3` probe.

## 1. The `_v3` failure and its cause

The probe "What was AAPL's closing price?" on `_v3` (about 12:22 ET, execution shown as Dec 1 12:22:04 in 43) returned ten AAPL price rows in which **every `line` value appeared exactly twice** (312, 233, 407, 339 and 22, two copies each). On Nov 24 (run 4, execution 1356) the same probe on the same key had returned ten distinct lines.

**Cause, as reported by Adam at 12:25 ET:** before the probe, Adam ran the workflow from "On form submission" and submitted the three raw files again into `_v3`. The executions list (43) shows that submission as Dec 1 12:20:54, succeeded in 9.821 s. A second ingest into a key that already holds one adds every chunk again, which matches the exact doubling.

**What it also shows:** the list in 43 shows no execution of this workflow between Nov 24 16:36:56 and Dec 1 12:20:54. The doubling therefore fits the Nov 24 copy surviving a week in memory plus the Dec 1 copy. A wipe followed by two Dec 1 submissions would look the same in the store, but only one Dec 1 submission appears in the list. Plan v0.3 had assumed a restart would probably have wiped `_v3`. On this evidence it did not.

## 2. The `_v4` ingest

| Step | Observed | File |
| --- | --- | --- |
| Key set | `globaledge_adam_v4` on Vector Store, Retreiver and Retreive Chunks. Clear Store off, embedding batch size 200 | 39, 40, 41 |
| Retreive Chunks query | Prompt `{{ $json.chatInput }}`, limit 10 | 41 |
| Submission | One form submission with the three raw files, as reported by Adam | 43 |
| Execution | Execution 1615, Dec 1 12:28:38, succeeded in 8.522 s | 43 |
| Item count at ingest | 1,253 items in the Vector Store output, the same count as runs 1, 2 and 4 | 42 |

The item count is items processed, not items resident (config v0.5, section 3), so the probe below is the real check.

## 3. The `_v4` probe

"What was AAPL's closing price?" on `_v4` (about 12:30 ET, table text pasted by Adam, 44): ten AAPL price rows with ten distinct `line` values (312, 233, 407, 339, 22, 449, 198, 159, 481, 453), rank 1 a price row (line 312, 2026-04-08, 0.70875). **Pass.** Scores differ from run 4 on Nov 24 only from about the fifth decimal (0.70874539 against 0.70871874 for line 312).

Sets 1 to 3 of the model comparison (S01 to S15) then ran on `_v4`, and the Retreive Chunks tables captured for each query showed no repeated line.

## 4. What it means

- **The rule it reinforces: one form submission per key.** Config v0.5 row 4a already says so. The re-ingest into `_v3` broke it, and the store doubled within two minutes of a clean week. The canvas's main button reads "Execute workflow from On form submission", so a test run started from the canvas starts the ingest path, and config v0.5 section 7, step 3 warns against that button. Any further ingest goes into `globaledge_adam_v5`, never into `_v4` again. `_v1` to `_v3` are retired.
- **A key change is a setting change.** Config v0.5 row 2 still names `_v3`, and v0.5 is spent, so a `config-v0.6.md` should record `_v4` and this run. That has not been written yet.
- **Run 5 status:** one submission, count read at ingest, a clean probe on price rows, and clean chunk tables on all five queries afterward. Sample, not accepted. Whether it meets config v0.5 section 4's standard is for a reviewer.
