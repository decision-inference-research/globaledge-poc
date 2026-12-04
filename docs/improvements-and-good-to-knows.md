# Improvements and good-to-knows

Date: 2026-11-17, updated 2026-11-23. Status: **discussion material from Leo, not decisions.** Collected from the local n8n checks in `lab-feasibility.md` and the I2 draft in `component-interfaces-draft.md`. Each item says whether it was **verified** (a local run or n8n's source code) or is an **idea** (untested). Leo's items have not been checked in the provided lab. G21 to G25 come from Adam's sample runs in the lab (author-reported) or n8n's source code.

**Update, 2026-11-23:** the team chose Agentic RAG, so the interface draft now uses the agent design (I4) with one store per source (I5). The local retrieval observations behind G3, G4, G5 and G9 ran on stores that Clear Store probably truncated to their last batch (G21; caveat in `lab-feasibility.md`). Treat them as node behaviour, not retrieval results, until they are re-run.

Use it to pick what to try, who owns it, and what evidence would show it helped.

## Part 1. Good to know

### How retrieval quality works

| # | Fact | Status | Why it matters |
|---|---|---|---|
| G1 | In the template chain and in retrieve-once, **the chat model plays no part in which chunks come back**. The question goes through the embedding model and the nearest chunks are returned. A stronger chat model returns the identical chunks. | Verified (n8n source; same 4 chunks on both paths) | Upgrading the chat model will not fix retrieval misses in those designs |
| G2 | What does change the retrieved chunks: the embedding model, the chunk text and size, top-K, and the query text. | Verified (n8n source) | These are the levers to tune for retrieval |
| G3 | In the agent design, **the chat model writes the search query** and decides how many searches to run. qwen2.5:7b rewrote the question to "risk factors Tesla". | Verified (local run) | Here a stronger chat model can change retrieval, for better or worse |
| G4 | In every design, whether the answer sticks to the chunks and cites the right page depends on the chat model. qwen2.5:7b cited pages it had been given correctly. | Verified on one question | Citation accuracy is a chat-model question; retrieval is an embedding question |
| G5 | **"2 of 4 pages overlap" is not a hit rate.** It measured agreement between two retrieval paths, not correctness. No one has yet listed which pages or articles *should* come back for each question. | Fact about our numbers | We cannot say whether any change "improves" retrieval until that list exists |
| G6 | Similarity search **always returns top-K items**, even for a company the data does not cover (e.g. Netflix). "No results" never happens. | Verified (n8n source, local runs) | Relevance has to be judged after retrieval (`evidence_status`), not by an empty list |
| G7 | Hard case: Tesla's 10-Q points to its 10-K for risk factors. The legal-proceedings pages that came back may be the best the PDF has. | Observed | Some "misses" are gaps in the data, not retrieval failures |

### n8n behaviour

| # | Fact | Status |
|---|---|---|
| G8 | The template's Question and Answer chain outputs only `response`. Its model sees chunk text only, with no page number, company or date, so it cannot cite them; asked to cite PDF pages, it said it did not know. | Verified (local run) |
| G9 | Template chain and a separate Retrieve Chunks return the same chunks **only while** query text, memory key, embeddings and top-K are identical. Any query rewrite breaks it. | Verified (4 of 4 same; 2 of 4 after the agent rewrote) |
| G10 | The agent with the vector store as a tool sees `pageContent` plus metadata (no score). With "Return Intermediate Steps" on, the exact chunks it used are available downstream. | Verified (local run) |
| G11 | The Simple Vector Store is emptied on every n8n restart and has **no metadata filter**. Separate memory keys (news, filings) work. | Verified |
| G12 | The Default Data Loader always writes its own `source: "blob"` into metadata. Do not name a field `source`. | Verified |
| G13 | Extract from File returns a PDF as one text blob with no page numbers. The Default Data Loader in PDF mode with Split Pages keeps `loc.pageNumber`. | Verified |
| G14 | Loading the news CSV as a whole file puts citation fields in text only, and the default splitter cut 7 long rows, losing title and URL on 7 chunks. Per-row loading keeps them in metadata. | Verified |
| G15 | Batched loading is much faster: 3 s for the news file against 40 s row by row; 3.6 s for the PDF against 14.5 s. | Verified (local GPU) |
| G16 | n8n installed with npm can crash the template chain ("reading 'asRetriever'") because of mismatched LangChain packages. Fixed locally by pinning one `@langchain/core`; the lab may have the same problem. | Verified locally; lab unknown |
| G21 | **Clear Store empties the store before every embedding batch** (200 chunks by default), not once per run, so only the last batch survives. Keep it off and use a fresh memory key for every ingest. | Lab (Adam, sample run 2: 53 of 1,253 kept); n8n source |
| G22 | The insert node's item count is items processed, not items in the store. Confirm a load with a probe that returns each expected source. | Lab (Adam, sample run 2) |
| G23 | The lab's in-memory store is shared by every user of the instance. A generic key such as the guide's `financial_rag_store` can hold other students' chunks. | Lab (node warning, Adam) |
| G24 | PDF page numbers appear only if **Split Pages in PDF** is added to the Default Data Loader options. Without it n8n loads the PDF as one document. Adam's template run had no `loc.pageNumber`; Leo's local run with the option on had it on every chunk. | n8n source; lab check pending |
| G25 | The agent's built-in vector-store tool returns no score: it computes similarity scores and then serialises only the document. A Call n8n Sub-Workflow Tool wrapping Retrieve Chunks (load mode) would return scores and allow metadata filters in a Code node. Analysis in `design-c-agentic-rag.md`. | Verified locally and in n8n source (no score); sub-workflow untested |

### The data

| # | Fact | Status |
|---|---|---|
| G17 | `sec_filings_10q.pdf` is four 10-Qs back to back: Alphabet pages 1 to 29, Amazon 30 to 61, Apple 62 to 88, Tesla 89 to 126. Period end 31 March 2026, Apple 28 March 2026 (period end, not filing date). | Verified |
| G18 | Tesla pages extract with tabs between words (144 chunks) and some garbled characters. | Verified |
| G19 | News: 500 articles from 17 to 22 April 2026; 491 bodies cut at about 200 characters; no ticker column; 10 duplicate titles. | Verified |
| G20 | Prices: 23 tickers, 12 to 28 rows each over six months, not daily. Some stop before the news window (GOOGL 6 April, TSLA 10 April). SPY is the S&P 500 ETF, not the index. | Verified |

## Part 2. Improvement candidates

Ordered roughly by expected value for effort. Owners are suggestions.

| # | Improvement | Why (links to Part 1) | Effort | Suggested owner | Status |
|---|---|---|---|---|---|
| I1 | **Build a labelled evidence list for the five questions**: for each, the pages or articles that should be retrieved. Then measure recall at top-K. | Without it nothing below can be shown to help (G5) | Small once the questions are known | Adam (HQ#76), with Tristan | Idea; blocked on the five questions |
| I2 | **Clean the Tesla text** before embedding: tabs to spaces, fix garbled characters. | Tabs between every word distort embeddings (G18) | Small | Chris (D3) or Adam (ingestion) | Idea |
| I3 | **Put a citation header with the company name in every chunk**, e.g. `[filing \| Tesla, Inc. \| 10-Q 2026-03-31 \| PDF page 112]`. | Filing pages mostly say "we" or "the Company"; the header helps company-specific queries match and keeps citations alive in any design (G8, G17) | Small | Leo / Adam | Header for news built and run; filings not yet |
| I4 | **Choose retrieve-once or the agent design** instead of the template chain. | Template chain cannot cite and drifts when queries are rewritten (G8, G9, G10) | Medium (rewire Part B) | Tristan, Adam, Leo | Agent design chosen (Agentic RAG); I2 draft updated 23 Nov. Tool build (built-in or sub-workflow, G25) still open |
| I5 | **Narrow by company**: one store per company, or filter on metadata after retrieval. | Stops another company's chunks taking top-K slots (G11, G17) | Small to medium | Adam / Tristan | One store per source (news, filings) in the 23 Nov I2 draft; per-company filtering would need tags plus the sub-workflow tool (G25) |
| I6 | **Compare embedding models**: `nomic-embed-text` (768 dimensions, local) against a stronger one such as `bge-m3` or a hosted model the lab offers. | Embeddings decide retrieval in A and B (G1, G2) | Medium; needs I1 to judge | Adam | Idea; depends on lab models |
| I7 | **Tune chunk size and top-K** per source. News: chunk size above the longest row so rows never split. Filings: try 500 to 1500 characters. | Chunking changes what is retrieved (G2, G14) | Small per run; needs I1 | Adam | News "no split" built and run; filings untested |
| I8 | **Set `evidence_status` rules from real scores**, after looking at score spread for answerable and unanswerable questions (e.g. Netflix). | Search always fills top-K (G6) | Small; needs I1 | Tristan (HQ#68), Adam | Idea |
| I9 | **Multi-query retriever**: the chat model writes several versions of the question and results are merged. | The one place a stronger chat model helps retrieval outside the agent design (G1, G3) | Small | Adam | Idea; node exists in n8n |
| I10 | **Reranker** on the retrieved chunks. | Can reorder top-K by relevance | Small | Adam | Idea; n8n offers Cohere only, which needs a key and a check against the No Code Track brief |
| I11 | **Stronger chat model for the agent**, if the agent design is chosen. | Better search queries and citation accuracy (G3, G4) | Small to swap; needs I1 to judge | Tristan | Idea; depends on lab models |
| I12 | **Tag news with tickers or companies** at ingestion. | No ticker column; enables I5 for news (G19) | Medium | Chris (D3/D4) | Idea |
| I13 | **Persistent vector store** (e.g. PGVector, Qdrant) instead of the Simple Vector Store. | Avoids re-ingesting after every restart (G11) | Medium; needs an external service | Leo | Idea; only if the brief and lab allow it |
| I14 | **Agree a rule for missing price dates** (nearest earlier row within N days, or fail). | Sparse prices (G20) | Small | Leo, Tristan | Open question in I2 draft |

## Questions for discussion

1. Can we get the five required questions so I1 can start? Everything marked "needs I1" waits on it. Adam's files refer to Q02 to Q05 from the course sample solution guide, so he may have the full list.
2. Which models does the lab offer for embeddings and chat? I6 and I11 depend on it. Partly answered by Adam: the lab offers `text-embedding-3-small`, `-3-large` and `ada-002`, plus gpt-6.x chat models; tool calling is untested there.
3. ~~Agent or fixed routing?~~ Answered: agent (Agentic RAG). I11 matters.
4. Is Tesla text cleaning (I2) and the company header (I3) done once in Chris's D3 handoff, or at ingestion in n8n?
5. Does the No Code Track brief allow an external service (I10, I13)?
