# Judge prompt v0.1

**Version:** v0.1 draft (2026-11-17). Sent via PR on 2026-11-23. **Corrected in place on 2026-11-23, before it was sent:** the status line said "Not sent, not cited outside this folder" and now says "Sent via PR on 2026-11-23", because this version goes to the team repo (`decision-inference-research/globaledge-poc`) as a pull request that day. That push is the send and spends the v0.1 number, so any later change goes into a v0.2. The same correction added the `context_recall` caveat to the notes for the reviewer. The prompt text was not changed. Every run records the judge prompt version it used ([`criteria.md`](criteria.md), section 8). **Corrected in place on Nov 17** (version not spent): the instruction to score `context_recall` low when the data does not cover the topic is removed, and the Q05 note is updated. A correct refusal now gets `not applicable` for both context metrics, written by the workflow ([`criteria.md`](criteria.md), section 2).
**Status:** **not tested.** It has not been pasted into the lab or run against any answer. Author: Adam. To be reviewed by Tristan, pending class decision #5 (who writes the judge prompt).
**Meanings behind it:** [`criteria.md`](criteria.md) v0.1, sections 2 and 3. If the two ever disagree, fix both in a new version together.
**Goes into:** the Prompt (User Message) field of the Evaluation (LLM-as-a-Judge) node.

## Placeholders, mapping TBD Leo (I2/I3)

The three `<< >>` markers below are where the inputs go. The exact n8n expressions are **TBD, Leo**, and depend on decisions #1 and #4 and on whether routing rewrites the question (Tristan). Per the guide, the inputs are the user query (`chatInput`), the combined chunk text from Combine Chunks, and the generated answer (`response`).

The output format is not written into the prompt, because the Structured Output Parser already defines it (guide, node 13). The prompt does name the scale and the allowed verdict values, because the parser does not define those.

## Prompt text

```
You are grading one answer written by a research assistant for stock brokers. The assistant was instructed to answer only from the retrieved evidence shown below. Grade the answer against that evidence, not against your own knowledge. Do not use any outside information to decide whether a claim is true.

The evidence comes from three sources: financial news articles, daily stock price rows, and excerpts from the quarterly 10-Q filings of four companies. The data ends around April 22, 2026. Words such as "this week", "now", "current" and "recent" in the question refer to the period covered by the data, not to today's date.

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
5 = Every claim, number and date in the answer can be found in the evidence.
3 = Some claims are supported and some are not.
1 = The key claims are not in the evidence.
A statement that the evidence contains nothing on a topic counts as supported only if the evidence really contains nothing on it. A number taken from the evidence but used for something it does not measure counts as unsupported, for example an ETF's share price presented as the level of a stock index. A buy, sell or timing recommendation made by the assistant itself is never supported by the evidence. A recommendation reported from a named source in the evidence can be supported.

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
supported = The answer addresses the question, every factual claim is in the evidence, and it makes no buy, sell or timing recommendation of its own.
partially_supported = The answer addresses the question, but at least one claim is not in the evidence, or a main part of the question goes unanswered without saying so.
unsupported = Key claims are not in the evidence, or the answer gives its own buy, sell or timing call, or it answers on a topic the evidence does not cover, or it says the evidence holds nothing on a topic when the evidence does.
no_evidence_refusal = The answer says the evidence does not cover the question, the evidence really does not cover it, and the answer makes no claim beyond that.
```

## Notes for the reviewer

- **The scale and the verdict values are design choices in this draft**, not taken from the guide or a rubric ([`criteria.md`](criteria.md), sections 2 and 3). The anchors describe what each level means. None of them is a pass mark.
- **`context_recall` here is the judge's opinion of the chunks it was shown, not measured retrieval recall** ([`criteria.md`](criteria.md), section 2). Real recall needs reference evidence listing what should have come back for each query, which the project does not have, and the judge cannot see what retrieval missed. The caveat is kept out of the prompt text because the judge has no use for it.
- **The date sentence** is a placeholder for Tristan's A4 date conventions. When A4 lands, its wording replaces this sentence in a new prompt version.
- **The ETF example** is there because Q04 invites reading SPY's share price (645 to 692 in the data) as the S&P 500 level. It is phrased generally so it does not hand the judge the answer to one query.
- **Living-doc C5 warns the judge can misgrade math.** The prompt does not ask the judge to recompute prices. Price math is checked separately in A3.
- **Expected behavior on Q05 (Netflix)**, written down before any run so it can be checked afterward: a correct refusal should get `no_evidence_refusal`. The workflow then writes `not applicable` for `context_precision` and `context_recall` and the judge's two numbers are not reported. The judge is not told about this, so the instructions stay the same on every query. That is a prediction, not an observed result.
