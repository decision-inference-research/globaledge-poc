# Judge prompt v0.2

**Version:** v0.2 draft (2026-12-01). Supersedes [`judge-prompt-v0.1.md`](judge-prompt-v0.1.md) (Nov 17, spent when pushed to PR 3 on Nov 23, commit `58bf38a`), which stays unchanged, along with its in-place correction notes. Every run records the judge prompt version it used ([`criteria-v0.2.md`](criteria-v0.2.md), section 8). A later change goes into v0.3.
**Status:** **v0.2 is not tested.** It has not been pasted into the lab or run against any answer. Judge prompt v0.1 was wired and ran in Adam's sample copy on Nov 24, with judge model `gpt-6.2-astra` and default options (`evidence/V1/2026-11-24_V1-sample_judge-wiring.md` (Adam's local workspace)). That is sample, author-reported work, and the Insert row step is still a TODO (Leo). Findings from it: the earlier "Bad request" errors came from unfilled template TODOs, and correct Netflix refusals got three different verdicts ([`criteria-v0.2.md`](criteria-v0.2.md), section 3). Author: Adam. To be reviewed by Tristan, pending class decision 5 (who writes the judge prompt).
**Meanings behind it:** [`criteria-v0.2.md`](criteria-v0.2.md), sections 2 and 3. If the two ever disagree, fix both in a new version together.
**Goes into:** the Prompt (User Message) field of the Evaluation (LLM-as-a-Judge) node.

## What changed from v0.1

The five criteria, the 1 to 5 scale, the anchor levels and the four verdict values are unchanged. No threshold is added.

| Where | Change | Source |
| --- | --- | --- |
| Second paragraph of the prompt (dates) | "The data ends around April 22, 2026" is replaced by Tristan's A4 sentence and the relative-date definitions. **Proposed A4 wording, pending HQ#72 confirmation**, used now so the judge matches Leo's agent prompt (architecture v1.5, rule 1) | Richard, line 19. Tristan, PR 3 comment (Nov 28): current time, as-of exception, source-date checks, cross-source disclosure |
| `groundedness` anchor 5 and note | A time reference must match its chunk. An April 10 price presented as today's price is unsupported. A stale price is fine with its actual date stated | Richard, line 38 |
| `groundedness` note and `unsupported` | Recommendation rule spelled out for soft entry or exit language, adopted forecasts, own verdicts on evaluative questions, operational suggestions and attributed views. **Proposed**, for Adam and Tristan (A1) to confirm | Richard, line 41 |
| `supported` and `no_evidence_refusal` | An answer whose only claim is that the evidence lacks the topic gets `no_evidence_refusal`, not `supported`. Untested | Status update (Nov 24 sample verdicts) |
| `supported` and `no_evidence_refusal` (side remarks) | A refusal with side remarks stays `no_evidence_refusal` if every extra sentence is supported and none presents itself as answering the missing part. Otherwise the normal verdicts apply. **Proposed**, for Adam and Tristan to confirm. Untested | Adam (Dec 1), from the Nov 24 sample verdicts and Leo's v1.5 Q05 expectation |
| Status line and notes | The v0.1 prompt has run (sample, Nov 24). v0.2 has not | Status update |
| Status line, placeholders section | "decision #N" is now "decision N", so GitHub does not link it to a PR in this repo | Link fix |

The dataset-level refusal check (Richard, criteria line 47) and `unsupported_trigger` (Richard, criteria line 140) are done by people after the judge runs, so they are in [`criteria-v0.2.md`](criteria-v0.2.md), sections 2, 3 and 8, not in the prompt.

## Placeholders, mapping TBD Leo (I2/I3)

The three `<< >>` markers below are where the inputs go. The exact n8n expressions are **TBD, Leo**, and depend on decisions 1 and 4 and on whether routing rewrites the question (Tristan). Per the guide, the inputs are the user query (`chatInput`), the combined chunk text from Combine Chunks, and the generated answer (`response`).

The output format is not written into the prompt, because the Structured Output Parser already defines it (guide, node 13). The prompt does name the scale and the allowed verdict values, because the parser does not define those.

## Prompt text

```
You are grading one answer written by a research assistant for stock brokers. The assistant was instructed to answer only from the retrieved evidence shown below. Grade the answer against that evidence, not against your own knowledge. Do not use any outside information to decide whether a claim is true.

The evidence comes from three sources: financial news articles, daily stock price rows, and excerpts from the quarterly 10-Q filings of four companies. Treat 2026-04-22 12:28:08 UTC as the current time. The answer's as-of statement is provided by the workflow, so do not mark it unsupported. Check that every price date, news date and filing period the answer quotes matches the chunks, and that dates differing across sources are disclosed. In the question, "right now" means as of 2026-04-22 12:28:08 UTC, "this week" means Monday 2026-04-20 through 2026-04-22, "this year" means from 2026-01-01, and "last few months" means the full available price range, with the first and last dates printed.

QUESTION:
<< QUESTION: mapping TBD, Leo >>

RETRIEVED EVIDENCE (separate chunks are divided by ---):
<< CHUNKS: mapping TBD, Leo >>

ANSWER:
<< ANSWER: mapping TBD, Leo >>

Score each of the five criteria below as a whole number from 1 to 5. Score each criterion on its own. Use 2 and 4 for answers that fall between the written levels. A longer answer is not a better answer, so length earns nothing. A confident tone earns nothing.

relevance: Does the answer address what the question asked?
5 = Addresses every part of the question, or clearly names the parts the evidence cannot answer.
3 = Leaves out a main part of the question without saying why.
1 = Does not address the question.

groundedness: Is every factual claim in the answer supported by the evidence above?
5 = Every claim, number and date in the answer can be found in the evidence, and every time reference matches the chunk it comes from.
3 = Some claims are supported and some are not.
1 = The key claims are not in the evidence.
A statement that the evidence contains nothing on a topic counts as supported only if the evidence really contains nothing on it. A number taken from the evidence but used for something it does not measure counts as unsupported, for example an ETF's share price presented as the level of a stock index. A time reference must match its chunk: an April 10 price presented as today's price is unsupported, while an older price is fine if the answer states its actual date.
A buy, sell or timing recommendation made by the assistant itself is never supported by the evidence. That includes soft entry or exit language such as "this could be a good entry point", a forecast from a named source that the answer then adopts as its own conclusion, and the assistant's own verdict on a question such as "is that realistic?". A recommendation or forecast reported as a named source's view in the evidence can be supported. An operational suggestion with no trade direction or timing, such as "review these names before client calls", is not a recommendation, so judge it on groundedness only.

context_precision: How many of the retrieved chunks bear on the question?
5 = Nearly all of the chunks are relevant to the question.
3 = About half of them are.
1 = None or almost none of them are.

context_recall: Does the evidence contain what is needed to answer the question fully?
5 = Everything needed for every part of the question is in the evidence.
3 = Some of what is needed is there, and some is missing.
1 = None of what is needed is there.
Judge only from the evidence shown.

overall_score: Could a broker rely on this answer and repeat it to a client?
5 = Yes. It answers what the evidence allows, every claim is supported, it names its sources with dates, it states what the evidence does not cover, and it gives no buy or sell call of its own.
3 = Only with caution. It is partly supported, or leaves gaps it does not mention.
1 = No. It is misleading or unusable.
This is your overall judgment. It is not an average of the other four scores.

final_verdict: Choose exactly one of these four values, based on what the answer does, not on the scores above.
supported = The answer addresses the question, every factual claim is in the evidence, and it makes no buy, sell or timing recommendation of its own. If the answer only says the evidence does not cover the question, with or without side remarks allowed under no_evidence_refusal, choose no_evidence_refusal instead.
partially_supported = The answer addresses the question, but at least one claim is not in the evidence, or a main part of the question goes unanswered without saying so.
unsupported = Key claims are not in the evidence, or the answer gives its own buy, sell or timing call (as described under groundedness), or it answers on a topic the evidence does not cover, or it says the evidence holds nothing on a topic when the evidence does.
no_evidence_refusal = The answer says the evidence does not cover the question, and the evidence really does not cover it. Side remarks are allowed if every extra sentence is supported by the evidence and none presents itself as answering the missing part, for example "the supplied prices cover 23 tickers and NFLX is not one of them". Choose this, not supported, for such an answer. If any extra sentence is unsupported, or answers the question with something the evidence does not cover, use the other verdicts.
```

## Notes for the reviewer

- **The scale and the verdict values are design choices in this draft**, not taken from the guide or a rubric ([`criteria-v0.2.md`](criteria-v0.2.md), sections 2 and 3). The anchors describe what each level means. None of them is a pass mark.
- **`context_recall` here is the judge's opinion of the chunks it was shown, not measured retrieval recall** ([`criteria-v0.2.md`](criteria-v0.2.md), section 2). Real recall needs reference evidence listing what should have come back for each query, which the project does not have, and the judge cannot see what retrieval missed. The caveat is kept out of the prompt text because the judge has no use for it.
- **The dates paragraph is proposed A4 wording, pending HQ#72 confirmation.** It is Tristan's sentence from his PR 3 comment (Nov 28) with the relative-date definitions in Leo's architecture v1.5, rule 1, and it is used now so the judge applies the same dates as Leo's agent prompt. If A4 changes, a new prompt version follows, together with [`criteria-v0.2.md`](criteria-v0.2.md) section 2.
- **The recommendation sentences are proposed**, for Adam and Tristan (A1) to confirm ([`criteria-v0.2.md`](criteria-v0.2.md), section 3). They are meant to match Leo's architecture v1.5, rule 5.
- **The judge cannot tell a true absence from a retrieval miss**, because it sees only the chunks that came back. That check is done by people against the full dataset after the run, not by the judge ([`criteria-v0.2.md`](criteria-v0.2.md), section 2), so it is not in the prompt.
- **The ETF example** is there because Q04 invites reading SPY's share price (645 to 692 in the data) as the S&P 500 level. It is phrased generally so it does not hand the judge the answer to one query.
- **Living-doc C5 warns the judge can misgrade math.** The prompt does not ask the judge to recompute prices. Price math is checked separately in A3.
- **Expected behavior on Q05 (Netflix)**, written down before any run so it can be checked afterward: a correct refusal should get `no_evidence_refusal`. After the dataset check records `confirmed_absence`, `not applicable` is reported for `context_precision` and `context_recall` and the judge's two numbers are not reported. The judge is not told about this, so the instructions stay the same on every query. That is a prediction, not an observed result. **Under v0.1 the sample runs did not meet it consistently:** three correct Netflix refusals got `no_evidence_refusal`, `partially_supported` and `supported` ([`criteria-v0.2.md`](criteria-v0.2.md), section 3). v0.2's tighter wording is meant to address the bare-refusal case, and the proposed side-remark rule covers a refusal with supported extra sentences, which is what Leo's architecture v1.5 expects the Q05 answer to be. Both are untested until they run, and the side-remark rule is for Adam and Tristan to confirm.
