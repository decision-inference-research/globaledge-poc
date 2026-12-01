# Lab paste: [judge prompt v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/judge-prompt-v0.2.md), sample mapping

**What this is:** the text of [`judge-prompt-v0.2.md`](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/judge-prompt-v0.2.md) ("Prompt text") ready to paste whole into the Evaluation (LLM-as-a-Judge) node in Adam's sample copy, for the HQ#82 model comparison ([`plan-v0.3.md`](plan-v0.3.md)). **The prompt wording is v0.2, unchanged.** Only the three `<< >>` placeholder lines are replaced, with the same three n8n expressions as the v0.1 sample mapping (`lab-paste_judge-prompt-v0.1_sample-mapping.md` (Adam's local workspace)). [`judge-prompt-v0.2.md`](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/judge-prompt-v0.2.md) is spent (pushed in `b9adf5c`) and was not edited.
**Check made on 2026-12-01 (offline):** the prompt block was copied by script from [`judge-prompt-v0.2.md`](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/judge-prompt-v0.2.md), which matches the pushed copy at `b9adf5c` exactly. The pasted block has 49 lines, and only lines 6, 9 and 12 (the QUESTION, CHUNKS and ANSWER lines) differ from v0.2. The only braces in it are the three `{{ }}` expressions.
**Status:** sample wiring, Dec 1, 2026. Not yet pasted into the lab and not run, so nothing here is an observed result. The mapping is the Nov 24 sample proposal for Leo (I2/I3) and is not agreed. Leo's own judge workflow targets [criteria v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/criteria-v0.2.md) and judge prompt v0.2 (PR 4, Dec 1, as reported by Adam) with his own wiring.

| Where | Field | Expression or value |
| --- | --- | --- |
| Prompt, QUESTION line | `<< QUESTION: mapping TBD, Leo >>` | `{{ $('When chat message received').item.json.chatInput }}` |
| Prompt, CHUNKS line | `<< CHUNKS: mapping TBD, Leo >>` | `{{ $json.concatenated_chunk_text }}` |
| Prompt, ANSWER line | `<< ANSWER: mapping TBD, Leo >>` | `{{ $json.response }}` |
| Chunk Text | `chunk_text` | `{{ $json.document.pageContent }}` (unchanged from Nov 24) |
| Combine Chunks | Field to concatenate | `chunk_text`, the template's `---` separator kept (unchanged from Nov 24) |

**How to paste.** Open the Evaluation (LLM-as-a-Judge) node, click into the Prompt (User Message) field, select all and delete, then paste everything between the two fence lines below (not the fences). The field must stay in **Expression** mode, as it was for v0.1, or the three `{{ }}` lines are sent as literal text. If the node has input data from an earlier execution, the expression preview under the field should show the resolved question, chunk text and answer. Judge Model stays `gpt-6.2-astra` with no options added.

## Prompt text to paste

```
You are grading one answer written by a research assistant for stock brokers. The assistant was instructed to answer only from the retrieved evidence shown below. Grade the answer against that evidence, not against your own knowledge. Do not use any outside information to decide whether a claim is true.

The evidence comes from three sources: financial news articles, daily stock price rows, and excerpts from the quarterly 10-Q filings of four companies. Treat 2026-04-22 12:28:08 UTC as the current time. The answer's as-of statement is provided by the workflow, so do not mark it unsupported. Check that every price date, news date and filing period the answer quotes matches the chunks, and that dates differing across sources are disclosed. In the question, "right now" means as of 2026-04-22 12:28:08 UTC, "this week" means Monday 2026-04-20 through 2026-04-22, "this year" means from 2026-01-01, and "last few months" means the full available price range, with the first and last dates printed.

QUESTION:
{{ $('When chat message received').item.json.chatInput }}

RETRIEVED EVIDENCE (separate chunks are divided by ---):
{{ $json.concatenated_chunk_text }}

ANSWER:
{{ $json.response }}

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
