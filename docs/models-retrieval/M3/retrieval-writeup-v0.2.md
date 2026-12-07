# M3: Retrieval configuration, representative results and limitations, v0.2

HQ#65 (M3). Acceptance: a teammate can reproduce the baseline configuration and source examples, observed results are kept apart from optional optimization proposals, and no performance threshold is invented.

**Version:** v0.2 draft (2026-12-07). Author: Adam. Revised after [Richard's PR 9 review](https://github.com/decision-inference-research/globaledge-poc/pull/9#issuecomment-7474154090). **Author-reported, not reviewed.** Adam cannot accept his own work (hit-list 19). A later change goes into v0.3.
**Scope:** this file documents the retrieval baseline as it was built and run in Adam's copy of the course lab template, on the raw supplied files and on Chris's D4 rows. It does not describe Leo's Design C, which is the integrated workflow. Design C's settings will be recorded in config v0.7 once its ingestion has run, and nothing below is a measurement of Design C.
**Label:** every result here is sample, one run per query, in the lab template with one shared store.
**Sources:** [config v0.6](https://github.com/decision-inference-research/globaledge-poc/blob/7e6fc2b/docs/models-retrieval/M1/config-v0.6.md) (PR #7, `7e6fc2b`) and [config v0.5](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/docs/models-retrieval/M1/config-v0.5.md) (`4226d25`, merged in PR #1) for settings and runs 1 to 7, [M2 expected evidence v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/e0a8534/docs/models-retrieval/M2/expected-evidence-v0.2.md) (PR #6, `e0a8534`) for the expected evidence and the scoring, with v0.3 (`b603ada`) keeping the same 22 groups, [findings v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/7e6fc2b/docs/models-retrieval/model-comparison/findings-v0.2.md) (PR #7) for the Dec 1 runs, and the Dec 4 D4 [lab score](lab-d4-v6-score.md) and [run note](../../../evidence/M2/2026-12-04_M2-lab-d4-v6_run-note.md) added with this file (section 3).

**Changes from v0.1**

| Section | Change |
| --- | --- |
| 4, AAPL probe | Corrected. The saved probe answer used the Apr 20 close (P0054, $273.05), which ranked third and was the latest price in its context. v0.1 wrongly said the answer used whatever row ranked first. |
| Sources, 4 | The published counts were scored against M2 expected evidence v0.2 (`e0a8534`), the revision `score_lab_d4_v6.py` reads, not v0.3. v0.3 (`b603ada`) keeps the same 22 groups, so the counts are unchanged. |

## 1. What was built

The baseline is the course template's retrieval chain with as few changes as possible, because the point was to establish what the supplied design retrieves before anything is tuned. The three supplied sources, a news CSV, a stock price CSV and a 10-Q PDF covering Alphabet, Amazon, Apple and Tesla, are uploaded once through the template's form, split, embedded and written into one in-memory store. At question time the template searches that store twice, once inside the Question and Answer node to give the generator its context and once in the Retreive Chunks node to give the judge its evidence, and both searches use the same embeddings and the same limit. Reading the saved executions on Dec 4 showed that these really are two separate searches, which held the same chunks in every run checked but are not guaranteed to. The final settings, as recorded in config v0.6, are below.

| Setting | Value |
| --- | --- |
| Vector store | Simple Vector Store (in memory), as in the template |
| Memory key | A fresh key per ingest, typed identically on Vector Store, Retreiver and Retreive Chunks (`globaledge_adam_v4` on the raw files, `globaledge_adam_v6` on D4, `globaledge_adam_v7` next) |
| Clear Store | Off |
| Embedding model and dimensions | `text-embedding-3-small` at 512, one Embeddings node feeding all three store nodes |
| Text splitter | Recursive Character Text Splitter, chunk size 2,000 characters, overlap 100 |
| Data loader | One Default Data Loader in binary mode for all three files |
| Ingestion route | Form Trigger with three file fields, one submission per key |
| Top-K | 10 on the answer side (Chunk Limit) and 10 on the judge side (Retreive Chunks) |
| Retreive Chunks | `load` mode, query `{{ $json.chatInput }}` |
| Embedding batch size | 200, as found |
| Score cutoff | None |
| Store layout | One shared store for news, prices and filings |

Two data variants were ingested into this same configuration. On the raw files the store reported 1,253 items at ingest (run 5, execution 1615, Dec 1). On Chris's D4 rows, turned into three upload files by [`make_lab_files.py`](make_lab_files.py) (section 3), it reported 1,350 items, which is exactly the 489 retrievable news rows, 500 price rows and 361 filing chunks, one document per CSV row (run 7, execution 1635, Dec 4). In the D4 variant every chunk begins with its own D4 id and a citation line, so a retrieved item can be traced to a single record, whereas on the raw files a news or price chunk could only be traced by its CSV line and a filing chunk by a range of PDF lines with no page or company.

## 2. Why each setting

The embedding model and dimensions were kept as the template set them, because they match the course guide and Leo's locked stack and because changing the dimensions means a full re-ingest. The chunk size was raised to 2,000 characters so that a news row stays whole, which matters because a news item that is split loses the link between its headline and its figures, and the overlap of 100 was left as found since it only affects the 10-Q pages. A single Embeddings node feeds ingestion and both searches so that the three cannot drift apart. The two top-K values are equal because the judge must read the same depth of evidence that the generator was given, and 10 is the template's value. No score cutoff was set, because the only evidence available on scores is a known-good spread of 0.6884 to 0.5202 on an Apple CEO question against a known-empty Netflix query whose top 10 ran from 0.4902 to 0.4679, which is too little to fix a cutoff without inventing a threshold, and calibration is part of Leo's Design C work. Clear Store is off and each ingest uses a fresh key because both alternatives failed in practice, as section 5 explains. The single shared store was kept because it is the template's design, and the point of the baseline was to see what that design retrieves.

## 3. How to reproduce it

A teammate with access to the lab can rebuild the baseline as follows. The steps below assume a fresh copy of the template workflow "Project-2 RAG [Template]_v_2".

1. Choose a memory key that has never been used in that lab, and type it identically on the Vector Store, Retreiver and Retreive Chunks nodes. Set Clear Store to off.
2. Check the remaining settings against the table in section 1, in particular the text splitter (2,000 and 100), the embeddings node (`text-embedding-3-small`, 512), Chunk Limit 10, and Retreive Chunks in `load` mode with limit 10 and the query `{{ $json.chatInput }}`.
3. Prepare the files. For the raw variant use the three supplied files (`global_news.csv`, `stock_price_details.csv`, `sec_filings_10q.pdf`). For the D4 variant run `python -I make_lab_files.py <dir with D4's news_records.csv, price_records.csv and filing_chunks.csv> <out dir>`, with the D4 files taken from `data/out` on main at `a2916a5`. It prints each file's row count and SHA-256, which should be `lab_news.csv` 489 rows (`e5d74d8f...`), `lab_prices.csv` 500 rows (`aadbeb69...`) and `lab_filings.csv` 361 rows (`c0042324...`).
4. Submit the form once with the three files. Do not use the canvas's main "Execute workflow" button while testing, because it starts the ingest path and a second submission into the same key copies every chunk again.
5. In the Executions tab, read the Vector Store item count. Expect 1,253 for the raw files and 1,350 for D4. This count is items processed, not items held, so it is not proof that the store is clean.
6. The real check is a probe. Ask "What was AAPL's closing price?" and read the Retreive Chunks table. It should show ten AAPL price rows with ten distinct ids. A repeated id means the store holds duplicates, and the fix is a new key, never a second submission into the old one.
7. Ask Q01 to Q05, each in a fresh chat session, and save each Retreive Chunks table. To score them against the M2 list, save the tables as `<run>_chunks.json` and run `python -I -B score_lab_d4_v6.py <repo_dir> <evidence dir> <lab files dir>`, where `<repo_dir>` is a clone that has fetched the M2 and model-comparison branches. On the Dec 4 evidence the script reproduces the published tables exactly.

Both scripts ([`make_lab_files.py`](make_lab_files.py) and [`score_lab_d4_v6.py`](score_lab_d4_v6.py)), the [Dec 4 evidence files](../../../evidence/M2/2026-12-04_lab-d4-v6/) and the [score](lab-d4-v6-score.md) are added with this file under `docs/models-retrieval/M3/` and `evidence/M2/`.

## 4. What it retrieved (observed, sample)

Each source type came back from the same ingest, and the D4 variant made each item traceable. The examples below are single items from the Dec 4 D4 run (`globaledge_adam_v6`) unless marked otherwise, chosen to show one item of each kind.

| Source | Example | Query and rank |
| --- | --- | --- |
| News | N0000, DW, Apr 21: Cook steps down in September, John Ternus succeeds | Q02, rank 4 (0.5931) |
| News, attributed view | N0268, Yale's Sonnenfeld via Fortune, Apr 21: the transition signals strength | Q02, rank 1 (0.6512) |
| Price | P0054, AAPL close on Apr 20, 2026 ($273.05) | AAPL probe, rank 3 (0.7351) |
| Filing | AAPL-p085-c01, the Item 1A introduction of the Apple 10-Q | Q02, rank 7 (0.5537) |
| News, J.P. Morgan call | N0305, BusinessLine, Apr 21: 7,600 target, about 6.9 percent above the 7,109.14 close | Q04, rank 1 (0.7397) |

Scored against the M2 expected-evidence list v0.2 (`e0a8534`), which groups the records each query needs into 22 must-have groups across Q01 to Q04, the raw-file store met 8 of 22 groups on Dec 1 and the D4 store met 9 of 22 on Dec 4 (7 of 24 against 5 of 24 on the older record-level count). The two runs met the same groups on Q01, Q03 and Q04, and the only gain came on Q02, where the D4 store returned two Apple 10-Q risk chunks for the first time. Per query on D4, Q01 met 1 of 2 groups, Q02 3 of 13, Q03 3 of 5 and Q04 2 of 2. Q05, the Netflix question, has no must-have evidence because Netflix is absent from all three sources, and its ten results were unrelated Amazon 10-Q chunks and general-market news.

The clearest pattern is that the store finds news that resembles the question but has no sense of dates. The AAPL probe returned ten AAPL rows dated from Oct 24, 2025 to Apr 20, 2026, in no date order, with scores between 0.7375 and 0.7305, and the latest of them, the Apr 20 close of $273.05 (P0054), ranked only third behind rows from Jan 30, 2026 and Oct 24, 2025. The saved answer still used that Apr 20 close because it was the latest price in the context, so the generator chose correctly from what it was given and the weakness lies in ranking that takes no account of dates, which would fail whenever the latest row was not retrieved at all. On Q01 the store returned six older AMZN rows and neither of the two rows the question needs, the Apr 13 close of 239.89 and the Apr 22 close of 255.36, a rise of 6.45 percent. Every Q01 answer on Dec 1 and Dec 4 therefore weighed the week's Amazon news against older prices and found little or mixed support, which was faithful to the context and wrong for the data. Q02 returned no AAPL price row and Q03 no BTC-USD row. Traps also came back on both days. Q03 retrieved a report that Bitcoin traded above $94,000, which conflicts with every other report in the window, and Q04 retrieved a record whose lead figure, an SPY close of $708.72, lies outside the price file. Fewer traps came back on D4, but mainly because D4 marks consent pages and duplicates as not retrievable, not because ranking improved.

## 5. Limitations

**Observed in the lab.** The Vector Store's item count is items processed, not items held, so it cannot show whether a store is clean, and only a probe can. Two stores were spoiled by setup rather than by retrieval. With Clear Store on, the first store returned only price rows from the end of the file, which fits the store being cleared once per embedding batch, although that cause is inferred rather than observed. A second form submission into an existing key doubled every row on Dec 1, and since no other ingest had run since Nov 24, the doubling fits a copy from Nov 24 surviving in the in-memory store for a week. The store should therefore be treated as keeping its contents between sessions, so a reused key can silently accumulate copies. On the raw files, filing chunks carried PDF line ranges but no page number and no company field, so an Apple risk chunk could not be told from a Tesla one by metadata. The template's two searches are independent, so the evidence the judge reads is only assumed, not guaranteed, to match what the generator read.

**In the data.** The data's own window bounds every answer. News ends at 2026-04-22 12:28:08 UTC, BTC-USD price rows end on Apr 9 and SPY rows on Apr 1, and the 10-Q periods end on Mar 28 or Mar 31 with no filing date in the data. Price rows are sparse, so some questions have a single row inside the week they ask about (Q01 has one AMZN row in Apr 20 to 22). Netflix is absent from all three sources. Many news records carry a useful title and description but a truncated, boilerplate or disclaimer body, and the raw news file holds five cookie-consent pages and six duplicates, which D4 now marks not retrievable.

**In the evidence.** Every run is a single run per query, so no run-to-run variation was measured. The M2 labels are author-reported, with only the must-have records spot-checked by Tristan, and three of its trap rows were added after the Dec 4 run returned them. None of this was measured on Design C.

## 6. Optimization proposals (not tested here)

These are kept apart from section 4 on purpose, because none of them was tested in the lab baseline. Most are already part of Leo's Design C and will be judged by its runs, not by this file. Prices could be served by a lookup on ticker and date rather than by semantic search, which addresses the date-blindness in section 4 directly, and Design C does this with `get_prices` over `ge_prices`. News and filings could be searched in separate stores that carry company and period metadata, so that a filing search for Apple cannot return a Tesla chunk and price rows cannot crowd out news, which is Design C's layout. Consent pages and duplicates could be dropped before ingestion, which D4 already does. A score cutoff could be calibrated once there are enough labelled queries, which is Leo's E8. A retrieval depth larger than the number of items finally used, followed by a filter, could protect the right record from being crowded out, and Design C's Phase 0 searches 15 and keeps 5. Whether any of these improves on 9 of 22 is an open question until Design C runs the five queries and they are scored against the same M2 list.
