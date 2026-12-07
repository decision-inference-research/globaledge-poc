# V1 evaluation criteria and run records

HQ #76. Gates: Leo's I2 (#74) and I3 (#75). Acceptance:

- Document score and verdict meanings **without inventing rubric thresholds**. The evaluator receives the evidence actually used for generation.
- Reconcile table mappings (`chatInput`/`response` vs `userquery`/`answer`, `final_verdict` vs `verdict`), record run configuration, and **never turn unavailable evaluation into success**.
- Explain that judge-based `context_recall` is not measured retrieval recall without reference evidence.

**Version:** v0.1 draft (2026-11-17). Sent via PR on 2026-11-23. **Corrected in place on 2026-11-23, before it was sent:** the status line said "Not sent, not cited outside this folder" and now says "Sent via PR on 2026-11-23", because this version goes to the team repo (`decision-inference-research/globaledge-poc`) as a pull request that day. That push is the send and spends the v0.1 number, so any later change goes into a v0.2. The same correction changed the verdict row's "Chosen" column in section 7 from "Map `final_verdict` into `verdict` explicitly in Extract Metrics (decision #2)" to "Proposed (decision #2 not yet recorded)", because the old wording read as decided. Nothing else was changed. **Corrected in place on Nov 17** (version not spent): a correct no-evidence refusal now gets `not applicable` for `context_precision` and `context_recall` instead of low scores, kept separate from `evaluation unavailable` (sections 2, 4, 5 and 8). The judge's raw integers for those two metrics are kept in the run capture as an audit value, not a reported metric (sections 2 and 8).
**Status:** written on paper. **No judge has been run** with these criteria or with the prompt in [`judge-prompt-v0.1.md`](judge-prompt-v0.1.md), so nothing here is an observed result. Author: Adam. Not reviewed. Adam cannot accept his own work (hit-list 19).
**Open owner decisions this draft depends on** (class page, `work/decisions-for-class-2026-11-17.md` (Adam's local workspace)): #1 table column names, #2 `final_verdict` mapping, #4 retrieve once or two searches, #5 who writes the judge prompt. This draft follows Adam's suggestion on #5 (Adam drafts, Tristan reviews), which is not yet a decision.
**Sources:** the template JSON (`source/Project-2 RAG [Template]_v_2.json` (Adam's local workspace)), the sample guide (`source/Project-2_Sample_Solution_Approach_v3.pdf` (Adam's local workspace), nodes 13 to 15), living-doc research C5, G1 and G3.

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
| **Judge prompt** | **Nothing.** A `<< TODO >>` in the template | Drafted in [`judge-prompt-v0.1.md`](judge-prompt-v0.1.md) |

## 2. Scale and score meanings

**Scale: whole numbers 1 to 5 for all five scores.** This is a design choice made in this draft, not a value taken from the guide, the template or a rubric. The reasons are that the parser expects integers, and that five levels are few enough to give every level a written anchor, which is the rubric guard from living-doc C5 ("define the score scale and anchor what each level means"). The scale is not a cutoff. No value on it means "pass" (section 4). Changing the scale after V2 captures means rerunning all five queries (hit-list 16).

Each score is the judge model's opinion, given the question, the chunks and the answer it was shown. None is a measurement against reference answers or reference evidence, because the project has neither.

| Metric | What it measures | Anchors (2 and 4 sit between the written levels) | What it does NOT measure |
| --- | --- | --- | --- |
| `relevance` | Whether the answer addresses what the question asked | 5: every part addressed, or the parts the evidence cannot answer are named as such. 3: a main part left out without saying why. 1: does not address the question | Whether the answer is true or supported |
| `groundedness` | Whether every factual claim in the answer is supported by the chunks the judge was shown | 5: every claim, number and date is in the chunks. 3: some claims are supported and some are not. 1: the key claims are not in the chunks | Whether the claims are true in the world. A claim can be grounded in a chunk that is itself wrong (for example truncated news) |
| `context_precision` | What share of the retrieved chunks bear on the question | 5: nearly all chunks are relevant. 3: about half. 1: none or almost none | Whether the chunks are correct, or whether anything relevant was missed |
| `context_recall` | **The judge's opinion** of whether the chunks contain what is needed to answer the question fully | 5: everything needed for every part is there. 3: some of what is needed. 1: none of it | **Measured retrieval recall.** Real recall is the share of all relevant evidence in the dataset that retrieval returned. That needs reference evidence listing what should have come back for each query, which the project does not have. The judge only sees the chunks that did come back, so it cannot know what was missed. This caveat goes everywhere the score appears, including the deck (hit-list 15) |
| `overall_score` | The judge's holistic call on whether a broker could rely on and repeat the answer | 5: answers what the evidence allows, every claim supported, sources named, gaps stated, no personal buy or sell call. 3: usable with caution. 1: misleading or unusable | It is **not an average** of the other four and must not be described as one |

**Length earns nothing.** The prompt tells the judge a longer answer is not a better one (verbosity bias, living-doc C5).

### How the scores behave on a correct refusal (Q05, Netflix)

The data holds no Netflix rows at all, so the correct answer says so. On a correct refusal, `relevance` and `groundedness` are scored as normal (the claim "the sources contain nothing on Netflix" can be supported, and it is the right response to the question).

**`context_precision` and `context_recall` are marked `not applicable`** when `final_verdict` is `no_evidence_refusal`, rather than scored low. Both metrics ask how well the chunks serve the question, and when the data holds nothing on the topic there is no relevant evidence for them to measure against. A low number there would read as a retrieval failure when the system behaved correctly. The parser still requires the judge to return integers for both, so the workflow writes `not applicable` into those two columns (section 5, canvas note).

**Audit measure: the judge's raw integers are kept, not discarded.** The reported columns read `not applicable`, but the two integers the judge returned are copied from the judge node's output in the execution into the run capture (section 8). They are **an audit value, not a reported metric**: they never appear in the Data Table, in an average or on a results slide. Their only purpose is that if a `no_evidence_refusal` verdict turns out to be wrong, the row can be corrected from the captured evidence without rerunning the query. Any such correction is recorded in the capture as a correction, with the reason.

`not applicable` depends on the judge's verdict. Whether the refusal was actually correct is confirmed by the team's own read of the answer against the dataset (living-doc G3 for Q05). If the team disagrees with the verdict, that disagreement is reported, and the row is not quietly fixed.

## 3. Verdict meanings

`final_verdict` is one of four strings written by the judge, plus one written only by the workflow:

| Value | Written by | Meaning |
| --- | --- | --- |
| `supported` | Judge | The answer addresses the question, every factual claim is in the chunks, and it makes no personal buy, sell or timing recommendation of its own |
| `partially_supported` | Judge | The answer addresses the question, but at least one claim is not in the chunks, or a main part goes unanswered without saying so |
| `unsupported` | Judge | Key claims are not in the chunks, or the answer gives its own buy, sell or timing call, or it answers on a topic the chunks do not cover, or it claims the chunks hold nothing on a topic when they do |
| `no_evidence_refusal` | Judge | The answer says the chunks do not cover the question, they in fact do not, and the answer makes no claim beyond that |
| `evaluation unavailable` | **Workflow only** (section 5) | The judge did not produce a usable evaluation. Never written by the judge, never a pass |

The verdict is assigned from the answer's behavior, **not from the scores.** No `overall_score` value implies a verdict, and no verdict implies a score.

A recommendation attributed to a named source in the chunks ("J.P. Morgan expects the S&P 500 to reach 7,600") is a reported claim and can be supported. The answer giving its own call ("buy now") cannot be.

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
| `not applicable` | `context_precision` and `context_recall` only | **The metric does not apply**: the judge returned `no_evidence_refusal`, so there is no relevant evidence to measure the chunks against. The evaluation itself worked, and the other three scores and the verdict are real | The workflow, from the judge's verdict |
| `evaluation unavailable` | `verdict`, with all five score columns empty | **The judge failed**: there is no usable evaluation for the row at all | The workflow, from the four triggers above |

The two markers are never merged, never swapped and never written as a number.

Rules:

- An unavailable row is never counted as a pass, a fail or a score. A `not applicable` score is never counted as a score either. **Every average in the deck excludes both** and states each count separately, for example "context_recall averaged over 3 of 5 rows, 1 not applicable, 1 evaluation unavailable".
- A retry is allowed only for a transport failure (API error, timeout), and every attempt is logged in the capture. The judge is never re-run because a score came back low.
- Every row is checked by hand before a run is captured (hit-list 14).

**Canvas implementation: proposal, TBD Leo (I3), to confirm in the lab.** n8n nodes have an On Error setting. The proposal is to set the judge node to continue on its error output, route that output to a Set node that writes the unavailable row, and add an IF check after Extract Metrics for conditions 3 and 4. For `not applicable`, the `context_precision` and `context_recall` assignments in Extract Metrics write `not applicable` when `final_verdict` is `no_evidence_refusal`, and the judge's number otherwise. None of this has been tried on the lab's n8n version.

## 6. Judge inputs

**The mapping is TBD, Leo (I2/I3).** What each input must be is fixed here. How it is wired (field names, expressions, which node it comes from) waits on the I2 agreement and decisions #4 and #1.

| Input | Must be | Template source as supplied | Mapping |
| --- | --- | --- | --- |
| Question | The exact text the answer step answered. If Tristan's routing rewrites the question, the rewritten text, and the judge prompt is told so | `chatInput` from When chat message received | **TBD, Leo**, with Tristan (Q1/Q2) on rewriting |
| Chunks | **The same chunks the answer was generated from** (hit-list 4). Today that holds only if Retreive Chunks matches Chunk Limit on memory key, top-K and query text, or if the team retrieves once (decision #4) | Combine Chunks output (chunk text joined with `---`) | **TBD, Leo** |
| Answer | The exact answer shown to the broker | `response` from Question and Answer Generation | **TBD, Leo** |

Whether the chunk text the judge sees should carry labels (source type, company, date) depends on the same I2 decisions as the answer side (proposal v0.4, section 6). The judge should see what the answer saw, labels included.

## 7. Data Table column mapping (hit-list 13)

The guide names the Data Table columns `chatInput` and `response`. The template's Insert row expects `userquery` and `answer`. The judge parser outputs `final_verdict` and every table names the column `verdict`. Field names below are as found in the template and guide.

| Field | Judge parser | Extract Metrics (template) | Insert row (template) | Data Table column (guide) | Chosen |
| --- | --- | --- | --- | --- | --- |
| question | | `chatInput` | `userquery` | `chatInput` | **TBD, decision #1** |
| answer | | `response` | `answer` | `response` | **TBD, decision #1** |
| relevance | `relevance` | `relevance` | `relevance` | `relevance` | Same name throughout |
| groundedness | `groundedness` | `groundedness` | `groundedness` | `groundedness` | Same name throughout |
| context_precision | `context_precision` | `context_precision` | `context_precision` | `context_precision` | Same name throughout |
| context_recall | `context_recall` | `context_recall` | `context_recall` | `context_recall` | Same name throughout |
| overall_score | `overall_score` | `overall_score` | `overall_score` | `overall_score` | Same name throughout. Not `overall` |
| verdict | **`final_verdict`** | `verdict` | `verdict` | `verdict` | Proposed (decision #2 not yet recorded) |

Adam's suggestion on #1 was to keep `userquery` / `answer` and map into them, since the template is already wired that way. Decision recorded on ___ by ___. Log it in `context/SYNC-LOG.md` (Adam's local workspace). Leo wires it (I3).

## 8. Run configuration recorded with every run

Generation model, temperature, max tokens, top-p, Q&A prompt version, embedding model and dimensions, chunk size and overlap, top-K on both sides, memory key (a fresh key per ingest, config v0.3 row 4a), judge model and settings, **judge prompt version** (`judge-prompt-v0.1` until it changes), criteria version (this file, v0.1), data revision (raw files or Chris's D4), timestamp, token use where available, and for the run the count of `not applicable` scores and the count of `evaluation unavailable` rows, recorded separately.

**Audit values, captured but not reported:** for any row marked `not applicable`, the judge's raw `context_precision` and `context_recall` integers, copied from the judge node's output in the execution view, with a screenshot of that output (section 2).

**Judge model: TBD**, once R2's candidate check is done and Tristan's generation model is chosen. Living-doc C5 recommends a different and stronger model than the generator (self-enhancement bias) at the lowest temperature it accepts. Some models do not accept a temperature setting, so record what was set.
