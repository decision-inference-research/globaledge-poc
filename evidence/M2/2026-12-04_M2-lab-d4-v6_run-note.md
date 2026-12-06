# Run note: M2 lab run on D4, `globaledge_adam_v6` (Dec 4, 2026)

**Label:** sample, Adam's lab copy, the lab template with one shared store, **not Design C**, one run per query. Data: Chris's D4 at `5d1c580` (PR 5, not accepted), turned into three lab upload files by [`docs/models-retrieval/M3/make_lab_files.py`](../../docs/models-retrieval/M3/make_lab_files.py). (Updated Dec 6 when added to the repo: PR 5 has since been merged to main at `a2916a5`, where `data/out` is identical to `5d1c580`. A merge is not acceptance, and D4 is still not accepted.) Author-reported by Adam, not independently verified. Adam cannot accept his own work (hit-list 19). Run facts are recorded as Adam gave them.
**Files:** [`2026-12-04_lab-d4-v6/`](2026-12-04_lab-d4-v6/) (`probe` and `Q01` to `Q05`, each `<run>_chunks.json`, the Retreive Chunks output of 10 items copied from n8n, and `<run>_answer.json`, the Q&A node output). Score: [`docs/models-retrieval/M3/lab-d4-v6-score.md`](../../docs/models-retrieval/M3/lab-d4-v6-score.md).

## Session log

Same columns as the session log in [`docs/models-retrieval/model-comparison/runs-sample-v3.md`](https://github.com/decision-inference-research/globaledge-poc/blob/78068a5/docs/models-retrieval/model-comparison/runs-sample-v3.md) (at `78068a5`, PR 7).

| Date and time | Key | Store check (10 items, price row at rank 1, no repeated id) | Ingest (execution, item count) | Retreive Chunks Prompt checked? | Prompts pasted (Q&A version, judge version) | Retries and reason | Session tokens |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-04, 13:28:28 ET | `globaledge_adam_v5` | **Not run. `_v5` is spent and was not queried** | **Failed attempt:** execution 1634, 1,253 items. **The raw source files were submitted by mistake** (`global_news.csv`, `sec_filings_10q.pdf`, `stock_price_details.csv`) instead of the lab upload files. Execution 1633 does not appear in the saved list | Not recorded | Not applicable (no query) | Re-ingest into a fresh key (`_v6`) with the right files. No second submission into `_v5` | Not recorded |
| 2026-12-04, 13:32:20 to about 13:50 ET | `globaledge_adam_v6` | **PASS** (probe, execution 1636, 13:40:00): 10 AAPL price rows, 10 distinct `price_id` values, rank 1 a price row (P0158, 2026-01-30, 0.7375). Dates: 2026-01-30, 2025-10-24, 2026-04-20, 2025-11-24, 2026-01-28, 2026-01-13, 2026-02-02, 2026-04-08, 2026-01-05, 2026-04-09 | Execution 1635, 13:32:20, succeeded in 5.641 s, **1,350 items** (489 news + 500 prices + 361 filing chunks, one document per CSV row) | Not recorded | `qa-comparison-prompt-v0.1`, judge prompt v0.2 sample mapping, judge `gpt-6.2-astra`. Generation `gpt-6-luna`. Fresh chat session before each query | None | Not recorded |

## Settings and executions

| Item | Value |
| --- | --- |
| Workflow | "Project-2 RAG [Template]_v_2 copy" |
| Key | `globaledge_adam_v6` on Vector Store, Retreiver and Retreive Chunks, Clear Store off |
| Chunking and retrieval | Chunk 2000 / 100, top-K 10, embedding settings as config v0.5 (`text-embedding-3-small` at 512) |
| Upload files | `lab_news.csv` 489 rows (SHA-256 `e5d74d8f`), `lab_prices.csv` 500 rows (`aadbeb69`), `lab_filings.csv` 361 chunks (`c0042324`). They leave out D4's 11 non-retrievable news rows (5 consent pages, 6 duplicates). Each chunk's text starts with its D4 id |
| Executions | Probe 1636 (13:40:00), Q01 1637 (13:44:29), Q02 1638 (13:45:42), Q03 1639 (13:46:30), Q04 1640 (13:47:34), Q05 1641 (13:49:11) |
| Status of every query execution | Error at Insert row (the data-table TODO), as on Dec 1. Not a failed run |

## What it means

- **The `_v5` mistake follows the one-submission rule.** The wrong files went into `_v5`, so that key is spent and was never queried. The right files went once into a fresh key, `_v6`. Config v0.5 row 4a and config v0.6 (PR 7) record the rule. **Config v0.6 (PR 7, pushed at `7e6fc2b`, updated Dec 6 when added to the repo) was corrected in place on Dec 4** to record `_v5` as run 6 (spent, wrong files, not queried) and `_v6` as run 7 (this run), and to name `globaledge_adam_v7` as the next key.
- **1,350 items equals the upload row count** (489 + 500 + 361), which fits one document per CSV row. As before, the count is items processed, so the probe and the five query tables are the real check. No id repeated in any of the six tables.
- **Scoring** against M2 v0.2 is in the score file. Sample, not accepted.
