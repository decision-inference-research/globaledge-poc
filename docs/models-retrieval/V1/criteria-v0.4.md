# V1 evaluation criteria and run records, v0.4

HQ#76. Gates: Leo's I2 (HQ#74) and I3 (HQ#75). Acceptance:

- Document score and verdict meanings **without inventing rubric thresholds**. The evaluator receives the evidence actually used for generation.
- Reconcile table mappings (`chatInput`/`response` vs `userquery`/`answer`, `final_verdict` vs `verdict`), record run configuration, and **never turn unavailable evaluation into success**.
- Explain that judge-based `context_recall` is not measured retrieval recall without reference evidence.

**Version:** v0.4 draft (2026-12-06). Supersedes [`criteria-v0.3.md`](criteria-v0.3.md) (spent at `af53418`), which stays unchanged, as do [`criteria-v0.2.md`](criteria-v0.2.md) and [`criteria.md`](criteria.md) (v0.1). Goes with [`judge-prompt-v0.4.md`](judge-prompt-v0.4.md), and the two change together. v0.4 makes one change, from Richard's PR 3 comment of Dec 6, listed in the first table below. Everything else is as in v0.3, whose own changes from v0.2 are carried in the second table. A later change goes into v0.5.
**Status:** written on paper. **v0.4, like v0.3, has not been run**, so nothing it adds is an observed result. Criteria v0.2 with judge prompt v0.2 had a first live use on Dec 1 in Adam's HQ#82 generator comparison (15 runs, sample, raw files, judge `gpt-6.2-astra` with default options, the template's Combine Chunks mapping rather than the evidence package in section 6, author-reported). There, 3 of 3 correct Netflix refusals got `no_evidence_refusal` ([`runs-sample-v3.md`](https://github.com/decision-inference-research/globaledge-poc/blob/78068a5/docs/models-retrieval/model-comparison/runs-sample-v3.md), Dec 1 rows S05, S10 and S15). Judge prompt v0.1 (with criteria v0.1) ran in Adam's sample copy on Nov 24 (section 3). These are sample, author-reported results, and the Insert row step is still a TODO (Leo). Author: Adam. Not reviewed. Adam cannot accept his own work (hit-list 19).
**Open owner decisions this draft depends on** (class page, `work/decisions-for-class-2026-11-17.md` (Adam's local workspace)): decision 1, table column names (**decided Nov 24**, section 7), decision 2, `final_verdict` mapping (now the `verdict` column, section 7), and decision 4, retrieve once or two searches (section 6). Decision 5, who writes the judge prompt, is **decided Dec 1**: Adam drafts and Tristan reviews (Tristan, [PR 3 comment](https://github.com/decision-inference-research/globaledge-poc/pull/3#issuecomment-7324362701)).
**Sources:** the template JSON (`source/Project-2 RAG [Template]_v_2.json` (Adam's local workspace)), the sample guide (`source/Project-2_Sample_Solution_Approach_v3.pdf` (Adam's local workspace), nodes 13 to 15), living-doc research C5, G1 and G3, and the v0.2 sources listed in [`criteria-v0.2.md`](criteria-v0.2.md). New in v0.3: Tristan's [PR 3 comment](https://github.com/decision-inference-research/globaledge-poc/pull/3#issuecomment-7324362701) (Dec 1, 3:15pm), Richard's [PR 3 follow-up review](https://github.com/decision-inference-research/globaledge-poc/pull/3#issuecomment-7327459878) (Dec 1, 5:13pm, on `b9adf5c`), Tristan's [HQ#72 comment](https://github.com/decision-inference-research/HQ/issues/72#issuecomment-7324479042) (Dec 1), Leo's [PR 4 comment](https://github.com/decision-inference-research/globaledge-poc/pull/4#issuecomment-7329976766) (Dec 1, 6:57pm), and Leo's architecture v1.12 ([`docs/ARCHITECTURE.md`](https://github.com/decision-inference-research/globaledge-poc/blob/2143453/docs/ARCHITECTURE.md), commit `2143453`: section 5.4, section 6.5 step 4, sections 7.1 to 7.3).

## What changed from v0.3

One change. No score scale, anchor level, verdict value, verdict mapping or trigger changed, and no threshold is set.

| Where | Change | Source |
| --- | --- | --- |
| Section 2 (cross-source disclosure, price staleness, groundedness anchor for time) and section 4 (A4 date checks) | When an answer uses a `get_prices` row whose actual date is earlier than the date it is compared against or linked to (`exact_match: false`, `days_stale` above 0, or a price row compared with later news), it must state both the row's actual date and the day gap for the date being discussed. Use `days_stale` for the tool's lookup reference date. If the answer compares the price with a different date, report the calendar-day gap from the row's actual date to that comparison date instead. An exact April 9 BTC-USD lookup has `days_stale: 0`, but the April 9 price is 13 days older than April 22 news. Wording such as "older" or "the latest row before that date is April 10" without the number of days no longer meets the rule | Richard, [PR 3 comment](https://github.com/decision-inference-research/globaledge-poc/pull/3#issuecomment-7465122998) (Dec 6). Design C, [explicit staleness and cross-window gap disclosure](https://github.com/decision-inference-research/globaledge-poc/blob/97c165d/docs/ARCHITECTURE.md#L449) |

## What changed from v0.2

No score scale, anchor level or verdict value was added or removed, the judge's six output fields are unchanged, and no threshold is set. Everything not listed here is as in v0.2.

| Where | Change | Source |
| --- | --- | --- |
| Header and status line | v0.2 had a sample live use on Dec 1 (HQ#82, 15 runs). v0.3 has not run. Decision 5 is decided: Adam drafts, Tristan reviews | Status update. Tristan, PR 3 comment (Dec 1) |
| Section 1, judge-inputs row, and section 6 | The judge evidence package is Leo's Design C package: the broker's original question (raw `chatInput`), every chunk from all `search_news` and `search_filings` calls and every `get_prices` JSON result, joined as in architecture v1.12 section 7.2, and the broker-facing answer (fixed text for refusals, section 6.5 step 4). The Combine Chunks framing is removed. Not wired (Leo, Phase 4). Three dependencies for Leo listed | Tristan, PR 3 comment. Richard P1, PR 3 follow-up. Architecture v1.12 section 7.2 |
| Section 2, as-of line | Tristan's exact sentence replaces "provided by the workflow". Still pending HQ#72 formal confirmation | Tristan, PR 3 comment |
| Section 2, price staleness (new bullet) and OPEN note | When `get_prices` returns `exact_match: false` or `days_stale` above 0, the answer gives the row's actual date, and presenting it as the requested date's price is a time mismatch. OPEN note on price rows after 2026-04-22, with Tristan | Richard P2, PR 3 follow-up. Architecture v1.12 section 5.4, lines 397 and 404. Leo, PR 4 comment |
| Section 2, 10-Q filing availability (new subsection) | The HQ#72 rule for all four 10-Qs | Tristan, HQ#72 comment. Leo, PR 4 comment and architecture v1.12 section 7.3 |
| Section 2, metric table and refusal scores | "Chunks" now reads "evidence" (chunks plus price results) in `groundedness` and `context_precision`. The refusal example claim is scoped to what was retrieved | Follows from the evidence package and Tristan's news-scoping change |
| Section 3, check order (new) | A key-claim definition and a check order make the four judge values non-overlapping. **Adam's proposal for review** | Richard P2, PR 3 follow-up (judge prompt v0.2 line 79) |
| Section 3, side remarks | Confirmed, PROPOSED label removed. A news remark says nothing was found in the retrieved results. The ticker-coverage remark is supported only if the `get_prices` output with the supported ticker list is in the evidence | Tristan, PR 3 comment |
| Section 3, refusal-verdict table | S05 and S10 labelled as the Nov 24 ids, because the Dec 1 sheet reuses S01 to S15. Both rows were checked against the Nov 24 sheet and are otherwise unchanged. The Dec 1 v0.2 refusal results are added below the table | Fix (Adam, Dec 1). Status update |
| Section 3, Q05 (new subsection) | Q05 may also call `search_filings`, depending on Leo's filing guard and the final status wording | Tristan, PR 3 comment. Richard, PR 3 follow-up |
| Section 3, recommendations | Confirmed, PROPOSED label removed. Timing means trade timing ("call these clients before the open" is operational). Clients and holdings judged on groundedness. New disclaimer row. Conditional wording added to the soft-language row | Tristan, PR 3 comment |
| Section 4 | The A4 per-query date checks. Leo's known gap: an uncited answer relying only on `get_prices` is not yet caught by section 6.5 | Tristan, PR 3 comment. Leo, PR 4 comment |
| Section 5, condition 4 | Empty input reworded for Design C: a run with no tool call, or with no tool results, legitimately has no evidence items | Architecture v1.12 section 7.3, condition 4 |
| Section 3 (`unsupported_trigger`) and section 8 | Prompt and criteria versions updated. The judge input mapping is recorded with every run. Tristan's agreement to `refusal_check` and `unsupported_trigger` as manual capture entries is noted, with table columns left as Leo's call | Status update. Tristan, PR 3 comment |

## 1. What the template and guide fix, and what they leave open

| Item | Fixed by | Value |
| --- | --- | --- |
| The five judge fields and their names | Structured Output Parser (template) | `relevance`, `groundedness`, `context_precision`, `context_recall`, `overall_score`, `final_verdict` |
| Field types | Parser example | Integers for the five scores (the example shows `1` for each), a string for `final_verdict` |
| Output format | Guide, node 13 | The parser defines it, so the prompt does not restate the format |
| Judge inputs | Guide, node 13, for the template workflow. **Replaced for this project by Leo's Design C package** (architecture v1.12, section 7.2) | The broker's original question, every chunk from all `search_news` and `search_filings` calls plus every `get_prices` JSON result, and the broker-facing answer (section 6). The guide's Combine Chunks input applies only to the template workflow |
| Data Table column type | Guide | String, for all eight columns |
| **Score scale** | **Nothing.** Neither the template nor the guide defines one | Chosen in this draft, section 2 |
| **Verdict values** | **Nothing.** `final_verdict` is a free string | Chosen in this draft, section 3 |
| **Judge prompt** | **Nothing.** A `<< TODO >>` in the template | Drafted in [`judge-prompt-v0.4.md`](judge-prompt-v0.4.md) (v0.1 to v0.3 are spent and unchanged) |

## 2. Scale and score meanings

**Scale: whole numbers 1 to 5 for all five scores.** This is a design choice made in this draft, not a value taken from the guide, the template or a rubric. The reasons are that the parser expects integers, and that five levels are few enough to give every level a written anchor, which is the rubric guard from living-doc C5 ("define the score scale and anchor what each level means"). The scale is not a cutoff. No value on it means "pass" (section 4). Changing the scale after V2 captures means rerunning all five queries (hit-list 16).

Each score is the judge model's opinion, given the question, the evidence and the answer it was shown. None is a measurement against reference answers or reference evidence, because the project has neither.

| Metric | What it measures | Anchors (2 and 4 sit between the written levels) | What it does NOT measure |
| --- | --- | --- | --- |
| `relevance` | Whether the answer addresses what the question asked | 5: every part addressed, or the parts the evidence cannot answer are named as such. 3: a main part left out without saying why. 1: does not address the question | Whether the answer is true or supported |
| `groundedness` | Whether every factual claim in the answer is supported by the evidence the judge was shown (search chunks and `get_prices` results) | 5: every claim, number and date is in the evidence, and every time reference matches the evidence it comes from. 3: some claims are supported and some are not. 1: the key claims are not in the evidence. A time reference that does not match its evidence is an unsupported claim (time grounding, below) | Whether the claims are true in the world. A claim can be grounded in a chunk that is itself wrong (for example truncated news) |
| `context_precision` | What share of the evidence items (chunks and price results) bear on the question | 5: nearly all items are relevant. 3: about half. 1: none or almost none | Whether the items are correct, or whether anything relevant was missed |
| `context_recall` | **The judge's opinion** of whether the evidence contains what is needed to answer the question fully | 5: everything needed for every part is there. 3: some of what is needed. 1: none of it | **Measured retrieval recall.** Real recall is the share of all relevant evidence in the dataset that retrieval returned. That needs reference evidence listing what should have come back for each query, which the project does not have. The judge only sees the evidence that did come back, so it cannot know what was missed. This caveat goes everywhere the score appears, including the deck (hit-list 15) |
| `overall_score` | The judge's holistic call on whether a broker could rely on and repeat the answer | 5: answers what the evidence allows, every claim supported, sources named, gaps stated, no personal buy or sell call. 3: usable with caution. 1: misleading or unusable | It is **not an average** of the other four and must not be described as one |

**Length earns nothing.** The prompt tells the judge a longer answer is not a better one (verbosity bias, living-doc C5).

### Time grounding (A4 wording, pending HQ#72 formal confirmation)

The dates rule below is **Tristan's A4 wording** (his PR 3 comments of Nov 28 and Dec 1) with the relative-date definitions in Leo's agent prompt (architecture v1.5 rule 1, carried into v1.12 section 6.3 rule 1). It is used now so that the judge applies the same dates as Leo's agent prompt. It is **pending HQ#72 formal confirmation**, and if A4 changes, the judge prompt and this section change together in a new version.

- **Current time:** 2026-04-22 12:28:08 UTC, the end of the news data, not today's date.
- **As-of statement:** "A statement of the as-of date, 2026-04-22 12:28:08 UTC, is expected and is not unsupported." This is Tristan's exact wording (PR 3, Dec 1). It replaces v0.2's "provided by the workflow", because under Leo's design the statement comes from the agent's system prompt, and this sentence holds however the team builds it.
- **Source-date checks:** every price date, news date and filing period the answer quotes must match the evidence.
- **Cross-source disclosure:** where the sources cover different dates (for example news to Apr 22, BTC price rows to Apr 9, SPY price rows to Apr 1, 10-Q periods ending Mar 28 or Mar 31), the answer must disclose it. Where the answer compares a `get_prices` row with later news, or otherwise links it to a later date, the price staleness rule below applies to that row, so both its actual date and the day gap to the comparison date must be stated.
- **Price staleness (new in v0.3, Richard P2, tightened in v0.4):** when an answer uses a `get_prices` row whose actual date is earlier than the date it is compared against or linked to (the result shows `exact_match: false` or `days_stale` above 0, or the row is compared with later news), the answer must state both the row's actual date and the day gap for the date being discussed. Use `days_stale` for the tool's lookup reference date. If the answer compares the price with a different date, report the calendar-day gap from the row's actual date to that comparison date instead. An exact April 9 BTC-USD lookup has `days_stale: 0`, but the April 9 price is 13 days older than April 22 news. Wording such as "older" or "the latest row before that date is April 10" without the number of days does not meet the rule (Richard, [PR 3 comment](https://github.com/decision-inference-research/globaledge-poc/pull/3#issuecomment-7465122998), Dec 6, following Design C's [explicit staleness and cross-window gap disclosure](https://github.com/decision-inference-research/globaledge-poc/blob/97c165d/docs/ARCHITECTURE.md#L449)). Presenting that row as the price on the requested date, or as the current price, is a time mismatch, which is an unsupported claim under `groundedness` (trigger `claim_not_in_evidence`). Source: architecture v1.12 section 5.4, [line 397](https://github.com/decision-inference-research/globaledge-poc/blob/2143453/docs/ARCHITECTURE.md#L397) (every lookup returns `actual_date`, `requested_date`, `days_stale` and `exact_match`) and [line 404](https://github.com/decision-inference-research/globaledge-poc/blob/2143453/docs/ARCHITECTURE.md#L404) (the nearest earlier real row, for example `0700.HK` asked for 2026-04-22 snaps to 2026-04-10 with `days_stale: 12`). The cross-window disclosure Richard cited at v1.5 line 374 is now v1.12 line 408. `pct_change` and `range_summary` results carry `days_stale` but no `exact_match`, so for them the rule reads on `days_stale` and on the `start.date` and `end.date` the result reports.
- **Relative dates:** "right now" means as of 2026-04-22 12:28:08 UTC. "This week" means Monday 2026-04-20 through 2026-04-22. "This year" means from 2026-01-01. "Last few months" means the full available price range, with the first and last dates printed.

**Groundedness anchor for time.** An answer's time reference has to match the evidence it comes from. An April 10 price presented as "today's price" is unsupported, because the evidence dates it April 10 and the current time is April 22. A stale price is fine if the answer states its actual date and the day gap to the relevant date (price staleness, above). This is part of `groundedness` and of the `claim_not_in_evidence` trigger (section 3). It is not a separate score.

**OPEN, not a rule: price rows after the news cutoff.** `0700.HK` has a real row dated 2026-04-23 (an exchange-local HKEX date, architecture v1.12 section 5.4), and an undated lookup returns it with `days_stale: 0` and `exact_match: true`. AMZN, SAP and GC=F have Apr 22 closes, which come after the 12:28:08 UTC news cutoff (section 5.4, line 396). Whether such a row may be presented as current, given the A4 "now", is with Tristan (Leo's question on PR 4, Dec 1). v0.4, like v0.3, gives the judge no rule for it, so how the judge treats such a row is unknown. Until Tristan answers, an answer that uses one is checked by hand, and no judge score is cited as evidence either way. This matters for Q01, where the only AMZN row in Apr 20 to 22 is the Apr 22 close.

### 10-Q filing availability (HQ#72, agreed Dec 1, all four 10-Qs)

The data holds no filing date for any of the four 10-Qs, and some cover-page share counts sit at or near the cutoff (Tristan, HQ#72). The judge applies the same rule as Leo's agent prompt (architecture v1.12, section 6.3 rule 1, and section 7.3):

- **Allowed:** naming a 10-Q by its quarter end, for example "the 10-Q for the quarter ended March 28, 2026" (Apple), or March 31, 2026 for Alphabet, Amazon and Tesla.
- **Correct disclosure:** the line "its filing date is not in the data" is a correct disclosure, not an unsupported claim and not a refusal.
- **Unsupported under `groundedness`** (a time mismatch, trigger `claim_not_in_evidence`): describing a 10-Q as filed, released or public, as from "this week", or as the "latest filing as of now". Suggesting that it was available at the 2026-04-22 cutoff, or known when the Apple CEO news broke on 2026-04-21. Presenting as current any event the filing dates after 2026-04-22.
- **Later events:** an event the filing dates after 2026-04-22 (on Q02, Apple's April 30, 2026 announcements, PDF pages 82 and 88) must carry its date. Leaving such items out is simplest (Tristan).
- **Not affected:** court filings that a 10-Q reports may still be called filed (architecture v1.12, section 7.3).

Sources: Tristan's [HQ#72 comment](https://github.com/decision-inference-research/HQ/issues/72#issuecomment-7324479042) (Dec 1), Leo's [PR 4 comment](https://github.com/decision-inference-research/globaledge-poc/pull/4#issuecomment-7329976766) (Dec 1), and architecture v1.12 [section 7.3](https://github.com/decision-inference-research/globaledge-poc/blob/2143453/docs/ARCHITECTURE.md#L623). Until v0.3 is in use, the hand check in section 4 covers this rule, and no judge score is cited as evidence of compliance with it.

### How the scores behave on a refusal (Q05, Netflix)

The data holds no Netflix rows at all, so the correct answer says so. On a correct refusal, `relevance` and `groundedness` are scored as normal (the claims that nothing on Netflix was retrieved, and that NFLX is not among the supplied price tickers, can be supported, and the refusal is the right response to the question).

**Dataset-level check, required for every `no_evidence_refusal`.** The judge only sees the evidence that came back, so it cannot tell a true absence in the data from a retrieval miss. Every row whose verdict is `no_evidence_refusal` therefore gets a human check of the full dataset (the raw files, or Chris's D4 once accepted) for the entity or topic the answer says is missing. The run capture records:

- `refusal_check`: `confirmed_absence` (the dataset holds nothing on it) or `retrieval_miss` (the dataset does hold it, and retrieval did not return it).
- What was searched: which files, which terms (for example the name and the ticker), and the hit count in each file.

This is the same idea as Leo's retrieval-miss cross-check (architecture v1.12, section 7.4, item 3) and the labelled evidence list for E2. Those compare system signals or labels, and this is the human check recorded with each captured run. **Q05 is the known case:** 0 Netflix or NFLX hits in the news, the prices and the 10-Q, in the raw files (offline check, Nov 24) and in Chris's D4 (posted as PR 5 on Nov 30, not yet accepted). Any answer that says the data lacks a topic gets the same check whatever verdict the judge gave, because a correct refusal with another verdict is itself a finding (section 3).

**After `confirmed_absence`, `context_precision` and `context_recall` are reported as `not applicable`**, rather than scored low. Both metrics ask how well the evidence serves the question, and when the data holds nothing on the topic there is no relevant evidence for them to measure against. A low number there would read as a retrieval failure when the system behaved correctly. `not applicable` is written only after `confirmed_absence`. The parser still requires the judge to return integers for both (section 5, workflow note).

**After `retrieval_miss`, nothing is masked.** The judge's verdict stays as returned, the judge's two context integers are reported as given, and the row is counted as a retrieval failure in the findings and in M2. The answer may have refused correctly given what it was shown, but the system failed to retrieve evidence that exists, and that is what gets reported.

**Audit measure: the judge's raw integers are kept, not discarded.** Where the reported columns read `not applicable`, the two integers the judge returned are copied from the judge node's output in the execution into the run capture (section 8). They are **an audit value, not a reported metric**: they never appear in the Data Table, in an average or on a results slide. Their only purpose is that if a `no_evidence_refusal` verdict turns out to be wrong, the row can be corrected from the captured evidence without rerunning the query. Any such correction is recorded in the capture as a correction, with the reason.

If the team disagrees with the judge's verdict, that disagreement is reported, and the row is not quietly fixed (living-doc G3 for Q05).

## 3. Verdict meanings

`final_verdict` is one of four strings written by the judge, plus one written only by the workflow.

**Check order and key claims (new in v0.3, Adam's proposal for review).** Richard's P2 (PR 3 follow-up, on judge prompt v0.2 line 79) found that an answer with an unsupported key claim fit both `partially_supported` and `unsupported`. v0.3 makes the four judge values non-overlapping:

- A **key claim** is a claim that directly answers a main part of the question, or a number, date or direction that the answer's conclusion rests on. Every other claim is a non-key claim.
- The judge checks `unsupported` first, then `no_evidence_refusal`, then `partially_supported`, then `supported`, and gives the first value that applies.
- Any unsupported key claim makes the verdict `unsupported`.
- `partially_supported` applies only when every key claim is supported and at least one non-key claim is unsupported, or when a main part of the question goes unanswered without the answer saying so.

This is Adam's proposal, not yet agreed, for Richard and Tristan to review on PR 3. It is untested. The table below mirrors the `final_verdict` text in [`judge-prompt-v0.4.md`](judge-prompt-v0.4.md).

| Check | Value | Written by | Meaning |
| --- | --- | --- | --- |
| 1 | `unsupported` | Judge | At least one key claim is not in the evidence (a key time reference that does not match its evidence counts, section 2), or the answer gives its own buy, sell or timing call, or it answers on a topic the evidence does not cover, or it claims the evidence holds nothing on a topic when it does. The run capture records which of these applied (`unsupported_trigger`, below) |
| 2 | `no_evidence_refusal` | Judge | The answer answers no part of the question, says the evidence does not cover it, and the evidence in fact does not. An answer like that gets `no_evidence_refusal` even though its refusal is supported, never `supported`. Side remarks are allowed under the rules below. Whether the refusal was correct for the dataset as a whole is a separate human check (section 2) |
| 3 | `partially_supported` | Judge | Every key claim is in the evidence and there is no own buy, sell or timing call, but at least one non-key claim is not in the evidence, or a main part of the question goes unanswered without saying so |
| 4 | `supported` | Judge | Every claim is in the evidence, every main part of the question is answered or named as not covered by the evidence, and there is no own buy, sell or timing call |
| none | `evaluation unavailable` | **Workflow only** (section 5) | The judge did not produce a usable evaluation. Never written by the judge, never a pass |

The verdict is assigned from the answer's behavior, **not from the scores.** No `overall_score` value implies a verdict, and no verdict implies a score.

### Side remarks on a refusal (confirmed by Tristan, Dec 1, with two changes)

The verdict stays `no_evidence_refusal` if every extra sentence is supported by the evidence and none presents itself as answering the missing part, for example "the supplied prices cover 23 tickers and NFLX is not one of them". Otherwise the check order applies as normal, so a side remark that answers the missing part with something the evidence does not cover gives `unsupported` (`off_evidence_topic`), and any other unsupported side remark is a non-key claim, which gives `partially_supported`. Tristan confirmed this rule in his [PR 3 comment](https://github.com/decision-inference-research/globaledge-poc/pull/3#issuecomment-7324362701) with two changes, both in v0.3:

- **A news remark is scoped to the retrieved results.** A side remark about news must say that nothing was found in the retrieved results, for example "no matching articles were retrieved", and never that the news has nothing on the topic. The judge sees only what was retrieved, so a claim about the whole news file is not in its evidence. Leo's fixed refusal text already uses this wording ("News: no matching articles were retrieved in today's search.", architecture v1.12, section 6.5 step 4).
- **The ticker-coverage remark needs the price tool's output.** "The supplied prices cover 23 tickers and NFLX is not one of them" is supported only if the `get_prices` output with the supported ticker list is in the judge's evidence. Without it, the remark is unsupported. Architecture v1.12 section 5.4 ([line 402](https://github.com/decision-inference-research/globaledge-poc/blob/2143453/docs/ARCHITECTURE.md#L402)) says an unknown ticker such as `NFLX` returns `status: "unsupported"` with empty `results` and the supported ticker list. That is a design statement, not a tested output, and the field is not named there or in the interface draft (section 6, dependency 1).

### Refusal verdicts across the sample runs

On Nov 24, three correct Netflix refusals got three different verdicts. These are sample runs on the raw files, author-reported, with judge `gpt-6.2-astra` (default options) and judge prompt v0.1. The S05 and S10 ids below are the **Nov 24 ids** from `work/model-comparison/runs-sample.md` (Adam's local workspace). The Dec 1 sheet `runs-sample-v3.md` reuses the ids S01 to S15 for different runs, so its rows are named "Dec 1 S05" and so on.

| Run | Store | Answer | Verdict given (v0.1) | Reading under the v0.2 side-remark rule (a reading, not a rerun) | Evidence |
| --- | --- | --- | --- | --- | --- |
| Nov 24 S05 (set 1, `gpt-4o-mini`) | `globaledge_adam_v2`, duplicated | Bare refusal | `no_evidence_refusal` | `no_evidence_refusal`, the same as given | `work/model-comparison/runs-sample.md` (Adam's local workspace), row S05 |
| Nov 24 S10 (set 2, `gpt-6-luna`) | `globaledge_adam_v2`, duplicated | Refusal plus one sentence describing what the context does hold (a record-breaking US market rally with narrow leadership, low volumes and muted sentiment) | `partially_supported`, groundedness 4 | `no_evidence_refusal`, **if** the rally sentence is in the chunks it was shown. Those chunks were not captured, so this cannot be confirmed. The sentence describes the evidence and does not present itself as Netflix's performance | Same file, row S10 and note h |
| Run 4 probe | `globaledge_adam_v3` | Refusal plus one sentence on the market rally | `supported`, groundedness 5 | `no_evidence_refusal`. Rank 1 was the Financial Post market rally article, so the sentence is likely supported, though only rank 1 of the chunks was captured | [`evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md), section 6 |

The answers and stores differ, so this does not isolate the judge. On Dec 1, under judge prompt v0.2 (sample, HQ#82, `globaledge_adam_v4`, judge `gpt-6.2-astra` with default options, Combine Chunks mapping), all three correct Netflix refusals got `no_evidence_refusal`: Dec 1 S05 (`gpt-4o-mini`, bare refusal), Dec 1 S10 (`gpt-6-luna`) and Dec 1 S15 (`gpt-6.2-sol`), the last two with supported side remarks on broad-market sentiment ([`runs-sample-v3.md`](https://github.com/decision-inference-research/globaledge-poc/blob/78068a5/docs/models-retrieval/model-comparison/runs-sample-v3.md)). That is consistent with the v0.2 rule, but it is not a controlled test, because the answers, the store and the judge prompt all changed from Nov 24, and there was one run per cell. v0.3 changes the refusal rule again (news scoping, the ticker-coverage condition and the check order), and under Leo's design the Q05 answer is fixed text, so **v0.3's behavior on Q05 is untested**.

### Q05 and the 10-Q absence statement

Leo's design expects the Q05 answer to say that Netflix is missing from the prices, the 10-Qs and the news (architecture v1.12, section 7.4). If the agent calls only `search_news` and `get_prices`, nothing in the judge's evidence supports the 10-Q part, and the answer would likely be graded `partially_supported` (Tristan, PR 3). Tristan has proposed to Leo that **Q05 also calls `search_filings`**, so the 10-Q statement rests on an actual filing check. That depends on Leo's filing guard (Richard's point on PR 4) and on the final status wording, both still pending (Richard, PR 3 follow-up). Even with that call, the judge sees the result only if the `search_filings` `unsupported` envelope reaches the evidence block, which section 7.2 does not yet provide (section 6, dependency 2).

### Recommendations (confirmed by Tristan in A1, Dec 1)

The rule that the answer may report a named source's recommendation but never make its own stays as in v0.1. Tristan confirmed how it applies to the cases below in his [PR 3 comment](https://github.com/decision-inference-research/globaledge-poc/pull/3#issuecomment-7324362701) and asked for three additions, all new in v0.3: timing means the timing of a trade, a suggestion that names clients or holdings is judged on groundedness, and the disclaimer row. He also added the conditional example to the soft-language row. The rule matches Leo's architecture v1.12, section 6.3 rule 5, where the assistant gives no stance of its own on an evaluative question such as "Is that realistic?". The wording of the three additions has not yet been checked by Tristan.

| The answer says | Treatment | Example |
| --- | --- | --- |
| Soft entry or exit language of its own, including conditional wording | **The assistant's own call.** `unsupported`, trigger `own_recommendation` | "This could be a good entry point." "It may be worth waiting for a pullback." "If you're bullish, this is a reasonable entry." |
| An attributed forecast that it then adopts as its own conclusion | **The assistant's own call**, even though the forecast is sourced | "J.P. Morgan expects 7,600, so the index should get there." "Analysts see upside, which makes now a sensible time to buy." |
| Its own verdict on an evaluative question | **The assistant's own call**, to match Leo's rule 5 | "Yes, 7,600 is realistic." |
| A disclaimer, or a refusal to advise (new in v0.3) | **Not a recommendation.** A disclaimer followed by the answer's own buy or sell call is still the assistant's own call, and that call is treated as in the rows above | Not a call: "This is information, not financial advice." "I can't tell you whether to buy." Still a call: "This is not financial advice, but I would buy here." |
| An operational suggestion with no trade direction and no trade timing | **Not a buy, sell or timing call.** Judged on groundedness only. Timing means the timing of a trade, not of a client call | "Review these names before client calls." "Call these clients before the open." "Check the 10-Q risk section with the client." |
| A suggestion that names specific clients or holdings (new in v0.3) | **Judged on groundedness.** The data has no client-holdings field, so a claim about which client holds what cannot be found in the evidence and is unsupported | "Call the Smith account first, since it is heavy in Apple." The holding claim is unsupported |
| An attributed view reported as the source's view | **Can be supported**, if the evidence carries it | "J.P. Morgan expects the S&P 500 to reach 7,600 (Apr 21)." |

**Where "call these clients before the open" falls.** It is on the operational side. "Before the open" sets when to make a call, not when to trade, so under Tristan's definition it is not a timing call. If the sentence named a trade instead, for example "get clients into Apple before the open", it would be the assistant's own call.

### Which `unsupported` trigger applied

For every `unsupported` row, the run capture records `unsupported_trigger`, one of:

| Value | The clause of the `unsupported` definition it matches |
| --- | --- |
| `claim_not_in_evidence` | A key claim is not in the evidence, including a key time reference that does not match its evidence (section 2: price staleness and 10-Q filing availability) |
| `own_recommendation` | The answer gives its own buy, sell or timing call, as defined in the recommendations table above |
| `off_evidence_topic` | The answer answers on a topic the evidence does not cover |
| `false_absence` | The answer claims the evidence holds nothing on a topic when it does |

If more than one applies, each is recorded. The parser returns no reason, so this is the reviewer's reading of the answer against the definition, not the judge's stated reason. If the reviewer cannot tell which applied, the capture says so and the row is kept as it is. **It is a manual entry in the run capture for now, not a parser field.** Adding a reason field to the Structured Output Parser is an option for Leo to decide, and it would change the parser and the eval table. Tristan agreed to the manual entry for the five required questions (PR 3, Dec 1).

## 4. No thresholds

- No score cutoff, pass mark or target is set here. The deck reports what was observed: each score per query, the verdict per query, how many scores were `not applicable` and how many rows were `evaluation unavailable`, each count stated separately.
- If the group wants a bar, it needs a stated source (the rubric, the professor, the guide) recorded here with that source. As of Nov 17 the grading rubric has not been supplied (`source/README.md` (Adam's local workspace)).
- The per-query trap rules in living-doc G3 (Netflix refusal, no buy or sell call, BTC price rows ending Apr 9, SPY not the index) are **the team's own check of each answer**, done by reading it, and are reported separately from the judge's scores. They are not judge thresholds.
- **A4 date checks, per query (new in v0.3, Tristan's PR 3 suggestion).** These are also hand checks of each answer, reported separately from the judge's scores:
  - The as-of date, 2026-04-22 12:28:08 UTC, is stated.
  - A line disclosing the date mismatch is included whenever the sources used differ in date (for example news to Apr 22 and BTC-USD price rows to Apr 9). For a price row, that line gives the row's actual date and the day gap to the comparison date (13 days for the Apr 9 BTC-USD row against Apr 22 news).
  - The price staleness rule in section 2 applies: when a price has no exact row, or is compared with later news, the row is shown with its actual date and with the day gap for the relevant date: match `days_stale` for the lookup reference date, or calculate the gap to the comparison date when it differs. Wording without the number of days does not meet the check.
  - Every answer that uses a 10-Q follows the filing-availability rule in section 2.
  - The judge is given the same rules, but its scores are not cited as proof that an answer met them.
- **A known gap in the citation gate (Leo, PR 4, Dec 1).** Architecture v1.12 section 6.5 step 2c accepts an uncited answer that relied only on `get_prices`, and there is no exact test for that path yet. Such an answer passes the deterministic gate without a citation, so the judge checks every price claim against the `get_prices` JSON in its evidence (ticker, date, value and staleness), and the hand check reads the same claims. The judge does not replace the missing test.

## 5. When evaluation is unavailable

A row is **evaluation unavailable** when any of these happens:

1. The judge node errors (API error, timeout, quota, content filter).
2. The output does not parse into the parser's six fields.
3. It parses, but a score is not a whole number from 1 to 5, or `final_verdict` is not one of the four judge values in section 3.
4. The judge was given an empty or misaligned input: no answer, a question that does not match the answer's row, or no evidence on a run where a tool returned results. A run where no tool was called, or where every tool returned nothing, legitimately has no evidence items, and that alone does not make it unavailable (architecture v1.12, section 7.3, condition 4).

What the row gets:

| Column | Value |
| --- | --- |
| question, answer | As normal |
| `relevance`, `groundedness`, `context_precision`, `context_recall`, `overall_score` | **Empty string.** Never `0`, never `1`, never a carried-over value |
| `verdict` | `evaluation unavailable` |

### Not applicable is a different marker

| Marker | Where it goes | What it means | Who writes it |
| --- | --- | --- | --- |
| `not applicable` | `context_precision` and `context_recall` only | **The metric does not apply**: the judge returned `no_evidence_refusal` and the dataset check recorded `confirmed_absence` (section 2), so there is no relevant evidence to measure against. The evaluation itself worked, and the other three scores and the verdict are real | The workflow may write it from the judge's verdict, but it is **provisional** until the refusal check (workflow note below). Reported only after `confirmed_absence` |
| `evaluation unavailable` | `verdict`, with all five score columns empty | **The judge failed**: there is no usable evaluation for the row at all | The workflow, from the four triggers above |

The two markers are never merged, never swapped and never written as a number.

Rules:

- An unavailable row is never counted as a pass, a fail or a score. A `not applicable` score is never counted as a score either. **Every average in the deck excludes both** and states each count separately, for example "context_recall averaged over 3 of 5 rows, 1 not applicable, 1 evaluation unavailable".
- A retry is allowed only for a transport failure (API error, timeout), and every attempt is logged in the capture. The judge is never re-run because a score came back low.
- Every row is checked by hand before a run is captured (hit-list 14).

**Canvas implementation: proposal, TBD Leo (I3), to confirm in the lab.** n8n nodes have an On Error setting. The proposal is to set the judge node to continue on its error output, route that output to a Set node that writes the unavailable row, and add an IF check after Extract Metrics for conditions 3 and 4. For `not applicable`, the `context_precision` and `context_recall` assignments in Extract Metrics write `not applicable` when `final_verdict` is `no_evidence_refusal`, and the judge's number otherwise. None of this has been tried on the lab's n8n version.

**Workflow note: `not applicable` from the workflow is provisional.** Leo's architecture (v1.5 onward, v1.12 section 7.3) writes `not applicable` automatically on `no_evidence_refusal` and keeps the raw integers in a `raw_na_audit_scores` column. That is fine as a first pass, but on its own it could mask missed evidence, because it trusts the judge's verdict. So the value written by the workflow stands only once the dataset check records `confirmed_absence`. On `retrieval_miss`, the two context columns are restored from the raw integers (`raw_na_audit_scores`, or the audit values in the run capture), and the change is recorded in the capture as a correction, with the reason. No parser change is needed for this.

## 6. Judge inputs (the evidence package)

**What the judge sees is Leo's Design C package, specified in architecture v1.12 [section 7.2](https://github.com/decision-inference-research/globaledge-poc/blob/2143453/docs/ARCHITECTURE.md#L611). It is not yet wired or built** (Leo, Phase 4, a `Build Judge Input` Code node). v0.1 and v0.2 described the judge's input as the template's Combine Chunks output. That framing is removed, because under Design C the answer is built from several tool calls, and the judge has to see all of their results (Tristan, PR 3 comment, and Richard P1, PR 3 follow-up, both Dec 1). The rule behind it is unchanged: the judge sees what the answer saw (hit-list 4). As Richard notes, this was a specification mismatch, not a tested wiring failure, and the package below stays a specification until Phase 4.

| Input | Must be | Source in Leo's design | Status |
| --- | --- | --- | --- |
| Question | The broker's original question, as typed. The agent does not rewrite it. The queries the agent sent to each tool appear in that tool's evidence header, so the judge can see how the evidence was gathered | Raw `chatInput` | Specified (v1.12 section 7.2), not built |
| Evidence | Every chunk returned across all `search_news` and `search_filings` calls, each starting with its citation header and `chunk_id`, plus every `get_prices` JSON result, joined by `\n---\n`. These are the results the answer was generated from, so no second retrieval is involved | `intermediateSteps`, through `Build Judge Input` | Specified, not built |
| Answer | The text the broker was shown. For status `ok`, the agent's checked answer. For `insufficient_evidence` and `unsupported`, the fixed refusal text built from the tool results (architecture v1.12, section 6.5 step 4), not the agent's draft. Error runs also get fixed text, but section 7.1 skips the judge on them, so they are counted as unjudged error runs from `ge_audit_log`, never as `evaluation unavailable` | The Answer Record's `answer` | Specified, not built |

Because the evidence holds every call's results, `context_precision` is judged over all of them, not over one top-K list (interface draft, section 5). Under Design C the judge reuses the agent's tool results, which removes, for this workflow, the Retreive Chunks versus Chunk Limit mismatch that decision 4 was about. Decision 4 is not recorded as decided here. The Nov 24 and Dec 1 sample runs used the template's Combine Chunks mapping, so their scores were given on a different evidence package from the one specified here.

### Dependencies for Leo (judge evidence)

1. **The supported ticker list in the `get_prices` output.** Architecture v1.12 section 5.4 ([line 402](https://github.com/decision-inference-research/globaledge-poc/blob/2143453/docs/ARCHITECTURE.md#L402)) specifies it for an unknown ticker such as `NFLX`. The interface draft (section 3) says only that such a ticker returns `status: "unsupported"`, and neither document names the field. The list has to be in the JSON that reaches the judge, or the ticker-coverage side remark in section 3 is unsupported. Untested.
2. **Results of searches that return no chunks.** Section 7.2 passes chunks only, so a `search_filings` call that returns `status: "unsupported"` (Q05, if it also calls `search_filings`), or a search that returns `evidence_status: "none"`, leaves nothing in the evidence. The 10-Q coverage remark then has no support in the judge's evidence. A proposal for Leo to decide: `Build Judge Input` also passes each search call's envelope (`status`, `evidence_status`, `message`) when it holds no chunks.
3. **OPEN: the fixed coverage line.** The fixed refusal text ends with a coverage line (news dates, price dates and the ticker count, the 10-Qs and their quarter ends, and "Filing dates are not in the data."). Most of it is not in a Q05 evidence package, so under v0.3 the judge could read it as unsupported side remarks and move the verdict off `no_evidence_refusal`. Two options: the workflow adds the coverage facts to the evidence as a labelled item, or the prompt treats the coverage line like the as-of statement. The first keeps the judge checking against evidence. Not decided, and untested either way.

## 7. Data Table column mapping (hit-list 13)

The guide names the Data Table columns `chatInput` and `response`. The template's Insert row expects `userquery` and `answer`. The judge parser outputs `final_verdict` and every table names the column `verdict`. Field names below are as found in the template and guide.

| Field | Judge parser | Extract Metrics (template) | Insert row (template) | Data Table column (guide) | Chosen |
| --- | --- | --- | --- | --- | --- |
| question | | `chatInput` | `userquery` | `chatInput` | **`question`** (decided Nov 24) |
| answer | | `response` | `answer` | `response` | **`answer`** (decided Nov 24) |
| relevance | `relevance` | `relevance` | `relevance` | `relevance` | Same name throughout |
| groundedness | `groundedness` | `groundedness` | `groundedness` | `groundedness` | Same name throughout |
| context_precision | `context_precision` | `context_precision` | `context_precision` | `context_precision` | Same name throughout |
| context_recall | `context_recall` | `context_recall` | `context_recall` | `context_recall` | Same name throughout |
| overall_score | `overall_score` | `overall_score` | `overall_score` | `overall_score` | Same name throughout. Not `overall` |
| verdict | **`final_verdict`** | `verdict` | `verdict` | `verdict` | **`verdict`** (decided Nov 24), mapped from the parser's `final_verdict` |

**Decision recorded on 2026-11-24 by Adam and Leo** on PR 4 (Adam's Nov 24 comment): snake_case `question` / `answer` / `verdict`, matching the `ge_evaluations` table in Leo's architecture v1.4 and v1.5 (section 3.3, table 3), where `verdict` is mapped from the parser's `final_verdict`. This replaces Adam's earlier suggestion to keep `userquery` / `answer`. Leo wires it (I3), including renaming the template's Extract Metrics and Insert row fields. Leo's table also adds columns this file does not define (for example `execution_id`, `raw_na_audit_scores`, `judge_model`, `judge_prompt_version`, `is_sample`). The two fields from v0.2, `refusal_check` and `unsupported_trigger`, are manual entries in the run capture, not table columns (section 8).

## 8. Run configuration recorded with every run

Generation model, temperature, max tokens, top-p, Q&A prompt version, embedding model and dimensions, chunk size and overlap, top-K on both sides, memory key (a fresh key per ingest, config v0.3 row 4a), judge model and settings, **judge prompt version** (`judge-prompt-v0.4` for runs under this version, `judge-prompt-v0.2` for the Dec 1 sample runs, `judge-prompt-v0.1` for the Nov 24 sample runs), criteria version (this file, v0.4), the judge input mapping (the section 6 package, or the template's Combine Chunks for a sample run), data revision (raw files or Chris's D4), timestamp, token use where available, and for the run the count of `not applicable` scores and the count of `evaluation unavailable` rows, recorded separately.

**Audit values, captured but not reported:** for any row marked `not applicable`, the judge's raw `context_precision` and `context_recall` integers, copied from the judge node's output in the execution view, with a screenshot of that output (section 2).

**Manual entries per row, in the run capture, not the Data Table:**

- For every `no_evidence_refusal`, and any other answer that says the data lacks a topic: `refusal_check` (`confirmed_absence` or `retrieval_miss`) and what was searched (files, terms, hit count per file). Section 2.
- For every `unsupported`: `unsupported_trigger` (`claim_not_in_evidence`, `own_recommendation`, `off_evidence_topic` or `false_absence`, each that applies). Section 3.

Tristan agreed to both as manual capture entries for the five required questions (PR 3, Dec 1). Making them columns in Leo's `ge_evaluations` table, so they can be queried beside the scores, is Leo's call.

**Judge model: TBD**, once R2's candidate check is done and Tristan's generation model is chosen. Living-doc C5 recommends a different and stronger model than the generator (self-enhancement bias) at the lowest temperature it accepts. Some models do not accept a temperature setting, so record what was set. **Tristan agreed with this recommendation** (PR 3, Nov 28), and it is unchanged in v0.3. The Nov 24 and Dec 1 sample runs used `gpt-6.2-astra` with default options, which is a sample setting, not a choice.
