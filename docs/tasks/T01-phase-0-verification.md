# T01: GE · phase 0 verification (HQ#73)

> **Status: ready for Codex (approved by Leo, 2026-12-01).** T00 is approved, so copy `compareChunks` from its reviewed `Report` node. Open questions 1, 2, 4, 5 and 8 are answered; question 3 doesn't block this task.

Goal: prove, on n8n `3.4` at `http://127.0.0.1:5679`, the six things Design C depends on before anyone builds Phases 1–4, and record the exact shapes the later Code nodes will parse.

Architecture section: `docs/ARCHITECTURE.md#9-phased-delivery-verification-gates-and-fallbacks` (Phase 0 row), v1.7, with §2, §3.1, §3.2, §4.1, §4.3, §5.1, §6.2, §8.1 and §8.2. Gate: Phase 0 + E1.

Input:

Tool-call arguments for the probe (interface contract §2.3; `section` is untagged here, so it must be ignored and left out of `filters_applied`):

```json
{ "query": "demand and pricing risks", "ticker": "TSLA", "section": "Risk Factors" }
```

Agent question: `What risk factors does Tesla describe? Cite the chunk_id for each point.`

Output:

Probe response (interface contract §2.4, mock values):

```json
{
  "status": "ok",
  "evidence_status": "found",
  "filters_applied": ["ticker"],
  "items": [
    {
      "chunk_id": "filing:112:1",
      "chunk_text": "[filing:112:1 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 112]\n…",
      "score": 0.71,
      "source_type": "filing",
      "company": "Tesla, Inc.",
      "ticker": "TSLA",
      "title": "Tesla, Inc. Form 10-Q",
      "outlet": null,
      "published_at": null,
      "filing_period_end": "2026-03-31",
      "filing_page_pdf": 112,
      "url": null,
      "is_sample": true
    }
  ]
}
```

`evidence_status` is a placeholder here (`found` when there is at least one item, else `none`). No score cutoff exists until E8, so nothing may be claimed from it.

`Phase 0 Report` output (throwaway diagnostic, not an interface; mock values). Every check in the table below appears, as `pass`, `fail` or `not_run`. A check whose data is missing is `not_run`, never `pass`:

```json
{
  "task": "T01",
  "is_sample": true,
  "execution_id": "…",
  "overall": "pass",
  "checks": [{ "id": "P0-5", "result": "pass", "detail": "126 pages, 0 empty, 4 of 4 covers matched" }],
  "replay_vs_agent": {
    "page_overlap_check": { "note": "Same PDF page does not mean same chunk.", "pages_in_both": [111, 112] },
    "chunk_parity_check": { "compared_by": "chunk_id", "chunks_in_both": 5, "only_in_replay": 0, "only_in_agent": 0, "without_key": { "replay": 0, "agent": 0 }, "same_chunks": true }
  },
  "raw_question_vs_agent": { "page_overlap_check": {}, "chunk_parity_check": {} },
  "intermediate_steps_keys": { "step": [], "action": [], "observation_type": "string" }
}
```

`overall` is `pass` only when every gate check passes, `incomplete` when any gate is `not_run`, else `fail`.

Nodes expected:

Two throwaway canvases, because the store-sharing and sub-workflow checks need a caller and a separate callee:

1. `GE · phase 0 verification (HQ#73, temporary)`: the harness, Manual Trigger → Report.
2. `GE · phase 0 search probe (HQ#73, temporary)`: the sub-workflow the agent calls.

Harness, left to right on **one serial main path** (as in the lab-check workflow), so the Report runs once. Check nodes have On Error = Continue, and the Report reads each node by name inside a `try`, so one failure still leaves a full Report:

| Node | Type |
|---|---|
| `Phase 0 Notes` | stickyNote (purpose, input, output, HQ#73, memory key, table, date) |
| `Run Phase 0` | manualTrigger |
| `Phase 0 Config` | set: `data_dir` = `/home/node/.n8n-files/data`, `question`, `contract_input` (the Input example), `is_sample: true` |
| `Read 10-Q PDF` | readWriteFile |
| `Extract PDF Pages (Join Pages Off)` | extractFromFile, `pdf`, `options.joinPages: false` |
| `Check Page Split` | code (path A, P0-5) |
| `Insert Filings (Clear Store Off)` | vectorStoreInMemory ≥ 1.2, `insert`, key `ge_phase0_filings_v1`, `clearStore: false` |
| ↳ `PDF Loader (Split Pages)`, `PDF Splitter (1000/100)` | documentDefaultDataLoader 1.1 (`binary`, `pdfLoader`, `textSplittingMode: custom`, `splitPages: true`), textSplitterRecursiveCharacterTextSplitter |
| ↳ `Embeddings (text-embedding-3-small, 512d)` | embeddingsOpenAi 1.2, credential `OpenAI account`, model `text-embedding-3-small`, **`options.dimensions: 512`**, other options left at default |
| `Check Split Pages Chunks` | code (path B, P0-6) |
| `Pick Known Chunks` → `Probe Known Chunks` | code (three chunks from the Insert output) → executeWorkflow → probe, once per item (P0-7) |
| `Probe Contract Input` | executeWorkflow → probe, with the Input example (P0-8) |
| `Probe Raw Question` | executeWorkflow → probe, with `question` |
| `Phase 0 Agent` | agent 3.1: Max Iterations 5, Return Intermediate Steps on, memory off, On Error = Continue (using error output) |
| ↳ `Chat Model (gpt-6-luna)` | lmChatOpenAi 1.3, credential `OpenAI account`, model by ID `gpt-6-luna`, temperature 0, **Max Retries 0**, Use Responses API at its default (on), **no Built-in Tools** |
| ↳ `search_filings_probe` | toolWorkflow 2.2 (source `database`) |
| `Extract Agent Steps` | code: one item per tool call, with its exact `toolInput`, plus the chunks it returned |
| `Probe Replay` | executeWorkflow → probe, once per item, with the agent's own arguments |
| `Compare Chunks` | code (P0-10, P0-11) |
| `Create Table` → `Insert Rows` → `Get by Ticker` → `Update Row` → `Upsert Row` → `Delete Rows` → `Get Remaining` → `Delete Table` | dataTable (P0-12) |
| `Phase 0 Report` | code |

Probe: `When Called by Agent` (executeWorkflowTrigger: `query` required, `ticker` and `section` optional) → `Retrieve Filing Chunks` (vectorStoreInMemory ≥ 1.2, `load`, same key, `topK` 15, metadata on, **Always Output Data on**) → `Format Probe Response` (code: page map, Tesla whitespace, citation header, ticker filter, first 5 by score, one object out), plus its own `Embeddings (text-embedding-3-small, 512d)` with the same settings as the harness, and a sticky note. Both workflows save their executions, so the paid calls can be counted.

**Chunk comparison**

`Compare Chunks` holds **T00's `compareChunks(left, right)` copied character for character**, so the same rules apply: unknown pages never overlap, page overlap is reported apart from parity, keys are never mixed, no-key chunks never match, and nothing is claimed when a side is empty. It runs twice:

- **Replay vs agent (gate).** The agent's own arguments sent straight to the probe, against what the agent saw in `intermediateSteps`. Same query and same store, so anything but `same_chunks: true` means the tool or `intermediateSteps` lost or changed chunks.
- **Raw question vs agent (recorded, not a gate).** The agent rewrites queries, so a difference is expected. This is the Clear-Store-off re-run that `docs/lab-feasibility.md` says is still owed.

Pass `text` = `chunk_text` and `page` = `filing_page_pdf`. Pass `chunk_id` only if P0-6 finds no collisions. If two different chunks share a `chunk_id`, pass `chunk_id: null` for every chunk so the comparison uses text, and report the collision.

**Build notes**

- Re-running the insert into the same key doubles every chunk. Bump `ge_phase0_filings_vN` in **both** workflows, or P0-7 fails on repeats.
- Memory key on ≥ 1.2 is a resource locator: `{ "__rl": true, "mode": "id", "value": "ge_phase0_filings_v1" }`.
- Without Always Output Data, an empty store stops the probe and the tool fails with "did not return a response". With it on, one empty item arrives; treat that as zero items and return `status: "error"`.
- Restarting or recreating the container empties the store.
- The Embeddings node defaults to **1536** dimensions. Set 512 on **both** Embeddings nodes: a mismatch may show up as wrong scores rather than an error. P0-14 catches it.
- If the API rejects temperature 0 for `gpt-6-luna`, remove the setting, record it, and carry on (§6.2 allows "0, or lowest supported"). Leave reasoning effort unset.
- Built-in Tools (web search, file search, code interpreter) stay off, or the agent can answer from outside the data.
- Attach `OpenAI account` by name. If either model is refused (unknown model, no access, quota), report it and stop. Don't substitute another model.
- `data_dir` is a path inside the container, not on the Mac. It is read-only: if a write fails there, that is intended.
- Don't touch any `ge_poc_*` key or `ge_*` table except `ge_phase0_crud_temporary`.

**What is already known about the 3.4 instance**

Claude read these on 2026-12-01 from the running container's configuration and n8n source. **No workflow was run, so treat them as expectations to confirm, not results.**

| Fact | Consequence for this task |
|---|---|
| n8n is `3.4.0` in Docker, `N8N_RELEASE_TYPE=rc`, external task runners. `@langchain/core`: one copy, `1.2.8` | The `n8n-local/package.json` override in `AGENTS.md` doesn't apply here. Confirm by running the AI nodes |
| n8n's default file access is limited to `~/.n8n-files`. The repo's `data/` is bind-mounted read-only at `/home/node/.n8n-files/data` (applied 2026-12-01, checksums match) | Read from that path. No environment variable changes. n8n's own Read node hasn't been run against it: that is P0-4 |
| `OpenAI account` (type `openAiApi`) is the only credential on `3.4`. Whether it can call `gpt-6-luna` and `text-embedding-3-small` hasn't been tested | P0-14 makes the first live calls. Ollama is retired; no Ollama node or credential is used |
| `embeddingsOpenAi` latest is 1.2: dimensions default 1536, 512 documents per request, Strip New Lines on, no retry setting. The Insert node embeds 200 chunks at a time | One Insert batch is one request. 468 chunks make 3 |
| `lmChatOpenAi` latest is 1.3: Responses API on by default, 2 retries by default | Max Retries 0, so every chat request is visible. Record the Responses API setting; it may affect the step shape (P0-9) |
| Each embedding request is logged as a run of the Embeddings node, and each chat request as a run of the Chat Model node | The execution data is the source for the paid-call count |
| `vectorStoreInMemory` ≤ 1.1 prefixes the memory key with the workflow id. From 1.2 keys are shared between workflows. The old `n8n/lab-*.json` files use 1.1 | Use **≥ 1.2** (3.4 offers up to 1.4). On 1.1, ingestion and the search sub-workflows would silently use different stores |
| `agent` default is 3.1, `toolWorkflow` default 2.2 | Use these. From 2.1 the tool returns all items of the sub-workflow's last node |
| Agent v3.1 builds each step as `{ action: { tool, toolInput, log, messageLog, toolCallId, type }, observation, itemIndex }`, where `observation` is a JSON **string** holding an **array** of the tool's item JSON | Expected shape for P0-9. If the run differs, the run wins |
| Manual and chat executions use a sub-workflow's draft; other modes use the published version | Publish the probe, and re-publish after each edit |
| `/mcp-server/http` on 5679 answers `401` without a token | The endpoint exists. P0-2 checks that Codex's client is on 5679 |

Test data:

- `data/sec_filings_10q.pdf`, all 126 pages, read from `data_dir`, `/home/node/.n8n-files/data`. Everything is `is_sample: true`.
- Known-chunk probes: one Alphabet chunk (pp. 1–29, among the first 200 inserted), one Apple chunk (62–88) and one Tesla chunk (89–126, in the last batch), picked from the Insert node's own output. The query is the chunk's own text, with its ticker. Use the chunk's `pageContent` exactly as the Insert node emitted it. Searching for a chunk by its own text tests whether it is in the store, not how good retrieval is (that is E2).
- Data table `ge_phase0_crud_temporary`, three real rows from `data/stock_price_details.csv`:

```json
[
  { "date": "2026-04-22", "ticker": "AMZN", "close": 255.3600006103516, "volume": 35978900, "ohlc_anomaly": false, "is_sample": true },
  { "date": "2026-04-23", "ticker": "0700.HK", "close": 495.2000122070313, "volume": 23497367, "ohlc_anomaly": false, "is_sample": true },
  { "date": "2026-02-04", "ticker": "USDJPY=X", "close": 155.7989959716797, "volume": 0, "ohlc_anomaly": true, "is_sample": true }
]
```

Acceptance criteria:

Gate checks. Record each result with its execution ID:

- [ ] **P0-1 Versions.** n8n version and release type, and the typeVersion of `agent`, `toolWorkflow`, `lmChatOpenAi`, `embeddingsOpenAi`, `vectorStoreInMemory`, `documentDefaultDataLoader`, `extractFromFile` and `dataTable`, recorded from the instance.
- [ ] **P0-2 MCP.** The client is connected to `http://127.0.0.1:5679` and reports `3.4`. Both instances run on this machine, so prove it isn't `2.49` on 5678 before the first edit.
- [ ] **P0-3 AI nodes load.** Agent, chat model, embeddings, loader, vector store and tool nodes all execute with no `@langchain/core` or `instanceof` type error.
- [ ] **P0-4 File read.** `Read 10-Q PDF` returns the binary from `/home/node/.n8n-files/data/sec_filings_10q.pdf` (999,782 bytes). If the mount is missing, report `not_run` and stop; don't fall back to a Form Trigger or change container settings.
- [ ] **P0-5 PDF path A.** `joinPages: false` gives an array of 126 strings. Pages 1, 30, 62 and 89 contain Alphabet, Amazon, Apple and Tesla. Record: empty pages, pages with no newline (`line_from` needs newlines), tab count on pages 89–126, and total characters (382,620 expected on the older instance; a difference is recorded, not failed).
- [ ] **P0-6 PDF path B.** Every chunk the Insert node emits carries `metadata.loc.pageNumber`, covering 126 distinct pages. Record the chunk count (468 on `1.123.92`; a difference is recorded, not failed) and the number of `filing:<pageNumber>:<loc.lines.from>` values shared by two different texts.
- [ ] **P0-7 Store shared across workflows, Clear Store off.** The probe, a separate workflow, returns each of the three known chunks, matched on `text` by T00 rule 3 after removing the citation header, with no repeated chunk in any response. Alphabet is the early-batch proof: with Clear Store on, only the last batch would survive.
- [ ] **P0-8 Sub-workflow tool.** The agent calls `search_filings_probe`, and its observation carries the contract envelope and a numeric `score` on every item. Called with the Input example, the probe returns `filters_applied` of exactly `["ticker"]`.
- [ ] **P0-9 `intermediateSteps` captured.** One complete real step is saved, with how `observation` must be parsed. If it differs from the expected shape above, say how.
- [ ] **P0-10 Replay parity.** `replay_vs_agent.chunk_parity_check.same_chunks` is `true`, and `pages_in_both` contains no `null`.
- [ ] **P0-12 Data Table CRUD.** Create, insert 3, read by ticker (`0700.HK` and `USDJPY=X` come back as exact strings), update, upsert, delete, read back 0, drop. `volume: 0` returns as a number and the booleans as booleans.
- [ ] **P0-14 OpenAI stack live.** `gpt-6-luna` and `text-embedding-3-small` both answer through `OpenAI account`. Vectors in **both** workflows' Embeddings run data have 512 numbers. Each known chunk of P0-7 scores at least 0.99 against itself (same text, model and dimensions; an identity check, not an evidence cutoff). Record the exact model ID returned, whether temperature 0 was accepted, and the Responses API setting.

Recorded, not pass or fail:

- [ ] **P0-11** `raw_question_vs_agent`, as both checks.
- [ ] **P0-13** Sub-workflow dispatch overhead in ms (caller node time minus probe execution time, over the three known-chunk probes, so no extra paid calls), and agent wall time (§8.1).

Evidence and hygiene:

- [ ] `compareChunks` is identical to T00's (diff shown), and T00's a–f stub cases pass through `Compare Chunks`, including its own mapping from items to `{ chunk_id, text, page }`. Recorded as **stubbed**, on a row separate from the n8n runs.
- [ ] One `docs/benchmarks.md` row per execution, naming instance `3.4`, agent typeVersion, chat model and temperature, embedding model and dimensions, `top_k` 15 → 5, chunk size 1000/100, and that execution's paid calls. A `Phase 0 captured shapes` section holds one real `intermediateSteps` step and one probe response, with chunk text cut to 200 characters.
- [ ] Handoff proposes, for Claude and Leo to confirm: PDF path A or B, sub-workflow tool or built-in fallback. Codex doesn't lock either.
- [ ] Both workflows exported to `n8n/ge-phase-0-verification.json` and `n8n/ge-phase-0-search-probe.json`, one canvas screenshot each, every node named by function.
- [ ] Both workflows, the `ge_phase0_*` memory key and any leftover table are **listed for deletion** in the handoff. Delete after Claude's review and Leo's OK, not before.
- [ ] **Exact paid API call count, in both the handoff and `docs/benchmarks.md`.**
  - Before the first run, check that `STATUS.md` says a paid key is in use.
  - Count from execution data, for **every** execution including failed and repeated ones: each run of an Embeddings node and each run of the Chat Model node is one call. Probe executions have their own records; count each call once.
  - `docs/benchmarks.md` gives, per execution: embedding calls, chat calls, and tokens where n8n reports them. The handoff line reads `Paid API calls: <total> (<n> text-embedding-3-small, <n> gpt-6-luna)`, and the benchmark rows add up to that total.
  - One clean run should make `ceil(chunks / 200) + 5 + 2N` embedding calls (insert batches, three known chunks, the contract input, the raw question, then N agent searches and N replays) and one chat call per agent turn, where N is the agent's tool calls. At 468 chunks, N = 1 and 2 turns, that is 10 + 2 = 12. Explain any difference.
  - n8n can't show a retry inside the Embeddings node, so state the total as "calls recorded by n8n". Estimates are labelled as estimates.
- [ ] No key appears in either export, the benchmarks or the handoff, and no Ollama node is in either workflow.

Out of scope:

- News ingestion, price parsing, `get_prices`, the real `search_*` tools, system prompt, answer record, audit log, judge.
- Score calibration (E8), retrieval quality (E2), tool-choice accuracy (E3), and building any §9 fallback. If a gate fails, report it and stop.
- The judge model `gpt-6.2-astra` (Phase 4). T01 makes no judge calls.
- Changing container settings, mounts or environment variables, and creating or editing credentials (Leo).
- `2.49`, `docs/ARCHITECTURE.md`, `docs/component-interfaces-draft.md`, commits and pushes.
