# n8n workflows

## Deploy Design C on another n8n 3.4

The exports here come from n8n `3.4.0` with AI Agent `3.1` and `vectorStoreInMemory` `1.4`. To run the whole system somewhere else, you need six workflows, four Data Tables, one OpenAI credential and the D4 data files.

### Workflows

| File | Role |
|---|---|
| `ge-agent-query.json` | **The main workflow.** A broker question comes in through its chat. The agent answers using the three tools, the answer gate checks it, and one audit row is written before the reply |
| `ge-search-news.json` | Sub-workflow tool `search_news` (memory key `ge_poc_news_v1`) |
| `ge-search-filings.json` | Sub-workflow tool `search_filings` (memory key `ge_poc_filings_v1`) |
| `ge-price-tool.json` | Sub-workflow tool `get_prices`, which reads the `ge_prices` table |
| `ge-judge-stub.json` | A placeholder the main workflow calls after each answer. The real judge isn't built yet, but the main workflow references this one, so import it |
| `ge-ingestion.json` | Run once, by hand, to load the data and test the load |

`ge-prune-price-loads.json` is optional maintenance: it deletes older price loads after repeated ingestions. Nothing else is needed to run the system. The `*-tests.json` files, `ge-tool-error-stub.json`, `ge-tool-throw-stub.json`, the two `ge-phase-0-*` files, and the three `lab-*` files are test harnesses or Phase 0 and lab checks. `ge-agent-query-draft.json` is Codex's repaired editor draft of the main workflow (see **Known issue** below).

### Before importing

- **Credential:** create an OpenAI credential, ideally named `OpenAI account`, with access to `gpt-6-luna` and `text-embedding-3-small`. After importing, select it on the chat model in `ge-agent-query`, and on the embeddings nodes in both search tools and in `ge-ingestion`.
- **Data files:** copy `data/out/news_records.jsonl`, `data/out/filing_chunks.jsonl` and `data/out/price_records.csv` to `/home/node/.n8n-files/data/out` inside the n8n container. Or change `data_dir` in `ge-ingestion`'s **Ingestion Config** node.
- **Audit table:** create the Data Table `ge_audit_log` by hand, with these 20 columns:
  - number: `iteration_count`, `agent_latency_ms`;
  - boolean: `citation_check_passed`;
  - string: `timestamp`, `execution_id`, `question`, `status`, `evidence_status`, `answer`, `tools_called`, `returned_chunk_ids`, `cited_chunk_ids`, `citation_fault_detail`, `agent_status_tag`, `agent_draft`, `error_detail`, `chat_model`, `embedding_model`, `memory_keys`, `run_config`.

  Without this table, every question gets the fail-closed audit-error reply. The ingestion workflow creates the other three tables (`ge_prices`, `ge_ingestion_log`, `ge_maintenance_lock`) if they don't exist. Every workflow finds its tables by name, so nothing needs re-linking.

### Setup order

1. Import `ge-search-news.json`, `ge-search-filings.json`, `ge-price-tool.json` and `ge-judge-stub.json`, and publish each one.
2. Import `ge-ingestion.json`, select the credential, and run it once from the editor. A good run loads 489 news chunks, 345 filing chunks and 500 price rows across 23 tickers. All five test passages come back in their top 5, and the run is logged in `ge_ingestion_log`. It makes about 10 paid embedding calls.
3. Import `ge-agent-query.json`, select the credential, and publish it. Ask a test question in its chat, for example Q01: *"Based on this week's news sentiment around Amazon, would you classify the current signal as bullish or bearish, and does the price data support that?"* Expect a reply in about 5–20 seconds and one new `ge_audit_log` row.

**Workflow IDs.** The agent calls the tools and the judge stub by workflow ID.
- **Imported with the command line** (`n8n import:workflow --input=<file>`): the IDs in the files are kept, so the links work as they are.
- **Imported through the editor's Import from File:** each workflow gets a new ID. Open `ge-agent-query` and re-select the target workflow in four nodes: `search_news`, `search_filings`, `get_prices` and `Start Judge`.

**After an n8n restart.** The search stores are in memory, so a restart empties them. Re-run `ge-ingestion` with a new `key_version` in its Ingestion Config (for example `v2`); it refuses a key it has used before. Then set `memory_key` in the **Search Config** node of both search tools to the new keys (`ge_poc_news_v2`, `ge_poc_filings_v2`). Each re-run also adds a new price load of 500 rows, and the price tool reads the newest completed load. `ge-prune-price-loads` can remove the older loads.

**Known issue: the `get_prices` input type (Codex, 2026-12-09).** Re-selecting the price workflow in the agent's `get_prices` node, or letting the editor refresh that node, can change its `tickers` input from text to an array. The model still sends text such as `AAPL`, so every price question fails with `Invalid input for 'tickers' [item 0]` before the price tool runs (editor runs 337–341). The fix is one expression: in `get_prices`, set `tickers` to `{{ $fromAI('tickers', 'Comma-separated full ticker symbols.', 'string', '').split(',') }}`, which splits the text into an array. `ge-agent-query-draft.json` already has it, and Codex's draft retests passed (342 for AAPL, 345 for unsupported XOM). Otherwise the draft matches `ge-agent-query.json`: the same prompt and the same gate code. If you import through the editor and have to re-select the workflows, start from the draft or apply this fix.

## Lab and feasibility workflows

Import any of these with **Import from File** in the n8n workflow menu.

| File | Use | Before running |
|---|---|---|
| `lab-check-retrieval-open-points.json` | **Run in the lab.** Checks Adam's retrieval open points 1 and 2; results land in the Report node. | Pick the lab's credential on **Embeddings** and **Chat model**, then upload `data/sec_filings_10q.pdf` and `data/global_news.csv` in its form. |
| `lab-feasibility-ingestion.json` | Local test behind the ingestion results in `docs/lab-feasibility.md`. | Change `/path/to/globaledge-poc/data/` in the Read nodes to your own `data/` folder (forward slashes), and select your own Ollama credential. |
| `lab-feasibility-retrieval-paths.json` | Local test behind the retrieval-path results in `docs/lab-feasibility.md`. | Same as above. |

Each workflow also carries these steps in a sticky note on its canvas. The two local tests expect Ollama with `qwen2.5:7b` and `nomic-embed-text`.

## Memory keys and Clear Store (changed 2026-11-23)

Every vector store insert node has **Clear Store off**. With it on, n8n empties the store before every embedding batch of 200 chunks, so only the last batch survives. Adam found this in the lab (sample run 2), and n8n's source confirms it (`n8n@1.123.0`, vector store insert operation). With it off, running the workflow again into the same memory key doubles every chunk, so:

- **Lab:** before each new run of `lab-check-retrieval-open-points.json`, raise the version suffix on its keys (`globaledge_leo_check_filings_v1`, `globaledge_leo_check_news_v1`) on every vector store node. The lab's in-memory store is shared by every lab user, so keep the keys unique to us.
- **Local:** a command-line run starts with an empty store. In the editor, change the keys before running again, or restart n8n.
