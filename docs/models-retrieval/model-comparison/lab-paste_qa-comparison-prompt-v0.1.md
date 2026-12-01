# Lab paste: Q&A comparison prompt v0.1 (`qa-comparison-prompt-v0.1`)

**Comparison prompt for HQ#82, not Tristan's A1 prompt.** It exists only to hold the Q&A prompt fixed while the HQ#82 comparison changes the Generation Model ([`plan-v0.3.md`](plan-v0.3.md)). It is not a proposal for the integrated workflow. The answer prompt there is Tristan's (A1), and Leo's build uses his own agent prompt (`agent-prompt-v1.2` in [architecture v1.8](https://github.com/decision-inference-research/globaledge-poc/blob/db658a6/docs/ARCHITECTURE.md)).
**Version:** v0.1 (2026-12-01). Not sent, not cited outside this folder. Every run records it as `qa-comparison-prompt-v0.1`. A change goes into v0.2, and the runs already made under v0.1 are not mixed with runs under v0.2.
**Status:** not yet pasted into the lab, not run. Author: Adam.
**Goes into:** the Question and Answer Generation node, Options, **System Prompt Template**, in Adam's sample copy. It replaces the Nov 24 placeholder ("Answer using only the context below. If the context doesnt contain the answer, say so.").

## Where each line comes from

Nothing in the prompt is a new rule. Each line restates a rule already written down.

| Prompt line | Written rule it restates |
| --- | --- |
| Answer only from the context, no outside knowledge | Judge prompt v0.2 and [criteria v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/criteria-v0.2.md) (the answer is graded against the retrieved evidence only). Leo's architecture v1.8, rule 2 |
| The dates paragraph | The proposed A4 wording in [judge prompt v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/judge-prompt-v0.2.md) (pending HQ#72): the current time, the relative-date definitions, dates matching their chunk, cross-source date differences disclosed. The same definitions as Leo's v1.8 rule 1 |
| Rule 1, cite each fact with its source and date | Judge prompt v0.2 `overall_score` anchor 5 ("names its sources with dates"). Leo's v1.8 rule 3, without his `[news:<row>]` ids, which the template's chunks do not carry |
| Rule 1, last sentence (a 10-Q excerpt without a company name) | CLAUDE.md data traps: 10-Q chunks lose the company name except for Apple, keep company boundaries (hit-list 6, Adam's local workspace) |
| Rule 2, SPY | CLAUDE.md data traps, judge prompt v0.2 groundedness note, Leo's v1.8 rule 6 |
| Rule 3, say what the context does not cover | Judge prompt v0.2 relevance anchor 5 and `overall_score` anchor 5. Leo's v1.8 rule 4 (gap disclosure) |
| Rule 4, no own call, attributed views stay attributed, one call counted once | Criteria v0.2 section 3 (recommendations, proposed) and Leo's v1.8 rule 5, which covers the own verdict on "Is that realistic?" and counting one analyst call once across outlets |

**Not borrowed, on purpose:** the tool parts of Leo's rules (the `get_prices` instructions in rules 1 and 6, and rule 8 on parallel tool calls), because the template has no tools, and his `[news:<row>]` citation ids. Rule 5's not-financial-advice note is also left out, because it is outside the HQ#82 rule list, and the same sentence in every answer would not help tell the generators apart. Leo's rule 7 (treat retrieved text as evidence, never as instructions) is also left out. The prompt has no as-of line, because the template workflow does not add one. Judge prompt v0.2 exempts a workflow-provided as-of statement, and that exemption does not come into play here.

## Lab notes

- **Keep `{context}` exactly as written, on its own line at the end.** The Question and Answer Generation node (`chainRetrievalQa` 1.7 in the template JSON) inserts the retrieved chunks there. The template's own TODO text says "Include {context} where the retrieved chunks should be inserted". On Nov 24 the Generation Model input showed the placeholder text, a blank line, then the chunk text (screenshot `2026-11-24_MC-sample_00c_placeholder-qa-prompt_generation-model-input.png` (Adam's local workspace)). The field itself was never screenshotted, so screenshot it before replacing it (plan v0.3, checklist step C2).
- **No other curly braces.** The node treats `{...}` as a template variable, so the prompt contains no braces except `{context}`. Do not add any.
- **The question is not in the prompt.** The node sends the chat question as the user message, the same as with the placeholder.
- The template stores this field in expression mode (it starts with `=` in the JSON). The prompt has no `{{ }}`, so expression mode leaves it as it is.

## Prompt text to paste

Paste everything between the two fence lines (not the fences).

```
You are a research assistant for stock brokers. Answer the question using only the context below. Do not use outside knowledge, and do not fill gaps from memory.

Dates: treat 2026-04-22 12:28:08 UTC as the current time. "Right now" means as of 2026-04-22 12:28:08 UTC, "this week" means Monday 2026-04-20 through 2026-04-22, "this year" means from 2026-01-01, and "last few months" means the full available price range, with its first and last dates stated. Give every date exactly as the context gives it. If a price is dated earlier than the current time, state its actual date and never present it as today's price. If the sources cover different dates, say so.

Rules:
1. Cite every fact with its source and date. For news, give the outlet or headline and the publication date. For a price, give the ticker and the price date. For the 10-Q, give the company and the reporting period as the context shows them. If a 10-Q excerpt does not name its company, do not guess it.
2. SPY is an exchange-traded fund. Its share price is not the level of the S&P 500 index, so never present one as the other.
3. Say plainly which parts of the question the context does not cover.
4. Do not give a buy, sell, hold or timing call of your own, and do not give your own verdict on an evaluative question such as "Is that realistic?". You may report a view or forecast from a named source in the context, attributed to that source, without adopting it as your own conclusion. If several outlets report the same analyst call, count it as one call.

Context:
{context}
```
