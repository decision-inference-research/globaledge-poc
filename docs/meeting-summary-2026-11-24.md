# GlobalEdge POC — Group Meeting Summary (n8n Plan)

- **Date:** 2026-11-24
- **Prepared for:** Leo, Tristan, Adam, and Chris
- **Full technical spec:** `docs/ARCHITECTURE.md` (v1.2, approved baseline)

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
| **Where it runs** | Build and run **100% locally** on Leo's n8n (`v2.43.7`, targeting **AI Agent v3.x**). Disregard course-lab portability. | Faster iteration, full control, zero shared-lab interference. If teammates want to run it, they import the exported JSON files saved under `n8n/`. |
| **Models** | Start with free local Ollama (**`qwen2.5:7b`** chat + **`nomic-embed-text`** embeddings). Upgrade to a more capable hosted model once API keys are ready. | Zero cost to build and debug the full pipeline first; easy swap later when keys arrive. |
| **Data storage** | Split into **3 clean stores**: News (`ge_poc_news_v1`), Filings (`ge_poc_filings_v1`), and a structured Price Data Table (`ge_prices`). | Prices never belong in vector search; splitting news and filings keeps them from crowding each other out. `Clear Store` stays **OFF** (n8n bug wipes earlier batches when ON), so every reload bumps the version (`_v2`, `_v3`, …). |
| **Search tools** | Build `search_news` and `search_filings` as **Sub-Workflow Tools** (`Retrieve Chunks` + Code node), verified in a quick pre-check first. | Built-in vector tools drop similarity scores and can't filter. Sub-workflows keep scores, support filters, and tell *"empty store bug"* apart from *"no relevant evidence"*. |
| **Data cleaning & anti-hallucination** | Pause Chris's `D4` handoff until we inspect what it looks like. Meanwhile, clean the raw `data/` files directly inside n8n (`is_sample: true`) using a **simple regex/keyword lookup table** for tickers, company aliases, and 10-Q sections. | Removes duplicate news, drops the Yahoo cookie-consent page, fixes Tesla's tab-broken PDF text, maps PDF pages to companies, and keeps entity/section mapping deterministic so the agent hallucinates less. |
| **Prices & missing data** | Support 4 exact operations (`lookup`, `pct_change`, `latest_n`, `range_summary`). **Never make up or substitute missing dates/prices**—return *"nothing found"* (`insufficient_evidence`). Always state when price data ends earlier than the news. | Protects broker trust. Prices are sparse (~weekly), and key tickers stop before the Apr 17–22 news (`SPY` Apr 1, `GOOGL` Apr 6, `BTC-USD` Apr 9, `TSLA` Apr 10). `SPY` is always labeled as the S&P 500 **ETF**, not the index. |
| **Ambiguous questions & compliance** | For broad questions (*"How is Alphabet doing?"*), answer directly and **state our assumptions and dates**. Only ask to clarify when a question is truly unresolvable. Never give buy/sell advice of our own; log every Q&A and check every citation in code. | Keeps broker prep fast while meeting FINRA 2210 / Reg BI and SEC 17a-4 expectations. |
| **Evaluation & Benchmarks** | Separate reusable **Judge workflow** writing clean `snake_case` columns (`question`, `answer`, `verdict`, plus 5 scores). Benchmark **3 systems only**: **Basic RAG**, **Agentic RAG (ours)**, and **Feed Everything** (after API key is added). | Keeps canvases screenshot-clean, keeps judge time out of the 10-second broker timer, and lets all 3 benchmark systems be scored by the exact same judge. |

---

## 3. Build Order (What Happens Next)

Each piece will be built as its own small, screenshot-ready workflow and exported to `n8n/`:

1. **Pre-check (Phase 0):** Quick test on Leo's n8n `2.43.7` + Agent `v3.x` to confirm sub-workflow tools return scores, PDF page splitting works cleanly, and capture the exact agent trace format (`intermediateSteps`).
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

### B. Sidenote for Adam — The 5 Required Questions (`Q01–Q05`)
Right now our repo docs only show indirect hints for four of the five course questions (`Q02` Apple news + 10-Q, `Q03` Bitcoin, `Q04` SPY, `Q05` Netflix) and nothing for `Q01`.
- **Ask:** Can Adam share the exact wording of `Q01–Q05`? Having the exact questions lets us agree on the ground-truth articles/pages expected for each one so our final Basic RAG vs. Agentic RAG vs. Feed Everything benchmarks are rock-solid.

### C. Sidenote for Chris — Inspecting `D4` Output
We heard Chris has a cleaned output ready, so we've paused wiring it in until everyone sees its exact format.
- **Ask:** Let's review Chris's `D4` files together—if they match cleanly, we can drop them right into `GE · ingestion` and flip `is_sample` from `true` to `false`.

### D. Hosted API Key Plan (for Later Benchmarks)
- Decide which hosted model/provider we'll switch to once API keys are available (both for a stronger Agentic RAG run and for the 1M-context **Feed Everything** benchmark), and agree on a small spending cap for test runs.
