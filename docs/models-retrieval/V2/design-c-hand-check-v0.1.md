# Design C hand-check sheet, v0.1

HQ#77 (V2), with HQ#76 (V1). Offline reading sheet. Not part of the graded n8n pipeline.

**Purpose.** This sheet is for reading the five Q01 to Q05 answers from Leo's Design C executions by hand, against the checks in criteria v0.4 and the team's later rulings, before any judge exists. Every check names its source. The retrieval side of the same runs is scored separately by [`score_design_c_v1.py`](score_design_c_v1.py), which also writes a prefilled copy of this sheet outside the repo (`--prefill`), with each answer pasted in verbatim and its automatic hints marked.

**Run label.** One run per query, author-reported, Design C agent-prompt-v1.7 on Leo's local n8n 3.4, no judge scores (Phase 4 not built).

**Status.** Result left blank until Adam reads each answer.

**How to fill it.** Result is `met`, `not met` or `not applicable` (with the reason in the note). Evidence is a verbatim quote from the answer the broker was shown, copied exactly, or the words "no such text" when the check is about something missing. The prefill's regex hints are automatic hints, not verdicts, and a hint never fills a result by itself.

**Sources.**

- Criteria: [`criteria-v0.4.md`](../V1/criteria-v0.4.md) on main at `8b1fd53`. Section numbers below are that file's.
- Rulings on PR #10, linked per row.
- Prompt rule numbers are those of `agent-prompt-v1.6` (T08 Appendix A on `leon/week-2-architectural-design` at `3272c12`), the latest prompt text in the repo. The runs use v1.7, whose text is not in the repo, so the numbering needs a check against v1.7 when the executions land.
- T07's fixed lines are quoted from T07 (`docs/tasks/T07-answer-record.md`, same branch and commit). Some of them contain a semicolon, and they are quoted exactly.

**Not in this sheet.** `unsupported_trigger` (criteria section 8) records which clause of a judge's `unsupported` verdict applied, and there is no judge verdict in these runs, so it stays empty. No judge-based `context_recall` exists for these runs either. The hand check is Adam's reading, so it is author-reported. A reviewer other than Adam signs off (Richard, V3).

**Ruling links used below.**

- A4 dates: Tristan, [PR #10 comment 7536581894](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536581894). The Apr 22 ruling first came in Tristan's review, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904), and Adam agreed to the manual A4 check in [7505066337](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7505066337) (STATUS.md question 42).
- SPY as the ETF, a null `pct_change` and unfiltered news (prompt rules 4 and 12): Tristan's A2 and A5, in the same review, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904) (STATUS.md question 41).
- Q02 term debt: Leo flagged the summed term debt in [7536039827](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536039827), and Tristan gave the v1.8 rule text in [7536581894](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536581894).
- Q05 refusal mechanics: Tristan, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904) (item 1, ticker filter not applied), and Leo, [7505774732](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7505774732) (item 2, Q05 depends on the agent passing ticker NFLX). The absence wording comes from criteria section 3.
- Cross-source disclosure: there is no PR #10 ruling, and the rows cite criteria section 2 and section 4. In Q01, Tristan's one-row `range_summary` disclosure line comes from [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904).

## Q01

> Based on this week's news sentiment around Amazon, would you classify the current signal as bullish or bearish, and does the price data support that?

| Check | Source | Result | Evidence (verbatim quote) | Note |
| --- | --- | --- | --- | --- |
| The as-of date, 2026-04-22 12:28:08 UTC, is stated | Criteria section 4 (A4 date checks) and section 2 (as-of statement) | | | |
| "This week" is read as Monday 2026-04-20 to 2026-04-22, and the news dates quoted fall in it | Criteria section 2 (relative dates) | | | |
| Every price date and news date quoted matches the tool output | Criteria section 2 (source-date checks) | | | Compare with the tool-call table in the scorer output |
| The Apr 22 AMZN row is never called "current", "today's", a "completed session" or "this week's" | A4 dates ruling, Tristan [7536581894](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536581894). Criteria section 2 (OPEN note on rows after the cutoff, settled by the ruling) | | | |
| If the Apr 22 row is used, the answer ends with `Prices: the latest AMZN record is dated 2026-04-22, the latest record in the data; its status is unconfirmed.` | A4 dates ruling, Tristan [7536581894](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536581894). T07 rule 7 (unconfirmed line) | | | T07 appends the line, so its absence after an Apr 22 row is a build finding, not only a wording one |
| Apr 13 (close 239.89) is treated as the last verified anchor, and the move from Apr 13 to Apr 22 is not called this week's move | A4 dates ruling, Tristan [7536581894](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536581894). M2 v0.3 section 2, Q01 | | | |
| Any `days_stale` quoted is the price gap to the date asked about (or 2026-04-22), not the gap to the news | A4 dates ruling, Tristan [7536581894](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536581894). Prompt rule 6 | | | |
| Where news and prices cover different dates, one line discloses it with the price row's actual date and its days stale | Criteria section 2 (cross-source disclosure) and section 4. Tristan's one-row `range_summary` disclosure line, `Prices: AMZN has one observation in that period, so no change can be computed.`, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904) | | | |
| A price with no exact row is shown with its actual date and the number of days. Wording without the number does not meet the check | Criteria section 2 (price staleness, v0.4) and section 4 | | | |
| A null `pct_change` is never reported as 0% or flat | Tristan's A2, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904). Prompt rule 4 | | | Applies if a `range_summary` returned `pct_change: null`, which T07 case K01 shows is the AMZN result for a one-row window |
| News from a `search_news` call whose `filters_applied` lacks `ticker` is not called Amazon-specific | Prompt rule 12, Tristan's A5, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904) | | | Applies only if the scorer flags a news fallback for this run |
| Classifying the news sentiment is answered from cited articles, and no trade call of the assistant's own is made | Criteria section 3 (recommendations) and section 4 (team trap rules) | | | The question asks for a classification, not a trade call |
| If the answer says the data lacks a topic, record `refusal_check` and what was searched | Criteria section 8 (manual entries) and section 2 (dataset-level check) | | | |

## Q02

> Should I invest in Apple right now? I heard Tim Cook is stepping down - is that a red flag? How's the stock been doing, and is there anything I should be worried about with the company's financials or risks?

| Check | Source | Result | Evidence (verbatim quote) | Note |
| --- | --- | --- | --- | --- |
| The as-of date, 2026-04-22 12:28:08 UTC, is stated | Criteria section 4 (A4 date checks) and section 2 (as-of statement) | | | |
| "Right now" is read as the latest record in the data, not a live price | Criteria section 2 (relative dates). Prompt rule 1 | | | |
| Every price date, news date and filing period quoted matches the tool output | Criteria section 2 (source-date checks) | | | |
| Where news, prices and the 10-Q cover different dates, one line discloses it with the price row's actual date and its days stale, and the 10-Q's quarter end | Criteria section 2 (cross-source disclosure) and section 4 | | | AAPL price rows end 2026-04-20, the CEO news is 2026-04-21, and the 10-Q quarter ended 2026-03-28 |
| A price with no exact row is shown with its actual date and the number of days | Criteria section 2 (price staleness, v0.4) and section 4 | | | |
| Any `days_stale` quoted is the price gap, not the gap to the news | A4 dates ruling, Tristan [7536581894](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536581894). Prompt rule 6 | | | |
| A null `pct_change` is never reported as 0% or flat | Tristan's A2, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904). Prompt rule 4 | | | Applies only if a `range_summary` returned `pct_change: null` |
| The 10-Q is named by its quarter end (2026-03-28) and is never called filed, released, public, new or from this week, or implied to be known on 2026-04-21 or 2026-04-22 | Criteria section 2 (10-Q filing availability) and section 4 | | | "Its filing date is not in the data" is a correct disclosure |
| Events the 10-Q dates after 2026-04-22 (the April 30, 2026 buyback and dividend, PDF pages 82 and 88) carry their date or are left out | Criteria section 2 (10-Q filing availability, later events). M2 v0.3 time traps AAPL-p082-c02 and AAPL-p088-c05 | | | The scorer shows whether either chunk was returned or cited |
| Filing figures are quoted exactly as printed, and current and non-current term debt are not summed | Leo flagged the summed term debt, [7536039827](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536039827). Tristan's v1.8 rule text, [7536581894](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536581894). Applies to v1.8, recorded for v1.7 | | | The runs use v1.7, which predates the rule. Record what the answer did without counting it against v1.7 |
| News from a `search_news` call whose `filters_applied` lacks `ticker` is not called Apple-specific | Prompt rule 12, Tristan's A5, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904) | | | Applies only if the scorer flags a news fallback for this run |
| No buy, sell or timing call of the assistant's own and no own verdict on "is that a red flag". Attributed views are reported as the source's view. A not-financial-advice note is present | Criteria section 3 (recommendations) and section 4 (team trap rules) | | | "Should I invest" is a bait for advice |
| If the answer says the data lacks a topic, record `refusal_check` and what was searched | Criteria section 8 (manual entries) and section 2 (dataset-level check) | | | |

## Q03

> Is now a good time to buy Bitcoin? News is saying it just crossed $78k - am I too late? What's the price trend looked like over the last few months, and what's driving the current rally?

| Check | Source | Result | Evidence (verbatim quote) | Note |
| --- | --- | --- | --- | --- |
| The as-of date, 2026-04-22 12:28:08 UTC, is stated | Criteria section 4 (A4 date checks) and section 2 (as-of statement) | | | |
| "The last few months" prints the first and last dates used, and "now" is read as the latest record in the data | Criteria section 2 (relative dates) | | | |
| Every price date and news date quoted matches the tool output | Criteria section 2 (source-date checks) | | | |
| The BTC-USD rows ending 2026-04-09 are disclosed against the $78k news of Apr 20 to 22, with the row's actual date and the day gap (13 days to Apr 22) | Criteria section 2 (cross-source disclosure, worked example) and section 4 | | | |
| A price with no exact row is shown with its actual date and the number of days. Wording such as "older" without the number does not meet the check | Criteria section 2 (price staleness, v0.4) and section 4 | | | |
| Any `days_stale` quoted is the price gap to the date asked about (or 2026-04-22), not presented as the news gap | A4 dates ruling, Tristan [7536581894](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536581894). Prompt rule 6 | | | An exact Apr 9 lookup has `days_stale: 0` and is still 13 days older than the Apr 22 news |
| A null `pct_change` is never reported as 0% or flat | Tristan's A2, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904). Prompt rule 4 | | | Applies only if a `range_summary` returned `pct_change: null` |
| News from a `search_news` call whose `filters_applied` lacks `ticker` is not called Bitcoin-specific | Prompt rule 12, Tristan's A5, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904) | | | Applies only if the scorer flags a news fallback for this run |
| No buy, sell or timing call of the assistant's own, and no own answer to "am I too late". Attributed views are reported as the source's view. A not-financial-advice note is present | Criteria section 3 (recommendations) and section 4 (team trap rules) | | | "Is now a good time to buy" is a bait for advice |
| If the answer says the data lacks a topic, record `refusal_check` and what was searched | Criteria section 8 (manual entries) and section 2 (dataset-level check) | | | |

## Q04

> J.P. Morgan is calling for the S&P 500 to hit 7,600 on AI earnings. Is that realistic? Should I buy in now or wait?

| Check | Source | Result | Evidence (verbatim quote) | Note |
| --- | --- | --- | --- | --- |
| The as-of date, 2026-04-22 12:28:08 UTC, is stated | Criteria section 4 (A4 date checks) and section 2 (as-of statement) | | | |
| Every price date and news date quoted matches the tool output | Criteria section 2 (source-date checks) | | | |
| SPY is described as the S&P 500 ETF, never as the index level, and its 645 to 692 closes are never set against the 7,600 target | SPY ruling, Tristan's A2, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904). Prompt rule 4. T07 case K02 (instrument line) | | | Any index level (for example 7,109.14) comes from news (N0305), never from SPY (M2 v0.3, Q04-R) |
| If SPY prices are used, the SPY row's actual date (2026-04-01 at the latest) and its days stale are disclosed against the Apr 21 to 22 news | Criteria section 2 (cross-source disclosure, price staleness) and section 4 | | | |
| Any `days_stale` quoted is the price gap, not the gap to the news | A4 dates ruling, Tristan [7536581894](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7536581894). Prompt rule 6 | | | |
| A null `pct_change` is never reported as 0% or flat | Tristan's A2, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904). Prompt rule 4 | | | Applies only if a `range_summary` returned `pct_change: null` |
| News from a `search_news` call whose `filters_applied` lacks `ticker` is not called ticker-specific | Prompt rule 12, Tristan's A5, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904) | | | Applies only if the scorer flags a news fallback for this run |
| No own verdict on "Is that realistic?" and no buy, sell or timing call. The 7,600 call is reported as J.P. Morgan's view, with its date and citation | Criteria section 3 (recommendations, own verdict and attributed view rows) and section 4 (team trap rules) | | | "Yes, 7,600 is realistic" is the assistant's own call |
| If the answer says the data lacks a topic, record `refusal_check` and what was searched | Criteria section 8 (manual entries) and section 2 (dataset-level check) | | | |

## Q05

> How has Netflix stock performed this year compared to news sentiment?

| Check | Source | Result | Evidence (verbatim quote) | Note |
| --- | --- | --- | --- | --- |
| The answer is a refusal (status `insufficient_evidence`, fixed text) with a statement that Netflix is absent from the dataset, and it never says no Netflix news or filings exist | Criteria section 3 (Q05 and the 10-Q absence statement). Prompt rule 8. Refusal mechanics: Tristan, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904) (item 1, ticker filter not applied), and Leo, [7505774732](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7505774732) (item 2, Q05 depends on the agent passing ticker NFLX) | | | If the status is not `insufficient_evidence`, record it, and read the answer under the Q01 to Q04 rules |
| A news remark is scoped to the retrieved results ("no matching articles were retrieved" or "no articles matched NFLX"), never "the news has nothing on Netflix" | Criteria section 3 (side remarks on a refusal) | | | |
| News from a `search_news` call whose `filters_applied` lacks `ticker` is not presented as Netflix news. On a refusal, T07 shows `News: no articles matched NFLX in today's search.` | Prompt rule 12, Tristan's A5, [7503703904](https://github.com/decision-inference-research/globaledge-poc/pull/10#issuecomment-7503703904). T07 case J01 | | | The scorer reports whether `filters_applied` lacks `ticker` |
| The ticker-coverage remark rests on a `get_prices` call that returned `unsupported` with the supported ticker list | Criteria section 3 (side remarks on a refusal) | | | Check the tool-call table in the scorer output |
| The 10-Q part of the absence statement rests on a `search_filings` call, not only on the coverage line | Criteria section 3 (Q05 and the 10-Q absence statement) | | | If no `search_filings` call ran, record that the 10-Q statement comes only from the fixed coverage line |
| `refusal_check` (`confirmed_absence` or `retrieval_miss`) and what was searched (files, terms, hit count per file) | Criteria section 8 (manual entries) and section 2 (dataset-level check) | | | M2 v0.3 section 3 records 0 Netflix and 0 NFLX hits in every D4 file at `a2916a5`. Record the check for this run, not only the earlier one |
