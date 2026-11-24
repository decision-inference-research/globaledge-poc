# M1 lab checks on run 3 (Nov 24, 2026)

**Label:** sample. Checks in the n8n lab against the `globaledge_adam_v2` store, which was built from the **raw supplied files** (`source/` (Adam's local workspace)), not Chris's D4 handoff.
**Status:** author-reported by Adam from his own lab session. Not independently verified. Adam cannot accept this work himself (hit-list 19).
**Config record:** [`docs/models-retrieval/M1/config-v0.3.md`](../../docs/models-retrieval/M1/config-v0.3.md). No setting value changed in this session, so v0.3 still describes the configuration (section 9).
**Earlier evidence:** [`2026-11-17_M1-sample_runs-2-and-3.md`](2026-11-17_M1-sample_runs-2-and-3.md) (runs 2 and 3) and [`2026-11-17_M1-sample_lab-checks.md`](2026-11-17_M1-sample_lab-checks.md) (practice run). Screenshots 01 to 08 are from Nov 17. Screenshots 09 to 20 are from this session.
**Corrected on 2026-11-24, after the first push (commit 5a24b43):** (1) Screenshots 14 and 15 had each other's file names. The names were swapped when the files were saved. The two files are renamed, so every reference to 14 and 15 in this file (sections 1, 3, 4, 8 and 11) now points to the right image, and the images themselves are unchanged. (2) Section 2 now says 695 and 704 are the numbers Adam reported. It had said how he read them, which he had not stated. (3) Section 3 no longer says that no one else edits Adam's copy, which had no source. (4) The risk-factors row in section 4 is now conditional on the fixed text already being in place. No result, score or setting changed.

## 1. Summary

- The settings that config v0.3 records were confirmed in the editor on all six nodes (screenshots 09 to 14).
- **Finding: the Retreive Chunks Prompt held fixed text** ("What did Apple announce about its CEO?") instead of the chat input. The judge-side search therefore ignored the question that was asked, which broke hit-list 4. It was restored to `{{ $json.chatInput }}`, the value config v0.3 row 17 already specifies. The failed screenshots are kept (13, 15, 16).
- A price probe returned an AAPL price row at rank 1 (screenshot 17). With the news and filing chunks seen on Nov 17, all three source types have now been retrieved from `globaledge_adam_v2`.
- The Netflix probe's top result is an unlabeled 10-Q table at a score of 0.5010 (screenshots 18 and 19). Only the top score was captured.
- The Evaluation (LLM-as-a-Judge) node failed with "Bad request - please check your parameters" on every chat run. Recorded as **evaluation unavailable**.
- Run 3 is execution #704. Its Vector Store output was not kept by n8n (screenshot 20), so its item count cannot be recovered. Run 3 therefore still does not meet config v0.3 section 4 (section 8 below).

## 2. Which execution is which run

| Run | Execution | Memory key | Clear Store | Items reported by Vector Store | Source |
| --- | --- | --- | --- | --- | --- |
| 2 | #695 | `globaledge_adam_v1` | On | 1,253 | Execution number as reported by Adam. Item count from the Nov 17 runs file. No screenshot in this session |
| 3 | #704 | `globaledge_adam_v2` | Off | **Not recoverable.** The execution shows "No output data" for Vector Store | Screenshot 20 |

Both runs used the Form Trigger upload route (config v0.3 row 21). 695 and 704 are the execution numbers Adam reported. 704 is not visible in the cropped screenshot 20, which shows the Vector Store node, which Adam reports is from execution 704, with key `globaledge_adam_v2`, batch size 200 and Clear Store off as run, input from On form submission (the news file, `global_news.csv`, 339 kB, is the item shown), and an empty output panel.

The Nov 24 probes returned results from `globaledge_adam_v2`, so the Nov 17 store was still in memory on Nov 24. Without the item count, this session cannot show that the key holds exactly one ingest and nothing else.

## 3. Settings confirmed in the editor (screenshots 09 to 14)

| Node | Setting | Seen | Config v0.3 row | Screenshot |
| --- | --- | --- | --- | --- |
| Recursive Character Text Splitter | Chunk size / overlap | 2000 / 100 | 9, 10 | 09 |
| Embeddings OpenAI | Model / dimensions | `text-embedding-3-small` / 512 | 5, 6 | 10 |
| Vector Store | Mode, key, batch, Clear Store | Insert Documents, `globaledge_adam_v2`, 200, **off** | 2, 4, 19 | 11 |
| Retreiver | Mode, key | Retrieve Documents (As Vector Store for Chain/Tool), `globaledge_adam_v2`, Rerank Results off | 2 | 12 |
| Retreive Chunks | Mode, key, limit | Get Many, `globaledge_adam_v2`, 10, Include Metadata on | 2, 16, 18 | 13 |
| Retreive Chunks | Prompt | **Fixed text "What did Apple announce about its CEO?"** (section 4) | 17 | 13 |
| Chunk Limit | Limit | 10 | 15 | 14 |

These are editor screenshots taken on Nov 24. They show the workflow as it stood that day, not necessarily as it stood when execution #704 ran on Nov 17. For #704 itself, only the Vector Store key, batch size and Clear Store setting are shown as run (screenshot 20). The splitter and embedding values at ingest time rest on Adam's Nov 17 report.

The embeddings credential is named "OpenAI account 3" in screenshot 10. That is the name of a stored credential, not a key, and no key value appears in any screenshot.

## 4. Finding: the judge-side search ignored the question (FAILED evidence)

**What was seen.** The Retreive Chunks Prompt field held the fixed text "What did Apple announce about its CEO?" (screenshot 13). The template ships this field as `<< TODO: Map the user's chat question >>`, so the text was typed into Adam's copy at some point. When it was typed is not recorded.

- On the AAPL probe, Retreive Chunks returned the DW article "Apple switches CEO" (news line 202) at rank 1 (screenshot 15, kept as FAILED).
- On the Netflix probe, it returned the same DW article at rank 1 (screenshot 16, kept as FAILED).

With fixed text, the judge-side search returns the Apple CEO chunks whatever the user asks, while the answer side (Retreiver feeding Chunk Limit) searches on the real question. On every question other than that one sentence, the judge would score chunks the answer never saw. That breaks hit-list 4 ("Answer and judge see different chunks"), which V1 and S6 treat as an outright failure.

**What was done.** The Prompt was set to `{{ $json.chatInput }}` (screenshot 17 shows it resolving to "What was AAPL's closing price?", screenshots 18 and 19 to "How has Netflix stock performed this year?"). Config v0.3 row 17 already specifies the chat input for the sample, so the workflow was brought back to the recorded configuration and no setting value changed.

**Which earlier results came through Retreive Chunks.** The Q&A node returns only `response` (Nov 17 lab checks, screenshot 08), so any result recorded with scores, `line` values or `loc.lines` came from Retreive Chunks. Answers came from the answer side and are not affected by this field.

| Earlier result | Path | Affected? |
| --- | --- | --- |
| Practice run, "What did Apple announce about its CEO?", 10 items, top score 0.688 (screenshots 06, 07) | Retreive Chunks | **No in content.** The chat input in screenshot 06 is the same sentence as the fixed text, so the search ran on the right question either way. The screenshots show the Settings tab, so the Prompt value at the time is not visible |
| Practice run, Q&A answer (screenshot 08) | Answer side | No |
| Run 3 ranked top 10 for "What did Apple announce about its CEO?" (0.6884 to 0.5202) | Retreive Chunks (scores and `loc.lines` are recorded) | **No in content**, for the same reason: the question recorded is the fixed sentence |
| Run 3 answers to "Tim Cook steps down", the Apple CEO question and the Netflix question | Answer side (the Nov 17 file says so) | No |
| Run 3 "Apple risk factors" result (described as real Apple 10-Q content, scores not captured) | **Not recorded.** The Nov 17 file says the result "describes the retrieved chunks" without naming the node | **Cannot tell.** If it came from Retreive Chunks **and the fixed text was already in place**, it was the Apple CEO result set, whose two Apple 10-Q chunks may or may not be the risk-factor text described. Re-run before citing it |
| Run 2, 40 results across four queries, all price rows with `line` 453 to 499 | **Not recorded**, though `line` values are only visible in chunk output, which points to Retreive Chunks | **Cannot tell.** If the fixed text was already in place, the "four different queries" were one query seen four times. The run 2 conclusion (only the last batch survived) would then rest on one query, the Apple CEO sentence, returning only price rows where the practice run and run 3 returned news at 0.688. That still supports the inference, but with less independent evidence than the Nov 17 file and config v0.3 section 1 describe |

Nothing in the files shows when the fixed text went in, so this list does not assume it was there on Nov 17. It records which results would change if it was.

## 5. Price probe (screenshot 17)

Query: "What was AAPL's closing price?" Retreive Chunks, `globaledge_adam_v2`, Prompt `{{ $json.chatInput }}`, limit 10.

| Rank | Source | Content | `line` / `loc.lines` | Score |
| --- | --- | --- | --- | --- |
| 1 | price row | AAPL, Apple (NASDAQ), Date 2026-04-08, Close 258.8999938964844 | line 312, lines 1 to 1 | 0.7088 |

Ranks 2 to 10 were not captured. The output panel shows a warning icon where the other screenshots show a green check. Its message was not captured.

With the Nov 17 results (8 news chunks and 2 Apple 10-Q chunks on the Apple CEO probe), **all three source types have now been retrieved from `globaledge_adam_v2`**. They came from three separate probes. No single probe has returned all three.

The question names no date, and the top row is dated Apr 8. Whether that is the latest AAPL row in the file was not checked here. Retrieval returning a price row is a load check only. Prices for answers go through Leo's A2 tool, never through semantic search (hit-list 9).

## 6. Netflix probe (screenshots 18 and 19)

Query: "How has Netflix stock performed this year?" Same settings as the price probe. The data holds no Netflix rows at all.

| Rank | Source | Content | `loc.lines` | Score |
| --- | --- | --- | --- | --- |
| 1 | 10-Q PDF chunk (`pdf.info` from iLovePDF, `totalPages` 126) | "Table of Contents", scheduled vesting of restricted stock units as of March 31, 2026, then a Changes in Stockholders' Equity table | 2012 to 2041 | 0.5010 |

The chunk text does not name a company, and the metadata has no company or page field, so the company cannot be identified from what was retrieved. It is a concrete example of the problem Chris's D3 labels have to solve (hit-list 5 and 6). Screenshot 18 shows the start of the first item and screenshot 19 its end, where the score and `loc.lines` appear.

**Only the top score was captured, not all 10.** The ranked top 10 for Netflix is still open.

| Probe | Store | Rank 1 score | Rank 10 score |
| --- | --- | --- | --- |
| "What was AAPL's closing price?" | `globaledge_adam_v2` | 0.7088 | not captured |
| "What did Apple announce about its CEO?" (Nov 17) | `globaledge_adam_v2` | 0.6884 | 0.5202 |
| "How has Netflix stock performed this year?" | `globaledge_adam_v2` | 0.5010 | not captured |

On these three single queries, the Netflix top score is lower than the Apple CEO probe's rank 10. That is an observation about three queries, not a cutoff. No threshold is set or proposed here, and the `weak` evidence rule stays with Tristan (Q3).

## 7. Judge error: evaluation unavailable

On every chat run in this session, the Evaluation (LLM-as-a-Judge) node failed with "Problem in node 'Evaluation (LLM-as-a-Judge)'. Bad request - please check your parameters" (screenshots 16 to 19). No judge output exists for any of these runs, so each is recorded as **evaluation unavailable** (V1 criteria v0.1, section 5, in PR #3). None is a score or a pass.

The cause was not investigated. It is a V1 follow-up. The first thing to look at is what Adam's copy has in the judge node's model and prompt fields, which the template ships as `<< TODO >>`. None of these runs is a V2 capture.

## 8. Run 3 against config v0.3 section 4

Section 4's standard: "A run counts as valid only when its count matches and a probe returns news, filing and price chunks from the expected sources." Section 7 adds that run 3 becomes usable "once its item count is logged and a price probe returns a price chunk".

| Criterion | Met? | Evidence |
| --- | --- | --- |
| Item count logged | **No, and it can no longer be.** Execution #704 kept no Vector Store output | Screenshot 20 |
| Item count matches the expected count | **No** (no count to compare) | |
| News chunks returned from the news file | Yes | Nov 17 Apple CEO probe, 8 news chunks |
| Filing chunks returned from the 10-Q PDF | Yes | Nov 17 Apple CEO probe, 2 Apple 10-Q chunks. Nov 24 Netflix probe, rank 1 |
| Price chunk returned from the price file | Yes | Nov 24 AAPL probe, rank 1 (screenshot 17) |
| All three from **a** probe | Only across three probes. No single probe returned all three | Sections 5 and 6 |
| Settings recorded | Yes for the editor on Nov 24 (09 to 14). For #704 as run, only key, batch size and Clear Store (20) | Section 3 |

**Run 3 stays provisional.** The retrieval half of the standard is met across probes. The count half is not and cannot be for this execution. This file does not call run 3 accepted or usable, and Adam cannot accept it himself.

## 9. Config version

No setting value changed. The Retreive Chunks Prompt was brought back to the value config v0.3 row 17 already records. So no `config-v0.4.md` is created.

Config v0.3 is spent (sent via PR #1 on Nov 23), and a few of its statements are now out of date: section 5 shows run 3's chunk count as TBD, section 7 lists steps 1 and 2 as still to do, and section 1 describes run 2 as "four different queries" (section 4 above). These are record updates, not setting changes. This file records them. Whether they justify a record-only v0.4 now, or wait for the next real change (for example the D4 re-ingest into `globaledge_adam_v3`), is Adam's call.

## 10. Still open

- **Item count for a valid run.** Record the Vector Store item count at ingest time, with a screenshot, before leaving the execution. The next ingest goes into `globaledge_adam_v3` (config v0.3 row 4a).
- **Netflix ranked top 10** with scores on `globaledge_adam_v2`.
- **Judge "Bad request"** cause, for V1.
- **Run 3 "Apple risk factors"** result: re-run with the Prompt on the chat input and capture its scores if M2 needs it.
- **Retreive Chunks Prompt check** on every run capture: the Prompt must show `{{ $json.chatInput }}` (or the agreed rewritten question) and resolve to the question asked. A screenshot of the field goes with the capture.

## 11. Screenshots in this session

| # | File | Shows |
| --- | --- | --- |
| 09 | [`2026-11-24_M1-sample_09_text-splitter-2000-100.png`](2026-11-24_M1-sample_09_text-splitter-2000-100.png) | Splitter 2000 / 100 |
| 10 | [`2026-11-24_M1-sample_10_embeddings-3-small-512.png`](2026-11-24_M1-sample_10_embeddings-3-small-512.png) | `text-embedding-3-small`, 512 |
| 11 | [`2026-11-24_M1-sample_11_vector-store-key-v2-clear-store-off.png`](2026-11-24_M1-sample_11_vector-store-key-v2-clear-store-off.png) | Vector Store key v2, batch 200, Clear Store off |
| 12 | [`2026-11-24_M1-sample_12_retreiver-key-v2.png`](2026-11-24_M1-sample_12_retreiver-key-v2.png) | Retreiver key v2 |
| 13 | [`2026-11-24_M1-sample_13_retreive-chunks-key-v2-prompt-fixed-text.png`](2026-11-24_M1-sample_13_retreive-chunks-key-v2-prompt-fixed-text.png) | Retreive Chunks key v2, limit 10, **Prompt as fixed text** (FAILED) |
| 14 | [`2026-11-24_M1-sample_14_chunk-limit-10.png`](2026-11-24_M1-sample_14_chunk-limit-10.png) | Chunk Limit 10 |
| 15 | [`2026-11-24_M1-sample_15_FAILED_aapl-probe-retreive-chunks-returns-apple-ceo.png`](2026-11-24_M1-sample_15_FAILED_aapl-probe-retreive-chunks-returns-apple-ceo.png) | AAPL probe, Retreive Chunks returns the Apple CEO article (FAILED) |
| 16 | [`2026-11-24_M1-sample_16_FAILED_netflix-probe-same-apple-ceo-results-and-judge-bad-request.png`](2026-11-24_M1-sample_16_FAILED_netflix-probe-same-apple-ceo-results-and-judge-bad-request.png) | Netflix probe, same Apple CEO result, judge "Bad request" (FAILED) |
| 17 | [`2026-11-24_M1-sample_17_retreive-chunks-prompt-chatinput_aapl-probe-price-row-score-0.7088.png`](2026-11-24_M1-sample_17_retreive-chunks-prompt-chatinput_aapl-probe-price-row-score-0.7088.png) | Prompt restored, AAPL price row at 0.7088 |
| 18 | [`2026-11-24_M1-sample_18_netflix-probe-top-result-unlabeled-10q-equity-table.png`](2026-11-24_M1-sample_18_netflix-probe-top-result-unlabeled-10q-equity-table.png) | Netflix probe, rank 1 text |
| 19 | [`2026-11-24_M1-sample_19_netflix-probe-top-result-score-0.5010-loc-2012-2041.png`](2026-11-24_M1-sample_19_netflix-probe-top-result-score-0.5010-loc-2012-2041.png) | Netflix probe, rank 1 score and `loc.lines` |
| 20 | [`2026-11-24_M1-sample_20_run3-execution-704-vector-store-no-output-data.png`](2026-11-24_M1-sample_20_run3-execution-704-vector-store-no-output-data.png) | Execution #704, Vector Store with no output data |
