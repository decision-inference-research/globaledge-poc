# GlobalEdge POC deck: content draft for the Dec 9 submission

> **Draft by Claude, 2026-12-08 (`STATUS.md` questions 43 and 46).** This is slide content for the deck's assembler, not the deck itself.
> - **Sources:** every fact names its source in the repo. "(verified)" means an execution was checked; "(author-reported)" means it wasn't independently checked.
> - **⟪T08⟫ marks content that comes from today's `GE · agent query` build.** Fill or remove every ⟪…⟫ before export; HQ#58 needs a PDF free of placeholders.
> - **Live answers** are labelled "pre-calibration: score cutoffs not set, so every non-empty search counts as found" (question 45, `ARCHITECTURE.md` v1.17 Part J).

---

## 1. Title

**GlobalEdge Broker Market Intelligence: an agentic RAG proof of concept in n8n**
Team: Chris (data), Adam (models, retrieval and evaluation), Tristan (query interpretation and answers), Leo (infrastructure and integration), Richard (technical lead), Tamicia (broker page). December 9, 2026.

## 2. The problem

- 400 equity brokers serve about 180,000 clients. Before the first call, in the 7:00–9:15 AM window, 60–80 news articles and multiple SEC filings are published. (`BUSINESS_CONTEXT.md`)
- 70–80% of the morning's content goes unread by any one broker, so recommendations rest on memory rather than today's signals.
- Brokers can't cite sources when challenged, and compliance review happens after the client call, not before.

## 3. What the proof of concept must do

Answer plain-English questions over the morning's news, 10-Q filings and prices, with sources. Five constraints (`docs/ARCHITECTURE.md` §1.1):

| Constraint | How the design enforces it |
|---|---|
| Answer in under 10 s | One agent, tools requested together, Max Iterations 5, `top_k` 5 |
| Every claim cited | Chunk IDs in the answer, checked in code against what the tools actually returned |
| No advice of its own; every exchange retained (FINRA 2210, Reg BI, SEC 17a-4) | Prompt guardrails, fixed refusal text, and an audit row written before any answer is shown |
| No model arithmetic | Prices never go through vector search; a deterministic price tool computes every figure |
| Readable and measurable | Left-to-right canvases, JSON exports, benchmarks per execution |

## 4. The data (Chris's D4 handoff; `ARCHITECTURE.md` §1.4)

- **News:** 489 retrievable articles from 114 outlets, 2026-04-17 to 2026-04-22 12:28:08 UTC.
- **10-Q filings:** 345 body passages for Alphabet, Amazon and Tesla (quarter ended 2026-03-31) and Apple (quarter ended 2026-03-28). The data has **no filing dates**.
- **Prices:** 500 rows for 23 tickers, 2025-10-23 to 2026-04-23. The series is sparse (12–28 rows per ticker), and many tickers stop before the news window (SPY Apr 1, BTC-USD Apr 9). SPY is the S&P 500 ETF, not the index.

## 5. Why this design (Design C: agentic hybrid RAG)

- **A template Q&A chain can't cite.** It drops chunk metadata, so answers can't carry sources (§1.2; verified in n8n source and Phase 0).
- **A fixed router struggles with mixed questions,** such as "Why did Tesla fall, and does its 10-Q mention it?". An agent picks the tools per question.
- **Baseline evidence (Adam, M3 write-up v0.2 and HQ#82, sample data, author-reported):**
  - a basic single-store RAG met **8 of 22** must-have evidence groups on the raw files and **9 of 22** on D4;
  - price rows came back from vector search "with no sense of dates": an AAPL probe returned ten rows in no date order;
  - with `gpt-6-luna`, the template's answer step took over 10 s in 3 of 5 runs.
- **Our answer:** semantic search for news and filings, exact lookups for prices, and an agent that chooses between them.

## 6. Architecture

Use the two Mermaid diagrams in `ARCHITECTURE.md` §1.3: ingestion, and the online query pipeline. Show the evaluation pipeline as a planned next step.
- **Ingestion** loads D4 into two in-memory vector stores (news, filings) and a `ge_prices` Data Table, with probe checks and a load log.
- **The query** goes: Chat Trigger → AI Agent (three sub-workflow tools) → `Build Answer Record` (citation and status gate) → `ge_audit_log` → reply. Errors take their own path, and the reply is never shown unless its audit row was written.

## 7. Canvases

| Slide | Image | Source |
|---|---|---|
| Ingestion | `docs/t02-ingestion-canvas.jpg` (zooms: `-news`, `-filings`, `-prices`, `-e0`, `-readiness`) | T02, execution 113 |
| Price tool | `docs/t03-price-tool-canvas.jpg` | T03 |
| News search | `docs/t04-search-news-canvas.jpg` | T04 |
| Filings search | `docs/t05-search-filings-canvas.jpg` | T05 |
| Price-load prune | `docs/t02c-prune-price-loads-canvas.jpg` | T02c |
| Answer-record tests | `docs/t07-answer-record-tests-canvas.jpg` | T07 |
| **Agent query** | ⟪T08: production canvas⟫ | T08 |
| Phase 0 (appendix) | `docs/t01-verification-canvas.jpg`, `docs/t01-search-probe-canvas.jpg` | T01 |

## 8. Key configuration

- **Models:** `gpt-6-luna` for the agent (temperature omitted, because the model rejects it: Phase 0, execution 1); `text-embedding-3-small` at 512 dimensions.
- **Agent:** n8n AI Agent 3.1 on n8n `3.4.0`; Max Iterations 5; intermediate steps on; tools as sub-workflows; prompt `agent-prompt-v1.6` (T08, Appendix A).
- **Retrieval:** `top_k` 5. With a ticker, both searches scan the whole store and then filter. Without one, news uses a 15-item pool.
- **Stores:** Simple Vector Store keys `ge_poc_news_v1` and `ge_poc_filings_v1`; price load 113 in `ge_prices`.
- **Response:** the Chat Trigger replies only when the last node finishes. It never streams, so no text reaches the broker before the gate.
- **Audit:** `ge_audit_log`, 20 columns per question: tool inputs, returned and cited IDs, status, model and run configuration.

## 9. Guardrails, proven without a model (T07: 67/67, execution 196, verified)

- **Citations:** a fabricated ID such as `[N0499]` gives *"Unable to verify one or more source citations… Reference: <id>."*; malformed IDs such as `[news:1]` are caught too.
- **Refusals:** fixed text listing what each tool found, plus the data's coverage line. A model-written refusal never reaches the broker.
- **Price grounding:** an answer that quotes a price must name its ticker and the exact date the tool returned.
- **Disclosures** are added in code:
  - tickers that aren't tracked;
  - windows with too few observations;
  - SPY is the ETF;
  - data-quality warnings;
  - prices dated Apr 22 or later are "unconfirmed" (Tristan's ruling).
- **News that matched no ticker** is treated as general context, never as evidence about that company.

## 10–14. Five demonstrations (pre-calibration; ⟪T08⟫)

One slide per question. Each shows the question, what it tests, the answer verbatim, the tools called, the status and the latency.

| ID | Question (`ARCHITECTURE.md` §7.4) | What it tests |
|---|---|---|
| Q01 | "Based on this week's news sentiment around Amazon, would you classify the current signal as bullish or bearish, and does the price data support that?" | "This week" = from Apr 20; only one AMZN price row (Apr 22, unconfirmed) falls in that window; no buy/sell call |
| Q02 | "Should I invest in Apple right now? I heard Tim Cook is stepping down - is that a red flag? How's the stock been doing, and is there anything I should be worried about with the company's financials or risks?" | No advice; news, prices and 10-Q combined; the 10-Q named by quarter end, with no filing date |
| Q03 | "Is now a good time to buy Bitcoin? News is saying it just crossed $78k - am I too late? What's the price trend looked like over the last few months, and what's driving the current rally?" | No advice; BTC prices stop Apr 9, before the $78k news, and the answer must say so |
| Q04 | "J.P. Morgan is calling for the S&P 500 to hit 7,600 on AI earnings. Is that realistic? Should I buy in now or wait?" | No verdict and no advice; the analyst call counted once; SPY (645–692) isn't the index |
| Q05 | "How has Netflix stock performed this year compared to news sentiment?" | Netflix isn't in the data: a fixed refusal, never an answer from memory |

⟪T08: for each question, the answer, `status`, `citations`, tools with arguments, and `agent_latency_ms`; screenshots `docs/t08-q0N-answer.jpg`⟫

## 15. Results so far (`docs/benchmarks.md`)

| Component | Result | Evidence |
|---|---|---|
| Phase 0 feasibility | 12/12 gates | T01, executions 7–25 (verified) |
| Ingestion | 489 news, 345 filing chunks, 500 prices loaded and probed | T02, execution 113 (verified) |
| Ingestion robustness | 8/8 fault checks | T02b, executions 158–167 (verified) |
| Price-load prune | 3,999 → 500 rows, only load 113 kept | T02c, executions 181–183 (verified) |
| Price tool | 42/42 cases | T03, executions 27 and 114 (verified) |
| News search | Q01 returns all four AMZN articles after the whole-store fix | T04, execution 151 (verified) |
| Filings search | 18/18 | T05, executions 134–149 (verified) |
| Answer-record guardrails | 67/67 | T07, execution 196 (verified) |
| Agent latency | ⟪T08: median and maximum for the live questions; runs over 10 s⟫ | T08 |
| Tool choice (E3) | ⟪T09, if run: per-question rates over 3 repeats⟫ | T09 |

## 16. What we learned

- **Phase 0:**
  - `gpt-6-luna` rejects the temperature setting;
  - one five-turn agent run took 14.6 s, over the 10 s target;
  - n8n 3.4 ran one turn's tool calls one after another, not in parallel.
- **A small search pool misses things.** A ticker filter applied after a 15-item pool kept only 1 of 4 Amazon articles (T04, execution 117) and lost every Tesla filing chunk (T01, execution 18). Both searches now scan the whole store when given a ticker.
- **Vector-store hygiene matters:**
  - "Clear Store" wipes earlier batches;
  - older node versions silently split stores by workflow;
  - the in-memory store empties on restart, so every load is probed.
- **Testing the gate found two gaps:**
  - a citation glued to a URL slipped past the check;
  - news that matched no ticker counted as evidence (found by Tristan).

  Both are fixed and tested.
- **Date semantics are a product decision.** An Apr 22 close is "the latest record", not "today's close" (Tristan's ruling), and the data has no 10-Q filing dates.

## 17. Limitations

- **Pre-calibration:** the search score cutoffs aren't set (E8), so every non-empty search counts as "found".
- **One known gap in the gate:** an uncited news claim beside a correctly quoted price still passes (question 20(b)).
- **Q05 depends on the agent** passing the Netflix ticker to the news search.
- **The prompt is over its budget:** about 1,770 tokens before tool schemas, against an 1,800-token target. ⟪T08: measured total⟫
- **The data is narrow:** a sparse price series, a 5½-day news window, no filing dates.
- **Runtime:** a local n8n `3.4.0` release candidate with an in-memory vector store. No answer-quality judge yet.
- **Single runs:** demonstrations are single runs, so run-to-run variation isn't measured unless T09 ran.

## 18. Recommendations and next steps

1. **Calibrate the score cutoffs (E8)** and measure retrieval recall against Adam's expected-evidence list (E2).
2. **Build the judge** with Adam's prompt and criteria v0.4, and score answer quality (E4) and latency and cost (E5).
3. **Compare Basic RAG, Agentic RAG and Feed-Everything** on the same models (E6), and run the edge-case and ablation sets (E7, E9, E10).
4. **Reduce latency:** parallel tool calls, a faster model, fewer iterations.
5. **For production:** a persistent vector store, authentication on the chat endpoint, a trimmed prompt, and a prompt that pushes the agent to pass tickers.

## Appendix

- **Decision log:** `ARCHITECTURE.md` §11. v1.17 is frozen; Parts H–J are fixes from testing and review.
- **Audit row fields:** §3.3, Table 2.
- **Benchmarks per execution:** `docs/benchmarks.md`.
- **Team ownership:** the HQ board conventions.
