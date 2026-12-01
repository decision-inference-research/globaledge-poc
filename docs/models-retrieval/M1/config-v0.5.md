# M1 retrieval baseline: config record v0.5

HQ #63. Acceptance: record model/store, embedding dimensions, chunking and retrieval settings **with rationale**. Preserve metadata and expose retrieval through the agreed I2 interface. Label sample-based work.

**Version:** v0.5 (2026-12-01). Supersedes [`config-v0.4.md`](config-v0.4.md) (Nov 24, spent when pushed in commit `31e8e49`), which stays unchanged. **v0.5 changes no setting.** It only carries the two qualifications from Richard's review of PR 1 (Nov 30) and one status update to the Label line (section 1). A later change gets a new file, `config-v0.6.md`, never an edit here, once this version is spent. A version number is spent when the file goes out or is cited outside this folder, not when it is edited (CLAUDE.md, Versioning, in Adam's local workspace). Until then it can be corrected in place with a dated note.
**Status:** baseline config, sample only, **not accepted**. Run 4 (`globaledge_adam_v3`, execution 1356, Nov 24): all three source types were retrieved from a single ingest whose count was read at ingest (1,253). No repeats is confirmed on the price probe only. The rest of the no-repeat check and the Netflix ranks 2 to 10 are TODO (section 4). Run 3's store is confirmed to hold duplicates (section 3). Everything here is author-reported by Adam and not independently verified.
**Label:** sample. The data is the **raw supplied files** in `source/` (Adam's local workspace), not Chris's D4 handoff. Chris posted the D4 data handoff as PR 5 on Nov 30, and an independent rerun that day passed 49/49 and rebuilt byte-identical outputs. D4 is not accepted yet, so v0.5 still describes the raw-file sample. Once D4 is accepted, the store is rebuilt from D4 under another fresh key, that rebuild is recorded in a later config version, and results from it are labeled live.
**Interface:** retrieval output follows `work/interface/retrieval-output-proposal-v0.4.md` (Adam's local workspace, and PR 2), which is a proposal and not the I2 agreement.
**Sources for every number below:** [`evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md`](../../../evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md) (run 4 checks, files 21 to 38), [`evidence/M1/2026-11-24_M1-sample_run3-checks.md`](../../../evidence/M1/2026-11-24_M1-sample_run3-checks.md) (run 3 checks, screenshots 09 to 20), `work/model-comparison/runs-sample.md` with `evidence/model-comparison/`, both in Adam's local workspace (duplicate store), [`evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md`](../../../evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md) (runs 2 and 3), [`evidence/M1/2026-11-17_M1-sample_lab-checks.md`](../../../evidence/M1/2026-11-17_M1-sample_lab-checks.md) with screenshots 01 to 08 (practice run), [`docs/models-retrieval/M1/data-check-2026-11-14.md`](data-check-2026-11-14.md) (offline analysis of the raw files) and `source/Project-2 RAG [Template]_v_2.json` (Adam's local workspace).

## 1. What changed from v0.4

**No setting changed.** Every value in section 2 is the same as in v0.4. v0.5 records corrections from Richard's review of PR 1 (Nov 30, on commit `31e8e49`) and one status update. Nothing was rerun for this version.

| Where in v0.4 | Was | Now | Reason |
| --- | --- | --- | --- |
| Run 2, wherever it appears: section 1 (the Clear Store rationale and the fresh-key paragraph), section 2 rows 2, 4 and 4a, section 3 (run 2 paragraph, the note under run 4, the first two rows of the node-behavior table), section 5 run 2 row, section 8 | "53 resident chunks" and "clears per embedding batch" stated as results, and v0.2's Clear Store on rule called "disproved" | Observed and inferred are kept apart. **Observed:** 1,253 items processed, and every returned result was a price row with `line` 453 to 499. **Inferred:** exactly 53 resident chunks, and Clear Store clearing once per embedding batch, both from the batch-size arithmetic and the load-order and per-source split assumptions. The caveat that the four results may have been one fixed query seen four times is kept. v0.2's rule is now "not safe to rely on". Clear Store off and a fresh key per ingest stay as a precaution | Richard, PR 1 review, first qualification |
| Section 3, run 3 table, the Apple risk-factors row | Listed as an observed result | **Unverified historical observation (Nov 17), not cited.** The source node and the timing of the fixed Retreive Chunks Prompt are unknown, so it needs a rerun before it is cited. Points to the run 4 risk-factors probe (author-reported sample evidence) | Richard, PR 1 review, second qualification |
| Section 3, run 3 paragraph | "news and filings on Nov 17" | Names the Apple CEO top 10 as the source of both, so the sentence does not rest on the risk-factors row | Same check as the second qualification |
| Label line | As of Nov 24, D4 not found | D4 posted as PR 5 on Nov 30, independent rerun passed 49/49 with byte-identical outputs, not accepted. v0.5 still describes the raw-file sample | Status update |

### What v0.4 changed from v0.3 (carried for the record)

**Setting change (Adam's decision, Nov 24).** Only the memory key and the ingest procedure change. Every other setting is as in v0.3.

| Setting | v0.3 | v0.4 |
| --- | --- | --- |
| Memory key, Adam's sample copy | `globaledge_adam_v2` | **`globaledge_adam_v3`**. `globaledge_adam_v2` is retired |
| Ingest | Form Trigger, item count to be read later from the Executions tab | **One fresh Form Trigger ingest into `_v3`, with the item count read and screenshotted at ingest** |

**Reason: the `_v2` store is duplicated.** The AAPL 2026-04-08 row appears at ranks 1 and 2 of one search with different scores, and three times in full in the answer-side context. The raw price file holds that row once and all 500 rows are distinct, so the data was ingested into `_v2` more than once. The extra ingests are inferred to have happened after the Nov 17 Apple CEO probe (its top 10 had ten different chunks), and the cause is unknown. Run 3's item count could not settle it, because execution 704 kept no Vector Store output.

**Record corrections, not setting changes.** These v0.3 statements were out of date (Adam's decision on Nov 24 was to fix them in v0.4):

| Where in v0.3 | Was | Now |
| --- | --- | --- |
| Section 1, run 2 | "Across four different queries" | Conditional, see below. The Retreive Chunks Prompt was found holding fixed text on Nov 24, and when it went in is not known |
| Section 3, run 3 | Item count unlogged, no price chunk observed | Count not recoverable, price chunk observed on Nov 24, duplicates confirmed |
| Section 5, run 3 | Count TBD, settings TBD, provisional | Filled in, key retired |
| Section 7, steps 1 to 3 | To do | Replaced by the steps for run 4 |

### Why v0.2's "Clear Store on for every ingest" is not safe to rely on

**Observed.** In run 2 (key `globaledge_adam_v1`, Clear Store on, every other setting as in run 3), the Vector Store node reported 1,253 items processed. Across what the Nov 17 file records as four different queries, all 40 results were price rows with `line` values between 453 and 499. No news or filing chunk came back. If those results came from Retreive Chunks and its fixed-text Prompt was already in place, they were one query seen four times, and the conclusion rests on that one query ([`evidence/M1/2026-11-24_M1-sample_run3-checks.md`](../../../evidence/M1/2026-11-24_M1-sample_run3-checks.md), section 4).

**Inferred, not observed.** At an embedding batch size of 200, 1,253 items make seven batches with 53 in the last. With the load order news, then filings, then prices, and the inferred split of 500 news, 253 filing pieces and 500 prices, the last batch is chunks 1,201 to 1,253, which are price rows 448 to 500. The observed rows sit entirely inside that range. The inferred mechanism is that Clear Store fires once per batch, so each batch wipes the one before it and only the last batch, exactly 53 price chunks, survives. Neither the resident count of 53 nor the per-batch clearing was observed directly. Both depend on the load-order and per-source split assumptions, and the full arithmetic is in the evidence file.

**What follows.** The observed result is enough to say that Clear Store on is not safe to rely on in this lab's template and n8n version, whatever the mechanism. Clear Store off with a fresh key per ingest is kept as a precaution.

### Why every re-ingest needs a fresh key

With Clear Store off, a second ingest into the same key adds every chunk again on top of the first (hit-list 3), and Clear Store on is not safe to rely on (run 2 above, with the mechanism inferred). A fresh key per ingest is therefore the precaution kept on these nodes to make sure the store holds exactly one copy of one ingest. The key has to change on Vector Store, Retreiver and Retreive Chunks together (hit-list 2), and the old key's store stays in memory until the instance restarts, so retired keys are never reused.

## 2. Settings

One line of rationale per setting. "Template" means the value is in the template JSON as supplied. TBD rows name who has to settle them.

| # | Setting | Value | Rationale | Status |
| --- | --- | --- | --- | --- |
| 1 | Vector store | Simple Vector Store (in-memory), as in the template | It is the provided node and needs no outside service, so the build stays on the lab canvas (hit-list 18) | Carried from v0.1 |
| 2 | Memory key, Adam's sample copy | `globaledge_adam_v3`, typed identically on Vector Store, Retreiver and Retreive Chunks | Unique to Adam's copy so no other lab user writes into the same store. `_v1` is retired because every result run 2 returned from it was a price row with `line` 453 to 499 (observed). That it held exactly 53 price chunks is inferred (section 1). `_v2` is retired because it holds duplicate chunks (section 1) | Changed in v0.4 |
| 3 | Memory key, integrated workflow | **TBD, Leo (I2/I3)** | Must be unique to the team and must not equal any of Adam's sample keys (hit-list 2). The fresh-key rule (row 4a) is proposed to Leo for the integrated workflow too | TBD |
| 4 | Clear Store | **Off**, as a precaution | On, it is not safe to rely on. In run 2 the node processed 1,253 items and every returned result was a price row with `line` 453 to 499 (observed). That it clears once per embedding batch and leaves only the last batch is inferred from the batch-size arithmetic and the load-order and split assumptions (section 1) | Changed in v0.3. v0.2 rule not safe to rely on (v0.4 said "disproved", corrected in v0.5) |
| 4a | Re-ingest rule | **Every re-ingest uses a fresh key** (`_v4` next), changed on all three nodes and logged in section 5. **One ingest per key, with the Vector Store item count read and screenshotted at ingest** | With Clear Store off a repeat ingest duplicates into the same store, and Clear Store on is not safe to rely on (row 4). `_v2` was duplicated and its count could not be recovered afterward | Count at ingest is new in v0.4 |
| 5 | Embedding model | `text-embedding-3-small` | Matches the guide. The template leaves the model as a TODO. The lab dropdown also lists `-3-large` and `ada-002` (R1, confirmed Nov 17). Large stays a later comparison (section 6) | Carried from v0.1 |
| 6 | Embedding dimensions | 512 | Already set in the template's Embeddings OpenAI node. Changing it means a full re-ingest (hit-list 1). Of the three listed models, only the text-embedding-3 pair supports the `dimensions` parameter | Carried from v0.1 |
| 7 | Embeddings wiring | One Embeddings OpenAI node feeding Vector Store, Retreiver and Retreive Chunks, as in the template | One node means ingest and both searches cannot drift apart on model or dimensions | Confirmed from the template JSON |
| 8 | Text splitter | Recursive Character Text Splitter, as in the template | The template's only splitter. It cuts only text longer than the chunk size | Carried from v0.1 |
| 9 | Chunk size | 2000 characters, typed in explicitly | Rendered news rows run 499 to 1,084 characters, so 2000 keeps every row whole. The blank-field default of 1000 would split 7 rows | Carried from v0.2, used in runs 2 and 3 |
| 10 | Chunk overlap | 100, as in the template | It never touches news rows. It only applies to 10-Q pages, 94 of 126 of which are over 2000 characters | Carried from v0.1, used in runs 2 and 3 |
| 11 | Data loader | One Default Data Loader, binary mode, shared by all three files, as in the template | Kept as found. News and prices are both plain `text/csv` blobs in metadata. `loc.lines` counts lines within a record for CSV chunks (1 to 8) but is a document-wide offset for PDF chunks (for example 2887 to 3266), so it cannot be parsed one way for both | Confirmed in run 3 |
| 12 | 10-Q input | **Runs 2, 3 and 4 used the raw PDF**, unlabeled. Adam's labeled sample split planned in v0.2 has not been used in a run. **Final: TBD, Chris (D3), now blocking** | Filing chunks carry no page number and no company field (run 3). Page-level citation is impossible from the loader alone, so the labels must arrive in the text | TBD, blocking |
| 13 | Price rows in the store | In the store for the sample (the template default). **Final: TBD, Leo (I2/A2)** | Price sentences are at most 213 characters, so each stays one chunk. They are never used for calculation (hit-list 9) | TBD |
| 14 | Store layout | **One shared store** for news, prices and filings. Revisit at M2. **Final: TBD, Leo and Tristan** | On the run 3 Apple CEO probe the top 10 held 8 news chunks, 2 filing chunks and no price rows, so one store did not crowd a source out on that query. Q03 (Bitcoin) is untested | Evidence added in v0.3, still TBD |
| 15 | Top-K, answer side (Chunk Limit) | 10, as in the template | Q02 needs Apple news and Apple 10-Q passages in one result set. Run 3's Apple CEO probe returned both in one top 10 | Carried from v0.1 |
| 16 | Top-K, judge side (Retreive Chunks) | 10, equal to Chunk Limit | The Q&A node returns only `response`, so the judge reads this search. It must return what the answer saw (hit-list 4) | Carried from v0.1 |
| 17 | Retreive Chunks query | The exact text the Q&A node receives. In the sample, the chat input. **Final mapping: TBD, Tristan (Q1/Q2)** | If routing rewrites the question, the judge-side search must use the rewritten text or the two searches diverge | TBD |
| 18 | Search mode | Retreive Chunks in `load` mode, as in the template | It returns `document` plus `score` per chunk, which the I2 output needs | Confirmed in the lab, screenshots 06 and 07 |
| 19 | Embedding batch size | 200, as found on the Vector Store node | Left unchanged. With Clear Store off the batch size no longer affects what the store holds | Observed, screenshot 04 |
| 20 | Score cutoff | None | One full known-good spread exists (0.6884 to 0.5202, section 3). The known-empty contrast (Netflix) has rank 1 only (0.4902 on Q05, run 4), and ranks 2 to 10 are **TBD, Adam**. The `weak` evidence rule is **TBD, Tristan (Q3)** after both are in | Carried from v0.1 |
| 21 | Ingestion route | Form Trigger with three file fields wired into Vector Store (Adam's workaround), used for runs 2, 3 and 4. **Final: TBD, Leo (I1)** | Manage Files could not be found in the lab, and a Read File node cannot read a local `C:\` path | TBD |

Generation Model, the Q&A system prompt, Judge Model, the judge prompt and the eval table are not part of M1. Adam's workflow copy holds test placeholders in Generation Model (gpt-4o-mini on Nov 17, changed during the Nov 24 model comparison) and the Q&A prompt, which are Tristan's to set.

## 3. Observed results (sample)

Everything in this section was observed in Adam's lab session on Nov 17, unless it is dated Nov 24 or marked as inferred or unverified where it appears. Nothing here is a tuning idea (those are in section 6). Details and the ranked list are in [`evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md`](../../../evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md).

### Run 2 (`globaledge_adam_v1`, Clear Store on): not valid

**Observed:** the node reported 1,253 items processed, and all 40 results across what the Nov 17 file records as four queries were price rows with `line` values 453 to 499, with no news or filing chunk. The four results may have been one fixed query seen four times (section 1). **Inferred, not observed:** that the store held only the final batch of exactly 53 price rows, and that Clear Store caused this by clearing once per embedding batch. Both rest on the batch-size arithmetic and the load-order and per-source split assumptions in section 1. The observed result alone is enough to treat the run as not valid.

### Run 3 (`globaledge_adam_v2`, Clear Store off): provisional, key retired

Run 3 does not meet section 4's standard and cannot. It is execution 704 (the number Adam reported), which kept no Vector Store output, so its item count is not recoverable. All three source types have been retrieved from `_v2`, across three probes: news and filings on Nov 17 (both from the Apple CEO top 10, not from the risk-factors row below), and an AAPL price row on Nov 24 (score 0.7088). **On Nov 24 the store was confirmed to hold duplicates** (section 1). The Nov 17 Apple CEO top 10 below had ten different chunks. Model comparison sets 1 and 2 (Nov 24) are labeled as run on a duplicated store. The other Nov 24 results on `_v2` (the probes in screenshots 17 to 19 and the first judge run) may be affected, which was not checked at the time.

| Probe | Observed |
| --- | --- |
| "Tim Cook steps down" | Correct answer: Cook steps down in September 2026, succeeded by John Ternus |
| "What did Apple announce about its CEO?" | Same correct answer. Top 10: 8 news, 2 Apple 10-Q chunks, 0 price rows. Scores 0.6884 (rank 1) to 0.5202 (rank 10) |
| "What risk factors does Apple disclose in its quarterly filing" | **Unverified historical observation (Nov 17), not cited.** Recorded on Nov 17 as real Apple 10-Q content (antitrust litigation, EU App Store investigations, cybersecurity, compliance risks), scores not captured. The source node and the timing of the fixed Retreive Chunks Prompt are unknown ([`evidence/M1/2026-11-24_M1-sample_run3-checks.md`](../../../evidence/M1/2026-11-24_M1-sample_run3-checks.md), section 4), so this result cannot be confirmed and needs a rerun before it is cited. For this question, see the separate run 4 risk-factors probe below (rank 1 an Apple 10-Q chunk, 0.6926, files 29 and 30), which is author-reported sample evidence |
| "How has Netflix stock performed this year?" | The answer refuses. Judge not running, placeholder generation model and prompt, so this is not a V2 result. Nov 24 rank 1: an unlabeled 10-Q table, score 0.5010. Ranks 2 to 10 **TBD, Adam** |

### Run 4 (`globaledge_adam_v3`, Clear Store off, Nov 24): all three source types retrieved, not accepted

Execution 1356, Nov 24, 16:25:39, succeeded (38). One form submission with the three raw files, as reported by Adam. The Vector Store node reported 1,253 items, read and screenshotted at ingest (24). Details are in [`evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md`](../../../evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md).

| Probe | Observed |
| --- | --- |
| "What was AAPL's closing price?" (Retreive Chunks, limit 10) | 10 AAPL price rows, 10 distinct `line` values, no repeats. Scores 0.7087 (rank 1) to 0.7028 (rank 9), with rank 10's score not captured. The table is text pasted by Adam, not a screenshot (25). On `_v2` the same question returned the Apr 8 row at ranks 1 and 2. A later run of the same question has two different rows at ranks 1 and 2, line 312 at 0.7087 and Jan 13 at 0.7060 (35) |
| "What did Apple announce about its CEO?" | Rank 1 news: DW, "Apple switches CEO", 0.6884, the same score as Nov 17 (26). Correct answer (27). Ranks 2 to 10 not captured |
| "What risk factors does Apple disclose in its quarterly filing?" | Rank 1 filing: an Apple 10-Q chunk, 0.6926 (29). The answer lists risks from the 10-Q (30). Ranks 2 to 10 not captured |
| "How has Netflix stock performed this year compared to news sentiment?" (Q05) | Rank 1: Financial Post market rally article, 0.4902 (32). The answer refuses (33). Ranks 2 to 10 **TODO, Adam** |

**The clean probe is the real check, not the 1,253.** The item count is items processed. Run 2 reported the same 1,253 while every result it returned was a price row with `line` 453 to 499 (observed). That its store held exactly 53 chunks is inferred (section 1).

### What runs 2 and 3 showed about the nodes

These are about how the lab's nodes behave, whatever is in the store. The first two rows come from run 2 and separate what was observed from what was inferred. The rest were observed.

| Observation | Evidence |
| --- | --- |
| **Inferred, not observed:** Clear Store on clears the store once per embedding batch, leaving only the last batch | Run 2. Inferred from the batch-size arithmetic under the load-order and per-source split assumptions (section 1). What was observed is 1,253 items processed and every returned result a price row with `line` 453 to 499. The four results may have been one fixed query seen four times |
| The Vector Store item count is items processed, not items resident | Run 2. **Observed:** the node reported 1,253 items while every returned result was a price row with `line` 453 to 499 and no news or filing chunk came back. **Inferred:** that exactly 53 chunks were resident (section 1) |
| Filing chunks have `loc.lines`, `pdf.info` and `totalPages: 126`, and no `loc.pageNumber` or company field | Run 3 |
| `loc.lines` is within-record for CSV chunks (1 to 8) and a document-wide offset for PDF chunks | Run 3 |
| The same article can occupy two top-K slots under two headlines (DW, ranks 1 and 2) | Run 3 |
| Non-article content is retrievable (Yahoo cookie-consent page, news line 396, rank 9) | Run 3 |
| The practice run's 0.688 on the DW article reproduces as 0.6884 in a store holding only this run's data | Practice run and run 3 |

## 4. Expected counts

| Source | Expected chunks | Basis |
| --- | --- | --- |
| News | 500 | 500 rows, longest rendered row 1,084 characters, so none is split at 2000 |
| Prices (if kept in the store) | 500 | 500 rows, longest sentence 213 characters |
| 10-Q, raw PDF (runs 2 to 4) | No independent prediction | The 253 is inferred from totals (1,253 minus 1,000), never counted per source |
| 10-Q, labeled pieces (Chris's D3 or Adam's sample split) | **TBD**, from the piece count | Pieces are cut no longer than the chunk size, so each should stay one chunk |

The item count is not proof the store is loaded (section 3). A run counts as valid only when its count matches and a probe returns news, filing and price chunks from the expected sources.

**Run 4 against this standard (Nov 24).** Author-reported. Not accepted.

| Criterion | Met? | Evidence |
| --- | --- | --- |
| Item count read at ingest | **Yes.** 1,253 | 24 |
| Count matches | **Only against earlier runs.** Same 1,253 as runs 1 and 2. It is 1,000 CSV rows plus 253 for the 10-Q, and the 253 has no independent prediction. It is items processed, so it does not show what the store holds | 24 |
| Price chunks from the price file | **Yes.** 10 AAPL rows. Each `line`, date and close matches `source/stock_price_details.csv` (Adam's local workspace) (checked offline) | 25 (pasted text), 35 |
| News chunks from the news file | **Yes,** rank 1 of the Apple CEO probe | 26 |
| Filing chunks from the 10-Q PDF | **Yes,** rank 1 of the risk-factors probe | 29 |
| All three source types from one ingest | **Yes, across three probes.** No single probe returned all three in what was captured | 25, 26, 29, 35, 38 |
| No repeated chunks (section 7, step 5) | **Price: yes.** News and filings: **TODO,** since only rank 1 of each table was captured | 25 |

**Run 4 status:** All three source types were retrieved from a single ingest whose count was read at ingest (1,253). No repeats is confirmed on the price probe only. The rest is TODO. Sample, not accepted. Whether this meets the standard is for a reviewer.

## 5. Ingestion log

| Run | Run time | Label | Memory key | Clear Store | Files | Chunks expected | Chunks reported | Settings screenshotted? | Usable? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 (practice) | Nov 16 to 17 | sample | `financial_rag_store` (shared) | Off | raw news, raw prices, raw 10-Q PDF | not set in advance | 1,253 | Vector Store only | **No** (shared store, see v0.2 section 3) |
| 2 | Nov 17 | sample | `globaledge_adam_v1` | On | raw news, raw prices, raw 10-Q PDF | 1,000 + raw 10-Q (no prediction) | 1,253 processed (observed). 53 resident is inferred, not observed (section 1) | **TBD, Adam** | **No** (every returned result was a price row with `line` 453 to 499, observed. That the store held only the last batch is inferred, section 1) |
| 3 | Nov 17 | sample | `globaledge_adam_v2` | Off | raw news, raw prices, raw 10-Q PDF | 1,000 + raw 10-Q (no prediction) | Not recoverable (execution 704 kept no output) | Editor on Nov 24 (09 to 14). As run: key, batch, Clear Store (20) | **Provisional, key retired** (duplicates confirmed Nov 24) |
| 4 | Nov 24, 16:25:39 (execution 1356, 38) | sample | `globaledge_adam_v3` | Off | raw news, raw prices, raw 10-Q PDF | 1,000 + raw 10-Q (no prediction) | 1,253 processed, read at ingest (24, 38) | Key on all three nodes, batch 200, Clear Store off, Retreive Chunks Prompt and limit 10 (21 to 24). Splitter, embeddings and Chunk Limit not retaken (09, 10 and 14 are from earlier on Nov 24) | **Sample, not accepted.** All three source types retrieved (25, 26, 29). No repeats confirmed on price, news and filings TODO. Netflix rank 1 only |
| | | | `globaledge_adam_v4` (next) | Off | | | | | |

## 6. Ideas for later tuning (not tested, not part of v0.5)

None of these has been run. Each needs its own config version and a rerun of anything already captured.

- Compare `text-embedding-3-large` at 512 against small (living-doc research question D4).
- A small grid over chunk size and top-K on the five queries (living-doc research question D2).
- Smaller pieces for the 10-Q, if M2 shows long filing chunks bury the relevant passage (living-doc gotcha 7).
- De-duplicate news before ingest (by article ID, not title), so one story does not take two top-K slots. This is a data step for Chris's D2, not a retrieval setting.
- Drop non-article rows such as the Yahoo consent page before ingest (Chris's D2).
- Take price rows out of the store **only if** M2 shows crowding on Q03. Run 3's Apple probe showed none.
- One store per source, if Tristan's routing needs source-specific searches.
- Retrieve once and feed the same chunks to the answer and the judge (proposal v0.4, section 6).

## 7. Run 4 (Adam's sample copy)

Status as of Nov 24 is at the end of each step.

1. Set `globaledge_adam_v3` on Vector Store, Retreiver and Retreive Chunks, with Clear Store off. Screenshot all three, the splitter, the embeddings and both top-K values. **Partly done:** the three nodes and Retreive Chunks limit 10 (21 to 24). The splitter, embeddings and Chunk Limit were not retaken on `_v3`.
2. Check that the Retreive Chunks Prompt is `{{ $json.chatInput }}` (row 17). **Done** (21).
3. Submit the form **once**, with the three raw files. Do not submit it again. Do not use the canvas button "Execute workflow from On form submission" while testing, since it starts from the form trigger. **Done,** one submission as reported by Adam. Execution 1356 is the only successful execution visible in 38.
4. **Before leaving that execution, read the Vector Store item count and screenshot it.** Runs 1 and 2 reported 1,253 with the same files and chunk settings, so a different count needs an explanation. **Done:** 1,253 (24, and again in execution 1356, 38).
5. Probe for news, filing and price chunks, and read the Retreive Chunks table on each probe for repeats: the same `line` twice within one CSV source, or the same `loc.lines` range twice for filing chunks. (`loc.lines` repeats by design on CSV chunks, so it cannot be used there.) A repeat means the store is duplicated again, so stop. **All three probes done (25, 26, 29). Repeat check done for price only (25). News and filings TODO,** and they can be read from the saved executions without rerunning.
6. Capture the Netflix query's ranked top 10 with scores (the known-empty contrast). **Rank 1 only (0.4902, 32). Ranks 2 to 10 TODO,** readable from the saved execution.
7. Fill section 5. Any re-ingest, including after a lab restart, goes into `globaledge_adam_v4`. **Section 5 filled.**

## 8. Conflicts with older files

- [`config-v0.4.md`](config-v0.4.md) is superseded by the corrections listed in section 1 (the run 2 wording throughout, the run 3 risk-factors row and the Label line). No setting changed. v0.4 was not edited.
- [`config-v0.3.md`](config-v0.3.md) rows 2 and 4a, sections 3, 5 and 7, and the run 2 wording in section 1 are superseded as listed in section 1, under "What v0.4 changed from v0.3". v0.3 was not edited.
- The earlier Nov 24 decision in `context/SYNC-LOG.md` (Adam's local workspace) put v0.4 at the D4 re-ingest. Adam's later Nov 24 decision moves it to this raw-file rebuild.
- `config-v0.2.md` (Adam's local workspace) row 4 sets Clear Store on for every ingest. Not safe to rely on after run 2 (section 1, observed result with the mechanism inferred). v0.2 was not edited.
- `config-v0.2.md` (Adam's local workspace) row 2 sets the memory key `globaledge_adam_v1`. Retired after run 2. v0.2 was not edited.
- `context/living-doc.md` (Adam's local workspace) (Nov 13 snapshot) lists the memory key as `financial_rag_store`. Its gotcha 4 does not mention the run 2 Clear Store result or the inferred per-batch clearing, and its data facts count "10 duplicate titles", which misses the DW pair under two headlines. The living doc was not edited.
