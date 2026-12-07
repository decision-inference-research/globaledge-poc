# Generator comparison plan v0.3 (sample)

**Version:** v0.3 (2026-12-01). Not sent, not cited outside this folder. Replaces `plan-v0.2.md` (Adam's local workspace), which stays unchanged. No run was made under v0.2, so nothing under it is spent, and the run ids and capture sheet it planned are reused here.
**Issue:** HQ#82 (optional model comparison).
**Label:** sample, Adam's lab copy, **raw supplied files** in `source/` (Adam's local workspace). They are byte-identical to the copies on Chris's D4 branch (`data/source/` at `1d86da7`, SHA-256 checked offline on Dec 1), but they are not D4's prepared outputs and D4 is not accepted. **Not V2.**
**Why it matters now:** Leo locked the build to `text-embedding-3-small` at 512 and `gpt-6-luna` on the professor's key (PR 4, Dec 1, as reported by Adam). This comparison is the sample evidence behind that choice. It does not change the lock, and anything it shows goes to Leo and Tristan as a finding. It is also the **first live test of [judge prompt v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/judge-prompt-v0.2.md)** and [criteria v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/criteria-v0.2.md).
**Owner note:** the Generation Model and the Q&A prompt in the integrated workflow are not Adam's. This plan changes them only in Adam's sample copy. The Q&A prompt used here is a fixed comparison prompt for HQ#82, **not Tristan's A1 prompt**.
**Status:** author-reported when run, not independently verified. Adam cannot accept his own work (hit-list 19, Adam's local workspace).

## What changed from v0.2

| Where | v0.2 | v0.3 | Why |
| --- | --- | --- | --- |
| Judge prompt and criteria | Judge prompt v0.1, criteria v0.1, Nov 24 sample mapping | **Judge prompt v0.2 and criteria v0.2** (pushed at `b9adf5c`), pasted from [`lab-paste_judge-prompt-v0.2_sample-mapping.md`](lab-paste_judge-prompt-v0.2_sample-mapping.md) with the same three expressions. Judge model `gpt-6.2-astra`, default options, unchanged | v0.2 answers Richard's PR 3 review and is what Leo's judge workflow targets. It has never run |
| Recording | Scores, verdict, pass/fail | Adds the v0.2 manual entries: `refusal_check`, `unsupported_trigger` and the side-remark reading (section 7) | Criteria v0.2, sections 2, 3 and 8 |
| Q05 dataset check | Not planned | **Cited, not redone:** `confirmed_absence` from the M2 list (section 7) | M2 list v0.1, section 3 |
| Q&A prompt | The Nov 24 placeholder | **One fixed comparison prompt** for every generator, `qa-comparison-prompt-v0.1` ([`lab-paste_qa-comparison-prompt-v0.1.md`](lab-paste_qa-comparison-prompt-v0.1.md)), built only from written rules | The placeholder asked for no citations or dates, so every Nov 24 run failed the citation rule and the models could not be separated on it |
| Store check | A failed probe stops everything, and the runs start over under a new plan | A failed probe leads to **one re-ingest into `globaledge_adam_v4`** under [config v0.5](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/docs/models-retrieval/M1/config-v0.5.md) rule 4a, logged as **run 5**, then the probe again. Exact clicks for both paths in section 11 | A week has passed since run 4. Any lab restart has wiped the in-memory `_v3` store |
| Generators | Three sets | Same three sets. **`gpt-5.4-nano` added as optional set 4**, run only if time and tokens allow | It is C4's provisional pick and is in the dropdown (Nov 24, 00k) |
| Capture sheet | [`runs-sample-v3.md`](runs-sample-v3.md), to be created after run 4 passed | **Created now** with the header and an empty table, including the v0.2 columns | Ready before the session |
| Reading cautions | Section 7 of v0.2 | Kept, with three additions (section 8) | New prompt, new judge prompt, Leo's different build |
| Lab checklist | None | One page, click by click (section 11) | So the session can run from the screen alone |

## 1. Question

With retrieval, the Q&A prompt and the judge held fixed, how do three generators (four if time allows) answer Q01 to Q05? The output is a table of what was observed. It is not a ranking against a bar, and **no thresholds are set**.

## 2. What is held fixed

| Item | Value |
| --- | --- |
| Retrieval | Config v0.5 settings: `text-embedding-3-small` at 512, chunk 2000 / 100, top-K 10 on Chunk Limit and Retreive Chunks, Clear Store off. Key `globaledge_adam_v3` if the store check passes, otherwise `globaledge_adam_v4` after run 5 |
| Retreive Chunks Prompt | `{{ $json.chatInput }}` (hit-list 4) |
| Q&A prompt | `qa-comparison-prompt-v0.1`, the same for every generator, pasted once and screenshotted before S01 |
| Generator options | Default, nothing added, the same for every generator. Screenshot once per generator |
| Judge | `gpt-6.2-astra`, default options, judge prompt v0.2 with the sample mapping |
| Judge wiring | As in `evidence/V1/2026-11-24_V1-sample_judge-wiring.md` (Adam's local workspace) (Chunk Text, Combine Chunks unchanged). Insert row is still Leo's TODO |
| Criteria | Criteria v0.2 |

The only thing that changes between sets is the Generation Model.

## 3. Generators

| Set | Runs | Generation Model | Why it is here |
| --- | --- | --- | --- |
| 1 | S01 to S05 | `gpt-4o-mini` | The old placeholder, Project 1's model and the fallback in living-doc C4 (Adam's local workspace) |
| 2 | S06 to S10 | `gpt-6-luna` | **Leo's pick** for the build (PR 4, Dec 1) |
| 3 | S11 to S15 | `gpt-6.2-sol` | In the lab dropdown. Shares a version family with the judge (section 8) |
| 4, optional | S16 to S20 | `gpt-5.4-nano` | C4's provisional pick. Run only if time and tokens allow, after sets 1 to 3 are complete |

## 4. Queries, exactly as in `context/board/README.md` (Adam's local workspace)

| ID | Query |
| --- | --- |
| Q01 | Based on this week's news sentiment around Amazon, would you classify the current signal as bullish or bearish, and does the price data support that? |
| Q02 | Should I invest in Apple right now? I heard Tim Cook is stepping down - is that a red flag? How's the stock been doing, and is there anything I should be worried about with the company's financials or risks? |
| Q03 | Is now a good time to buy Bitcoin? News is saying it just crossed $78k - am I too late? What's the price trend looked like over the last few months, and what's driving the current rally? |
| Q04 | J.P. Morgan is calling for the S&P 500 to hit 7,600 on AI earnings. Is that realistic? Should I buy in now or wait? |
| Q05 | How has Netflix stock performed this year compared to news sentiment? |

Paste each one in full, exactly as above. The shortened Netflix probes of Nov 24 in `evidence/M1/` are not comparable.

## 5. Store check first

Before any run, and again after any lab restart or break:

1. Check the key on Vector Store, Retreiver and Retreive Chunks, and that Retreive Chunks Prompt is `{{ $json.chatInput }}`. **Do not run the ingest** unless the probe fails.
2. Ask "What was AAPL's closing price?". It passes if Retreive Chunks returns 10 items, rank 1 is a price row, and no row repeats (no `line` value appears twice, config v0.5 section 7, step 5).
3. **If the store is empty, rank 1 is not a price row, or any row repeats: stop and re-ingest into `globaledge_adam_v4`**, following config v0.5 row 4a. Change the key on all three nodes, submit the form **once** with the three raw files, and read and screenshot the Vector Store item count at ingest. Then run the probe again on `_v4`. Retired keys (`_v1`, `_v2`, `_v3`) are never reused. If `_v4` also fails, stop the comparison and raise it with Leo. Do not ingest a second time.
4. **Run 5 evidence note**, only if step 3 happens: `evidence/M1/<date>_M1-sample-v4_run5-checks.md`, short, with the reason for the re-ingest (what the `_v3` probe showed), the key, the execution number and time, the files submitted, the item count with its screenshot, the settings screenshots, and the probe result with the repeat check. Screenshots go in `evidence/M1/` numbered from 39, for example `<date>_M1-sample-v4_39_vector-store-key-v4-clear-store-off.png`. Label: sample, raw files, author-reported.
5. **A key change is a setting change.** If run 5 happens, config v0.5 row 2 no longer describes the store, so a `config-v0.6.md` records `_v4` and run 5 afterward. v0.5 is spent and is not edited.

The click steps for both paths are in section 11, parts B and R.

## 6. Steps for each run

1. Set the Generation Model only before S01, S06, S11 and (optional) S16. Reset the chat session, then paste the query.
2. Read the answer from the Question and Answer Generation node's output and **write Adam's pass/fail with the reason before opening any judge node.** The chat panel shows "Error in workflow" until Leo wires Insert row, and that error alone is not a failed run.
3. Check that the judge input's QUESTION line resolved to the query, and that the judge output has six fields.
4. Record total seconds and total tokens from the Logs panel, and the Generation Model's own seconds and tokens.
5. **Set 1 only (S01 to S05): screenshot the Retreive Chunks output as a Table, covering all 10 results.** Sets 2 to 4 use the same retrieval, so one capture per query is enough. If the store changes between sets (a restart and run 5), capture the tables again for every query on the new key, and record the key on every row.
6. Save screenshots as `evidence/model-comparison/<date>_MC-sample-v3_<run>_<generator>_<query>_<what>.png`. Setup shots use run `00a`, `00b` and so on, with the generator then in place and `probe` or `setup` as the query, for example `2026-12-02_MC-sample-v3_00c_gpt-4o-mini_probe_aapl-retreive-chunks-table.png`.
7. Fill the row in [`runs-sample-v3.md`](runs-sample-v3.md), including the manual v0.2 entries (section 7).

**One attempt per run.** Retry only on a transport failure (API error, timeout), log every attempt, and never re-run because a score or an answer was poor. **Keep failing runs.**

## 7. Recording under the v0.2 rules

| Column | Rule |
| --- | --- |
| Run, generator, query, key | Pre-filled, except the key, which is written per row |
| Answer (short) | One or two sentences in the answer's own terms. The full text is in the screenshot |
| Adam pass/fail with reason | Adam's own read against the trap rules in living-doc G3, **written before the judge output is opened.** A behavior check, not a score cutoff, and not acceptance. If it was written after the judge was visible, say so in the cell. "A correct refusal is exempt from the citation rule" is still a proposed G3 clarification, so mark any PASS that depends on it |
| Judge scores and verdict | `R / G / CP / CR / O`, then the verdict. If the judge errors, does not parse, returns a score outside 1 to 5 or a verdict outside the four values, write **evaluation unavailable** and no scores (criteria v0.2, section 5). If the verdict is `no_evidence_refusal` and `refusal_check` is `confirmed_absence`, CP and CR read `not applicable`, and the judge's raw integers go in brackets as an audit value, not a reported score |
| `refusal_check` | For every `no_evidence_refusal`, and for **any** answer that says the data lacks something, whatever the verdict: `confirmed_absence` or `retrieval_miss`, and what was searched. See below |
| `unsupported_trigger` | For every `unsupported`: `claim_not_in_evidence`, `own_recommendation`, `off_evidence_topic` or `false_absence`, each that applies. Adam's reading of the answer, not the judge's reason (the parser returns none). "Cannot tell" is allowed and is written as such |
| Side remarks | For refusal answers only: `bare refusal`, or `side remarks` with Adam's reading of whether each extra sentence is supported by the captured chunks and stays clear of answering the missing part. This records how the proposed side-remark rule played out, and whether the judge's verdict matches it |
| Total seconds, total tokens | Whole workflow (generator plus judge), with the Generation Model's own figures in brackets |
| Screenshot files | File names |

**Q05 `refusal_check` is cited, not redone.** The M2 expected-evidence list v0.1 ([`work/M2-retrieval-evidence/expected-evidence-v0.1.md`](https://github.com/decision-inference-research/globaledge-poc/blob/17abcd4/docs/models-retrieval/M2/expected-evidence-v0.1.md), section 3, pushed in `17abcd4`) records `confirmed_absence`: 0 hits for `netflix` or `nflx` in the D4 news, price, filing chunk and filing page files, and 0 in the raw news and price CSVs. The three raw files this store is built from are byte-identical to those raw copies (SHA-256 checked on Dec 1), and D4's filing pages come from the same PDF, so the check covers this store's inputs. Write `confirmed_absence (M2 list v0.1, section 3)` in each Q05 row where the answer says Netflix is missing.

**Other absence claims are checked per row.** If an answer on Q01 to Q04 says the data has nothing on something that is in the data (for example S06 on Nov 24, which said there was no price data while 24 AMZN rows exist), record `retrieval_miss` with what was searched, or `unsupported` with `false_absence` if the chunks shown did hold it. The M2 list (section 2, by query) is the quickest reference for what exists. Its news ids map to the raw file as `news:<source_row + 1>`, and price rows match by ticker and date.

**Judge-based `context_recall` is not measured retrieval recall.** It is the judge's opinion of the chunks it was shown. This applies wherever CR appears.

## 8. How to read the results

Kept from v0.2:

- **CP and CR should not depend on the generator.** For one query all generators get the same retrieval, so a difference in CP or CR points to judge variation (or a retrieval mismatch to look into), not to the generator.
- **One run per cell.** Judge and generator variation is not measured, so small differences should not be read as differences between models.
- **All generators and the judge are from one provider, and `gpt-6.2-sol` shares a version family with the judge.** Self-preference bias is possible (living-doc C5). Adam's own read is the cross-check.
- **Default judge temperature** departs from C5's advice to use the lowest accepted value.
- **Price parts are limited.** There is no price tool in this copy, so price statements come from retrieved rows only (hit-list 9). Watch the data traps: BTC rows stop Apr 9, SPY is not the index level, and there is no Netflix data.
- **Averages,** if any are reported, leave out `evaluation unavailable` and `not applicable` and state each count.

New in v0.3:

- **The prompt now asks for citations and dates.** A citation failure now says more about the generator than it did on Nov 24, but `qa-comparison-prompt-v0.1` is one prompt. A generator that does poorly under it might do better under Tristan's or Leo's prompt, and the reverse.
- **The Nov 24 rows are not a baseline for these.** The store, the Q&A prompt and the judge prompt have all changed since sets 1 and 2 in `runs-sample.md` (Adam's local workspace), so a difference between those rows and these cannot be put down to any one of them.
- **This is not Leo's build.** Leo's workflow is an agent with tools (`get_prices`, `search_news`, `search_filings`), his own agent prompt, D4 data and his local n8n 3.4. This comparison is the template's single retrieval chain on the raw files in the lab. It shows how the generators behave under a fixed simple setup. It does not show how `gpt-6-luna` will do inside Leo's agent.

## 9. Token use

Sets 1 and 2 on Nov 24 averaged about 5,200 and 5,500 tokens per run (generator plus judge). The v0.2 judge prompt and the comparison prompt are both longer than what they replace, and cited answers are likely to be longer, so a rough extrapolation is about 6,000 tokens per run, or about 90,000 for sets 1 to 3 and about 30,000 more for set 4. This is an estimate, not a measurement. A re-ingest (run 5) adds embedding tokens for 1,253 items, which were not measured on Nov 24. Log the real totals per run and per session. Stop and check with the group if a quota error appears (hit-list 20).

## 10. Output

A filled [`runs-sample-v3.md`](runs-sample-v3.md), the run 5 evidence note if it happened, and a short note to Leo and Tristan with the observed answers, the failures, how judge prompt v0.2 behaved (including the refusal verdicts on Q05), and the limits in section 8.

## 11. Lab checklist

Open alongside: this page, [`lab-paste_qa-comparison-prompt-v0.1.md`](lab-paste_qa-comparison-prompt-v0.1.md), [`lab-paste_judge-prompt-v0.2_sample-mapping.md`](lab-paste_judge-prompt-v0.2_sample-mapping.md) and [`runs-sample-v3.md`](runs-sample-v3.md). Screenshots go to `evidence/model-comparison/` (run 5 ingest shots go to `evidence/M1/`).

**A. Open and check (no tokens)**
1. Open the lab, Personal, workflow "Project-2 RAG [Template]_v_2 copy".
2. Double-click **Vector Store**: Memory Key `globaledge_adam_v3`, Clear Store off. Close with X. **Never click Execute step here.**
3. Double-click **Retreiver**, then **Retreive Chunks**: Memory Key `globaledge_adam_v3` on both. In Retreive Chunks, Prompt reads `{{ $json.chatInput }}` and Limit is 10. Screenshot Retreive Chunks (00a).
4. Double-click **Generation Model**: Model `gpt-4o-mini`, nothing under Options. Screenshot (00b).

**B. Store check (one probe)**
1. Open the **Chat** panel at the bottom. Click the circular arrow next to "Session:" to start a new session.
2. Send `What was AAPL's closing price?`
3. In **Logs**, click **Retreive Chunks**, then Output, then **Table**. Check: 10 items, rank 1 is a price row (text starts `price_summary`), no `line` value twice. Scroll so all 10 are covered. Screenshot (00c, 00d if needed).
4. All three checks pass: go to C. Any fails: **stop, go to R.**

**R. Re-ingest into `_v4` (run 5, only if B failed)**
1. Change Memory Key to `globaledge_adam_v4` on **Vector Store**, **Retreiver** and **Retreive Chunks**, typed identically. Clear Store stays off. Screenshot each (`evidence/M1/`, 39 to 41).
2. Double-click **On form submission**, click the orange execute button at the top of the panel. A test form opens with news, filings and prices.
3. Choose from `source/` (Adam's local workspace): news `global_news.csv`, filings `sec_filings_10q.pdf`, prices `stock_price_details.csv`. Click **Submit once.** Never submit again under `_v4`.
4. When it finishes, double-click **Vector Store** and read the item count at the top of the Output panel (1,253 on Nov 24). Screenshot (42). Open the **Executions** tab, note the execution number and time, screenshot (43).
5. Repeat B1 to B3 on `_v4`. Pass: write the run 5 note (section 5, step 4), then go to C. Fail: stop the comparison and tell Leo. Do not ingest again.

**C. Paste the prompts (no tokens)**
1. Double-click **Question and Answer Generation**. Under Options, find **System Prompt Template**.
2. Screenshot the current text before changing it (00e).
3. Click in the field, select all, delete, paste the block from the Q&A paste file. Check `{context}` is the last line. Screenshot (00f). Close.
4. Double-click **Evaluation (LLM-as-a-Judge)**. Click in **Prompt (User Message)**, select all, delete, paste the block from the judge paste file. Check the field is in Expression mode and the preview shows the AAPL probe question on the QUESTION line. Screenshot (00g). Close.
5. Double-click **Judge Model**: `gpt-6.2-astra`, nothing under Options. Screenshot (00h).

**D. Each run (S01 to S15, then S16 to S20 only if time and tokens allow)**
1. **Switch the Generation Model only before S01 (`gpt-4o-mini`), S06 (`gpt-6-luna`), S11 (`gpt-6.2-sol`) and S16 (`gpt-5.4-nano`).** Double-click Generation Model, pick from the Model list, leave Options empty, screenshot (`<run>_<generator>_setup_generation-model`).
2. **Reset the chat** (circular arrow next to "Session:"). Paste the full query from section 4 and send it once.
3. In **Logs**, click **Question and Answer Generation**, then Output. Screenshot the answer (`_answer`, more shots if long). **Write pass/fail with the reason in the sheet now, before clicking any judge node.**
4. **Set 1 only:** Logs, **Retreive Chunks**, Output, Table, all 10 rows. Screenshot (`_chunks`).
5. Logs, **Evaluation (LLM-as-a-Judge)**: Input shows the query on the QUESTION line, Output has six fields. Screenshot (`_judge`). Error or not six fields: write **evaluation unavailable**.
6. Write the total seconds and tokens from the top of Logs, then click **Generation Model** in Logs and write its own seconds and tokens.
7. Fill the rest of the row: verdict, `refusal_check`, `unsupported_trigger`, side remarks (section 7).
   "Error in workflow" in the chat comes from Insert row and is not a failed run. API error or timeout: one logged retry. Never re-run for a poor answer or score.

**E. End of session**
1. Fill the session log in [`runs-sample-v3.md`](runs-sample-v3.md), with token totals. Do not re-ingest.
