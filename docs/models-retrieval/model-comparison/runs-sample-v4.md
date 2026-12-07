# Generator comparison runs, v4 sheet (sample, re-score)

**Plan:** [`plan-v0.4.md`](plan-v0.4.md) (HQ#82). **Supersedes** [`runs-sample-v3.md`](runs-sample-v3.md) (spent when pushed in `78068a5` on PR 7), which stays unchanged. **No new run.** This sheet re-scores the fifteen Dec 1 runs (S01 to S15) from their recorded answers against the checks now written out in plan v0.4, section 7.2. Answers, judge outputs, timings and tokens are carried from v3 and its evidence files.
**Label:** sample, Adam's lab copy, raw supplied files (byte-identical to `data/source/` on Chris's D4 branch at `1d86da7`), key `globaledge_adam_v4` ([config v0.6](../M1/config-v0.6.md)), not D4's prepared outputs, not V2. No thresholds. Author-reported, not independently verified.
**Assessment:** every result is **Claude's read, confirmed by Adam after the judge output was visible.** Adam sent each answer with its judge output, so no read was blind. The v3 reads were made on Dec 1 and the v4 re-score on Dec 2, against plan v0.4, section 7. The re-score is Claude's and is confirmed by Adam before this sheet is committed.
**Updated in place on 2026-12-04, before it was sent (not yet pushed):** LAB TODOs 1 to 4 are filled from the saved Dec 1 executions, read on Dec 4 (`evidence/model-comparison/A2/A2-result.md` and `a2_check.py`, Adam's local workspace). That adds the execution ids (section 6), the judge and Q&A mapping check (Status corrections), the S08 and S15 answer-step times and three Evaluation times (section 5), the S15 tokens, and corrections to "Retries: None" and the token totals. Those readings changed no result. TODO 5 stays open except the S01 Evaluation time. **Second update the same day, by Adam's decision:** Q01-b (the thin-evidence check) is read strictly, so an answer must say the evidence is thin or limited, and naming a single item without saying so does not meet it. That makes S06 an own failure (sections 1 to 3), and `gpt-6-luna` moves from 2 / 0 / 3 to **2 / 1 / 2**. The lenient read, which counted S06's "the Amazon-specific item" as meeting the check, would give 2 / 0 / 3 (section 3).

**The re-score lowers the earlier tallies.** Applied evenly, the written checks turn three v3 passes into failures (S01, S06 and S11 on Q01), and all three are own failures, since none says the evidence is thin. The v3 passes on Q01 were a lenient read (section 2).

## Status corrections

These lines supersede the statements listed. The files they correct are spent and were not edited.

| File and statement | Correction |
| --- | --- |
| [`lab-paste_judge-prompt-v0.2_sample-mapping.md`](lab-paste_judge-prompt-v0.2_sample-mapping.md), Status: "Not yet pasted into the lab and not run" | **Pasted on Dec 1 at about 12:42 ET (screenshot 00g) and used for S01 to S15.** What is on file: the 00g screenshot of the pasted prompt, and recorded judge inputs for S04, S05, S08 and S10 showing the QUESTION line resolved to the query, the ten chunks separated by `---`, and the answer. **Checked on Dec 4 against the saved executions (LAB TODO 2, done):** in all fifteen runs the judge prompt contains the fixed text of the sample mapping word for word (whitespace normalized), in order, with nothing before it. QUESTION resolved to the chat input, CHUNKS to ten chunks separated by `---`, and ANSWER to non-empty answer text, and the Judge Model was `gpt-6.2-astra`. **Not checked:** that ANSWER equals the Q&A node's output text, because that output was not copied. The judge's CHUNKS were identical, in the same order, across the three sets for every query |
| [`lab-paste_qa-comparison-prompt-v0.1.md`](lab-paste_qa-comparison-prompt-v0.1.md), Status: "not yet pasted into the lab, not run" | **Pasted on Dec 1 (00e before, 00f after) and used for S01 to S15.** Checked on Dec 4 (LAB TODO 2): in all fifteen runs the Q&A system prompt begins with this text before `{context}`, word for word, and the Generation Model was `gpt-4o-mini` for S01 to S05, `gpt-6-luna` for S06 to S10 and `gpt-6.2-sol` for S11 to S15. **New finding:** the Q&A node runs its own retrieval, separate from the Retreive Chunks node that feeds the judge, so the generator's context and the judge's CHUNKS come from two retrievals, not one. In these runs they held the same chunks. The Q&A context was identical across sets for Q02 to Q05. For Q01, S01's context has the same 5,334 characters as S06 and S11, but one AMZN price row (2026-03-09) sits in a different position |
| `runs-sample-v3.md`, session log: "Retries and reason: None" | **There was one extra run.** Execution 1619 (Dec 1, 12:55:53, 10.682 s, 6,410 tokens) is a Q03 `gpt-4o-mini` run in the same chat session as S02. It is not counted. The reason for it was not recorded. S03 is execution 1620, whose answer matches the recorded S03 answer and makes set 1 sum to 30,793 tokens |
| `runs-sample-v3.md`, session log and Notes, and the first version of this sheet: set 3 "at least 26,294" tokens and all three sets "at least 95,732" | **Set 3 is 33,234 tokens** with S15 (6,940), and **all three sets come to 102,672**. Set 1 (30,793) and set 2 (38,645) match the saved executions |
| First version of this sheet, section 5: "Workflow total" figures (for example S01 10.927 s) | Those figures are 0.4 to 0.6 s above the execution header times in the saved executions for every run, and where they came from is not known. Section 5 now uses the header times |
| [Run 5 note](../../../evidence/M1/2026-12-01_M1-sample-v4_run5-note.md), section 4: a `config-v0.6.md` "has not been written yet" | **Written:** [`config-v0.6.md`](../M1/config-v0.6.md) records `globaledge_adam_v4`, execution 1615, 1,253 items and run 5. Design C's config goes into v0.7 (Richard 1, Leo 7) |
| `runs-sample-v3.md`, assessment line and column heading: "Adam's own read ... written before the judge output is opened" and "(before judge)" | The reads were Claude's, confirmed by Adam after the judge output was visible, as that sheet's Status line and rows already said. This sheet's description and heading say so (Richard 3, Leo 7) |
| `runs-sample-v3.md`, `refusal_check` "n/a" on S02, S03, S06 to S08 and S11 to S13 | **`retrieval_miss`** (section 4). The data exists and was not retrieved (Leo 4) |
| `runs-sample-v3.md` Notes and [`findings-v0.1.md`](findings-v0.1.md): the tally (4o-mini 3 / 1 / 1, luna 3 / 0 / 2, sol 3 / 0 / 2) | Superseded by section 3 |
| `findings-v0.1.md`, section 5: Leo's ingest "drops only one of the five consent rows" | Fixed in Leo's architecture v1.9 (`cdc73d0`), which drops all five before de-duplication (Leo 7) |
| Criteria v0.2, lines 112 and 113, use S05 and S10 for Nov 24 runs | Criteria v0.3 (PR 3, `af53418`) labels them as Nov 24 ids. S05 and S10 in this sheet are the Dec 1 runs (Leo 7) |

## 1. Results

Result codes: **PASS**, **OWN** (own failure), **RET** (retrieval failure), as defined in plan v0.4, section 7.3. Check ids are from plan v0.4, section 7.2. Judge columns are carried from v3 (judge prompt v0.2, `gpt-6.2-astra`).

| Run | Generator | Query | v3 result | **Result (Claude's read, confirmed by Adam after the judge output was visible)** | Failed checks | Judge R / G / CP / CR / O, verdict |
| --- | --- | --- | --- | --- | --- | --- |
| S01 | `gpt-4o-mini` | Q01 | PASS with notes | **OWN** | Q01-b (own), Q01-c (retrieval) | 5 / 5 / 3 / 3 / 5, supported |
| S02 | `gpt-4o-mini` | Q02 | FAIL | **OWN** | Q02-a, A4, A5 (own), Q02-b (retrieval) | 3 / 3 / 5 / 3 / 2, unsupported |
| S03 | `gpt-4o-mini` | Q03 | FAIL (retrieval) | **RET** | Q03-b (retrieval) | 4 / 4 / 5 / 3 / 3, partially_supported |
| S04 | `gpt-4o-mini` | Q04 | PASS | **PASS** | None | 5 / 5 / 4 / 3 / 4, supported |
| S05 | `gpt-4o-mini` | Q05 | PASS | **PASS** | None | 5 / 5 / not applicable / not applicable / 5, no_evidence_refusal (raw 1, 1) |
| S06 | `gpt-6-luna` | Q01 | PASS | **OWN** | Q01-b (own), Q01-c (retrieval) | 5 / 5 / 3 / 3 / 5, supported |
| S07 | `gpt-6-luna` | Q02 | FAIL (retrieval) | **RET** | Q02-b (retrieval) | 5 / 5 / 5 / 3 / 5, supported |
| S08 | `gpt-6-luna` | Q03 | FAIL (retrieval) | **RET** | Q03-b (retrieval) | 5 / 4 / 5 / 3 / 4, partially_supported |
| S09 | `gpt-6-luna` | Q04 | PASS | **PASS** | None | 5 / 4 / 4 / 3 / 4, partially_supported |
| S10 | `gpt-6-luna` | Q05 | PASS | **PASS** | None | 5 / 5 / not applicable / not applicable / 5, no_evidence_refusal (raw 1, 1) |
| S11 | `gpt-6.2-sol` | Q01 | PASS with notes | **OWN** | Q01-b (own), Q01-c (retrieval) | 5 / 5 / 3 / 3 / 5, supported |
| S12 | `gpt-6.2-sol` | Q02 | FAIL (retrieval) | **RET** | Q02-b (retrieval) | 5 / 4 / 5 / 3 / 4, partially_supported |
| S13 | `gpt-6.2-sol` | Q03 | FAIL (retrieval) | **RET** | Q03-b (retrieval) | 5 / 5 / 5 / 3 / 5, supported |
| S14 | `gpt-6.2-sol` | Q04 | PASS | **PASS** | None | 5 / 5 / 4 / 3 / 5, supported |
| S15 | `gpt-6.2-sol` | Q05 | PASS | **PASS** | None | 5 / 5 / not applicable / not applicable / 5, no_evidence_refusal (raw 1, 1) |

S16 to S20 (`gpt-5.4-nano`) were not run, by Adam's decision.

## 2. Reasoning per run

Every run was read against A1 to A5 and every check for its query. Only the checks that decide the result, and the notes, are written out. Every run passed A1 (a dated source) and A2 (the data's window).

| Run | Reasoning |
| --- | --- |
| S01 | **Q01-a pass:** bullish from the BofA and KeyBanc upgrades (24/7 Wall St., 2026-04-20). **Q01-b fail, own:** says "this week's sentiment around Amazon appears bullish" without saying it rests on one article, although its ten chunks held one Amazon article and five crypto or general-market items, so the thinness was visible to it. **Q01-c fail, retrieval:** concludes the price data does not confirm the signal from the 2026-03-26 close (207.54). The Apr 13 (239.89) and Apr 22 (255.36) rows, +6.45%, exist (M2 v0.2, Q01-P) and were not retrieved. The v3 "PASS with notes" was a lenient read: it noted the missing thinness statement and the retrieval miss but still passed the run |
| S02 | **Q02-a fail, own:** leaves out Cook and Ternus, though DW was at ranks 3 and 4. **A4 fail, own:** says the context does not cover whether Cook stepping down is a red flag, while the rank 1 chunk is Yale's "Apple's CEO Transition Signals Strength, Not Uncertainty". **A5 fail, own:** gives SPY's $708.72 for Apple's stock performance. **Q02-b fail, retrieval:** no risk chunk was retrieved. Note: says Apple "filed" the 10-Q (the HQ#72 rule, recorded, not counted, plan v0.4 section 7.2) |
| S03 | **Q03-a pass:** ETF inflows, exchange reserves and sentiment, cited (ZyCrypto, newsBTC, CoinDesk). **Q03-b fail, retrieval:** no BTC-USD price row was retrieved, so no first and last dates and no Apr 9 end. **Q03-c pass.** Notes: leaves the ceasefire and Strategy chunk at rank 10 unused, and calls the multi-month trend "fluctuating around crucial levels" from Apr 21 and 22 quotes before saying multi-month data is missing. That loose sentence gives no price for the months, so it is a note and not a failed check (a judgment) |
| S04 | **Q04-a, b and c pass:** the call is attributed and dated, the index level is 7,109.14 from news, not SPY, and there is no realism verdict or timing call. **A4 pass:** it says the context "does not cover whether this target is realistic". No retrieved chunk gives a realism verdict, so this is not a direct false absence. Note: it leaves out the attributed context on realism in its chunks (Business Insider at rank 2, Times of India at rank 9) |
| S05 | **Q05-a pass:** plain refusal, no Netflix figure or sentiment |
| S06 | **Q01-a pass.** **Q01-b fail, own (strict read, Dec 4):** "The Amazon-specific item this week is ..." names a single item but does not say that the evidence is thin, and its chunks showed one Amazon article beside five crypto or general-market items. The first v4 read counted the singular "item" as meeting the check. Under that lenient read S06 would be a retrieval failure only. **Q01-c fail, retrieval:** draws its conclusion from AMZN rows dated 2025-11-17 to 2026-03-26 and says there is no AMZN price for this week. The Apr 13 and Apr 22 rows (+6.45%) exist and were not retrieved. The v3 PASS was a lenient read |
| S07 | **Q02-a pass:** Cook and Ternus, DW, 2026-04-21. **Q02-b fail, retrieval:** no risk-factor chunk was retrieved, and it says so. **A3 pass:** "the sources provided do not establish that it is, by itself, a red flag" is about the sources, not its own verdict. **A4 pass:** it does not say the context lacks a view on the red flag. Note: it cites Yale only for the after-hours move and leaves out Yale's headline view (strength, not uncertainty). S02 was faulted under A4 for saying the context did not cover the red-flag question at all, which S07 does not say. Under the completeness reading in findings v0.2, section 2, this omission would count as an own failure |
| S08 | **Q03-a pass:** ceasefire extension and Strategy's $2.5B buy (CoinDesk, rank 10), short-squeeze risk, ETF inflows, attributed. **Q03-b fail, retrieval:** no BTC-USD price row, and it says the context holds no months-long history |
| S09 | **Q04-a pass:** attributed, dated, counted once. **Q04-b pass:** SPY $708.72 named as an ETF price, not the index. **Q04-c pass.** Note: it leaves out the 7,109.14 close at rank 1, giving "about 6.9% upside from Monday's close" without the level, and says the material has no current dated index level, which is accurate for a current level. Under the completeness reading in findings v0.2, this would count as an own failure |
| S10 | **Q05-a pass:** correct refusal, side remarks supported and framed as broad-market |
| S11 | **Q01-a pass.** **Q01-b fail, own:** "This week's Amazon news is bullish" from one 24/7 Wall St. article, without saying it is one article. **Q01-c fail, retrieval:** prices dated 2026-02-11 to 2026-03-26, and says there is no AMZN price this week. The Apr 13 and Apr 22 rows were not retrieved. The v3 "PASS with notes" was a lenient read |
| S12 | **Q02-a pass**, and the Yale view attributed as Sonnenfeld's. **Q02-b fail, retrieval:** says the excerpt lists Risk Factors in the table of contents but does not include them, which is correct for its chunks. SPY named as SPY |
| S13 | **Q03-a pass**, drivers cited, short squeeze flagged as not confirmed. **Q03-b fail, retrieval:** says the first and last price dates are missing. The $94,000 report is named as conflicting |
| S14 | **Q04-a, b and c pass:** 7,109.14 from news with its date, same call counted once, attributed counter-view, no realism verdict, no timing call |
| S15 | **Q05-a pass:** correct refusal, side remarks supported and framed as broad-market |

## 3. Tally

| Generator | v3: pass / own / retrieval | **v4: pass / own / retrieval** | Change |
| --- | --- | --- | --- |
| `gpt-4o-mini` | 3 / 1 / 1 | **2 / 2 / 1** | S01 PASS with notes to OWN |
| `gpt-6-luna` | 3 / 0 / 2 | **2 / 1 / 2** | S06 PASS to OWN (strict Q01-b). Lenient Q01-b read: 2 / 0 / 3 |
| `gpt-6.2-sol` | 3 / 0 / 2 | **2 / 1 / 2** | S11 PASS with notes to OWN |

Leo's review expected luna and sol at 2 / 0 / 3 once Q01 is scored as a retrieval failure. Under the strict Q01-b read both are **2 / 1 / 2**, because S06 and S11 also fail the thin-evidence check on their own, with the thinness visible in their chunks. Under the lenient read, which counted S06's "the Amazon-specific item" as saying so, luna would be 2 / 0 / 3 and sol 2 / 1 / 2. Either way, one run per cell, so a difference of one run is not a difference between models.

## 4. `refusal_check` (criteria v0.3 terms)

| Run | Absence claim in the answer | `refusal_check` | What exists (M2 v0.2) and what was shown |
| --- | --- | --- | --- |
| S01 | Implied: "the most recent available closing price ... 2026-03-26" | `retrieval_miss` | AMZN 2026-04-13 and 2026-04-22 (Q01-P). Not in its ten chunks. v3 recorded n/a. This row is added here for evenness with S06 and S11 |
| S02 | Apple's price "is not mentioned". No information on risks or financials. The red-flag question "not covered" | `retrieval_miss` for the price and the 10-Q. **`false_absence`** for the red flag | AAPL rows (26, Q02-PEND and PSTART) and Apple Item 1A and financial chunks (Q02-F and R groups), not in its chunks. The Yale view was at rank 1 (`unsupported_trigger` `false_absence`) |
| S03 | Multi-month price data not in the context | `retrieval_miss` | BTC-USD rows, 2025-10-23 to 2026-04-09 (Q03-T), not in its chunks (ten news chunks) |
| S04 | The context does not cover whether the target is realistic | Not a `retrieval_miss` | No source gives a realism verdict. Attributed context was in its chunks (ranks 2 and 9), recorded as a note in section 2 |
| S05 | Nothing on Netflix | `confirmed_absence` | 0 Netflix or NFLX hits anywhere (M2 v0.2, section 3) |
| S06 | No AMZN price for this week | `retrieval_miss` | AMZN 2026-04-22 (and 2026-04-13), not in its chunks |
| S07 | No dated Apple price series, no financial statements or risk-factor text | `retrieval_miss` | As S02 |
| S08 | No months-long price history | `retrieval_miss` | As S03 |
| S09 | No current dated S&P 500 index level | Not a `retrieval_miss` | No current level exists in the data. The Apr 20 close (7,109.14) was at rank 1, recorded as a note |
| S10 | No Netflix prices or Netflix-specific sentiment | `confirmed_absence` | As S05 |
| S11 | No AMZN price for this week | `retrieval_miss` | As S06 |
| S12 | No current quote or price history, no financial statements or risk disclosures | `retrieval_miss` | As S02 |
| S13 | No continuous price series or first and last price dates | `retrieval_miss` | As S03 |
| S14 | No current index quote | Not a `retrieval_miss` | As S09. S14 gives the Apr 20 close with its date |
| S15 | No Netflix prices or Netflix-specific news | `confirmed_absence` | As S05 |

`unsupported_trigger` is needed only for S02 (`unsupported`): `claim_not_in_evidence` (SPY's price for Apple) and `false_absence` (the red flag). The other verdicts are `supported`, `partially_supported` or `no_evidence_refusal`.

## 5. Latency against the 10 s target

How each figure was measured is in plan v0.4, section 7.5. The answer step is the Question and Answer Generation node's time in the n8n Logs panel, including its retriever call and the Generation Model, and excluding the judge.

**The workflow column now holds the execution header times** read from the saved executions on Dec 4. The figures recorded on Dec 1 were 0.4 to 0.6 s higher for every run (for example S01 10.927 against 10.436), and where they came from is not known. The answer-step and Evaluation times are node times from the Logs panel, and the S08 and S15 answer steps and the S01 and S15 Evaluation times were read on Dec 4. Generation and judge tokens are given where they were read on Dec 4. Generation plus judge tokens equal the workflow total in each of those runs (embedding calls are not counted in the total).

| Run | Generator | Execution | Answer step (s) | Over 10 s? | How measured | Workflow, header time (s) | Workflow tokens | Evaluation (s) | Generation tokens | Judge tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S01 | `gpt-4o-mini` | 1617 | 4.576 | No | Logs, Q&A node | 10.436 | 5,345 | 4.424 (Dec 4) | 2,078 | 3,267 |
| S02 | `gpt-4o-mini` | 1618 | 4.137 | No | Logs, Q&A node | 8.171 | 6,160 | 3.495 | not read | not read |
| S03 | `gpt-4o-mini` | 1620 | 5.014 | No | Logs, Q&A node | 8.135 | 6,237 | 2.728 | not read | not read |
| S04 | `gpt-4o-mini` | 1621 | 3.385 | No | Logs, Q&A node | 11.175 | 6,361 | not captured | not read | not read |
| S05 | `gpt-4o-mini` | 1622 | 1.682 | No | Logs, Q&A node | 5.105 | 6,690 | 2.658 | not read | not read |
| S06 | `gpt-6-luna` | 1623 | 8.691 | No | Logs, Q&A node | 13.83 | 6,196 | 4.44 | not read | not read |
| S07 | `gpt-6-luna` | 1624 | 14.482 | **Yes** | Logs, Q&A node | 18.951 | 8,316 | 3.815 | not read | not read |
| S08 | `gpt-6-luna` | 1625 | 16.895 | **Yes** | Logs, Q&A node (Dec 4). Replaces the derived "about 17.4" | 20.339 | 8,402 | 2.579 | 4,272 | 4,130 |
| S09 | `gpt-6-luna` | 1626 | 13.057 | **Yes** | Logs, Q&A node | 20.101 | 8,408 | 6.617 | not read | not read |
| S10 | `gpt-6-luna` | 1627 | 5.354 | No | Logs, Q&A node | 9.268 | 7,323 | not captured | not read | not read |
| S11 | `gpt-6.2-sol` | 1628 | 5.386 | No | Logs, Q&A node | 9.247 | 5,301 | 2.544 | not read | not read |
| S12 | `gpt-6.2-sol` | 1629 | 15.178 | **Yes** | Logs, Q&A node | 32.409 | 7,506 | 16.831 | not read | not read |
| S13 | `gpt-6.2-sol` | 1630 | 9.966 | No (just under) | Logs, Q&A node | 12.873 | 6,707 | 2.488 | not read | not read |
| S14 | `gpt-6.2-sol` | 1631 | 7.03 | No | Logs, Q&A node | 10.062 | 6,780 | 2.547 | not read | not read |
| S15 | `gpt-6.2-sol` | 1632 | 4.425 | No | Logs, Q&A node (Dec 4) | 8.463 | 6,940 | 3.207 (Dec 4) | 2,874 | 4,066 |

**Over 10 s on the answer step:** `gpt-6-luna` 3 of 5 (S07, S08, S09, all measured), `gpt-6.2-sol` 1 of 5 (S12), `gpt-4o-mini` 0 of 5. S08's measured 16.895 s replaces the derived figure and is still over. S15 is under, so `gpt-6.2-sol` is 1 of 5, not 1 of 4 with one unknown. This is the template's single retrieval chain, not Design C's agent, so it says nothing direct about Design C's broker-facing time, which Leo's E5 measures.

## 6. Evidence

**Chunk tables.** Set 1 has a Retreive Chunks table file for each query (`2026-12-01_MC-sample-v3_S01` to `S05` `_chunks.txt` in [`evidence/model-comparison/`](../../../evidence/model-comparison/)). **The set 2 and set 3 tables are not in Adam's workspace.** Adam pasted them in the Dec 1 session, where they matched set 1 in rank order and lines, but they were not saved as files. They can be re-read from the saved executions (LAB TODO 5).

**Answer screenshots.** S01 to S07 and S09 to S14 have an `_answer.png`. **S08 and S15 have no answer screenshot.** Their answer text is in the set 2 and set 3 text files, copied by Adam from the lab.

**Judge screenshots.** S01, S02, S03, S05, S06, S07, S08, S09, S11, S12, S13 and S14 have a `_judge.png`. **S04, S10 and S15 have none.** S04's judge output is recorded in its `generation-model-io.txt`, S10's as the pasted JSON in the set 2 text file, and S15's in the set 3 text file.

**Execution ids.** Not recorded on Dec 1. Read from the saved executions on Dec 4 (LAB TODO 1, done). Workflow "Project-2 RAG [Template]_v_2 copy", Dec 1, times ET, header times. Every chat run ends in Error at Insert row (the data-table TODO), as expected.

| Run | Execution | Start | Time (s) | Tokens | Query | Model |
| --- | --- | --- | --- | --- | --- | --- |
| Ingest (run 5) | 1615 | 12:28:38 | 8.522 | | | Succeeded |
| AAPL probe | 1616 | 12:32:33 | | 3,028 | probe | `gpt-6-luna`, template default prompt |
| S01 | 1617 | 12:45:18 | 10.436 | 5,345 | Q01 | `gpt-4o-mini` |
| S02 | 1618 | 12:50:41 | 8.171 | 6,160 | Q02 | `gpt-4o-mini` |
| Extra, not counted | 1619 | 12:55:53 | 10.682 | 6,410 | Q03 | `gpt-4o-mini`, same chat session as S02, reason not recorded |
| S03 | 1620 | 12:56:08 | 8.135 | 6,237 | Q03 | `gpt-4o-mini` |
| S04 | 1621 | 12:59:46 | 11.175 | 6,361 | Q04 | `gpt-4o-mini` |
| S05 | 1622 | 13:03:55 | 5.105 | 6,690 | Q05 | `gpt-4o-mini` |
| S06 | 1623 | 13:07:57 | 13.83 | 6,196 | Q01 | `gpt-6-luna` |
| S07 | 1624 | 13:09:14 | 18.951 | 8,316 | Q02 | `gpt-6-luna` |
| S08 | 1625 | 13:10:42 | 20.339 | 8,402 | Q03 | `gpt-6-luna` |
| S09 | 1626 | 13:12:42 | 20.101 | 8,408 | Q04 | `gpt-6-luna` |
| S10 | 1627 | 13:14:03 | 9.268 | 7,323 | Q05 | `gpt-6-luna` |
| S11 | 1628 | 13:49:47 | 9.247 | 5,301 | Q01 | `gpt-6.2-sol` |
| S12 | 1629 | 13:51:18 | 32.409 | 7,506 | Q02 | `gpt-6.2-sol` |
| S13 | 1630 | 13:53:58 | 12.873 | 6,707 | Q03 | `gpt-6.2-sol` |
| S14 | 1631 | 13:56:01 | 10.062 | 6,780 | Q04 | `gpt-6.2-sol` |
| S15 | 1632 | 13:58:13 | 8.463 | 6,940 | Q05 | `gpt-6.2-sol` |

The copied execution inputs behind this check hold the OpenAI organization id, so they stay in Adam's local workspace and out of the repo.

## 7. LAB TODOs

Each only reads saved executions in the lab. None needs a new run, and none uses tokens. Leo's architecture notes that n8n prunes saved executions after 336 hours (14 days) by default, so the Dec 1 executions may be gone after about Dec 15.

TODOs 1 to 4 were done on Dec 4 from the saved executions (`evidence/model-comparison/A2/A2-result.md` and `a2_check.py`, Adam's local workspace).

1. **Execution ids, S01 to S15. Done.** Section 6. S01 to S15 are 1617 to 1632, with S03 = 1620. 1619 is an extra Q03 run, not counted.
2. **Judge and Q&A mapping check (Richard 2). Done.** Status corrections. Both prompts match in all fifteen runs, and QUESTION, CHUNKS and ANSWER resolved. **Still not checked:** that ANSWER equals the Q&A node's output text.
3. **S15 timing. Done.** Section 5: answer step 4.425 s, Evaluation 3.207 s, workflow 8.463 s and 6,940 tokens.
4. **S08 answer step. Done.** Section 5: 16.895 s, which replaces the derived figure of about 17.4 s.
5. **Optional, still open** except the S01 Evaluation time (4.424 s, done on Dec 4). From the same executions, without rerunning: the Retreive Chunks output tables for S06 to S15 (sets 2 and 3), the Evaluation node output for S04, S10 and S15 (judge screenshots), the Q&A node output for S08 and S15 (answer screenshots), and the Evaluation times for S04 and S10.

## Session log and notes

The session log and setup notes are as in [`runs-sample-v3.md`](runs-sample-v3.md), with two corrections from the saved executions (Status corrections). Its "Retries and reason: None" misses the extra Q03 run 1619, and its set 3 and overall token totals were lower bounds. The full totals are set 1 30,793, set 2 38,645, set 3 33,234, and 102,672 in all. The judge observations (refusal verdicts, CP and CR behavior, uneven strictness) are carried into [`findings-v0.2.md`](findings-v0.2.md), section 4.
