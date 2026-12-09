# AGENTS.md: GlobalEdge POC

This file is for the AI agents working in this repo: **Gemini** (designer), **Claude** (interpreter and reviewer) and **Codex** (builder). Read this file first, every session. A human (Leo) owns the repo and makes the final call on everything.

## What we are building

A proof of concept: brokers ask questions in plain English about the morning's news, SEC filings and prices, and get sourced answers. It is built as n8n workflows on Leo's local instance. The hand-in is a PDF deck with canvas screenshots, example inputs and outputs, and benchmarks. Nothing has to run in the course lab. So every workflow must be **readable in a screenshot** and **measurable**.

## Read order

Read these at the start of every session, in this order:

1. `AGENTS.md` (this file): rules and handoff formats
2. `STATUS.md`: current state, the latest handoff, open questions
3. `BUSINESS_CONTEXT.md`: what the system must do, and the data dictionary
4. `docs/ARCHITECTURE.md`: the agreed design (Gemini's, based on the team draft)
5. Only what your task needs:
   - `docs/component-interfaces-draft.md`: the team's interface contract (JSON in and out for each component)
   - `docs/lab-feasibility.md`: what has actually been tested on the n8n instance, and the known pitfalls
   - `docs/tasks/<task>.md`: your task spec, if you are Codex

If anything in the files you read conflicts, stop and record it in `STATUS.md` under **Open questions**. Don't resolve it yourself.

## Roles and who may edit what

| File or area | Leo | Gemini | Claude | Codex |
|---|---|---|---|---|
| `BUSINESS_CONTEXT.md` | edits | read | read | read |
| `docs/component-interfaces-draft.md` | edits (team-owned) | read | read | read |
| `docs/ARCHITECTURE.md` | approves | **writes** | read | read |
| `docs/tasks/*.md` | approves | read | **writes** | read |
| n8n workflows, `n8n/*.json` | approves | — | read | **writes** |
| `docs/benchmarks.md` | read | — | reviews | **writes** |
| `STATUS.md` | edits | updates | updates | updates |
| `docs/status-archive.md` | — | append | append | append |

- **Gemini (designer).** Turns the business context and the team draft into `docs/ARCHITECTURE.md`. Builds on `component-interfaces-draft.md`; doesn't replace it. Changes the architecture only to resolve a conflict Leo has confirmed, and records every change in the decision log at the bottom of `ARCHITECTURE.md`.
- **Claude (interpreter and reviewer).** Splits the architecture into small task specs in `docs/tasks/`, one workflow or sub-workflow per task. Reviews Codex's work against the spec and gives a verdict in `STATUS.md`. Doesn't build workflows.
- **Codex (builder).** Builds and tests workflows on the local n8n instance, exports them to `n8n/`, and records evidence in `docs/benchmarks.md`. Doesn't change the architecture or specs. If a spec can't be followed as written, report why under Open questions.

Agents never change an interface defined in `component-interfaces-draft.md` (field names, `status` values, envelope). Those belong to the team. Propose the change under Open questions.

## Git

Leo commits. Agents **don't commit, push, or switch branches**. Leave changes in the working tree, and list every file you changed in your handoff.

## n8n instances

Leo runs **two parallel local n8n instances** (loopback only, updated 2026-11-24):

| Item | Value |
|---|---|
| Primary instance (v3.x) | **n8n `3.4`** at `http://127.0.0.1:5679` — **primary build, MCP, and `n8n/*.json` export target** for all Design C workflows |
| Secondary instance (v2.x) | **n8n `2.49`** at `http://127.0.0.1:5678` (secondary local instance; updated from `2.43.7`; MCP supported since ≥ 2.13) |
| Access for agents | n8n instance-level MCP server targeting primary **`3.4`** (`http://127.0.0.1:5679`; verify in Phase 0 before editing) |
| Models | **OpenAI production stack** via n8n `3.4` credential **`OpenAI account`** (locked 2026-12-01; local Ollama `qwen2.5:7b` / `nomic-embed-text` retired): **`gpt-6-luna`** (agent/chat & E6 Feed-Everything), **`text-embedding-3-small`** at **`512` dimensions** (embeddings), and **`gpt-6.2-astra`** (Phase 4 judge). Refer to credentials by name only; check `Paid key in use` in `STATUS.md` and log paid API call counts in handoffs |

**Rules**

- **Naming.** `GE · <component> (<issue>)`, e.g. `GE · price tool (HQ#70)`. Throwaway test workflows end in `(temporary)`, and you delete them, or list them for deletion, when the task is done.
- **Export after every change.** Save the workflow to `n8n/<kebab-name>.json`. The repo copy must match the instance.
- **Credentials.** Refer to credentials by name only. Never put keys in a workflow, a file, or a prompt. Agents don't create credentials that hold paid keys; Leo does. Local `.env` / API key files are gitignored via `.gitignore` and must never be committed.
- **Activation.** You may activate workflows on the local instance for testing. Before running anything that calls a **paid** API, check that `STATUS.md` says a paid key is in use, and log the run count in your handoff.
- **Screenshot-ready canvas.** Name nodes by what they do, not "Code1". Lay nodes out left to right. Add one sticky note per workflow covering purpose, input, output and issue number. The canvas goes into the deck as it is.
- **Follow the contract.** Use the input and output shapes in `component-interfaces-draft.md`: `snake_case`, the `status` values, `is_sample`, and the citation fields.
- **Database access.** Agents may read n8n's SQLite database for aggregate evidence only, never vectors, and list each query in the handoff. They never write to it; every write goes through n8n (MCP or a Data Table node in a temporary workflow).

**Known pitfalls** (the evidence is in `docs/lab-feasibility.md`)

- The Simple Vector Store loses its contents on restart. Re-run ingestion, and log the chunk count.
- Keep `Clear Store` **OFF** on every Vector Store Insert node (when ON, n8n wipes earlier batches per 200-item batch). Increment the `_vN` memory key on every re-ingest and verify zero duplicate `chunk_id`s in E0 probes.
- Always use **`vectorStoreInMemory` ≥ `1.2`** (`1.4` verified in Phase 0 on n8n `3.4.0`). At `≤ 1.1`, n8n prefixes the memory key with the workflow ID, so ingestion and search sub-workflows silently read different stores.
- The Simple Vector Store has no metadata filter. News and filings go in separate memory keys.
- Don't use the Question and Answer chain (design A). It drops metadata, so answers can't cite.
- Don't name a metadata field `source`; the Default Data Loader overwrites it. Use `outlet`.
- For raw PDF ingestion, **`Extract from File` (`pdf`, `joinPages: false`)** is the primary path (verified in Phase 0 T01 exec 7 on n8n `3.4.0`: 126 non-empty pages, `0` tabs, `0` garbled chars on Tesla), with `Default Data Loader` (`Split Pages: ON`) as the §9 fallback (tabs still appeared on 50 of 149 Tesla chunks). Map pages to companies (1–29 Alphabet, 30–61 Amazon, 62–88 Apple, 89–126 Tesla) and keep whitespace normalization as a safeguard. *(Raw PDF loading may be replaced by Chris's pre-chunked D4 files once PR #5 is approved.)*
- Load news one row per item, so `title`, `url` and `published_at` survive as metadata.
- Prices never go through retrieval. Calculations are deterministic and report the dates they actually used.
- The old `@langchain/core` override (constraint 8 in `n8n-local/package.json`) was for npm `1.123.92` and does **not** apply to the Docker `3.4.0` (`@langchain/core` `1.2.8`, verified clean in Phase 0 T01) or `2.49.5` instances. Always record which instance (`3.4.0` primary vs `2.49.5` secondary) and AI Agent node version produced each `n8n/*.json` export and benchmark row so node schemas don't drift.

## Evidence and claims

- Every result you report is either **verified** (name the workflow and execution ID: "ran, execution 14") or **unverified** ("author-reported, not reviewed"). Never present an unverified result as fact.
- For every finished task, Codex adds a row to `docs/benchmarks.md`: date, workflow, execution ID, question or input, a short output summary, pass or fail against the acceptance criteria, latency, model, and retrieval settings (top_k, chunk size).
- Use mock data only when it is labelled `is_sample: true`.

## Status updates

**Read `STATUS.md` before starting. Update it before finishing.**

- Overwrite **Current state** and **Handoff**. Don't leave old content in them.
- Add one line to the top of **Log**.
- When the Log passes about 20 lines, move the oldest lines to `docs/status-archive.md`.

## Handoff formats

Use the format for your role in the **Handoff** section of `STATUS.md`.

### Gemini → Claude: design ready

```
From: Gemini   To: Claude   Date:
Design: docs/ARCHITECTURE.md, sections <…>
Changed since last version: <…, or "first version">
Based on: component-interfaces-draft.md (interfaces unchanged / proposed change in Open questions)
Ready to split into tasks: <components>
Assumptions Leo should check: <…>
```

### Claude → Codex: task ready

```
From: Claude   To: Codex   Date:
Task: docs/tasks/<id>.md (<issue>)
Build: <one workflow / sub-workflow>
Watch out for: <pitfalls that apply>
```

Every task spec in `docs/tasks/<id>.md` uses this template:

```
# <id>: <title> (<issue>)
Goal: one sentence
Architecture section: docs/ARCHITECTURE.md#<…>
Input: JSON example (from the interface contract)
Output: JSON example (from the interface contract)
Nodes expected: list, with node types
Test data: which file and rows, or the exact input
Acceptance criteria:
- [ ] …
Out of scope: …
```

### Codex → Claude: build ready for review

```
From: Codex   To: Claude   Date:
Task: <id> (<issue>)
Workflow: <name> (n8n id <…>), exported to n8n/<file>.json
Tests: execution <ids>; acceptance criteria met: <x of y>
Benchmarks: docs/benchmarks.md rows added: <n>
Deviations from spec: <…, or none>
Files changed: <list>
Paid API calls: <count, or none>
```

### Claude → Leo: review verdict

```
From: Claude   To: Leo   Date:
Task: <id> (<issue>)
Verdict: approve / changes needed / blocked
Checked: <criteria, executions inspected>
Issues: <…, with the level: design, spec or build>
Ready to commit: <files>
```

When something fails, name the level that was wrong (**design**, **spec** or **build**), so the fix goes to the right file.
