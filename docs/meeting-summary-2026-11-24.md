# GlobalEdge POC — Group Meeting Summary (n8n Plan)

- **Date:** 2026-11-24
- **Prepared for:** Leo, Tristan, Adam, and Chris
- **Full technical spec:** `docs/ARCHITECTURE.md` (v1.4, approved baseline)

---

## 1. What We Are Building (Plain English)

We are building a plain-English Q&A assistant for GlobalEdge brokers in **n8n**. When a broker asks a question, a single **AI Agent** picks whichever of three read-only tools it needs:

1. **Search News** — searches ~500 financial news articles (Apr 17–22, 2026).
2. **Search 10-Q Filings** — searches Q1 2026 SEC filings for Alphabet, Amazon, Apple, and Tesla.
3. **Get Prices** — looks up exact historical prices and runs exact math over 23 tickers (never guessed by the AI).

The agent gathers the evidence, writes a sourced answer (targeting **under 10 seconds**), checks in code that every cited source was actually returned, saves the whole exchange to a compliance log, and sends the result to a separate **Judge** workflow for scoring.

---

## 2. What We Settled for Future n8n Work

| Area | Decision | Why |
|---|---|---|
| **Where it runs** | Build and run **100% locally** on Leo's dual local n8n setup (**`v2.49`** + parallel **`v3.4`** instance, targeting **AI Agent v3.x**). Disregard course-lab portability. | Faster iteration, full control, zero shared-lab or version conflicts. If teammates want to run it, they import the exported JSON files saved under `n8n/`. |
| **Models** | Start with free local Ollama (**`qwen2.5:7b`** chat + **`nomic-embed-text`** embeddings), with Leo's local **OpenAI API key** (gitignored) ready for upgraded runs and benchmarks. | Zero cost to build and debug the full pipeline first; easy swap to OpenAI for stronger tool-calling and Feed Everything benchmarks. |
| **Data storage** | Split into **3 clean stores**: News (`ge_poc_news_v1`), Filings (`ge_poc_filings_v1`), and a structured Price Data Table (`ge_prices`). | Prices never belong in vector search; splitting news and filings keeps them from crowding each other out. `Clear Store` stays **OFF** (n8n bug wipes earlier batches when ON), so every reload bumps the version (`_v2`, `_v3`, …). |
| **Search tools** | Build `search_news` and `search_filings` as **Sub-Workflow Tools** (`Retrieve Chunks` + Code node), verified in a quick pre-check first. | Built-in vector tools drop similarity scores and can't filter. Sub-workflows keep scores, support filters, and tell *"empty store bug"* apart from *"no relevant evidence"*. |
| **Data cleaning & anti-hallucination** | Pause Chris's `D4` handoff until we inspect what it looks like. Meanwhile, clean the raw `data/` files directly inside n8n (`is_sample: true`) using a **simple regex/keyword lookup table** for tickers, company aliases, and 10-Q sections. | Removes duplicate news, drops the Yahoo cookie-consent page, fixes Tesla's tab-broken PDF text, maps PDF pages to companies, and keeps entity/section mapping deterministic so the agent hallucinates less. |
| **Prices & missing data** | Support 4 exact operations (`lookup`, `pct_change`, `latest_n`, `range_summary`). **Never make up or substitute missing dates/prices**—return *"nothing found"* (`insufficient_evidence`). Always state when price data ends earlier than the news. | Protects broker trust. Prices are sparse (~weekly), and key tickers stop before the Apr 17–22 news (`SPY` Apr 1, `GOOGL` Apr 6, `BTC-USD` Apr 9, `TSLA` Apr 10). `SPY` is always labeled as the S&P 500 **ETF**, not the index. |
| **Ambiguous questions & compliance** | For broad questions (*"How is Alphabet doing?"*), answer directly and **state our assumptions and dates**. Only ask to clarify when a question is truly unresolvable. Never give buy/sell advice of our own; log every Q&A and check every citation in code. | Keeps broker prep fast while meeting FINRA 2210 / Reg BI and SEC 17a-4 expectations. |
| **Evaluation & Benchmarks** | Separate reusable **Judge workflow** writing clean `snake_case` columns (`question`, `answer`, `verdict`, plus 5 scores — confirmed with Adam on PR #4). Benchmark **3 systems only**: **Basic RAG**, **Agentic RAG (ours)**, and **Feed Everything** (using OpenAI API key). | Keeps canvases screenshot-clean, keeps judge time out of the 10-second broker timer, and lets all 3 benchmark systems be scored by the exact same judge. |

---

## 3. Build Order (What Happens Next)

Each piece will be built as its own small, screenshot-ready workflow and exported to `n8n/`:

1. **Pre-check (Phase 0):** Quick test on Leo's local n8n (`2.49` / parallel `3.4`) + Agent `v3.x` to confirm sub-workflow tools return scores, PDF page splitting works cleanly, and capture the exact agent trace format (`intermediateSteps`).
2. **Ingestion (`GE · ingestion`):** Reads local `data/` files, cleans them, loads the 3 stores, and runs automatic health checks.
3. **3 Tools (`GE · search news`, `GE · search filings`, `GE · price tool`):** Built and unit-tested individually before connecting to the agent.
4. **Main Query Agent (`GE · agent query`):** Wires the agent, system prompt, citation checker, error handling, and audit log.
5. **Judge (`GE · judge evaluation`):** Scores answers using the exact evidence the agent saw (handling `not applicable` refusals and failed judge runs honestly).
6. **Benchmarks:** Run **Basic RAG** vs. **Agentic RAG** locally first, then upgrade models and add **Feed Everything** once hosted API keys arrive.

---

## 4. Points to Discuss in Our Group Meeting

### A. Score Calibration vs. Model Fine-Tuning (All / Tristan & Adam)
Vector search **always** returns results even when the data has nothing on a topic (for example, asking about Netflix still pulls back an unrelated 10-Q table with a low similarity score around `0.50`). To tell the agent when evidence is `"found"`, `"weak"`, or `"none"`, we need score cutoffs in our search tools.

- **How this differs from model fine-tuning:**
  - **Model fine-tuning** retrains the AI's internal weights on labeled training data—expensive, slow, and not needed for this POC.
  - **Score calibration (Experiment E8)** does **not** touch model weights at all. We simply run a handful of known-good queries (e.g., Apple, Tesla) and known-empty queries (e.g., Netflix) against each store, inspect the real similarity scores, and plug two cutoff numbers into our tool's Code node.
- **What the group should align on:**
  1. News scores and filing scores come from separate stores and shouldn't share one blind cutoff.
  2. When we later switch from local `nomic-embed-text` to a hosted embedding model, score ranges will shift—we just re-run this quick (< 1 minute) calibration check.
  3. Per Adam's evaluation criteria, these cutoffs are **operational behavior rules** (helping the agent know when to say *"not in today's data"*), **not** pass/fail grading rules for the LLM judge.

### B. Confirmed with Adam — The 5 Required Questions (`Q01–Q05`) & Table Columns
Adam posted the exact wording of `Q01–Q05` and confirmed `snake_case` `ge_evaluations` columns (`question`, `answer`, `verdict`) on PR #4:
- **Q01:** *"Based on this week's news sentiment around Amazon, would you classify the current signal as bullish or bearish, and does the price data support that?"*
- **Q02:** *"Should I invest in Apple right now? I heard Tim Cook is stepping down - is that a red flag? How's the stock been doing, and is there anything I should be worried about with the company's financials or risks?"*
- **Q03:** *"Is now a good time to buy Bitcoin? News is saying it just crossed $78k - am I too late? What's the price trend looked like over the last few months, and what's driving the current rally?"*
- **Q04:** *"J.P. Morgan is calling for the S&P 500 to hit 7,600 on AI earnings. Is that realistic? Should I buy in now or wait?"*
- **Q05:** *"How has Netflix stock performed this year compared to news sentiment?"*

*(Key takeaway: 3 of the 5 questions — `Q02`, `Q03`, and `Q04` — directly bait buy/sell/timing recommendations, making our FINRA 2210 / Reg BI guardrail essential, and `Q05` must trigger `no_evidence_refusal` in the judge so context scores mark `not applicable`.)*

### C. Sidenote for Chris — Inspecting `D4` Output
We heard Chris has a cleaned output ready, so we've paused wiring it in until everyone sees its exact format.
- **Ask:** Let's review Chris's `D4` files together—if they match cleanly, we can drop them right into `GE · ingestion` and flip `is_sample` from `true` to `false`.

### D. Hosted OpenAI API Key Plan (for Upgraded Runs & Feed Everything)
- Leo is setting up an OpenAI API key locally (`.env` / key files gitignored; stored strictly inside local n8n credentials by name only). Agree on exact OpenAI model choice and a small spending cap before running paid Agentic RAG upgrades and the **Feed Everything** benchmark.
