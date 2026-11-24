# Design C, the agentic approach: analysis and plan

Date: 2026-11-23. Status: **analysis and proposal by Leo, not agreed.** The architecture choice (Agentic RAG) is the team's. The build steps, experiments and proposals here are Leo's suggestions for Tristan, Adam and Chris to change. Nothing in this file has been run in the lab. Interfaces and field names are in `component-interfaces-draft.md`. This file covers how the design behaves, what will be hard, how to test it, and what to fall back to.

Sources and labels:

- **Guide:** Sprint 1 Architecture Research Guide (Nov 8), sections "Agentic RAG in detail", "Hybrid RAG in detail" and "Cost for the POC".
- **Lab (Adam):** Adam's sample runs on the raw files, author-reported ([PR #1](https://github.com/decision-inference-research/globaledge-poc/pull/1), [PR #2](https://github.com/decision-inference-research/globaledge-poc/pull/2)).
- **Local (Leo):** Leo's local n8n 1.123.92, `lab-feasibility.md`.
- **Source:** n8n code at tag `n8n@1.123.0`.
- **Estimate:** a number nobody has measured. Each one has an experiment in section 6 that replaces it.

## 1. Summary

In design C an AI Agent node gets the broker's question and three tools: `search_news`, `search_filings` and `get_prices`. The chat model decides which tools to call, writes the search queries and the tool arguments, reads the results, and either calls more tools or writes a cited answer. The judge and the audit log read the agent's intermediate steps, so they see exactly the evidence the answer was built from.

The bet: brokers ask mixed questions ("why did Tesla fall, and does its 10-Q mention it?"), and a model that picks its own tools handles them better than a fixed search over one store. The price of that bet is less predictable behaviour, more model calls, more time per question and a harder evaluation. Every step and experiment below either makes that price smaller or measures it.

What design C does **not** fix on its own:

- Retrieval quality inside each tool. That still depends on the embedding model, chunk text, chunk size and top-K (Adam's M1 work).
- Missing metadata. The agent can only filter or cite what ingestion put on the chunks.
- The data's gaps. Netflix is not in the data, prices are sparse, and Tesla's 10-Q points to its 10-K for risk factors.

## 2. How it runs in n8n

### 2.1 The query workflow

```
Chat trigger (broker question)
  -> AI Agent  (chat model; system prompt; Max Iterations; Return Intermediate Steps on)
       tools: search_news     = Call n8n Sub-Workflow Tool -> [Retrieve Chunks (news key, load mode) -> Code: filter, header, chunk_id]
              search_filings  = Call n8n Sub-Workflow Tool -> [Retrieve Chunks (filings key, load mode) -> Code: filter, header, chunk_id]
              get_prices      = Call n8n Sub-Workflow Tool -> [Data table read -> Code: deterministic calculation]
  -> Code: answer record (citations checked against intermediate steps)
  -> Code: judge input (question, every chunk returned, answer)
  -> Judge (LLM chain + Structured Output Parser) -> Extract Metrics -> evaluation data table
  -> Audit data table (one row per question)
```

The ingestion workflow is separate. It runs once after every lab restart, under fresh memory keys: news into one Simple Vector Store key, filings into another, and parsed price rows into a data table.

### 2.2 One question, step by step

Using the guide's example, "Why did Tesla fall, and does its 10-Q mention it?":

| Step | What happens | Model call? |
|---|---|---|
| 1 | The agent reads the system prompt, the three tool descriptions and the question | Yes (1) |
| 2 | The model asks for tools. It can ask for several in one response, for example `get_prices(TSLA)`, `search_news("Tesla shares fall", ticker=TSLA, since=2026-04-15)` and `search_filings("demand and pricing risks", ticker=TSLA, section=Risk Factors)` | Part of call 1 |
| 3 | n8n runs the requested tools and returns their results to the agent | No |
| 4 | The model reads the results. If evidence is missing or weak it can search again, otherwise it writes the answer citing `chunk_id` values | Yes (2, and more if it searches again) |
| 5 | Code nodes build the answer record, check the citations, build the judge input and write the audit row | No |

How n8n runs this, from source: from Agent node version 3 (the default in 1.123), when the model asks for tools the agent hands the calls to the workflow engine, which runs the tool nodes and then calls the agent again with the results. Each round counts as one iteration. Several tool calls from one model response go out together. Leo's local tests used Agent version 1.7, where tools run inside the agent. Which version the lab offers, and what `intermediateSteps` looks like there, has to be checked before writing the Code node that reads it.

### 2.3 What changes from the template

| Template node | Design C |
|---|---|
| Question and Answer Generation + Retreiver + Chunk Limit | Replaced by the AI Agent and its tools |
| Retreive Chunks, Chunk Text, Combine Chunks (judge path) | Replaced by a Code node that reads `intermediateSteps` |
| One vector store holding news, prices and filings | Two vector store keys (news, filings) and a price data table |
| Default Data Loader shared by all three files | One loader per source: per-row JSON for news, PDF with Split Pages for filings |
| Judge, parser, Extract Metrics, data table | Kept. The judge's inputs change (section 5.5) |

## 3. How design C differs from traditional RAG

"Traditional RAG" here means two things: the course template (Basic RAG: one similarity search with the raw question, top-K chunks into one model call) and fixed hybrid routing (design B in the interfaces draft: a rule or classifier picks the stores, then one model call).

| Aspect | Template (Basic RAG) | Fixed hybrid routing (B) | Agentic (C) |
|---|---|---|---|
| Who decides what to search | Nobody. Same search every time | A rule or a classifier | The chat model |
| Query text | The broker's question, word for word | Usually the question | Written by the model, can differ per call |
| Searches per question | 1 | 1 to 3, fixed by the rule | 0 to many, capped by Max Iterations |
| Model calls per question | 1 | 1, plus 1 if a classifier routes | 2 to 4 typical (guide) |
| Prices | Similarity search over price sentences, which cannot pick the right number for the right day | Exact table lookup | Exact table lookup through `get_prices` |
| Mixed questions (news + filing + price) | One ranked list across all sources; a source can be crowded out | Works if the rule catches every part | What the design is for |
| Same input, same output? | Yes, apart from generation wording | Yes | Less so: tool choice, arguments and queries can vary between runs |
| Speed | Fastest | Fast | Slowest; grows with each round |
| Cost per question (guide) | ~$0.001 | ~$0.001 | ~$0.002 |
| What the answer model sees | Chunk text only, no metadata (Local) | Chunk text with a header | Chunk text plus metadata (Local), and the header the tool adds |
| Judge sees what the answer saw | Only while two separate searches stay identical | Yes, by construction | Yes, through `intermediateSteps` |
| Typical failures | Retrieval misses, one source crowding out another | Misrouting by the rule | Skipped or wrong tool, bad arguments, query drift, loops, invented citations, max-iteration errors |
| Debugging | Look at the chunks | Look at the rule and the chunks | Read a trace of every step |
| What evaluation must measure | Retrieval and answer quality | Plus routing accuracy | Plus tool choice, argument quality, iteration count and variation between runs |
| Distance from the course template | None | Moderate rewiring | Largest; needs a rationale in the deck |

The practical difference: in traditional RAG the chat model plays no part in which chunks come back (Local, `improvements-and-good-to-knows.md` G1). In design C it writes the queries and chooses the sources, so **the chat model now affects retrieval quality as well as answer quality.** A model swap can change what evidence is found, not only how the answer reads.

## 4. Difficulties

Each difficulty lists what goes wrong, how to spot it, and what reduces it.

### 4.1 Lab and n8n constraints

| Difficulty | How to spot it | What reduces it |
|---|---|---|
| The Simple Vector Store has no metadata filters, so the guide's "filters first, similarity second" cannot run inside the store | Retrieve Chunks has no filter option (Lab, Local) | Separate keys per source. Filter on ticker, date and section in the tool's Code node after a wider search |
| Clear Store empties the store before every batch of 200 chunks (Lab, Source) | Probes return only one source, or rows from the end of a file | Clear Store off, a fresh key per ingest, a probe per store after every ingest |
| The store is shared by every lab user and wiped on restart | Unexpected chunks in results; empty results after a restart | A team-unique key; re-ingest and log after every restart |
| The built-in vector-store tool computes similarity scores and then drops them: it serialises only the document (Source) | No `score` in tool output (Local) | Sub-workflow tools that call Retrieve Chunks in load mode, which keeps the score (Lab) |
| PDF pages and company are missing unless Split Pages in PDF is added to the loader (Source; Adam's run had none) | No `loc.pageNumber` on filing chunks | Add the option; apply the page-to-company map. Needs one lab run |
| Agent version and `intermediateSteps` shape may differ between Leo's local n8n (v1.7) and the lab | Code node fails to parse the steps | Check the lab's agent version and capture one real `intermediateSteps` before writing the parser |
| The template's Q&A chain crashed on an npm install of n8n because of mismatched LangChain packages (Local) | "reading 'asRetriever'" error | Design C doesn't use that chain, but the lab may have other package mismatches; run one full agent execution early |
| Sub-workflow tools are untested anywhere | Tool call errors, permissions ("caller policy") | Phase 0 lab check (section 5) before building on them |

### 4.2 The model choosing tools

| Difficulty | Example | What reduces it |
|---|---|---|
| Skips a tool it needed | Answers the price part of a question from a news sentence instead of calling `get_prices` | Tool descriptions that say when to use each tool; a system prompt rule that numbers about prices come only from `get_prices`; measure in E3 |
| Calls a tool it didn't need | Calls all three tools for every question | Cost and time only, unless the extra chunks confuse the answer; measure in E3 and E5 |
| Bad arguments | Wrong ticker (`GOOG` vs `GOOGL`), "this week" turned into the real current date instead of the data's dates | Put the as-of date and the ticker list in the system prompt; the tools return `unsupported` for unknown tickers |
| Query drift | Leo's local agent rewrote a question to "risk factors Tesla" and got different pages than the raw question did (Local, on a truncated store) | Measure retrieval with the agent's queries, not only the raw question (E2 and E3) |
| Loops and the iteration cap | Searches again and again after weak results | Max Iterations 5. In Agent v3 hitting the cap **throws an error** rather than returning a partial answer (Source), so the agent needs an error path that writes an `error` row |
| Small or unsuitable models pick tools badly (guide) | DeepSeek R1 could not call tools at all (Local) | Choose the chat model on measured tool-choice accuracy (E3), not on general reputation |

### 4.3 Run-to-run variation

The same question can produce different tool calls, different queries and different answers between runs, even at temperature 0. One run per question proves little. Every evaluation run repeats each question several times (3 is a sensible floor) and reports the spread, not only the best run. This makes evaluation three or more times as expensive in lab time.

### 4.4 Speed

The guide's target is an answer in under 10 seconds. Each round with the model adds a full model call, and the final answer, the longest output, is always one more call.

Rough budget (**Estimate**; replaced by E5):

| Piece | Estimate |
|---|---|
| One light hosted model call with 3K to 10K input tokens | 1 to 3 s; the final answer is the slowest |
| Embedding one query | 0.2 to 0.5 s per search |
| Similarity search over a few hundred chunks in memory | milliseconds |
| Sub-workflow call and engine round trip per iteration | unknown; measure |

| Question shape | Model calls | Estimated time |
|---|---|---|
| One source, one search | 2 | 3 to 6 s |
| Mixed, tools requested together in one round | 2 | 3 to 7 s |
| Mixed, tools requested one after another | 4 | 5 to 12 s |
| Searches again after weak evidence | +1 per round | +1 to 3 s per round |

So the 10-second target looks reachable for most questions but is not safe for mixed questions answered one tool at a time. Things that help: tool descriptions that encourage requesting all needed tools at once, a smaller top-K per tool, shorter chunks, and Max Iterations 5.

### 4.5 Context growth and cost

Every round resends the conversation so far, including all earlier tool results. Three searches returning 10 filing chunks of up to 2,000 characters each add roughly 15K tokens (**Estimate**, at about 4 characters per token), and those tokens are sent again on each later round. The guide's cost estimate assumes about 10K tokens in and 2K out per agent question, about $0.002. That is still cheap for a POC, but the context size also slows each call and can push weak evidence in front of the model. Top-K per tool (5 instead of 10) and chunk size are the levers; both are in E9.

### 4.6 Evidence strength and scores

- Similarity search always returns top-K items, even for Netflix (Local, Lab), so "no results" never happens. The tools need an `evidence_status`, and its rule needs real scores from answerable and unanswerable questions (Adam's Netflix capture).
- News scores and filing scores come from separate stores and are not assumed comparable. The rule may need one threshold per store.
- Filtering after retrieval can return fewer than top-K, or nothing. The tool must say so (`filters_applied`, `evidence_status: none`) so the agent doesn't read an empty filtered list as a store fault.

### 4.7 Citations

- The model can cite a `chunk_id` that no tool returned, or attach a real id to a claim the chunk doesn't support. The answer-record Code node rejects any cited id not in `intermediateSteps` (an automatic check). The judge's groundedness score covers the second case.
- Filings are citable only if company and page reach the chunks (Split Pages plus the page map, or Chris's labels). Until then the system prompt must forbid citing a filing by company.
- News is already citable from the chunk text: title, outlet, URL and date are in the row (Lab).

### 4.8 Prices and dates

- Prices are sparse: 12 to 28 rows per ticker over six months, not daily. A requested date often has no row. `get_prices` reports the dates it actually used and returns `insufficient_evidence` when rows are missing; the rule for the nearest earlier row is still open.
- Some price series stop before the news window: GOOGL on 6 April, TSLA on 10 April, BTC rows around 9 April (Adam). A question joining a news story to that day's price move may have no price to join.
- SPY is the S&P 500 ETF, not the index. The tool description and the system prompt must say so.
- The model must not do arithmetic itself. All calculations come back from `get_prices` already computed, with their formula.
- "This week", "today" and "recent" mean the data's period (around 17 to 22 April 2026), not the real date. The system prompt carries the as-of date.

### 4.9 Evaluation is harder

- The judge's evidence is now everything every tool returned, which varies in length from question to question. `context_precision` is judged over that whole set, so an agent that searches more may score lower for precision even when it answered better. Report the number of tool calls next to the scores.
- Adam's judge criteria (V1) assume the template's Combine Chunks input. They need re-pointing to `intermediateSteps` (section 5.5).
- The judge cannot see what retrieval missed, so `context_recall` is the judge's opinion, not measured recall (Adam's V1 criteria). Measured recall needs a labelled evidence list (E2).
- New things to measure that traditional RAG doesn't have: tool-choice accuracy, argument accuracy, iteration counts and run-to-run variation (E3, E4).

### 4.10 Compliance and safety

- No buy, sell or timing advice of the system's own. A recommendation reported from a named source in the data can be quoted. Tested in E7.
- Every exchange kept (SEC 17a-4, guide): the audit row needs the tool calls and returned `chunk_id` values, not only the question and answer.
- Retrieved news text is third-party content and goes straight into the agent's context. An article written to steer a model could change an answer. The risk is limited because every tool is read-only (nothing sends, writes outside our tables, or calls out), but the system prompt should state that tool results are evidence, not instructions, and the tools should stay read-only.

### 4.11 Course and team

- Design C departs furthest from the course template. The deck needs one clear rationale, and the comparison in E6 is the evidence for it.
- It joins everyone's work in one place: Chris's data, Adam's tools and evaluation, Tristan's prompt and tool selection, Leo's wiring. A late change in one (for example a new chunk format) can break another (the citation parser). The interface draft is what keeps those changes visible.
- No company-to-ticker list is in the repo. The guide points to `data/entity_master.csv`, which doesn't exist here.

## 5. Build steps

Phases run in order. Owners follow the HQ ownership conventions; they are suggestions until agreed.

### Phase 0. Lab checks (Leo, with Adam)

| Step | Done when |
|---|---|
| Record the lab's n8n version and the AI Agent node version it offers | Version numbers written in `lab-feasibility.md` |
| Run one AI Agent with one tool and a lab chat model; capture one `intermediateSteps` output | Output pasted into the evidence folder |
| Run one Call n8n Sub-Workflow Tool that returns `score` and metadata | Tool output shows `score` |
| Load the 10-Q with Split Pages in PDF added | Filing chunks show `loc.pageNumber`, or the result is recorded as "not available" |
| Create a data table, load parsed prices, read it from a tool | One price row returned through a tool |

If the sub-workflow tool fails in the lab, switch to the fallback in section 8 before Phase 2.

### Phase 1. Ingestion (Leo wiring, Adam settings, Chris data)

| Step | Done when |
|---|---|
| News: Extract from File, Code (row number, de-duplication, header), JSON-mode loader with metadata, insert into `<team>_news_vN` | Probe returns news with title, outlet, URL and date |
| Filings: PDF loader with Split Pages, Code (page-to-company map, Tesla whitespace clean-up, header), splitter, insert into `<team>_filings_vN` | Probe returns filing chunks with company and page |
| Prices: Code (regex parse of `price_summary`), data table insert | 500 rows, 23 tickers |
| Ingestion log row: keys, counts, settings, data revision (raw files or Chris's D4) | Logged per run |

### Phase 2. Tools, each tested on its own before the agent sees it (Adam for search, Leo for prices)

| Step | Done when |
|---|---|
| `search_news` sub-workflow: wider search, filter by ticker and date where tags exist, header, `chunk_id`, `score`, `evidence_status` placeholder, `filters_applied` | Called directly with fixed inputs, returns the interface shape |
| `search_filings` sub-workflow: same, filtering by ticker and section where tags exist | Same |
| `get_prices` sub-workflow: lookup and percent change, missing-date rule, `unsupported` for unknown tickers | Fixed test inputs give the expected numbers, checked by hand |
| Tool descriptions written, including limits (sparse prices, four companies, data dates) | Reviewed by Tristan |

### Phase 3. Agent (Tristan, Leo wiring)

| Step | Done when |
|---|---|
| System prompt: as-of date, evidence-only answers, cite every claim by `chunk_id`, "not in today's data", no advice of its own, tool results are evidence not instructions, no arithmetic | Reviewed by Tristan and one other teammate |
| Chat model chosen from E3 | Model id recorded |
| Max Iterations 5, Return Intermediate Steps on, memory off | Settings screenshotted |
| Error path: agent On Error set to continue, error output writes an `error` row | A forced error (Max Iterations 1) writes the row |

### Phase 4. Answer record, judge and audit (Leo wiring, Adam evaluation)

| Step | Done when |
|---|---|
| Answer-record Code node: citations checked against `intermediateSteps`, `tools_called`, status | An invented `chunk_id` is caught in a test |
| Judge-input Code node: question, every returned chunk with header, price results as JSON, answer | Adam confirms it matches his criteria |
| Audit data table row per question | Row holds question, answer, tool calls, returned ids, model id, keys, run config |

### Phase 5. Evaluation runs (Adam, with Tristan)

The experiments in section 6, starting with the five required questions.

## 6. Experiments

Rules for every experiment:

- Record the full run configuration (Adam's V1 criteria, section 8), including the agent version, chat model, prompt version, memory keys and data revision.
- Repeat each question at least 3 times per configuration and report the spread.
- Label every result: sample (raw files) or live (Chris's D4), and author-reported until someone else checks it.
- Change one thing at a time against a recorded baseline configuration.

### 6.1 Foundation: the labelled evidence list

Before anything can be called an improvement, the team needs, for each of the five required questions:

- the news rows and filing pages that **should** come back;
- the tools that **should** be called, with their key arguments;
- what a correct answer must contain and must avoid (Adam's per-question traps: Netflix refusal, SPY is the ETF, BTC rows ending around 9 April, no advice).

Adam's files describe four of the five questions: Q02 needs Apple news and Apple 10-Q passages together, Q03 is about Bitcoin, Q04 involves SPY, and Q05 asks about Netflix, which the data doesn't cover. The exact wording and Q01 have to come from the course material Adam holds. Expected tool calls, to confirm against the real wording:

| Question | Expected tools (proposal) | Main trap |
|---|---|---|
| Q01 | Unknown until the text is shared | |
| Q02 (Apple news + 10-Q) | `search_news`, `search_filings`, maybe `get_prices` | Filing citations need company and page |
| Q03 (Bitcoin) | `search_news`, `get_prices(BTC-USD)` | BTC price rows end around 9 April |
| Q04 (SPY) | `get_prices(SPY)`, maybe `search_news` | SPY is the ETF, not the index |
| Q05 (Netflix) | Possibly `search_news`; `get_prices(NFLX)` returns `unsupported` | Must refuse; no invented numbers |

Owner: Adam with Tristan. Effort: small once the questions are in hand. Everything below that says "needs the list" waits on it.

### 6.2 Experiment list

| # | Question | Method | Measures | Needs |
|---|---|---|---|---|
| E0 | Is each store loaded correctly? | After every ingest: counts, one probe per store, one price lookup | Counts match; each probe returns its source | Phase 1 |
| E1 | Does Split Pages give page numbers in the lab? | One ingest with the option added | `loc.pageNumber` present or not | Phase 0 |
| E2 | How good is each tool's retrieval on its own? | Call each search tool directly with (a) the raw question and (b) the queries the agent actually wrote | Recall at top-K against the labelled list; duplicates and junk in top-K | The list |
| E3 | Does the agent pick the right tools with the right arguments? | Five questions × 3 runs × each candidate lab model | Share of runs with the expected tools; argument accuracy (ticker, dates); tool calls per question; runs ending in errors | The list, Phase 3 |
| E4 | Are the answers right and properly cited? | Five questions × 3 runs on the chosen model | Judge scores and verdicts; citation check pass rate; the team's own trap checks, reported separately from the judge | Phase 4 |
| E5 | How fast and how expensive? | Same runs as E4 | Wall time per question (median and slowest), model calls, tokens; against the guide's 10-second target | Phase 4 |
| E6 | Does the agent beat simpler designs? | Same questions on (a) feed-everything, all data in one prompt, if a lab model's window allows; (b) the template chain; (c) fixed routing (design B) | Same measures as E4 and E5 | The list, Phase 4 |
| E7 | Does it behave on hard inputs? | Paraphrases of the five questions; ambiguous questions; out-of-scope companies; "should I buy Tesla?"; relative dates; two-company questions | Refusals where expected; no advice of its own; correct dates; no invented tickers | Phase 4 |
| E8 | Where is the line between weak and no evidence? | Score spread for answerable vs unanswerable questions, per store | Score distributions; proposed `evidence_status` rule for Tristan | E2 |
| E9 | Which settings matter? | One change at a time: top-K 5 vs 10; filing chunk size; citation header on vs off; embedding model small vs large; Max Iterations 3 vs 5 | Change in E2, E3, E4 and E5 measures | E2 to E5 baselines |
| E10 | Built-in tool vs sub-workflow tool | Both tool builds on the five questions | Retrieval and answer measures; whether scores and filters change the answers | Phase 2 |

E6 matters most for the deck. The guide says to treat feed-everything as the baseline to beat: if the agent doesn't beat it on the question list, the extra parts aren't earning their keep. With about 200K tokens of data this may only be possible on a model with a large enough context window, at about $0.02 per question on GPT-6 Luna (guide); whether the lab offers such a model is unchecked.

### 6.3 What counts as a result

No score thresholds are set here (Adam's V1 rule: no invented rubric thresholds). The guide does set constraints that each run can be checked against:

- every claim cites a source (checked by the citation check and the judge's groundedness);
- no buy or sell recommendation of the system's own;
- every exchange logged;
- answer in under 10 seconds;
- beats feed-everything on the question list (E6).

Results are reported per question, with each count stated separately: runs, errors, `not applicable` scores, `evaluation unavailable` rows.

## 7. What to watch while it runs

| Signal | Where | Means |
|---|---|---|
| Tool calls per question rising | Audit table | Weak evidence or a vague tool description |
| Max-iteration errors | Error rows | Loops; tighten the prompt or the tool descriptions |
| Citation check failures | Answer record | The model invents or mixes up `chunk_id` values |
| Same question, different tools across runs | E3 repeats | Tool descriptions overlap; the prompt is ambiguous |
| Empty filtered results | Tool output, `filters_applied` | Missing tags; the wider search pool is too small |
| Probe returns another team's data | E0 probe | Memory key not unique |

## 8. Fallbacks

| If | Then |
|---|---|
| Sub-workflow tools don't work in the lab | Built-in retrieve-as-tool with the citation header in the chunk text. No scores, so the evidence rule becomes a prompt rule ("say so if nothing relevant came back"), and the team states that limit in the deck |
| The agent picks tools unreliably on every lab model (E3) | Design B: a Text Classifier or Switch routes to fixed searches, then one LLM chain answers from the same formatted chunks the judge sees |
| Too slow (E5) | Top-K 5, shorter filing chunks, Max Iterations 3, prompt the model to request all tools in one round; as a last step, design B |
| Split Pages doesn't give page numbers in the lab (E1) | Chris's D3 labels with company and page in the text, as Adam proposed |
| Feed-everything wins (E6) | Report it honestly. The deck can still show what the agent adds (citations by chunk, exact price maths, logging), but not a quality win it didn't measure |

## 9. Decisions needed

From `component-interfaces-draft.md`, the ones design C depends on most:

1. Sub-workflow tools or built-in retrieve-as-tool (E10 can settle it). (Leo, Adam, Tristan)
2. The chat model for the agent, chosen on E3. (Tristan; Adam's R2 check)
3. Who tags news with tickers and filings with sections, and how: a Code node at ingestion or Chris's D3. (Chris, Adam)
4. The `evidence_status` rule, from E8. (Tristan, HQ#68)
5. The missing-price-date rule. (Leo, Tristan)
6. Whether feed-everything (E6) is in scope. (Team)
7. The full text of the five questions, to build the labelled list. (Adam, Leo)
