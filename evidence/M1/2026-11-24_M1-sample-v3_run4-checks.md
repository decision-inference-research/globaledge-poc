# M1 run 4 checks (Nov 24, 2026)

**Label:** sample. Run 4 is the ingest into `globaledge_adam_v3` from the **raw supplied files** (`source/` (Adam's local workspace)), not Chris's D4 handoff.
**Status:** author-reported by Adam from his own lab session. Not independently verified. Adam cannot accept this work himself (hit-list 19). Run 4 is not accepted.
**Config record:** [`docs/models-retrieval/M1/config-v0.4.md`](../../docs/models-retrieval/M1/config-v0.4.md), which supersedes v0.3.
**Earlier evidence:** [`2026-11-24_M1-sample_run3-checks.md`](2026-11-24_M1-sample_run3-checks.md) (run 3, files 09 to 20). It was written before the duplicates in `globaledge_adam_v2` were found, so it does not mention them.
**Updated later on Nov 24, before this file was sent:** execution 1356 and the probes in files 26 to 38.

## 1. Summary

- `globaledge_adam_v2` (run 3) holds duplicate chunks, so the store was rebuilt under a fresh key, `globaledge_adam_v3`.
- Run 4 is execution 1356 (Nov 24, 16:25:39, succeeded). One form submission with the three raw files, as reported by Adam. The Vector Store node reported **1,253 items**, read and screenshotted at ingest (24, 38).
- The AAPL price probe returned **10 distinct AAPL price rows with no repeats** (25).
- 1,253 is the number of items processed. Run 2 reported the same 1,253 while its store held 53, so the clean probe is the real check and the count is supporting evidence.
- A news probe, a filing probe, the Netflix question (Q05) and a second AAPL run were done on `_v3` (26 to 37).
- **Status:** All three source types were retrieved from a single ingest whose count was read at ingest (1,253). No repeats is confirmed on the price probe only. The rest is TODO. Sample, not accepted.
- **Still to do:** the news and filing repeat check, Netflix ranks 2 to 10, and AAPL rank 10's score (section 8).

## 2. Why the store was rebuilt

The raw price file holds the AAPL 2026-04-08 row once (data row 312), and all 500 rows are distinct. On `_v2`:

- The answer-side context of an AAPL price probe showed that row three times in full (model comparison screenshot 00c).
- Retreive Chunks returned it at ranks 1 and 2 with different scores, 0.708797 and 0.708773 (00j). Rank 2's `line` value is cut off in that screenshot, but the row is in the raw file only once.

So the data went into `_v2` more than once. The cause is unknown, and the extra ingests are inferred to have happened after the Nov 17 Apple CEO probe. The 00 screenshots are in `evidence/model-comparison/` (Adam's local workspace).

## 3. Settings seen (21 to 24)

| Node | Setting | Seen | Config v0.4 row | File |
| --- | --- | --- | --- | --- |
| Retreive Chunks | Mode, key, limit | Get Many, `globaledge_adam_v3`, 10 | 2, 16, 18 | 21 |
| Retreive Chunks | Prompt | `{{ $json.chatInput }}` | 17 | 21 |
| Retreiver | Mode, key | Retrieve Documents (As Vector Store for Chain/Tool), `globaledge_adam_v3`, Rerank Results off | 2 | 22 |
| Vector Store, before ingest | Mode, key, batch, Clear Store | Insert Documents, `globaledge_adam_v3`, 200, **off**, no input or output data yet | 2, 4, 19 | 23 |
| Vector Store, after ingest | Same four settings | Unchanged, 1,253 items | 2, 4, 19 | 24 |

**The output panels in 21 and 22 are not `_v3` results.** Both show the Netflix question from chat session 4fe90..., which is model comparison run S10 on `globaledge_adam_v2`, and 23 shows the Vector Store before the `_v3` ingest. Use 21 and 22 for the settings only. The warning icon in both panels was not opened.

**Not retaken on `_v3`:** the splitter (2000 / 100), the embeddings (`text-embedding-3-small` at 512) and Chunk Limit (10). Screenshots 09, 10 and 14 show them earlier on Nov 24. The matching count of 1,253 is consistent with a 2000-character chunk size, because a 1000-character default would split 7 news rows.

## 4. Ingest (24)

| Item | Value | Where from |
| --- | --- | --- |
| Time | Nov 24, 16:25:39, succeeded in 8.966 s | 38 |
| Execution number | 1356 | 38 |
| Other ingests | Adam reports this is the only ingest in the Executions list. In the part of the list visible in 38 (12:46:44 to 16:35:20 on Nov 24, plus one row cut off at the top), it is the only execution that succeeded, and the others end in Error as chat runs do | Adam, 38 |
| Route | Form Trigger ("On form submission", 1 item) | 24 |
| Files | `global_news.csv` (339 kB), `sec_filings_10q.pdf` (1000 kB), `stock_price_details.csv` | The first file name and size, and the second's size, are visible in 24. The second name is cut off and the third file is off screen, so those rest on Adam's report. The two sizes match the files in `source/` (Adam's local workspace) (338,803 and 999,782 bytes) |
| Items reported by Vector Store | 1,253 | 24, 38 |
| First output item | `line` 1 of the news file, `loc.lines` 1 to 8 | 24 |

The count equals runs 1 and 2, which are recorded with the same three files. It is 1,000 CSV rows plus 253, and the 253 for the 10-Q has no independent prediction (config v0.4 section 4).

## 5. AAPL price probe (25)

Query: "What was AAPL's closing price?" Retreive Chunks, `globaledge_adam_v3`, limit 10, Table view. **File 25 is the table as text pasted by Adam, not a screenshot,** and rank 10's score is missing from the paste.

| Rank | `line` | Date | Close | Score |
| --- | --- | --- | --- | --- |
| 1 | 312 | 2026-04-08 | 258.8999938964844 | 0.708745 |
| 2 | 233 | 2026-01-13 | 260.8059387207031 | 0.706060 |
| 3 | 407 | 2025-10-24 | 262.3200378417969 | 0.705345 |
| 4 | 339 | 2025-12-03 | 283.8843688964844 | 0.704158 |
| 5 | 22 | 2026-04-09 | 260.489990234375 | 0.703898 |
| 6 | 449 | 2026-02-26 | 272.95001220703125 | 0.703058 |
| 7 | 481 | 2026-01-16 | 255.29112243652344 | 0.702853 |
| 8 | 198 | 2026-02-17 | 263.8800048828125 | 0.702833 |
| 9 | 159 | 2026-01-30 | 259.2374267578125 | 0.702831 |
| 10 | 453 | 2026-01-28 | 256.2002868652344 | not in the paste |

Scores are rounded to six places here. File 25 has them as pasted.

- **No repeats.** All 10 `line` values are different. A second copy of a row would score almost the same as the first, so on a duplicated store it would be expected to appear next to it, as it did on `_v2`.
- **Offline check on the raw file (Nov 24):** all 10 rows match `stock_price_details.csv` on `line`, date, ticker AAPL and close. The file has 26 AAPL rows.
- **More than the last batch is in the store.** Run 2's 40 results were all price rows 453 to 499. Here `line` 22 to 407 came back too. With the same inferred load order as in config v0.4 section 1, these rows fall in embedding batches 4 to 7 of 7. Batches 1 to 3 hold news and part of the filings. The news row in 26 comes from batch 2 (row 202).
- **Judge side only.** This is the Retreive Chunks search. The answer-side chunks on `_v3` were not captured.
- **A load check, not a price answer.** The question names no date, and the file has AAPL rows after Apr 9 (Apr 17 and 20) that are not in this top 10. Prices for answers go through Leo's A2 tool (hit-list 9). No score cutoff is set or proposed.

## 6. News, filing, Netflix and second AAPL probes (26 to 37)

All on `globaledge_adam_v3`, as reported by Adam. The node settings were not retaken for these runs. Each table shows 10 items, but **only the first rank is visible (ranks 1 and 2 for AAPL).** Every run ends in "Problem in node Insert row", because that node is still a template TODO (Leo's). The judge ran before it.

| Probe | Rank 1 | Answer | Judge R / G / CP / CR / O, verdict | Seconds, tokens | Files |
| --- | --- | --- | --- | --- | --- |
| "What did Apple announce about its CEO?" | DW (English), "Apple switches CEO: What it means for the tech giant", Apr 21, 0.688374 | Cook steps down as CEO in September, John Ternus succeeds him. Correct | 5 / 5 / 4 / 5 / 4, `supported` | 5.262, 5,528 | 26 to 28 |
| "What risk factors does Apple disclose in its quarterly filing?" | 10-Q chunk ("Available Information", "Business Seasonality and Product Introductions"), 0.692614 | Macroeconomic conditions, seasonality and launches, cybersecurity, antitrust litigation, changing legal and regulatory obligations | 5 / 5 / 3 / 3 / 4, `supported` | 7.835, 8,196 | 29 to 31 |
| "How has Netflix stock performed this year compared to news sentiment?" (Q05 in full) | Financial Post, "Stock Market's Rally to Record High Masks Weak Building Blocks", Apr 20, 0.490191 | Refuses on Netflix, then one sentence on the market rally | 5 / 5 / 1 / 1 / 4, `supported` | 6.472, 6,124 | 32 to 34 |
| "What was AAPL's closing price?" (second run) | AAPL 2026-04-08, `line` 312, 0.708719. Rank 2: AAPL 2026-01-13, 0.706043 | "AAPL closed at $260.49 on April 9, 2026" | 5 / 5 / 5 / 5 / 4, `supported` | 6.45, 2,993 | 35 to 37 |

**The judge scores are sample output, not V2, and no threshold applies.** context_recall is the judge's opinion of the chunks it was shown. It is not measured retrieval recall. The Generation Model and Judge Model were not screenshotted for these runs. The last settings on record are `gpt-6-luna` and `gpt-6.2-astra`.

- **News:** 0.6884 is the same rank 1 score as the Nov 17 probe on `_v2`. `line` is not visible in 26, but the title is news row 202.
- **Filing:** the metadata is not visible in 29. Offline check: the rank 1 text is on PDF page 77 of `sec_filings_10q.pdf`, an Apple page, and the five risks in the answer are on Apple pages 77 and 84 to 87. The chunk itself names Apple only through its website address, so hit-list 5 and 6 still stand. The Nov 17 version of this question could not be confirmed (run 3 checks, section 4). Cite this run instead.
- **Netflix:** the refusal is correct, since the data has no Netflix. On `_v2` a shorter version of the question had an unlabeled 10-Q table at rank 1 (0.5010). The questions differ, so the two scores are not comparable.
- **Judge consistency:** this is the third different verdict for a correct Netflix refusal in Adam's sample runs. The other two are in the model comparison, which is not in this repo. The answers and stores differ between the three runs, so this does not isolate the judge. It is a V1 question.
- **AAPL:** the April 9 close matches the price file (260.489990234375, `line` 22), which was rank 5 in file 25. The price file has later AAPL rows (Apr 17 and 20) and neither is in the file 25 top 10. The judge still gave context_recall 5, because it only sees the chunks it is given. Prices for answers go through Leo's A2 tool (hit-list 9).
- **The second AAPL run is not the file 25 run.** Line 312 scored 0.708719 here and 0.708745 in file 25, so scores move slightly between runs on the same store.

## 7. Run 4 against config v0.4 section 4

Standard: "A run counts as valid only when its count matches and a probe returns news, filing and price chunks from the expected sources."

| Criterion | Met? | Evidence |
| --- | --- | --- |
| Item count read at ingest | Yes, 1,253 | 24 |
| Count matches | Only against runs 1 and 2. No independent prediction for the 10-Q, and it is items processed | 24 |
| Price chunks from the price file | Yes | 25, 35 |
| News chunks from the news file | Yes, rank 1 of the news probe | 26 |
| Filing chunks from the 10-Q PDF | Yes, rank 1 of the filing probe | 29 |
| All three source types from one ingest | Yes, across three probes. No single probe returned all three in what was captured | 25, 26, 29, 38 |
| No repeated chunks | Price: yes. News and filings: **TODO**, since only rank 1 was captured | 25 |

**Run 4 status:** All three source types were retrieved from a single ingest whose count was read at ingest (1,253). No repeats is confirmed on the price probe only. The rest is TODO. Sample, not accepted. Whether this meets the standard is for a reviewer.

## 8. Still open

The first three can be read later from the saved executions without rerunning anything, as reported by Adam.

- News and filing probes: ranks 2 to 10, read for repeats.
- Netflix (Q05): ranks 2 to 10 with scores.
- AAPL: rank 10's score, and a screenshot of the table in file 25.
- Splitter, embeddings and Chunk Limit screenshots on `_v3`.
- Judge verdicts on a correct refusal (V1).
- The cause of the extra ingests into `_v2`. Until it is known, check for repeats again before any run that uses `_v3`.

## 9. Files in this session

| # | File | Shows |
| --- | --- | --- |
| 21 | [`2026-11-24_M1-sample-v3_21_retreive-chunks-key-v3-prompt-chatinput.png`](2026-11-24_M1-sample-v3_21_retreive-chunks-key-v3-prompt-chatinput.png) | Retreive Chunks key v3, Prompt `{{ $json.chatInput }}`, limit 10. Output is from S10 on `_v2` |
| 22 | [`2026-11-24_M1-sample-v3_22_retreiver-key-v3.png`](2026-11-24_M1-sample-v3_22_retreiver-key-v3.png) | Retreiver key v3. Output is from S10 on `_v2` |
| 23 | [`2026-11-24_M1-sample-v3_23_vector-store-key-v3-clear-store-off-before-ingest.png`](2026-11-24_M1-sample-v3_23_vector-store-key-v3-clear-store-off-before-ingest.png) | Vector Store key v3, batch 200, Clear Store off, before ingest |
| 24 | [`2026-11-24_M1-sample-v3_24_run4-vector-store-1253-items-form-input.png`](2026-11-24_M1-sample-v3_24_run4-vector-store-1253-items-form-input.png) | Vector Store after ingest, 1,253 items |
| 25 | [`2026-11-24_M1-sample-v3_25_aapl-probe-retreive-chunks-table.txt`](2026-11-24_M1-sample-v3_25_aapl-probe-retreive-chunks-table.txt) | AAPL probe table, text pasted by Adam |
| 26 | [`2026-11-24_M1-sample-v3_26_news-probe-retreive-chunks-rank1-dw-0.6884.png`](2026-11-24_M1-sample-v3_26_news-probe-retreive-chunks-rank1-dw-0.6884.png) | News probe, Retreive Chunks rank 1, DW article, 0.6884 |
| 27 | [`2026-11-24_M1-sample-v3_27_news-probe-answer.png`](2026-11-24_M1-sample-v3_27_news-probe-answer.png) | News probe, answer |
| 28 | [`2026-11-24_M1-sample-v3_28_news-probe-judge.png`](2026-11-24_M1-sample-v3_28_news-probe-judge.png) | News probe, judge output |
| 29 | [`2026-11-24_M1-sample-v3_29_filing-probe-retreive-chunks-rank1-10q-0.6926.png`](2026-11-24_M1-sample-v3_29_filing-probe-retreive-chunks-rank1-10q-0.6926.png) | Filing probe, Retreive Chunks rank 1, Apple 10-Q chunk, 0.6926 |
| 30 | [`2026-11-24_M1-sample-v3_30_filing-probe-answer-apple-10q-risks.png`](2026-11-24_M1-sample-v3_30_filing-probe-answer-apple-10q-risks.png) | Filing probe, answer |
| 31 | [`2026-11-24_M1-sample-v3_31_filing-probe-judge.png`](2026-11-24_M1-sample-v3_31_filing-probe-judge.png) | Filing probe, judge output |
| 32 | [`2026-11-24_M1-sample-v3_32_netflix-probe-retreive-chunks-rank1-0.4902.png`](2026-11-24_M1-sample-v3_32_netflix-probe-retreive-chunks-rank1-0.4902.png) | Netflix probe (Q05), Retreive Chunks rank 1, 0.4902 |
| 33 | [`2026-11-24_M1-sample-v3_33_netflix-probe-answer.png`](2026-11-24_M1-sample-v3_33_netflix-probe-answer.png) | Netflix probe, answer |
| 34 | [`2026-11-24_M1-sample-v3_34_netflix-probe-judge.png`](2026-11-24_M1-sample-v3_34_netflix-probe-judge.png) | Netflix probe, judge output |
| 35 | [`2026-11-24_M1-sample-v3_35_aapl-probe-retreive-chunks-ranks1-2-distinct.png`](2026-11-24_M1-sample-v3_35_aapl-probe-retreive-chunks-ranks1-2-distinct.png) | AAPL probe, second run, Retreive Chunks ranks 1 and 2 |
| 36 | [`2026-11-24_M1-sample-v3_36_aapl-probe-answer.png`](2026-11-24_M1-sample-v3_36_aapl-probe-answer.png) | AAPL probe, second run, answer |
| 37 | [`2026-11-24_M1-sample-v3_37_aapl-probe-judge.png`](2026-11-24_M1-sample-v3_37_aapl-probe-judge.png) | AAPL probe, second run, judge output |
| 38 | [`2026-11-24_M1-sample-v3_38_run4-execution-1356-vector-store-1253-items.png`](2026-11-24_M1-sample-v3_38_run4-execution-1356-vector-store-1253-items.png) | Execution 1356, Vector Store 1,253 items, Executions list |
