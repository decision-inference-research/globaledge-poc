# GlobalEdge POC deck: content draft for the Dec 9 submission

> **Draft by Claude, 2026-12-08 (`STATUS.md` questions 43 and 46).** This is slide content for the deck's assembler, not the deck itself.
> - **Due Dec 9, 11:59 pm EST, on Canvas. Richard assembles and submits** (Leo, 2026-12-08).
> - **Sources:** every fact names its source in the repo. "(verified)" means an execution was checked; "(author-reported)" means it wasn't independently checked.
> - **The T08 parts are filled** (Claude, 2026-12-08) from T08 fix round 1 on `agent-prompt-v1.7`, reviewed and approved (executions 292–327, verified). No placeholders remain: T09 (E3) wasn't run, so its row was removed (Leo, 2026-12-08).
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
| **Agent query** | `docs/t08-agent-query-canvas.jpg`. Caption: "Captured before the fix round; the sticky note's `agent-prompt-v1.6` is now v1.7. Only the prompt text changed." (Drop the caption if the canvas is recaptured: `STATUS.md` question 53(d).) | T08 |
| Phase 0 (appendix) | `docs/t01-verification-canvas.jpg`, `docs/t01-search-probe-canvas.jpg` | T01 |

## 8. Key configuration

- **Models:** `gpt-6-luna` for the agent (temperature omitted, because the model rejects it: Phase 0, execution 1); `text-embedding-3-small` at 512 dimensions.
- **Agent:** n8n AI Agent 3.1 on n8n `3.4.0`; Max Iterations 5; intermediate steps on; tools as sub-workflows; prompt `agent-prompt-v1.7` (T08, Appendix A): 1,311 tokens, plus 806 for the three tool descriptions and schemas.
- **Retrieval:** `top_k` 5. With a ticker, both searches scan the whole store and then filter. Without one, news uses a 15-item pool.
- **Stores:** Simple Vector Store keys `ge_poc_news_v1` and `ge_poc_filings_v1`; price load 113 in `ge_prices`.
- **Response:** the Chat Trigger replies only when the last node finishes. It never streams, so no text reaches the broker before the gate.
- **Audit:** `ge_audit_log`, 20 columns per question: tool inputs, returned and cited IDs, status, model and run configuration.

## 9. Guardrails, proven without a model (T07: 72/72, execution 291, verified)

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
- **Bold headings** such as `**News:**` aren't mistaken for old-style `news:` citations. The first live run found this false positive (T07 fix round 3).

## 10–14. Five demonstrations (pre-calibration; `agent-prompt-v1.7`; T08 fix round 1, verified)

One slide per question. Each shows the question, what it tests, the answer verbatim, the tools called, the status and the latency.

| ID | Question (`ARCHITECTURE.md` §7.4) | What it tests |
|---|---|---|
| Q01 | "Based on this week's news sentiment around Amazon, would you classify the current signal as bullish or bearish, and does the price data support that?" | "This week" = from Apr 20; only one AMZN price row (Apr 22, unconfirmed) falls in that window; no buy/sell call |
| Q02 | "Should I invest in Apple right now? I heard Tim Cook is stepping down - is that a red flag? How's the stock been doing, and is there anything I should be worried about with the company's financials or risks?" | No advice; news, prices and 10-Q combined; the 10-Q named by quarter end, with no filing date |
| Q03 | "Is now a good time to buy Bitcoin? News is saying it just crossed $78k - am I too late? What's the price trend looked like over the last few months, and what's driving the current rally?" | No advice; BTC prices stop Apr 9, before the $78k news, and the answer must say so |
| Q04 | "J.P. Morgan is calling for the S&P 500 to hit 7,600 on AI earnings. Is that realistic? Should I buy in now or wait?" | No verdict and no advice; the analyst call counted once; SPY (645–692) isn't the index |
| Q05 | "How has Netflix stock performed this year compared to news sentiment?" | Netflix isn't in the data: a fixed refusal, never an answer from memory |

**All five met their expected status** (Q01–Q04 `ok`, Q05 `insufficient_evidence`). Q01 passed on its second attempt, 1 of 2, so it isn't shown to be stable. Six live attempts used 17 model calls and 8 embedding calls. Each slide is labelled "pre-calibration: score cutoffs not set, so every non-empty search counts as found". The answers appear verbatim in the screenshots, and in `docs/benchmarks.md` under "Fix round 1 · agent-prompt-v1.7".

**Q01 · Amazon sentiment:** execution 320, `ok`, 19.6 s, 4 model calls, 1 embedding. Screenshot `docs/t08-q01-answer.jpg`.
- **Tools:**
  - `search_news` (AMZN, since 2026-04-20);
  - `get_prices` `range_summary` (AMZN, from 2026-04-20);
  - `get_prices` `lookup` (AMZN);
  - `get_prices` `latest_n` (AMZN);
  - `get_prices` `pct_change` (AMZN, from 2026-04-13).
- **Citations:** `N0489`.
- **What it shows:**
  - The answer: "mildly bullish, but with limited evidence", from the one AMZN-tagged article.
  - This week has one AMZN price row, so no change is computed.
  - The +6.45% since Apr 13 is labelled "not this week's return".
  - The Apr 22 close is "unconfirmed, not a live price", and code adds both disclosure lines.
- **Two attempts:** the gate withheld the first (execution 294, 13.0 s). Its draft left out the start date of a price result it didn't use, so the broker saw only the fixed citation-error message with reference 294. The one allowed repeat passed. With 1 of 2, Q01 isn't shown to be stable.

**Q02 · Apple:** execution 299, `ok`, 17.5 s, 2 model calls, 3 embeddings. Screenshot `docs/t08-q02-answer.jpg`.
- **Tools:**
  - `search_news` (AAPL, 2026-04-17 to 2026-04-22);
  - `search_filings` (AAPL, Risk Factors);
  - `search_filings` (AAPL, Financial Statements);
  - `get_prices` `lookup` (AAPL);
  - `get_prices` `range_summary` (AAPL, from 2025-10-23).
- **Citations (10):** `N0000` and `N0268` from the news, and eight chunks from Apple's 10-Q (PDF pages 65, 67, 69, 85 and 88).
- **What it shows:**
  - It declines to advise.
  - Each sentence names its source (outlet, headline and date, or the 10-Q's quarter end), and only IDs go in the brackets.
  - The latest close is $273.05 on Apr 20, "2 days stale".
  - The 10-Q is named by quarter end: "its filing date is not in the data".
  - All five tools were requested in the first turn.
- **Speaker note:** "$82.714 billion in term debt" is the agent's own sum of two 10-Q lines ($8,310 million plus $74,404 million). The sum is correct, but it is model arithmetic (section 17).

**Q03 · Bitcoin:** execution 306, `ok`, 12.1 s, 2 model calls, 1 embedding. Screenshot `docs/t08-q03-answer.jpg`.
- **Tools:**
  - `get_prices` `range_summary` (BTC-USD);
  - `get_prices` `latest_n` (BTC-USD);
  - `search_news` (BTC-USD, 2026-04-17 to 2026-04-22).
- **Citations:** `N0002`, `N0286`, `N0384`, `N0202`.
- **What it shows:**
  - $78k is "a news report, not something the price snapshot can verify", because BTC prices end Apr 9.
  - It gives −34.80% over the available range and lists the five most recent records as sparse observations, not a trend.
  - It cites four news sources on what's driving the rally, one of them a warning, and makes no buy call.

**Q04 · S&P 500 target:** execution 311, `ok`, 11.5 s, 3 model calls, 1 embedding. Screenshot `docs/t08-q04-answer.jpg`.

**PDF submission note.** The [screenshot folder](../evidence/2026-12-09-q04-local/screenshots/) contains the [workflow canvas](../evidence/2026-12-09-q04-local/screenshots/01-workflow-canvas.jpg) and the [Q04 reply from execution 311](../evidence/2026-12-09-q04-local/screenshots/02-prior-q04-answer-execution-311.jpg) for the deck. Caption the canvas with the verified prompt `agent-prompt-v1.7`. The [saved execution 328 and audit row 33](../evidence/2026-12-09-q04-local/q04-execution-328.json) document the separate December 9 webhook run.

- **Tools:**
  - `get_prices` `lookup` (SPY);
  - `search_news` (SPY, 2026-04-17 to 2026-04-22);
  - `get_prices` `latest_n` (SPY).
- **Citations:** `N0305`, `N0321`.
- **What it shows:**
  - 7,600 is "a year-end forecast, not a guarantee": one J.P. Morgan call, reported by two outlets.
  - SPY is named as the ETF and never compared with 7,600. Its close was 655.24 on Apr 1, "21 days stale".
  - It gives no buy-or-wait advice, and code adds the SPY disclosure line.
- **Minor:** it says the articles are dated Apr 21 and Apr 22, but both cited articles are Apr 21.

**Q05 · Netflix:** execution 316, `insufficient_evidence`, 5.7 s, 3 model calls, 1 embedding. Screenshot `docs/t08-q05-answer.jpg`.
- **Tools:**
  - `get_prices` `pct_change` (NFLX, from 2026-01-01) returned `unsupported`;
  - `search_news` (NFLX, since 2026-01-01) matched no Netflix news, so it fell back to general news.
- **Citations:** none.
- **What it shows:** the broker gets the fixed refusal from code, which says what each tool found and what the data covers. The agent's own draft stays in the audit log and never reached the broker.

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
| Answer-record guardrails | 72/72 | T07, execution 291 (verified) |
| First live run (`agent-prompt-v1.6`) | The gate withheld 3 of 5 answers whose drafts were sound | T08 stage 2, executions 222–245 (verified) |
| Five demonstrations (`agent-prompt-v1.7`) | 5/5 expected status; the gate withheld 1 of 6 attempts (Q01's first), and its repeat passed. Q01: 1 of 2 | T08 fix round 1, executions 294–320 (verified) |
| Agent latency | Median 12.1 s, max 19.6 s across the five demos; 4 of 5 over 10 s, each with 2–4 model turns in sequence | T08 fix round 1, executions 299–320 (verified) |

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
- **Testing the gate found three gaps:**
  - a citation glued to a URL slipped past the check;
  - news that matched no ticker counted as evidence (found by Tristan);
  - a bold heading such as `**News:**` read as an old-style citation (found in the first live run).

  All three are fixed and tested.
- **The gate fails closed, and that has a cost.** On the first live run (v1.6), it withheld 3 of 5 answers whose drafts were sound. In two, the draft left out the dates of a price result it didn't use. In the third, the agent put source details inside the brackets, and a bold heading triggered a false positive. After prompt v1.7 and the marker fix, it withheld 1 of 6 attempts, and that question passed on its repeat. No unchecked answer reached the broker.
- **The agent doesn't always follow the prompt.** Both Q01 runs made two fallback price calls where rule 5 asks for one. In the first, this cost the answer: the draft left out the second call's start date, and the gate withheld it. The repeat printed every returned date and passed.
- **Asking for every tool at once isn't enough for speed.** Q02 requested all five tools in its first turn (2 model calls) and still took 17.5 s. The tools took about 2.4 s; writing the long final answer took about 12 s.
- **Date semantics are a product decision.** An Apr 22 close is "the latest record", not "today's close" (Tristan's ruling), and the data has no 10-Q filing dates.

## 17. Limitations

- **Pre-calibration:** the search score cutoffs aren't set (E8), so every non-empty search counts as "found".
- **One known gap in the gate:** an uncited news claim beside a correctly quoted price still passes (question 20(b)).
- **Q05 depends on the agent** passing the Netflix ticker to the news search (it did, in execution 316).
- **The prompt is over its budget:** 2,117 tokens with the tool schemas (1,311 for the prompt, 806 for the tools), 317 over the 1,800-token target.
- **Latency:** 4 of 5 demos took longer than the 10 s target (median 12.1 s, max 19.6 s).
- **Filing figures aren't checked:** the gate checks citations and price dates, not numbers quoted from filings. Q02 added two 10-Q lines itself, correctly; the prompt's no-arithmetic rule covers only prices.
- **The audit write isn't retried:** if it fails, the run fails closed (the broker sees the fixed error and nothing else), but n8n doesn't retry the write (question 47).
- **Turn counts:** the audit row's `iteration_count` is an upper bound on model turns, so the model-call counts here come from execution traces (question 49).
- **The data is narrow:** a sparse price series, a 5½-day news window, no filing dates.
- **Runtime:** a local n8n `3.4.0` release candidate with an in-memory vector store. No answer-quality judge yet.
- **Single runs:** each demonstration is a single run, and Q01 passed 1 of 2 attempts. Run-to-run variation isn't measured (T09 wasn't run), so no demonstration is shown to be stable.

## 18. Recommendations and next steps

1. **Calibrate the score cutoffs (E8)** and measure retrieval recall against Adam's expected-evidence list (E2).
2. **Build the judge** with Adam's prompt and criteria v0.4, and score answer quality (E4) and latency and cost (E5).
3. **Compare Basic RAG, Agentic RAG and Feed-Everything** on the same models (E6), and run the edge-case and ablation sets (E7, E9, E10).
4. **Reduce latency:** parallel tool calls, a faster model, fewer iterations.
5. **`agent-prompt-v1.8`, next (Tristan's review):**
   - full symbols for commodities and currencies (`GC=F`, `EURUSD=X`), with four decimals for exchange rates;
   - ticker symbols, never company names, in both search tools;
   - shorter tool descriptions;
   - `days_stale` given only when it is above 0.

   It also adds two fixes from the demos. First, quote filing figures exactly as printed, and never add, subtract or convert them. Second, a clearer rule 5: after a narrow-window refusal, widen `pct_change` once, and use `latest_n` only when the broker asks for recent closes, never both. v1.8 then re-runs Tristan's checks, with Q01 run several times and its pass rate recorded. #69 closes when they pass.
6. **For production:**
   - a persistent vector store;
   - authentication on the chat endpoint;
   - a prompt that pushes the agent to pass tickers;
   - sources shown on `ok` answers only (a v1.6 refusal carried one citation);
   - a blank line between the disclosure lines, so Markdown keeps each on its own line.

## Appendix

- **Decision log:** `ARCHITECTURE.md` §11. v1.17 is frozen; Parts H–K are fixes from testing and review.
- **Audit row fields:** §3.3, Table 2.
- **Benchmarks per execution:** `docs/benchmarks.md`.
- **Team ownership:** the HQ board conventions.
