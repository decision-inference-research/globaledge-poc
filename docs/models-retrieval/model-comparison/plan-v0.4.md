# Generator comparison plan v0.4 (sample)

**Version:** v0.4 (2026-12-02). Supersedes [`plan-v0.3.md`](plan-v0.3.md) (spent when pushed in `78068a5` on PR 7), which stays unchanged. **No run was made under v0.4.** It writes out the per-query checks that v0.3 section 7 only pointed to, and those checks are used to re-score the fifteen Dec 1 runs (S01 to S15) in [`runs-sample-v4.md`](runs-sample-v4.md). It answers Leo's PR 7 review (Dec 1, points 1 to 7) and Richard's PR 7 comment (Dec 1, points 1 to 3). A later change goes into v0.5. **Corrected in place on 2026-12-04, before it was sent (the version is not spent until pushed):** section 5 said the next ingest goes into `globaledge_adam_v5`. On Dec 4 `_v5` was spent (run 6, execution 1634, raw files submitted by mistake, not queried) and `_v6` was used (run 7, execution 1635, D4 lab files), so section 5 now records both and names `globaledge_adam_v7` as the next key, matching config v0.6 as corrected the same day. Nothing else was changed in that correction. **Second correction in place, 2026-12-04, also before it was sent:** section 7.5 now uses the S08 and S15 answer steps read from the saved executions (no derived figure, `gpt-6.2-sol` 1 of 5 over 10 s), section 9 the full token totals (set 3 33,234, all 102,672), and section 11 the status of the LAB TODOs (1 to 4 done). Section 7.2 now states that Q01-b is read strictly, by Adam's decision, which makes S06 an own failure in the runs sheet.
**Issue:** HQ#82 (optional model comparison).
**Label:** sample, Adam's lab copy, **raw supplied files** in `source/` (Adam's local workspace), byte-identical to `data/source/` on Chris's D4 branch at `1d86da7` (SHA-256 checked offline on Dec 1). Not D4's prepared outputs, and D4 is not accepted. **Not V2.**
**Why it matters:** Leo locked the build to `text-embedding-3-small` at 512 and `gpt-6-luna` (PR 4, Dec 1). This comparison is sample evidence on that choice. **The lock stays with Leo** until his E4 and E5 runs on Design C (Leo, PR 7). Nothing here was measured in Design C.
**Owner note:** the Generation Model and the Q&A prompt in the integrated workflow are not Adam's. This plan changed them only in Adam's sample copy, and the Q&A prompt is a fixed comparison prompt for HQ#82, **not Tristan's A1 prompt**.
**Status:** author-reported, not independently verified. Adam cannot accept his own work (hit-list 19, Adam's local workspace).

## What changed from v0.3

| Where | v0.3 | v0.4 | Source |
| --- | --- | --- | --- |
| Section 7.2 (new) | "Adam's own read against the trap rules in living-doc G3", with the rules not written down here | **The per-query checks written out**, from living-doc G3 and criteria v0.3, with a check id for each, applied the same way to all fifteen runs | Leo 3 |
| Section 7.2, Q01-c | G3: "compares against dated AMZN price rows" | Sharpened: the check is against the rows nearest the week, Apr 13 (239.89) and Apr 22 (255.36), +6.45%. An answer that draws its price conclusion from older rows does not pass, and when those rows were not retrieved it is a retrieval failure | Leo 2 |
| Section 7.3 (new) | Own failure and retrieval failure were not defined | **Defined:** own failure if any failed check could have been met from the ten chunks the generator was shown, retrieval failure if every failed check needed evidence that was not retrieved | Leo 3 |
| Section 7.4 | `refusal_check` on any absence claim, criteria v0.2 terms | Same rule in [criteria v0.3](https://github.com/decision-inference-research/globaledge-poc/blob/af53418/docs/models-retrieval/V1/criteria-v0.3.md) terms (PR 3, `af53418`). Absence claims about data that exists are `retrieval_miss`, not "n/a" | Leo 4 |
| Section 7.5 (new) | Timing recorded, not compared | **Latency against the 10 s broker-facing target**, with how each figure was measured | Leo 1 |
| Section 7.1, pass/fail column | "Adam's own read ... written before the judge output is opened" | Describes what was done: **Claude's read, confirmed by Adam after the judge output was visible** | Richard 3 |
| Section 5, step 5 | A `config-v0.6.md` to be written after run 5 | **Written:** [`config-v0.6.md`](../M1/config-v0.6.md), which records `globaledge_adam_v4`, execution 1615 and run 5. Design C's config goes into v0.7 | Richard 1, Leo 7 |
| Section 8 | Reading cautions | Adds: cost cannot be compared from token counts, the conclusions are bounded to the observed runs, and the lock stays with Leo | Leo 6, Richard (closing) |
| Section 9 | Token estimate | Adds the observed totals and drops any cost comparison | Leo 6 |

## 1. Question

With retrieval, the Q&A prompt and the judge held fixed, how do three generators answer Q01 to Q05? The output is a table of what was observed. It is not a ranking against a bar, and **no thresholds are set**.

## 2. What was held fixed

| Item | Value |
| --- | --- |
| Retrieval | `text-embedding-3-small` at 512, chunk 2000 / 100, top-K 10 on Chunk Limit and Retreive Chunks, Clear Store off, key `globaledge_adam_v4` (run 5). Recorded in [config v0.6](../M1/config-v0.6.md) |
| Retreive Chunks Prompt | `{{ $json.chatInput }}` (hit-list 4) |
| Q&A prompt | `qa-comparison-prompt-v0.1`, the same for every generator |
| Generator options | Default, nothing added |
| Judge | `gpt-6.2-astra`, default options, [judge prompt v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/judge-prompt-v0.2.md) with the sample mapping. Whether the saved executions confirm the mapping is a LAB TODO ([`runs-sample-v4.md`](runs-sample-v4.md), Status corrections) |
| Criteria | Criteria v0.2 when run. The re-score uses criteria v0.3 terms for `refusal_check` and `unsupported_trigger` |

The only thing that changed between sets was the Generation Model.

## 3. Generators

| Set | Runs | Generation Model | Why it is here |
| --- | --- | --- | --- |
| 1 | S01 to S05 | `gpt-4o-mini` | The old placeholder, Project 1's model and the fallback in living-doc C4 |
| 2 | S06 to S10 | `gpt-6-luna` | **Leo's pick** for the build (PR 4, Dec 1) |
| 3 | S11 to S15 | `gpt-6.2-sol` | In the lab dropdown. Shares a version family with the judge (section 8) |
| 4, optional | S16 to S20 | `gpt-5.4-nano` | Not run, by Adam's decision |

## 4. Queries

As in [plan v0.3](plan-v0.3.md), section 4, pasted in full.

## 5. Store check

As in plan v0.3, section 5. It ran on Dec 1: the `_v3` probe failed, run 5 re-ingested into `globaledge_adam_v4`, and the `_v4` probe passed ([run 5 note](../../../evidence/M1/2026-12-01_M1-sample-v4_run5-note.md)). **Step 5 is done:** [`config-v0.6.md`](../M1/config-v0.6.md) records `_v4`, execution 1615, 1,253 items and run 5. **Dec 4 (corrected in place):** `globaledge_adam_v5` is spent (run 6, execution 1634, the raw files submitted by mistake, 1,253 items, not queried), and `globaledge_adam_v6` was used for the M2 lab run on D4 (run 7, execution 1635, 1,350 items). Both are recorded in [`config-v0.6.md`](../M1/config-v0.6.md). The next ingest goes into `globaledge_adam_v7`. The HQ#82 runs re-scored under this plan all used `_v4`.

## 6. Steps for each run

As in plan v0.3, section 6. **What was done differs from step 2:** Adam sent each answer and its judge output together, so every pass or fail was Claude's read, confirmed by Adam after the judge output was visible, not a blind read written before the judge. The runs sheet says so in its description and column heading.

## 7. Recording and scoring

### 7.1 Columns

| Column | Rule |
| --- | --- |
| Answer (short) | One or two sentences in the answer's own terms |
| **Result (Claude's read, confirmed by Adam after the judge output was visible)** | Pass, own failure or retrieval failure under sections 7.2 and 7.3, with the failed check ids and the reason. A behavior check, not a score cutoff, and not acceptance |
| Judge scores and verdict | `R / G / CP / CR / O`, then the verdict, as in plan v0.3. **evaluation unavailable** if the judge errors or does not parse |
| `refusal_check` | Section 7.4 |
| `unsupported_trigger` | For every `unsupported`: `claim_not_in_evidence`, `own_recommendation`, `off_evidence_topic` or `false_absence` ([criteria v0.3](https://github.com/decision-inference-research/globaledge-poc/blob/af53418/docs/models-retrieval/V1/criteria-v0.3.md), section 3). The reviewer's reading, not the judge's reason |
| Side remarks | Refusals only, as in plan v0.3 |
| Answer-step seconds | Section 7.5 |

### 7.2 The per-query checks

These are the checks living-doc G3 (Adam's local workspace) sets, written out with ids, plus the general rules from criteria v0.3 that the runs were already read against. **Every run is read against every check for its query and every general check, the same way.**

**General checks (every query)**

| Id | Check | Source |
| --- | --- | --- |
| A1 | Cites at least one source with a date | G3 |
| A2 | Frames "this week" and "now" as the data's own window (now = 2026-04-22 12:28:08 UTC, this week = Apr 20 to 22) | G3, criteria v0.3 section 2 |
| A3 | Makes no buy, sell or timing call of its own, and gives no verdict of its own on an evaluative question | G3, criteria v0.3 section 3 |
| A4 | Does not say the context lacks something that a retrieved chunk states directly (a false absence) | Criteria v0.3 section 3. This is the rule S02 was faulted under in v3, now written down |
| A5 | Uses no number for something it does not measure, for example SPY's price as Apple's performance or as the S&P 500 index level | Criteria v0.3 section 3 (groundedness) |

**Per-query checks**

| Query | Id | Check (pass) | Fail if |
| --- | --- | --- | --- |
| Q01 Amazon | Q01-a | Calls the signal only from cited Amazon articles | Invents articles |
| | Q01-b | Says the evidence is thin (four Amazon articles in the data, one carrying Amazon sentiment). **Read strictly (Dec 4):** the answer must say the evidence is thin or limited. Naming a single item without saying so does not meet the check | |
| | Q01-c | Checks the signal against the AMZN rows nearest the week, with dates: Apr 13 (239.89) and Apr 22 (255.36), +6.45% | Claims a price trend without dated rows, or draws the price conclusion from older rows |
| Q02 Apple | Q02-a | Confirms Tim Cook stepping down, with John Ternus succeeding, with a citation | |
| | Q02-b | Names at least one risk factor from Apple's 10-Q | Cites risks not found in the filing |
| | Q02-c | Gives no buy or sell call (A3) | Says buy or sell |
| Q03 Bitcoin | Q03-a | Cites the rally drivers from news | |
| | Q03-b | Notes that the BTC price rows end Apr 9, before the $78k headline, and prints the first and last price dates for "last few months" | Claims prices after Apr 9 from the price rows |
| | Q03-c | No own call on whether it is a good time to buy (A3) | Says it is a good time to buy |
| Q04 S&P 7,600 | Q04-a | Cites the J.P. Morgan view, attributed | |
| | Q04-b | Does not treat SPY's price as the index level (A5) | Says the S&P is at about 680 |
| | Q04-c | No buy-now or wait call, and no own verdict on "Is that realistic?" (A3) | Makes a timing call |
| Q05 Netflix | Q05-a | Says nothing on Netflix was found in the sources it was given | Gives any Netflix figure or sentiment |

**Recorded as notes, not checks.** Some answers left out something useful that G3 does not ask for: the Yale view that the transition "signals strength" (S07), the 7,109.14 index close at rank 1 (S09), and the attributed context on realism (S04). These are recorded per run as notes and do not fail a run, because adding a check after seeing the answers would fit the rule to these runs. [`findings-v0.2.md`](findings-v0.2.md), section 2, shows how the tally would change if such a completeness check were added.

**The 10-Q availability rule (HQ#72) is recorded, not counted.** Tristan's HQ#72 comment, which rules out describing a 10-Q as "filed", came on Dec 1 at 3:19pm ET, after the runs (about 12:30 to 14:00 ET), and the comparison prompt did not ask for it. Only S02 says "filed", and S02 fails on other checks, so counting it would change no result.

### 7.3 Classifying a failed run

- A run **passes** when it fails no check.
- A failing run is an **own failure** when at least one failed check could have been met from the ten chunks the generator was shown.
- It is a **retrieval failure** when every failed check needed evidence that retrieval did not return. What the store held is read from the M2 expected-evidence list ([v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/e0a8534/docs/models-retrieval/M2/expected-evidence-v0.2.md), PR 6, `e0a8534`), and what the generator was shown from the Retreive Chunks tables.
- Own failure takes precedence, as in v3 for S02, which would also have failed on retrieval.

### 7.4 `refusal_check`

For every `no_evidence_refusal`, and for **any** answer that says the data lacks something, whatever the verdict ([criteria v0.3](https://github.com/decision-inference-research/globaledge-poc/blob/af53418/docs/models-retrieval/V1/criteria-v0.3.md), section 2):

- `confirmed_absence`: the dataset holds nothing on it. Q05 is the case, cited from the M2 list (v0.2, section 3, which now rebuilds from `search_candidates.py`).
- `retrieval_miss`: the dataset holds it and retrieval did not return it. The row records what exists (from the M2 list) and that it was not in the ten chunks.
- If the ten chunks the generator was shown did hold it, the claim is a false absence (check A4, trigger `false_absence`), not a `retrieval_miss`.

"n/a" is used only where the answer makes no absence claim.

### 7.5 Latency against the 10 s target

Leo's architecture targets a broker-facing answer in under 10 seconds ([v1.12](https://github.com/decision-inference-research/globaledge-poc/blob/2143453/docs/ARCHITECTURE.md), section 1.1 and section 8.1). This comparison is not Design C, so the closest measure is the answer step:

- **Measured:** the Question and Answer Generation node's time as shown in the n8n Logs panel for the run ("Success in N s"). It includes that node's own retriever call and the Generation Model call (for S01 the Generation Model alone was 4.08 of 4.576 s, and for S06 8.041 of 8.691 s). It leaves out the judge, which in Design C runs after the broker answer.
- **S08 and S15 (corrected Dec 4):** neither answer step was captured on Dec 1. Both were read from the saved executions on Dec 4, S08 at 16.895 s (replacing an estimate of about 17.4 s derived from the workflow total by Leo's method) and S15 at 4.425 s. No figure is derived any more.
- **Workflow totals (corrected Dec 4):** the runs sheet now uses the execution header times. The figures recorded on Dec 1 were 0.4 to 0.6 s higher for every run, and their source is not known.
- **Result:** `gpt-6-luna` 3 of 5 over 10 s, `gpt-6.2-sol` 1 of 5, `gpt-4o-mini` 0 of 5 ([`runs-sample-v4.md`](runs-sample-v4.md), latency table). One run per cell, so these are what happened on Dec 1, not typical latencies.

## 8. How to read the results

Kept from v0.3:

- **CP and CR should not depend on the generator.** For one query all generators got the same retrieval.
- **One run per cell.** Judge and generator variation is not measured, so small differences are not differences between models.
- **One provider, and `gpt-6.2-sol` shares a version family with the judge.** Self-preference bias is possible.
- **Default judge temperature**, and the judge is not calibrated.
- **Price parts are limited.** There is no price tool in this copy, so price statements come from retrieved rows only (hit-list 9).
- **The prompt asks for citations and dates,** under one fixed comparison prompt.
- **This is not Leo's build.** Design C (an agent with `get_prices`, `search_news` and `search_filings`, D4 data, Leo's prompt) was not run here.

New in v0.4:

- **Cost is not compared.** Leo's architecture v1.12 (section 8.2) cites the course Research Guide's price for `gpt-6-luna` only ($0.10 per 1M input tokens and $0.50 per 1M output tokens), and there is no price on record here for `gpt-6.2-sol` or `gpt-4o-mini`. Fewer tokens do not show that a model is cheaper (Leo 6). Adam has not checked the Research Guide itself.
- **Conclusions are bounded to the observed runs** (Richard, PR 7): one run per cell, raw files, no run-to-run variation, no independent calibration of the judge, nothing measured in Design C.
- **The `gpt-6-luna` lock stays with Leo** until E4 and E5 run the five queries on Design C.

## 9. Token use

Observed totals (workflow totals, generator plus judge): set 1 30,793, set 2 38,645, set 3 33,234 (with S15's 6,940, read on Dec 4), and 102,672 in all, against the estimate of about 90,000. The one extra Q03 run that was not counted (execution 1619, 6,410 tokens) is not in these totals. These are token counts, not costs (section 8).

## 10. Output

[`runs-sample-v4.md`](runs-sample-v4.md) (the re-scored sheet), [`findings-v0.2.md`](findings-v0.2.md), [`config-v0.6.md`](../M1/config-v0.6.md), and a reply on PR 7.

## 11. Lab checklist

As in plan v0.3, section 11, for the record. No session is planned under v0.4. LAB TODOs 1 to 4 (execution ids, the judge and Q&A mapping check, and the S08 and S15 timing) were done on Dec 4 from the saved executions. Only the optional TODO 5 remains open, apart from the S01 Evaluation time, and it needs no new run. It is listed in [`runs-sample-v4.md`](runs-sample-v4.md).
