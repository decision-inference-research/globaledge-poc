# n8n feasibility check (HQ#73)

Dates: 2026-11-15, updated 2026-11-17 with the retrieval-path checks prompted by Adam's proposal, and 2026-11-23 with a Clear Store caveat on those checks (end of "Retrieval paths"). Status: **author-reported, not independently reviewed.**

## Scope: local instance, not the provided lab

Every result below is from Leo's local n8n at `http://127.0.0.1:5678`, started with `start-n8n.cmd` (npm install, bound to loopback only). The provided course lab has not been checked. The capability findings carry over only if the lab runs a similar n8n version with the same nodes enabled; the open items at the bottom must be re-run there before HQ#73 can be accepted.

## Instance

| Item | Value |
|---|---|
| n8n version | 1.123.92, Community plan, not Docker |
| Node.js | 22.19.0 |
| Database | SQLite, in `n8n-local/data/.n8n/database.sqlite` |
| Execution mode | regular (single process), no concurrency limit |
| Execution timeout | none set (max configurable 3600 s) |
| Binary data | default mode (held in memory) |
| Execution history | all runs saved, pruned after 336 h or 10,000 runs |
| Listen address | 127.0.0.1 only |

## Results

Checks marked "ran" were executed in the workflow `lab-feasibility-check (HQ#73, temporary)` (id `WAjdOhDaoNzRLzmm`, execution 4), which is still in the instance and can be re-run.

### Models

| Check | Result | How checked |
|---|---|---|
| Chat model nodes present | Anthropic, OpenAI, Azure OpenAI, Bedrock, Gemini, Vertex, Groq, Mistral, Cohere, DeepSeek, OpenRouter, xAI, Ollama, Lemonade, Vercel AI Gateway | node list |
| Embedding nodes present | OpenAI, Azure OpenAI, Bedrock, Gemini, Vertex, Mistral, Cohere, HuggingFace Inference, Ollama, Lemonade | node list |
| AI Agent, workflow-as-tool, MCP client, reranker (Cohere only) | present | node list |
| Local Ollama reachable from n8n | yes, HTTP 200 from `127.0.0.1:11434` | ran |
| Local Ollama models | `deepseek-r1:14b`, `deepseek-r1:32b`. Ollama reported 0.6.0 on 15 Nov and 0.40.16 on 17 Nov (it updated itself) | `ollama list` |
| DeepSeek R1 tool calling | **not supported**: Ollama returns "does not support tools" | direct API call |
| Models pulled for this check | `qwen2.5:7b` (4.7 GB) and `nomic-embed-text` (274 MB), both 100% on GPU | `ollama pull`, `ollama ps` |
| AI Agent tool call with `qwen2.5:7b` | works: the agent called the mock `get_close` tool once and answered from its result, about 1 s warm | ran, execution 6 |
| Embeddings with `nomic-embed-text` | work: 768 dimensions | direct API call |
| In-memory vector insert and query | works: 3 mock documents inserted, query "Tesla margins" ranked the Tesla document first (0.77 vs 0.53) | ran, execution 6 |
| Hosted model call from n8n | **not tested**: no hosted credential exists | credentials page |

The model checks are in the workflow `lab-feasibility-models (HQ#73, temporary)` (id `U4Y7WBUUKWmz37j6`), using the credential `Ollama local (127.0.0.1:11434)`. Execution 5 of that workflow returned a wrong top hit because the test cleared the store on every item; that was a test mistake, fixed before execution 6.

### Storage

| Check | Result | How checked |
|---|---|---|
| Workflows and executions survive restart | yes: workflows from 9 Nov present after the 15 Nov start | observed |
| Data tables | work: created a table, inserted 2 rows, read them back, deleted it. 50 MB size limit | ran via REST |
| In-memory vector store | works (see retrieval paths below); contents are lost on restart by design | ran |
| In-memory store metadata filters | **none**: the node has no filter option; separating news and filings by memory key works | node source, ran |
| Persistent vector stores | PGVector, Qdrant, Pinecone, Supabase, Milvus, Weaviate, Redis, MongoDB Atlas, Azure AI Search nodes present; none has a backing service here | node list |
| File read from disk | works (read a JSON file and parsed it) | ran |
| PDF and CSV extraction | work through Extract from File and through the Default Data Loader's binary mode (details below) | ran |

### Ingestion of the supplied sample files

Run in the workflow `lab-feasibility-ingestion (HQ#73, temporary)` (id `v7eLWFYasGtr5vhc`, execution 7) against the three files in `data/`. Whole run: 61 s. Embedding used `nomic-embed-text` on the local GPU, 1000-character chunks with 100 overlap; these settings are for timing only and are not Adam's baseline.

| File | Size | Read and extract | Result | Embed and insert (in-memory) |
|---|---|---|---|---|
| `global_news.csv` | 339 KB | 35 ms | 500 rows, 7 columns as in the data dictionary | 39.9 s for 500 documents (one embedding call per row) |
| `stock_price_details.csv` | 101 KB | 14 ms | 500 rows, one `price_summary` sentence each; a Code node regex parsed 500 of 500 into date, ticker, name, OHLC, volume; 23 tickers | not embedded |
| `sec_filings_10q.pdf` | 1.0 MB | 2.4 s | 126 pages, 382,620 characters of text | 14.5 s for 467 chunks (batched) |

- Metadata survives the vector store: a news query returned `title`, `url` and `published_at` with each hit.
- No size or time limit was hit. The saved execution record was 4.3 MB, because every run stores all node data in SQLite.

What the files mean for the design:

1. **The PDF is four filings in one.** It holds the 10-Qs of Alphabet, Amazon, Apple and Tesla back to back. Extract from File returns one text blob with no page breaks. *Corrected on 17 Nov:* the Default Data Loader in PDF mode keeps page numbers, so page-level citation is possible (see below).
2. **News bodies are truncated.** 491 of 500 `content` values end in `[+N chars]` at about 200 characters, so retrieval works on headline, summary and a short excerpt. There is no ticker column; all articles fall between 17 and 22 April 2026; 10 titles are duplicated.
3. **Prices are sparse.** Each ticker has 12 to 28 rows spread over 23 October 2025 to 23 April 2026, not a daily series. Any calculation must say which two dates it actually used and return "insufficient observations" when the requested dates are missing. Coverage for some tickers ends before the news window (GOOGL on 6 April, TSLA on 10 April).

### Retrieval paths (17 Nov, prompted by Adam's proposal)

Run in the workflow `lab-feasibility-retrieval-paths (HQ#73/#74, temporary)` (id `RetrPathsChk0001`), executed from the n8n command line because the n8n server was not running. Export: `n8n/lab-feasibility-retrieval-paths.json`. Same models as above; agent and chat at temperature 0.

| Check (Adam's open point) | Result | How checked |
|---|---|---|
| PDF through the Default Data Loader, binary mode, PDF loader, Split Pages on | 126 pages, 468 chunks, every chunk has `metadata.loc.pageNumber`; insert took 3.6 s | ran |
| Page-to-company map | covers on PDF pages 1 (Alphabet), 30 (Amazon), 62 (Apple), 89 (Tesla); matches Adam's map | ran |
| Tesla text quality | all 144 chunks from pages 89 to 126 have tabs between words; some characters garbled (`�C` for a dash) | ran |
| News CSV through the binary CSV loader (whole file) | text is `column: value` lines with title, url, published_at; metadata has only `line` and `loc`; the default splitter cut 7 long rows, so 7 of 507 chunks have no title or URL; insert took 3.0 s | ran |
| News CSV per row (Extract from File, then JSON-mode loader) | `title`, `url`, `published_at` land in metadata | ran on 15 Nov, execution 7 |
| Retrieve Chunks output (point 1) | one item per chunk: `document.pageContent`, `document.metadata`, `score` | ran |
| Question and Answer chain exposes its documents? (point 2) | **no**: the node outputs only `response`. Documents are formatted as `{page_content}`, so metadata never reaches the model | n8n source (`ChainRetrievalQa`, LangChain `DEFAULT_DOCUMENT_PROMPT`) |
| Question and Answer chain with Simple Vector Store | crashed with "Cannot read properties of undefined (reading 'asRetriever')" until the local install was fixed (constraint 8). After the fix it runs: output is only `response`; the model's prompt held the same 4 chunks as Retrieve Chunks with the same question, as text only, with no page number, company or metadata; asked to cite PDF pages, it said it did not know | ran, before and after the fix |
| Agent with the vector store as a tool | the tool returns `pageContent` plus metadata, no score; the agent cited PDF pages correctly | ran |
| Agent "Return Intermediate Steps" | output includes the tool input and every chunk the agent saw | ran |
| Same chunks for answer and judge? | the agent rewrote the question to "risk factors Tesla" and saw pages 111, 112, 112, 113; Retrieve Chunks with the raw question returned 113, 112, 115, 125 | ran |

Batched loading is much faster than per-row loading on this machine: 3.0 s for the news file against 39.9 s on 15 Nov, and 3.6 s for the PDF against 14.5 s.

**Caveat, added 2026-11-23: these stores were probably truncated.** The retrieval-path runs inserted with Clear Store on. From node version 1.1, the Vector Store insert embeds documents in batches of 200 (`embeddingBatchSize`), and the in-memory store deletes the key's contents at the start of every batch when Clear Store is on (n8n source at `n8n@1.123.0`: `insertOperation.ts` and `MemoryVectorStoreManager.addDocuments`). Adam saw the same thing in the lab: his sample run 2 kept 53 of 1,253 items. So the filings store above probably held only chunks 401 to 468, the last pages of Tesla's 10-Q, and the CSV store only its last 107 chunks. Every retrieved page in the table (111 to 125) falls inside that range.

- **Still valid:** what the nodes do. The Question and Answer chain returns only `response` and its model sees no metadata; the agent's tool returns `pageContent` plus metadata and no score; Return Intermediate Steps exposes every chunk; Retrieve Chunks returns `document` and `score`; Split Pages keeps `loc.pageNumber` (counted on the insert node's output, which lists every chunk processed, whether or not it stayed in the store).
- **Needs a re-run with Clear Store off:** the retrieval observations ("4 of 4 chunks matched", "2 of 4 after the agent rewrote", "the agent cited PDF pages correctly"). Both workflows now have Clear Store off.

### Credentials

| Check | Result |
|---|---|
| Existing credentials | none |
| Can create credentials | yes (instance owner) |
| Sharing with teammates | not available on Community plan; one user, one personal project |
| Variables, external secrets | not available on Community plan |
| Community nodes | enabled, none installed |

### Connectivity and runtime

| Check | Result | How checked |
|---|---|---|
| Outbound HTTPS | works (`example.com` 200) | ran |
| OpenAI and Anthropic API hosts reachable | yes (401 without a key, as expected) | ran |
| Code node, JavaScript | works; `$env` readable; built-in modules such as `fs` blocked | ran |
| Code node, Python | works (Pyodide runner, about 1 s per run; native Python runner off) | ran |
| Sub-workflows | Execute Workflow nodes present; caller policy "same owner" | settings, not run |
| Chat trigger, webhook | present, but URLs are `127.0.0.1` so teammates and external services cannot reach them | settings |
| Public REST API | enabled | settings |

## Constraints

1. **Local models only work on this machine.** `qwen2.5:7b` handles tool calls and `nomic-embed-text` handles embeddings, but both run in Ollama on Leo's GPU. The provided lab cannot reach them, so the lab needs its own model access. DeepSeek R1 cannot call tools and is not usable for the agent.
2. **Model quality is untested.** One mock tool call and three mock documents show the plumbing works; they say nothing about routing or retrieval quality on the real questions and data.
3. **No persistent vector store.** Only the in-memory store works out of the box; an index would be rebuilt after every restart unless an external store is approved.
4. **Local only.** Nothing here is reachable by teammates, and anything the lab would need from this machine is unreachable from the lab.
5. **No credential sharing.** Each person would enter their own keys.
6. **Binary data in memory.** Files load into the n8n process. The supplied 1 MB PDF is no problem; larger files were not tried.
7. **The brief requires the provided lab.** `CONTEXT.md` says the workflow is built "using n8n within the provided lab environment". This local instance is therefore a development sandbox only, and anything that depends on it (local Ollama, local files on `E:`) will not exist in the lab.
8. **The template's Question and Answer chain crashes on n8n installed with npm (fixed locally on 17 Nov).** The npm install held two copies of `@langchain/core` (1.3.5 at the top level, 1.1.8 inside n8n's packages), so the Vector Store Retriever does not recognise the Simple Vector Store as a vector store and crashes. Cause, confirmed on 17 Nov: the Simple Vector Store class comes from `@langchain/classic`, which npm resolved against the top-level `@langchain/core` 1.3.5, while the Vector Store Retriever checks against n8n's own pinned 1.1.8, so the `instanceof` check fails. npm pulled newer LangChain packages than n8n 1.123.92 pins; for example `@langchain/openai` 1.2.9 needs core 1.1.27 or later. Any n8n installed with npm today may hit the same crash. Whether the lab does depends on how it was installed, so the template chain must be run once in the lab. Designs B and C in the interface draft never use the Vector Store Retriever and ran without error here.
   *Local fix, 17 Nov:* added `"overrides": { "@langchain/core": "1.3.5" }` to `n8n-local/package.json` and re-ran `npm install` (47 s, removed 21 packages), leaving one copy of `@langchain/core`. The retriever now recognises the store, the OpenAI, Anthropic, Gemini, Ollama, Agent, Q&A chain, Qdrant and PGVector node modules load, and the full lab check passed from the command line. n8n now runs on `@langchain/core` 1.3.5 instead of the 1.1.8 it pins, so watch for odd behaviour in other AI nodes. To undo: restore `package.json.bak-2026-11-17` and `package-lock.json.bak-2026-11-17` in `n8n-local/` and run `npm install`.

## Still open for HQ#73

- Repeat these checks on the provided lab, including how files get into it (upload, URL, or form), since reading from a local disk path will not carry over.
- Get the full No Code Track guidelines: `CONTEXT.md` contains only their first sentence, and not the five required questions.
- Find out which models the provided lab offers and run one chat call and one embedding call there.
- Insert into a vector store, restart, and confirm what survives.
- Run the template's Question and Answer chain once in the lab (constraint 8) and paste one Retrieve Chunks item there, to close Adam's open points 1 and 2 on the real environment. `n8n/lab-check-retrieval-open-points.json` does both in one run: import it, set the two model credentials, upload the PDF and the news CSV in its form, and copy the Report node's output. It ran on the local instance on 17 Nov: through the form before the fix (executions 12 and 13, chain crash recorded in the Report), and from the command line after the fix with every node succeeding.
- Check the course template JSON (`Project-2 RAG [Template]_v_2.json`, not available to this check) for its node versions and settings.
- Added 2026-11-23, for the Agentic RAG design (`component-interfaces-draft.md`):
  - Load the PDF in the lab with **Split Pages in PDF** added to the Default Data Loader options, and check that filing chunks carry `loc.pageNumber`. Adam's template run had none, which fits the option being absent: n8n then loads the PDF as one document.
  - Run one **Call n8n Sub-Workflow Tool** from an AI Agent in the lab and check that it returns `score` and metadata. Also record the AI Agent node version the lab offers: from version 3 the agent hands tool calls to the workflow engine, while Leo's local tests used version 1.7, so the `intermediateSteps` output may look different.
  - Create a data table in the lab, load the parsed prices, and read it from a tool.
  - Re-run the retrieval-path comparison with Clear Store off (caveat above).
