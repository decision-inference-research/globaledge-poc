# Phase 0 (T01) Sanitized Execution Archive (`HQ#73`)

Durable, sanitized execution records for Phase 0 (`T01`) on local **n8n `3.4.0-rc`** (`http://127.0.0.1:5679`), archived in fulfillment of Richard's PR #8 cleanup condition ([`#issuecomment-7451202753`](https://github.com/decision-inference-research/globaledge-poc/pull/8#issuecomment-7451202753)) prior to deleting the two temporary Phase 0 workflows from the n8n instance.

## Linked artifacts

- **PR #8 (merged into `main` at `58b66b9`):** [`decision-inference-research/globaledge-poc#8`](https://github.com/decision-inference-research/globaledge-poc/pull/8)
- **Task spec:** [`docs/tasks/T01-phase-0-verification.md`](../../docs/tasks/T01-phase-0-verification.md)
- **Benchmark ledger:** [`docs/benchmarks.md`](../../docs/benchmarks.md) (section `T01 · Phase 0 verification (HQ#73)`)
- **Workflow exports & canvases:**
  - Harness: [`n8n/ge-phase-0-verification.json`](../../n8n/ge-phase-0-verification.json) (`89noTXVkJu4KSXrq`, exported `versionId`: `b3fdc97d-2b75-4871-87ca-6bbf23261322`, post-replay clean export without pin data; live execution 7 ran `199347a9-234e-42aa-ae54-fb2a81f97a2d`, and saved-output Report replay 25 ran `790d2b75-8831-4771-a4b8-886a7c6240e5`) · [canvas](../../docs/t01-verification-canvas.jpg)
  - Search probe: [`n8n/ge-phase-0-search-probe.json`](../../n8n/ge-phase-0-search-probe.json) (`Dq0nqzy5pCwfYC9W`, `versionId`: `c0d30476-3d00-42c5-a114-06ce93d7e165`, exact match to executions 8–24) · [canvas](../../docs/t01-search-probe-canvas.jpg)

## Archived executions

All 19 records reconcile against `docs/benchmarks.md` (`wall_ms`, embedding counts/dimensions, chat token totals `24,716 / 1,094`, replay parity `17/17`, and `overall: "pass"` across all 14 checks in execution 25). Executions `1–6` (incomplete first live attempt where `temperature: 0` returned HTTP 400) were not requested and are not included here.

| Exec ID | File | Workflow | Role | Wall ms | Size (bytes) | SHA-256 (12) |
|---:|---|---|---|---:|---:|---|
| 7 | [`execution-07.json`](execution-07.json) | Harness (`89noTXVkJu4KSXrq`) | Live run: 472 chunks inserted, 3 known + contract + raw probes, 6 agent calls (5 chat turns), 6 exact replays, Data Table CRUD | 22,257 | 4,427,116 | `005992cec2b4` |
| 8 | [`execution-08.json`](execution-08.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: known chunk 1 (GOOGL, insert index 0, p. 1) | 246 | 56,128 | `e5be2c28f254` |
| 9 | [`execution-09.json`](execution-09.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: known chunk 2 (AAPL, insert index 224, p. 62) | 229 | 54,375 | `ddfe67e054c9` |
| 10 | [`execution-10.json`](execution-10.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: known chunk 3 (TSLA, insert index 400, p. 110) | 362 | 54,959 | `ca736e110546` |
| 11 | [`execution-11.json`](execution-11.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: contract input (`demand and pricing risks`, TSLA) | 276 | 53,144 | `13fb154ba4e5` |
| 12 | [`execution-12.json`](execution-12.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: raw question | 252 | 52,976 | `d96d56c4f5a7` |
| 13 | [`execution-13.json`](execution-13.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: agent tool call 1 | 248 | 52,288 | `fe9b67eba3e3` |
| 14 | [`execution-14.json`](execution-14.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: agent tool call 2 | 268 | 53,533 | `3d2f66379672` |
| 15 | [`execution-15.json`](execution-15.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: agent tool call 3 | 305 | 52,962 | `740e8d2429e2` |
| 16 | [`execution-16.json`](execution-16.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: agent tool call 4 | 220 | 52,988 | `2e19a4238a68` |
| 17 | [`execution-17.json`](execution-17.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: agent tool call 5 | 261 | 53,632 | `27dabcd3a3d2` |
| 18 | [`execution-18.json`](execution-18.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: agent tool call 6 (`ok/none`, 15 AAPL filtered out for TSLA) | 237 | 45,350 | `ea6b11a3dcc3` |
| 19 | [`execution-19.json`](execution-19.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: exact replay 1 | 284 | 52,319 | `373e14df0770` |
| 20 | [`execution-20.json`](execution-20.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: exact replay 2 | 395 | 53,567 | `8eec024e592a` |
| 21 | [`execution-21.json`](execution-21.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: exact replay 3 | 572 | 52,991 | `e76ad889b7e0` |
| 22 | [`execution-22.json`](execution-22.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: exact replay 4 | 243 | 53,020 | `ba869f9f2c35` |
| 23 | [`execution-23.json`](execution-23.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: exact replay 5 | 339 | 53,661 | `34e41418bc93` |
| 24 | [`execution-24.json`](execution-24.json) | Probe (`Dq0nqzy5pCwfYC9W`) | Child run: exact replay 6 (`ok/none`, matches call 6) | 241 | 45,367 | `4ca562023c1c` |
| 25 | [`execution-25.json`](execution-25.json) | Harness (`89noTXVkJu4KSXrq`) | Corrected Report replay against saved outputs from execution 7 and child runs 8–24 (`12/12` gates pass, 0 paid calls) | 911 | 3,313,132 | `4da51eebd119` |

## Sanitization applied

Each file records its exact per-file redaction counts under `sanitization.counts`. All non-sensitive node outputs—including timings, unabridged `Phase 0 Agent.intermediateSteps`, tool envelopes, `Chat Model` prompts/responses/token usage, `Compare Chunks`, Data Table CRUD rows, `execution_metadata`, and `Phase 0 Report`—are preserved verbatim.

- **Embedding vectors omitted (`472` batch vectors in execution 7; `1` query vector each in executions 8–24):** raw 512-float arrays were replaced in-process inside the container with structured summaries (`__sanitized__`, `vector_count` / `dimensions`, `distinct_dimensions`, `all_finite: true`) so no raw vectors were exported or committed while preserving P0-14 evidence.
- **OpenAI organization header redacted:** `options.configuration.defaultHeaders["openai-platform"]` (`org-...`) replaced with `<REDACTED_OPENAI_ORG>` (5 occurrences in execution 7). `openai_api_key` remained LangChain's secret reference `{ lc: 1, type: "secret", id: ["OPENAI_API_KEY"] }` (no raw API keys existed in any execution).
- **Personal n8n project & email metadata redacted:** `Create Table` output fields `projectId`, `project.id`, `project.name` (which held the local owner email), and `project.creatorId` replaced with `<REDACTED_PROJECT_ID>`, `<REDACTED_PERSONAL_PROJECT_NAME>`, and `<REDACTED_CREATOR_ID>` (executions 7 and 25).
- **Internal n8n tokens & IDs redacted:** `resumeToken` (all 19 executions) → `<REDACTED_RESUME_TOKEN>`; `usedCredentialIds` (10 entries in execution 7) → `<REDACTED_CREDENTIAL_ID>`; ephemeral `filesystem-v2:` binary storage UUIDs (4 entries in execution 7) → `<REDACTED_BINARY_STORAGE_REF>` (preserving `fileName`, `mimeType`, `bytes: 999782`, and `directory`).
- **Workflow snapshot omitted:** embedded `workflowData` was replaced by `exportedWorkflowPath`, `workflowVersionId`, and `workflowSnapshotSha256` to avoid duplicating the committed `n8n/*.json` exports.

Post-export verification across all 19 JSON files confirmed **0** remaining matches for API keys (`sk-`), OpenAI org/project IDs (`org-`, `proj_`), Bearer/session tokens, email addresses, local `/Users/` paths, `filesystem-v2:` storage refs, unredacted `resumeToken` / `usedCredentialIds` / `projectId` / `creatorId` fields, or raw numeric vectors (`length >= 64`).

## Database queries used (strictly read-only)

Exported directly from `n8n-3x-test-n8n-1` (`/home/node/.n8n/database.sqlite`) using Node's `node:sqlite` `DatabaseSync(path, { readOnly: true })` (0 writes, 0 credential-table reads, vectors summarized in-memory before output):

- `SELECT id, workflowId, finished, mode, status, startedAt, stoppedAt, storedAt, jsonSizeBytes, binaryDataSizeBytes, workflowVersionId FROM execution_entity WHERE id = ?` (IDs `7..25`)
- `SELECT data, workflowData FROM execution_data WHERE executionId = ?` (IDs `7..25`)
- `SELECT key, value FROM execution_metadata WHERE executionId = ? ORDER BY id ASC` (IDs `7..25`)
