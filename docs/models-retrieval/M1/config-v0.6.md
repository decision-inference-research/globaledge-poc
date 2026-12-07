# M1 retrieval baseline: config record v0.6

HQ #63. Acceptance: record model/store, embedding dimensions, chunking and retrieval settings **with rationale**. Preserve metadata and expose retrieval through the agreed I2 interface. Label sample-based work.

**Version:** v0.6 (2026-12-02). Supersedes [`config-v0.5.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/docs/models-retrieval/M1/config-v0.5.md) (Dec 1, spent when pushed in commit `4226d25`), which stays unchanged. **v0.6 records one setting change, the memory key `globaledge_adam_v4`, and run 5,** the re-ingest of Dec 1 that model comparison plan v0.3 (section 5, step 5) said must be recorded in a `config-v0.6.md`. It answers Richard's first point on PR 7 (Dec 1), which asked for this record. A later change gets a new file. **Corrected in place on 2026-12-04, before it was sent (the version is not spent until pushed):** two Dec 4 ingests are added as run 6 (`globaledge_adam_v5`, execution 1634, the raw source files submitted by mistake, 1,253 items, spent and not queried) and run 7 (`globaledge_adam_v6`, execution 1635, the D4 lab upload files, 1,350 items), and the next key is now `globaledge_adam_v7` instead of `_v5`, which was used on Dec 4. The places changed are the Status and Label lines, section 1 (row 4a), section 2 (rows 2, 4a, 12 and 21), section 3 (runs 6 and 7), section 5, section 7 (step 7) and section 8. Nothing else was changed. **Leo's Design C configuration (separate news and filings stores, prices in `ge_prices`, D4 data) is a different setup and goes into `config-v0.7.md`,** not into this file.
**Status:** baseline config, sample only, **not accepted**. Run 5 (`globaledge_adam_v4`, execution 1615, Dec 1): one form submission, 1,253 items read at ingest, a clean price probe, and Retreive Chunks tables on all five required queries with no repeated `line` (section 3). Run 6 (`globaledge_adam_v5`, execution 1634, Dec 4): wrong files, spent, not queried. Run 7 (`globaledge_adam_v6`, execution 1635, Dec 4): the D4 lab upload files, 1,350 items, a clean probe and no repeated id on the five query tables (section 3). Everything here is author-reported by Adam and not independently verified.
**Label:** sample. The data is the **raw supplied files** in `source/` (Adam's local workspace), byte-identical to `data/source/` on Chris's D4 branch at `1d86da7` (SHA-256 checked offline on Dec 1), not D4's prepared outputs. That holds for runs 1 to 6. **Run 7 used D4's prepared outputs** at `5d1c580`, turned into three lab upload files (489 news rows, 500 price rows, 361 filing chunks, built by `make_lab_files.py` in Adam's local workspace, `work/M2-retrieval-checks/lab-d4-5d1c580/`), so its results are labeled sample on D4. D4 (PR 5) is not accepted. Once it is, the store is rebuilt from D4 under a fresh key and recorded in a later config version, and results from it are labeled live.
**Interface:** retrieval output follows `work/interface/retrieval-output-proposal-v0.4.md` (Adam's local workspace, and PR 2), which is a proposal and not the I2 agreement.
**Sources for every number below:** [`evidence/M1/2026-12-01_M1-sample-v4_run5-note.md`](../../../evidence/M1/2026-12-01_M1-sample-v4_run5-note.md) (run 5, files 39 to 44), the Retreive Chunks tables for Q01 to Q05 in [`evidence/model-comparison/`](../../../evidence/model-comparison/) (`2026-12-01_MC-sample-v3_S01` to `S05` `_chunks.txt`), and config v0.5 with its sources for everything carried from it.

## 1. What changed from v0.5

**One setting changed: the memory key.** Every other value in section 2 is the same as in v0.5. Nothing was rerun for this version. It records what happened on Dec 1.

| Where in v0.5 | Was | Now | Reason |
| --- | --- | --- | --- |
| Section 2, row 2 (memory key) | `globaledge_adam_v3` | **`globaledge_adam_v4`**. `_v3` is retired | The `_v3` store check failed on Dec 1 because every row appeared twice, after a second form submission into `_v3` at 12:20:54 (run 5 note, section 1) |
| Section 2, row 4a (re-ingest rule) | `_v4` next | **`globaledge_adam_v7` next** (`_v5` and `_v6` were used on Dec 4, runs 6 and 7). One form submission per key, and the canvas's main button ("Execute workflow from On form submission") starts the ingest path, so it is not used while testing | Run 5 note, section 4 |
| Section 2, row 14 (store layout) | One shared store, "Q03 (Bitcoin) is untested" | Still one shared store in the sample. **Evidence added:** on the five required queries the shared store returned no AMZN row inside Apr 20 to 22, no AAPL or BTC-USD price row, and no Apple risk-factor chunk for Q02 (section 3) | HQ#82 runs, Dec 1 |
| Section 2, row 20 (score cutoff) | Netflix contrast at rank 1 only | **The full Netflix top 10 on `_v4`**, 0.4902 (rank 1) to 0.4679 (rank 10). No cutoff set | S05 chunk table |
| Sections 3, 4 and 5 | Runs 1 to 4 | **Run 5 added.** Runs 1 to 4 are carried from v0.5 unchanged | Run 5 note |
| Section 4 (run 4 TODOs) | No-repeat check for news and filings, and Netflix ranks 2 to 10, TODO on `_v3` | **Superseded.** `_v3` is retired. On `_v4` the five query tables show no repeated `line` across news, price and filing chunks, and the Netflix top 10 is captured | Section 4 |

## 2. Settings

One line of rationale per setting. "Template" means the value is in the template JSON as supplied. TBD rows name who has to settle them. Rows not marked as changed are as in v0.5.

| # | Setting | Value | Rationale | Status |
| --- | --- | --- | --- | --- |
| 1 | Vector store | Simple Vector Store (in-memory), as in the template | It is the provided node and needs no outside service, so the build stays on the lab canvas (hit-list 18) | Carried from v0.1 |
| 2 | Memory key, Adam's sample copy | **`globaledge_adam_v4`** for the HQ#82 runs (Dec 1, run 5), and **`globaledge_adam_v6`** for the D4 lab run (Dec 4, run 7), typed identically on Vector Store, Retreiver and Retreive Chunks | Unique to Adam's copy. `_v1` is retired (run 2), `_v2` holds duplicates (run 3), `_v3` was doubled by a second submission on Dec 1 (run 5 note), and `_v5` holds the raw files submitted by mistake on Dec 4 (run 6), so it is spent and was never queried | **Changed in v0.6** (corrected Dec 4) |
| 3 | Memory key, integrated workflow | **TBD, Leo (I2/I3)** | Must be unique to the team and must not equal any of Adam's sample keys (hit-list 2) | TBD. Design C keys go in config v0.7 |
| 4 | Clear Store | **Off**, as a precaution | On, it is not safe to rely on (run 2, config v0.5 section 1) | Carried from v0.5 |
| 4a | Re-ingest rule | **Every re-ingest uses a fresh key (`globaledge_adam_v7` next),** changed on all three nodes and logged in section 5. **One form submission per key,** with the Vector Store item count read and screenshotted at ingest | A second submission into a key that already holds one copies every chunk again. That is what happened to `_v3` on Dec 1. On Dec 4 the wrong files went into `_v5`, and the rule held: `_v5` was left unqueried and the right files went once into a fresh key, `_v6` | **Changed in v0.6** (next key, corrected Dec 4) |
| 5 | Embedding model | `text-embedding-3-small` | Matches the guide and Leo's locked stack | Carried from v0.1 |
| 6 | Embedding dimensions | 512 | Set in the template. Changing it means a full re-ingest (hit-list 1) | Carried from v0.1 |
| 7 | Embeddings wiring | One Embeddings OpenAI node feeding Vector Store, Retreiver and Retreive Chunks | Ingest and both searches cannot drift apart | Carried from v0.5 |
| 8 | Text splitter | Recursive Character Text Splitter, as in the template | The template's only splitter | Carried from v0.1 |
| 9 | Chunk size | 2000 characters, typed in explicitly | Keeps every news row whole | Carried from v0.2 |
| 10 | Chunk overlap | 100, as in the template | Only applies to 10-Q pages | Carried from v0.1 |
| 11 | Data loader | One Default Data Loader, binary mode, shared by all three files | Kept as found | Confirmed in run 3 |
| 12 | 10-Q input | **Runs 2 to 6 used the raw PDF**, unlabeled. **Run 7 used D4's 361 filing chunks** (one document per CSV row, each with company, period and PDF page in its text). **Final: TBD, Chris (D3)** | Filing chunks carry no page number and no company field | TBD, blocking |
| 13 | Price rows in the store | In the store for the sample. **Final: TBD, Leo** (Design C serves prices from `ge_prices`, config v0.7) | Never used for calculation (hit-list 9) | TBD |
| 14 | Store layout | **One shared store** for news, prices and filings in the sample. **Final: Leo's Design C, config v0.7** | On the five required queries (`_v4`, Dec 1) the shared store returned no in-week AMZN row, no AAPL or BTC-USD price row and no Apple risk-factor chunk for Q02, while crypto and general-market news took five of ten Q01 slots (section 3) | Evidence updated in v0.6 |
| 15 | Top-K, answer side (Chunk Limit) | 10, as in the template | Carried | Carried from v0.1 |
| 16 | Top-K, judge side (Retreive Chunks) | 10, equal to Chunk Limit | The judge reads this search, so it must match the answer side (hit-list 4) | Carried from v0.1 |
| 17 | Retreive Chunks query | `{{ $json.chatInput }}` in the sample. **Final mapping: TBD** (Design C passes the broker's question and the agent's tool results to the judge, config v0.7) | The two searches must use the same text | Checked on Dec 1 (39 to 41) |
| 18 | Search mode | Retreive Chunks in `load` mode | Returns `document` plus `score` | Carried |
| 19 | Embedding batch size | 200, as found on the Vector Store node | With Clear Store off it does not affect what the store holds | Observed again on Dec 1 (39) |
| 20 | Score cutoff | None | Known-good spread 0.6884 to 0.5202 (config v0.5, section 3). **Known-empty contrast (Netflix, Q05) on `_v4`: 0.4902 (rank 1) to 0.4679 (rank 10)**, with the Apple risk chunk at rank 3 (0.4794). The `weak` evidence rule is **TBD, Tristan**, and Leo's E8 calibrates Design C's cutoffs | Updated in v0.6 |
| 21 | Ingestion route | Form Trigger with three file fields wired into Vector Store, used for runs 2 to 7. **Final: Leo's Design C ingestion, config v0.7** | Manage Files could not be found in the lab | TBD |

## 3. Observed results (sample)

Runs 1 to 4 are as recorded in [config v0.5](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/docs/models-retrieval/M1/config-v0.5.md), section 3, and are not repeated here.

### Run 5 (`globaledge_adam_v4`, Clear Store off, Dec 1): clean on the probe and on all five queries, not accepted

Details are in the [run 5 note](../../../evidence/M1/2026-12-01_M1-sample-v4_run5-note.md).

| Step | Observed | Evidence |
| --- | --- | --- |
| Why | The `_v3` probe returned ten AAPL rows with every `line` twice, after a second form submission into `_v3` at 12:20:54 | Run 5 note, section 1, file 43 |
| Key set | `globaledge_adam_v4` on Vector Store, Retreiver and Retreive Chunks, Clear Store off, batch size 200, Retreive Chunks Prompt `{{ $json.chatInput }}`, limit 10 | 39, 40, 41 |
| Submission | One form submission with the three raw files, as reported by Adam | 43 |
| Execution | **Execution 1615**, Dec 1 12:28:38, succeeded in 8.522 s | 43 |
| Item count at ingest | **1,253 items** in the Vector Store output, the same as runs 1, 2 and 4 | 42 |
| Price probe | "What was AAPL's closing price?": ten AAPL price rows, ten distinct `line` values, rank 1 line 312 (2026-04-08) at 0.70875 | 44 |
| Q01 to Q05 tables (HQ#82, set 1) | Ten results each, no repeated `line` in any table. Q01: N0489 at rank 1 and four AMZN rows dated 2025-11-17 to 2026-03-26, with no AMZN row inside Apr 20 to 22. Q02: news and one Apple 10-Q chunk (cover and table of contents), no AAPL price row and no risk-factor text. Q03: ten news chunks, no BTC-USD price row. Q04: ten news chunks with the J.P. Morgan article at rank 1. Q05: no Netflix content, rank 1 at 0.4902 | `evidence/model-comparison/2026-12-01_MC-sample-v3_S01` to `S05` `_chunks.txt` |
| Sets 2 and 3 | Same rank order and lines as set 1 on every query, as reported by Adam from tables pasted in the session. Those tables were not saved as files | Runs sheet notes |

**What the five queries show about the store, not the generators.** The shared store returns news that resembles the question and has no notion of dates, so it brought back older AMZN rows rather than the Apr 13 and Apr 22 rows Q01 needs, no price row at all for Q02 and Q03, and no Apple risk factor for Q02, although an Apple risk chunk came back at rank 3 for the Netflix question. These are sample observations on one store, not a measurement of Design C.

### Run 6 (`globaledge_adam_v5`, Dec 4): wrong files, spent, not queried

Execution 1634, Dec 4 13:28:28 ET, 1,253 items. **The raw source files were submitted by mistake** (`global_news.csv`, `sec_filings_10q.pdf`, `stock_price_details.csv`) instead of the D4 lab upload files. Under row 4a the key was not reused and never queried. Execution 1633 does not appear in the saved executions list. As recorded by Adam in the run note `evidence/M2/2026-12-04_M2-lab-d4-v6_run-note.md` (Adam's local workspace).

### Run 7 (`globaledge_adam_v6`, Clear Store off, Dec 4): D4 lab files, clean probe, not accepted

| Step | Observed |
| --- | --- |
| Files | The three D4 lab upload files built from Chris's D4 at `5d1c580`: `lab_news.csv` 489 rows (SHA-256 `e5d74d8f`, D4's 11 non-retrievable rows left out), `lab_prices.csv` 500 rows (`aadbeb69`), `lab_filings.csv` 361 chunks (`c0042324`). Each row's text starts with its D4 id |
| Execution | **Execution 1635**, Dec 4 13:32:20 ET, succeeded in 5.641 s |
| Item count at ingest | **1,350 items**, equal to 489 + 500 + 361, one document per CSV row |
| Settings | Chunk 2000 / 100, top-K 10, embedding settings as in this file, Clear Store off |
| Price probe | Execution 1636: ten AAPL price rows, ten distinct `price_id` values, rank 1 a price row (P0158, 2026-01-30, 0.7375) |
| Q01 to Q05 | Executions 1637 to 1641, `gpt-6-luna`. No id repeated in any of the five tables. Scored against M2 expected-evidence v0.2: 9 of 22 groups on Q01 to Q04 (8 of 22 for run 5 on the raw files). The only gain is Q02, where Apple Item 1A chunks came back. Still no in-week AMZN row, no AAPL or BTC-USD price row |
| Not recorded | The Retreive Chunks Prompt setting and session tokens |

Details and the score are in Adam's local workspace (`evidence/M2/2026-12-04_M2-lab-d4-v6_run-note.md` and `work/M2-retrieval-checks/lab-d4-v6-score.md`). Sample on D4, not accepted.

## 4. Expected counts and the run 5 check

The expected counts are as in config v0.5, section 4 (500 news, 500 prices, no independent prediction for the raw 10-Q). The item count is items processed, not items resident, so the probe and the query tables are the real check.

| Criterion | Met? | Evidence |
| --- | --- | --- |
| Item count read at ingest | **Yes.** 1,253 | 42 |
| Count matches | **Only against earlier runs** (runs 1, 2 and 4). It is items processed | 42 |
| Price chunks from the price file | **Yes.** Ten AAPL rows on the probe, and AMZN rows on Q01 | 44, S01 chunks |
| News chunks from the news file | **Yes.** Every query table | S01 to S05 chunks |
| Filing chunks from the 10-Q PDF | **Yes.** Q02 (cover and table of contents) and Q05 (two filing chunks) | S02 and S05 chunks |
| All three source types from one ingest | **Yes, across the probe and the query tables.** Q05 alone returned news and filing chunks, and the probe returned price rows | 44, S05 chunks |
| No repeated chunks | **Yes on everything captured.** No repeated `line` on the probe or on any of the five set 1 tables | 44, S01 to S05 chunks |

**Run 5 status:** one submission, count read at ingest, and no repeat on anything captured. Sample, not accepted. Whether this meets the standard is for a reviewer.

## 5. Ingestion log

| Run | Run time | Label | Memory key | Clear Store | Files | Chunks expected | Chunks reported | Settings screenshotted? | Usable? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 to 4 | Nov 16 to Nov 24 | sample | `financial_rag_store`, `_v1`, `_v2`, `_v3` | as in v0.5 | raw files | as in v0.5 | as in v0.5 | as in v0.5 | As in config v0.5, section 5. **`_v3` retired on Dec 1** (doubled by a second submission) |
| 5 | Dec 1, 12:28:38 (execution 1615, 43) | sample | `globaledge_adam_v4` | Off | raw news, raw prices, raw 10-Q PDF | 1,000 + raw 10-Q (no prediction) | 1,253 processed, read at ingest (42) | Key on all three nodes, batch 200, Clear Store off, Retreive Chunks Prompt and limit 10 (39 to 41) | **Sample, not accepted.** Clean probe and clean tables on Q01 to Q05 |
| 6 | Dec 4, 13:28:28 (execution 1634) | sample | `globaledge_adam_v5` | Off | **Raw** news, prices and 10-Q PDF, submitted by mistake | not applicable | 1,253 | Not recorded | **No. Spent, not queried** (wrong files) |
| 7 | Dec 4, 13:32:20 (execution 1635) | sample on D4 (`5d1c580`, not accepted) | `globaledge_adam_v6` | Off | D4 lab upload files: 489 news, 500 prices, 361 filing chunks | 1,350 (one per CSV row) | 1,350 | Not recorded beyond the run facts | **Sample, not accepted.** Clean probe (1636) and no repeated id on Q01 to Q05 (1637 to 1641) |
| | | | `globaledge_adam_v7` (next) | Off | | | | | |

## 6. Ideas for later tuning

As in config v0.5, section 6. Several of them (separate stores per source, prices out of the vector store, news de-duplication and the consent-page drop) are now part of Leo's Design C, which config v0.7 will record.

## 7. Run 5 (Adam's sample copy)

1. Set `globaledge_adam_v4` on Vector Store, Retreiver and Retreive Chunks, with Clear Store off. **Done** (39 to 41).
2. Check that the Retreive Chunks Prompt is `{{ $json.chatInput }}`. **Done** (41).
3. Submit the form **once**, with the three raw files. **Done,** one submission as reported by Adam (43).
4. Read the Vector Store item count and screenshot it. **Done:** 1,253 (42).
5. Probe and read the table for repeats. **Done** on the AAPL probe (44) and on the five query tables.
6. Capture the Netflix top 10. **Done** (S05 chunks).
7. Fill section 5. Any re-ingest goes into a fresh key. **Section 5 filled.** (Corrected Dec 4: `_v5` and `_v6` were used on Dec 4, runs 6 and 7, so the next key is `globaledge_adam_v7`.)

## 8. Conflicts with older files

- [Config v0.5](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/docs/models-retrieval/M1/config-v0.5.md) rows 2, 4a, 14 and 20 and its run 4 TODOs are superseded as listed in section 1. v0.5 was not edited.
- The [run 5 note](../../../evidence/M1/2026-12-01_M1-sample-v4_run5-note.md), section 4, says a `config-v0.6.md` "has not been written yet". This file is that record. The note was not edited, and [`runs-sample-v4.md`](../model-comparison/runs-sample-v4.md) (Status corrections) records the update.
- Model comparison [plan v0.3](../model-comparison/plan-v0.3.md), section 5, step 5, asked for this file. [Plan v0.4](../model-comparison/plan-v0.4.md) points here.
- Design C (Leo's architecture v1.12) is not described here. It goes into `config-v0.7.md`. Run 7 is a D4 rebuild of the **lab template's single store**, recorded here because it changes the sample copy's key. It is not the Design C rebuild.
- [Plan v0.4](../model-comparison/plan-v0.4.md), section 5, was corrected in place on Dec 4 to match: `_v5` spent, `_v6` used, `_v7` next.
