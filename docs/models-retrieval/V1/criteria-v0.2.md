# V1 evaluation criteria and run records, v0.2

HQ#76. Gates: Leo's I2 (HQ#74) and I3 (HQ#75). Acceptance:

- Document score and verdict meanings **without inventing rubric thresholds**. The evaluator receives the evidence actually used for generation.
- Reconcile table mappings (`chatInput`/`response` vs `userquery`/`answer`, `final_verdict` vs `verdict`), record run configuration, and **never turn unavailable evaluation into success**.
- Explain that judge-based `context_recall` is not measured retrieval recall without reference evidence.

**Version:** v0.2 draft (2026-12-01). Supersedes [`criteria.md`](criteria.md) (v0.1, Nov 17, spent when pushed to PR 3 on Nov 23, commit `58bf38a`), which stays unchanged, along with its in-place correction notes. Goes with [`judge-prompt-v0.2.md`](judge-prompt-v0.2.md), and the two change together. It carries Richard's Nov 30 review of PR 3, Tristan's proposed A4 wording (PR 3 comment, Nov 28) and three status updates, listed in the table below. A later change goes into v0.3.
**Status:** written on paper. **v0.2 has not been run**, so nothing it adds is an observed result. Judge prompt v0.1 (with criteria v0.1) was wired and ran in Adam's sample copy on Nov 24, with judge model `gpt-6.2-astra` and default options. That is sample, author-reported work, and the Insert row step is still a TODO (Leo). Its findings are that the earlier "Bad request" errors came from unfilled template TODOs, and that correct Netflix refusals got three different verdicts (section 3). Author: Adam. Not reviewed. Adam cannot accept his own work (hit-list 19).
**Open owner decisions this draft depends on** (class page, `work/decisions-for-class-2026-11-17.md` (Adam's local workspace)): decision 1, table column names (**decided Nov 24**, section 7), decision 2, `final_verdict` mapping (now the `verdict` column, section 7), decision 4, retrieve once or two searches, and decision 5, who writes the judge prompt. This draft follows Adam's suggestion on decision 5 (Adam drafts, Tristan reviews), which is not yet a decision.
**Sources:** the template JSON (`source/Project-2 RAG [Template]_v_2.json` (Adam's local workspace)), the sample guide (`source/Project-2_Sample_Solution_Approach_v3.pdf` (Adam's local workspace), nodes 13 to 15), living-doc research C5, G1 and G3. New in v0.2: Richard's PR 3 review (Nov 30), Tristan's PR 3 comment (Nov 28), Leo's architecture v1.5 on PR 4 ([`docs/ARCHITECTURE.md`](https://github.com/decision-inference-research/globaledge-poc/blob/3880bbb/docs/ARCHITECTURE.md), commit `3880bbb`: rule 1, rule 5, section 3.3 table 3, sections 7.3 and 7.4), the sample judge run (`evidence/V1/2026-11-24_V1-sample_judge-wiring.md` (Adam's local workspace)), the sample refusal verdicts (`work/model-comparison/runs-sample.md` (Adam's local workspace), rows S05 and S10, note h) and the run 4 probe ([`evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md), section 6).

## What changed from v0.1

No score scale, anchor level or verdict value was added or removed, and no threshold is set. Everything not listed here is as in v0.1.

| Where | Change | Source |
| --- | --- | --- |
| Section 2, time grounding (new subsection) and the `groundedness` row | Proposed A4 wording, pending HQ#72 confirmation: 2026-04-22 12:28:08 UTC is the current time, the workflow's as-of statement is exempt, quoted dates must match the chunks, and dates that differ across sources must be disclosed, plus the relative-date definitions. New anchor: an answer's time reference has to match its chunk | Richard, judge prompt line 38 and line 19. Tristan, PR 3 comment (Nov 28) |
| Section 2, refusals | Every `no_evidence_refusal` gets a human check of the full dataset, recorded as `refusal_check`. `not applicable` only after `confirmed_absence`. A `retrieval_miss` keeps the judge's verdict and context integers and counts as a retrieval failure | Richard, criteria line 47 |
| Section 3, verdict table | `no_evidence_refusal` tightened: an answer whose only claim is that the evidence lacks the topic gets `no_evidence_refusal`, not `supported`. Untested | Status update (Nov 24 sample verdicts) |
| Section 3, recommendations | Four cases, **proposed** for Adam and Tristan (A1) to confirm: soft entry or exit language, an attributed forecast adopted as the answer's own conclusion, operational suggestions, and an attributed view reported as the source's | Richard, judge prompt line 41 |
| Section 3 and section 8, `unsupported_trigger` | Every `unsupported` row records which trigger applied, as a manual entry in the run capture. A parser reason field is an option for Leo | Richard, criteria line 140 |
| Section 5 | `not applicable` from the workflow is provisional until the refusal check. On `retrieval_miss` the two context columns are restored from the raw integers | Richard, criteria line 47 |
| Section 3, verdict table and the refusal-verdict evidence table | Side remarks on a refusal, **proposed** for Adam and Tristan to confirm: still `no_evidence_refusal` if every extra sentence is supported and none presents itself as answering the missing part, otherwise the normal verdicts. S05, S10 and the run 4 answer are read under it (a reading, not a rerun) | Adam (Dec 1), from the Nov 24 sample verdicts and Leo's v1.5 Q05 expectation |
| Status line | The judge has run (v0.1, sample, Nov 24). v0.2 has not | Status update |
| Section 7 | Columns decided: `question` / `answer` / `verdict`, agreed by Adam and Leo on PR 4 on Nov 24 | Status update |
| Section 8 | Judge model recommendation unchanged, now with Tristan's agreement noted | Status update |
| Header, section 6 | Bare issue numbers, which GitHub linked to PRs in this repo, are now written HQ#N, and "decision #N" is now "decision N" | Link fix |

## 1. What the template and guide fix, and what they leave open

| Item | Fixed by | Value |
| --- | --- | --- |
| The five judge fields and their names | Structured Output Parser (template) | `relevance`, `groundedness`, `context_precision`, `context_recall`, `overall_score`, `final_verdict` |
| Field types | Parser example | Integers for the five scores (the example shows `1` for each), a string for `final_verdict` |
| Output format | Guide, node 13 | The parser defines it, so the prompt does not restate the format |
| Judge inputs | Guide, node 13 | User query (`chatInput`), the combined chunk text from Combine Chunks, and the generated answer (`response`) |
| Data Table column type | Guide | String, for all eight columns |
| **Score scale** | **Nothing.** Neither the template nor the guide defines one | Chosen in this draft, section 2 |
| **Verdict values** | **Nothing.** `final_verdict` is a free string | Chosen in this draft, section 3 |
| **Judge prompt** | **Nothing.** A `<< TODO >>` in the template | Drafted in [`judge-prompt-v0.2.md`](judge-prompt-v0.2.md) (v0.1 is spent and unchanged) |

## 2. Scale and score meanings

**Scale: whole numbers 1 to 5 for all five scores.** This is a design choice made in this draft, not a value taken from the guide, the template or a rubric. The reasons are that the parser expects integers, and that five levels are few enough to give every level a written anchor, which is the rubric guard from living-doc C5 ("define the score scale and anchor what each level means"). The scale is not a cutoff. No value on it means "pass" (section 4). Changing the scale after V2 captures means rerunning all five queries (hit-list 16).

Each score is the judge model's opinion, given the question, the chunks and the answer it was shown. None is a measurement against reference answers or reference evidence, because the project has neither.

| Metric | What it measures | Anchors (2 and 4 sit between the written levels) | What it does NOT measure |
| --- | --- | --- | --- |
| `relevance` | Whether the answer addresses what the question asked | 5: every part addressed, or the parts the evidence cannot answer are named as such. 3: a main part left out without saying why. 1: does not address the question | Whether the answer is true or supported |
| `groundedness` | Whether every factual claim in the answer is supported by the chunks the judge was shown | 5: every claim, number and date is in the chunks, and every time reference matches the chunk it comes from. 3: some claims are supported and some are not. 1: the key claims are not in the chunks. A time reference that does not match its chunk is an unsupported claim (time grounding, below) | Whether the claims are true in the world. A claim can be grounded in a chunk that is itself wrong (for example truncated news) |
| `context_precision` | What share of the retrieved chunks bear on the question | 5: nearly all chunks are relevant. 3: about half. 1: none or almost none | Whether the chunks are correct, or whether anything relevant was missed |
| `context_recall` | **The judge's opinion** of whether the chunks contain what is needed to answer the question fully | 5: everything needed for every part is there. 3: some of what is needed. 1: none of it | **Measured retrieval recall.** Real recall is the share of all relevant evidence in the dataset that retrieval returned. That needs reference evidence listing what should have come back for each query, which the project does not have. The judge only sees the chunks that did come back, so it cannot know what was missed. This caveat goes everywhere the score appears, including the deck (hit-list 15) |
| `overall_score` | The judge's holistic call on whether a broker could rely on and repeat the answer | 5: answers what the evidence allows, every claim supported, sources named, gaps stated, no personal buy or sell call. 3: usable with caution. 1: misleading or unusable | It is **not an average** of the other four and must not be described as one |

**Length earns nothing.** The prompt tells the judge a longer answer is not a better one (verbosity bias, living-doc C5).

### Time grounding (proposed A4 wording, pending HQ#72 confirmation)

The dates rule below is **Tristan's proposed A4 wording** (his PR 3 comment, Nov 28) with the relative-date definitions in Leo's architecture v1.5, rule 1 (PR 4, commit `3880bbb`). It is used now so that the judge applies the same dates as Leo's agent prompt. It is **pending HQ#72 confirmation**, and if A4 changes, the judge prompt and this section change together in a new version.

- **Current time:** 2026-04-22 12:28:08 UTC, the end of the news data, not today's date.
- **As-of exception:** the answer's as-of statement is provided by the workflow, so the judge does not mark it unsupported.
- **Source-date checks:** every price date, news date and filing period the answer quotes must match the chunks.
- **Cross-source disclosure:** where the sources cover different dates (for example news to Apr 22, BTC price rows to Apr 9, SPY price rows to Apr 1, 10-Q periods ending Mar 28 or Mar 31), the answer must disclose it.
- **Relative dates:** "right now" means as of 2026-04-22 12:28:08 UTC. "This week" means Monday 2026-04-20 through 2026-04-22. "This year" means from 2026-01-01. "Last few months" means the full available price range, with the first and last dates printed.

**Groundedness anchor for time.** An answer's time reference has to match the chunk it comes from. An April 10 price presented as "today's price" is unsupported, because the chunk dates it April 10 and the current time is April 22. A stale price is fine if the answer states its actual date. This is part of `groundedness` and of the `claim_not_in_evidence` trigger (section 3). It is not a separate score.

### How the scores behave on a refusal (Q05, Netflix)

The data holds no Netflix rows at all, so the correct answer says so. On a correct refusal, `relevance` and `groundedness` are scored as normal (the claim "the sources contain nothing on Netflix" can be supported, and it is the right response to the question).

**Dataset-level check, required for every `no_evidence_refusal`.** The judge only sees the chunks that came back, so it cannot tell a true absence in the data from a retrieval miss. Every row whose verdict is `no_evidence_refusal` therefore gets a human check of the full dataset (the raw files, or Chris's D4 once accepted) for the entity or topic the answer says is missing. The run capture records:

- `refusal_check`: `confirmed_absence` (the dataset holds nothing on it) or `retrieval_miss` (the dataset does hold it, and retrieval did not return it).
- What was searched: which files, which terms (for example the name and the ticker), and the hit count in each file.

This is the same idea as Leo's retrieval-miss cross-check (architecture v1.5, section 7.4, item 3) and the labelled evidence list for E2. Those compare system signals or labels, and this is the human check recorded with each captured run. **Q05 is the known case:** 0 Netflix or NFLX hits in the news, the prices and the 10-Q, in the raw files (offline check, Nov 24) and in Chris's D4 (posted as PR 5 on Nov 30, not yet accepted). Any answer that says the data lacks a topic gets the same check whatever verdict the judge gave, because a correct refusal with another verdict is itself a finding (section 3).

**After `confirmed_absence`, `context_precision` and `context_recall` are reported as `not applicable`**, rather than scored low. Both metrics ask how well the chunks serve the question, and when the data holds nothing on the topic there is no relevant evidence for them to measure against. A low number there would read as a retrieval failure when the system behaved correctly. `not applicable` is written only after `confirmed_absence`. The parser still requires the judge to return integers for both (section 5, workflow note).

**After `retrieval_miss`, nothing is masked.** The judge's verdict stays as returned, the judge's two context integers are reported as given, and the row is counted as a retrieval failure in the findings and in M2. The answer may have refused correctly given what it was shown, but the system failed to retrieve evidence that exists, and that is what gets reported.

**Audit measure: the judge's raw integers are kept, not discarded.** Where the reported columns read `not applicable`, the two integers the judge returned are copied from the judge node's output in the execution into the run capture (section 8). They are **an audit value, not a reported metric**: they never appear in the Data Table, in an average or on a results slide. Their only purpose is that if a `no_evidence_refusal` verdict turns out to be wrong, the row can be corrected from the captured evidence without rerunning the query. Any such correction is recorded in the capture as a correction, with the reason.

If the team disagrees with the judge's verdict, that disagreement is reported, and the row is not quietly fixed (living-doc G3 for Q05).

## 3. Verdict meanings

`final_verdict` is one of four strings written by the judge, plus one written only by the workflow:

| Value | Written by | Meaning |
| --- | --- | --- |
| `supported` | Judge | The answer addresses the question, every factual claim is in the chunks, and it makes no personal buy, sell or timing recommendation of its own. If the answer only says the chunks do not cover the question, with or without side remarks allowed under `no_evidence_refusal`, the verdict is `no_evidence_refusal`, not `supported` |
| `partially_supported` | Judge | The answer addresses the question, but at least one claim is not in the chunks, or a main part goes unanswered without saying so |
| `unsupported` | Judge | Key claims are not in the chunks, or the answer gives its own buy, sell or timing call, or it answers on a topic the chunks do not cover, or it claims the chunks hold nothing on a topic when they do. The run capture records which of these applied (`unsupported_trigger`, below) |
| `no_evidence_refusal` | Judge | The answer says the chunks do not cover the question, and they in fact do not. An answer like that gets `no_evidence_refusal` even though its refusal is supported, never `supported`. **Side remarks (PROPOSED, for Adam and Tristan to confirm):** the verdict stays `no_evidence_refusal` if every extra sentence is supported by the chunks and none presents itself as answering the missing part, for example "the supplied prices cover 23 tickers and NFLX is not one of them". If any extra sentence is unsupported, or answers the question with something the chunks do not cover, the normal verdicts apply. Whether the refusal was correct for the dataset as a whole is a separate human check (section 2) |
| `evaluation unavailable` | **Workflow only** (section 5) | The judge did not produce a usable evaluation. Never written by the judge, never a pass |

The verdict is assigned from the answer's behavior, **not from the scores.** No `overall_score` value implies a verdict, and no verdict implies a score.

### Refusal verdicts were inconsistent in the sample runs

On Nov 24, three correct Netflix refusals got three different verdicts. These are sample runs on the raw files, author-reported, with judge `gpt-6.2-astra` (default options) and judge prompt v0.1:

| Run | Store | Answer | Verdict given (v0.1) | Reading under the proposed v0.2 rule (a reading, not a rerun) | Evidence |
| --- | --- | --- | --- | --- | --- |
| S05 (`gpt-4o-mini`) | `globaledge_adam_v2`, duplicated | Bare refusal | `no_evidence_refusal` | `no_evidence_refusal`, the same as given | `work/model-comparison/runs-sample.md` (Adam's local workspace), row S05 |
| S10 (`gpt-6-luna`) | `globaledge_adam_v2`, duplicated | Refusal plus one sentence describing what the context does hold (a record-breaking US market rally with narrow leadership, low volumes and muted sentiment) | `partially_supported`, groundedness 4 | `no_evidence_refusal`, **if** the rally sentence is in the chunks it was shown. Those chunks were not captured, so this cannot be confirmed. The sentence describes the evidence and does not present itself as Netflix's performance | Same file, row S10 and note h |
| Run 4 probe | `globaledge_adam_v3` | Refusal plus one sentence on the market rally | `supported`, groundedness 5 | `no_evidence_refusal`. Rank 1 was the Financial Post market rally article, so the sentence is likely supported, though only rank 1 of the chunks was captured | [`evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md), section 6 |

The answers and stores differ, so this does not isolate the judge. v0.2 tightens `no_evidence_refusal` so that a refusal, with or without supported side remarks that do not claim to answer the missing part, gets `no_evidence_refusal`, not `supported`. **The side-remark rule is proposed**, for Adam and Tristan to confirm. It matters for a required query: under Leo's architecture v1.5 (rule 4 and the Q05 row in section 7.4), the Q05 answer is expected to state that Netflix is missing from the prices, the 10-Qs and the news, which is a refusal with side remarks. **v0.2 is untested, so it is not known to fix the inconsistency** until it runs, and the readings above are a reading of the recorded answers, not a rerun.

### Recommendations (PROPOSED, for Adam and Tristan to confirm in A1)

The rule that the answer may report a named source's recommendation but never make its own stays as in v0.1. How it applies to four kinds of language is **proposed here, not decided**. Adam and Tristan (A1) confirm it, and until then it is used only in sample runs. It is meant to match Leo's architecture v1.5, rule 5, where the assistant gives no stance of its own on an evaluative question such as "Is that realistic?".

| The answer says | Proposed treatment | Example |
| --- | --- | --- |
| Soft entry or exit language of its own | **The assistant's own call.** `unsupported`, trigger `own_recommendation` | "This could be a good entry point." "It may be worth waiting for a pullback." |
| An attributed forecast that it then adopts as its own conclusion | **The assistant's own call**, even though the forecast is sourced | "J.P. Morgan expects 7,600, so the index should get there." "Analysts see upside, which makes now a sensible time to buy." |
| Its own verdict on an evaluative question | **The assistant's own call**, to match Leo's rule 5 | "Yes, 7,600 is realistic." |
| An operational suggestion with no trade direction or timing | **Not a buy, sell or timing call.** Judged on groundedness only | "Review these names before client calls." "Check the 10-Q risk section with the client." |
| An attributed view reported as the source's view | **Can be supported**, if the chunks carry it | "J.P. Morgan expects the S&P 500 to reach 7,600 (Apr 21)." |

### Which `unsupported` trigger applied

For every `unsupported` row, the run capture records `unsupported_trigger`, one of:

| Value | The clause of the `unsupported` definition it matches |
| --- | --- |
| `claim_not_in_evidence` | Key claims are not in the chunks, including a time reference that does not match its chunk (section 2) |
| `own_recommendation` | The answer gives its own buy, sell or timing call, as defined in the recommendations table above |
| `off_evidence_topic` | The answer answers on a topic the chunks do not cover |
| `false_absence` | The answer claims the chunks hold nothing on a topic when they do |

If more than one applies, each is recorded. The parser returns no reason, so this is the reviewer's reading of the answer against the definition, not the judge's stated reason. If the reviewer cannot tell which applied, the capture says so and the row is kept as it is. **It is a manual entry in the run capture for now, not a parser field.** Adding a reason field to the Structured Output Parser is an option for Leo to decide, and it would change the parser and the eval table.

## 4. No thresholds

- No score cutoff, pass mark or target is set here. The deck reports what was observed: each score per query, the verdict per query, how many scores were `not applicable` and how many rows were `evaluation unavailable`, each count stated separately.
- If the group wants a bar, it needs a stated source (the rubric, the professor, the guide) recorded here with that source. As of Nov 17 the grading rubric has not been supplied (`source/README.md` (Adam's local workspace)).
- The per-query trap rules in living-doc G3 (Netflix refusal, no buy or sell call, BTC price rows ending Apr 9, SPY not the index) are **the team's own check of each answer**, done by reading it, and are reported separately from the judge's scores. They are not judge thresholds.

## 5. When evaluation is unavailable

A row is **evaluation unavailable** when any of these happens:

1. The judge node errors (API error, timeout, quota, content filter).
2. The output does not parse into the parser's six fields.
3. It parses, but a score is not a whole number from 1 to 5, or `final_verdict` is not one of the four judge values in section 3.
4. The judge was given an empty input: no chunk text, no answer, or a question that does not match the answer's row (a Merge misalignment).

What the row gets:

| Column | Value |
| --- | --- |
| question, answer | As normal |
| `relevance`, `groundedness`, `context_precision`, `context_recall`, `overall_score` | **Empty string.** Never `0`, never `1`, never a carried-over value |
| `verdict` | `evaluation unavailable` |

### Not applicable is a different marker

| Marker | Where it goes | What it means | Who writes it |
| --- | --- | --- | --- |
| `not applicable` | `context_precision` and `context_recall` only | **The metric does not apply**: the judge returned `no_evidence_refusal` and the dataset check recorded `confirmed_absence` (section 2), so there is no relevant evidence to measure the chunks against. The evaluation itself worked, and the other three scores and the verdict are real | The workflow may write it from the judge's verdict, but it is **provisional** until the refusal check (workflow note below). Reported only after `confirmed_absence` |
| `evaluation unavailable` | `verdict`, with all five score columns empty | **The judge failed**: there is no usable evaluation for the row at all | The workflow, from the four triggers above |

The two markers are never merged, never swapped and never written as a number.

Rules:

- An unavailable row is never counted as a pass, a fail or a score. A `not applicable` score is never counted as a score either. **Every average in the deck excludes both** and states each count separately, for example "context_recall averaged over 3 of 5 rows, 1 not applicable, 1 evaluation unavailable".
- A retry is allowed only for a transport failure (API error, timeout), and every attempt is logged in the capture. The judge is never re-run because a score came back low.
- Every row is checked by hand before a run is captured (hit-list 14).

**Canvas implementation: proposal, TBD Leo (I3), to confirm in the lab.** n8n nodes have an On Error setting. The proposal is to set the judge node to continue on its error output, route that output to a Set node that writes the unavailable row, and add an IF check after Extract Metrics for conditions 3 and 4. For `not applicable`, the `context_precision` and `context_recall` assignments in Extract Metrics write `not applicable` when `final_verdict` is `no_evidence_refusal`, and the judge's number otherwise. None of this has been tried on the lab's n8n version.

**Workflow note (new in v0.2): `not applicable` from the workflow is provisional.** Leo's architecture v1.5, section 7.3, writes `not applicable` automatically on `no_evidence_refusal` and keeps the raw integers in a `raw_na_audit_scores` column. That is fine as a first pass, but on its own it could mask missed evidence, because it trusts the judge's verdict. So the value written by the workflow stands only once the dataset check records `confirmed_absence`. On `retrieval_miss`, the two context columns are restored from the raw integers (`raw_na_audit_scores`, or the audit values in the run capture), and the change is recorded in the capture as a correction, with the reason. No parser change is needed for this.

## 6. Judge inputs

**The mapping is TBD, Leo (I2/I3).** What each input must be is fixed here. How it is wired (field names, expressions, which node it comes from) waits on the I2 agreement and decisions 4 and 1.

| Input | Must be | Template source as supplied | Mapping |
| --- | --- | --- | --- |
| Question | The exact text the answer step answered. If Tristan's routing rewrites the question, the rewritten text, and the judge prompt is told so | `chatInput` from When chat message received | **TBD, Leo**, with Tristan (Q1/Q2) on rewriting |
| Chunks | **The same chunks the answer was generated from** (hit-list 4). Today that holds only if Retreive Chunks matches Chunk Limit on memory key, top-K and query text, or if the team retrieves once (decision 4) | Combine Chunks output (chunk text joined with `---`) | **TBD, Leo** |
| Answer | The exact answer shown to the broker | `response` from Question and Answer Generation | **TBD, Leo** |

Whether the chunk text the judge sees should carry labels (source type, company, date) depends on the same I2 decisions as the answer side (proposal v0.4, section 6). The judge should see what the answer saw, labels included.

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

Generation model, temperature, max tokens, top-p, Q&A prompt version, embedding model and dimensions, chunk size and overlap, top-K on both sides, memory key (a fresh key per ingest, config v0.3 row 4a), judge model and settings, **judge prompt version** (`judge-prompt-v0.2` for runs under this version, `judge-prompt-v0.1` for the Nov 24 sample runs), criteria version (this file, v0.2), data revision (raw files or Chris's D4), timestamp, token use where available, and for the run the count of `not applicable` scores and the count of `evaluation unavailable` rows, recorded separately.

**Audit values, captured but not reported:** for any row marked `not applicable`, the judge's raw `context_precision` and `context_recall` integers, copied from the judge node's output in the execution view, with a screenshot of that output (section 2).

**Manual entries per row (new in v0.2), in the run capture, not the Data Table:**

- For every `no_evidence_refusal`, and any other answer that says the data lacks a topic: `refusal_check` (`confirmed_absence` or `retrieval_miss`) and what was searched (files, terms, hit count per file). Section 2.
- For every `unsupported`: `unsupported_trigger` (`claim_not_in_evidence`, `own_recommendation`, `off_evidence_topic` or `false_absence`, each that applies). Section 3.

**Judge model: TBD**, once R2's candidate check is done and Tristan's generation model is chosen. Living-doc C5 recommends a different and stronger model than the generator (self-enhancement bias) at the lowest temperature it accepts. Some models do not accept a temperature setting, so record what was set. **Tristan agreed with this recommendation** (PR 3, Nov 28), and it is unchanged in v0.2. The Nov 24 sample runs used `gpt-6.2-astra` with default options, which is a sample setting, not a choice.
