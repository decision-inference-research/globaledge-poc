# STATUS

Read before you start, update before you finish. The rules and handoff formats are in `AGENTS.md`.

## Current state
<!-- Overwrite this section on every update. -->

Updated: 2026-11-24 by Gemini

- **Phase:** task split (architecture v1.2 approved by Leo; handed off to Claude)
- **Active task:** Split `docs/ARCHITECTURE.md` v1.2 into task specs (`docs/tasks/*.md`), with Claude, pending start (begin with Phase 0 verification HQ#73)
- **n8n:** version 2.43.7 (confirmed by Leo, local-only at `http://127.0.0.1:5678`, targeting AI Agent v3.x); MCP status & `@langchain/core` check pending Phase 0
- **Models:** local Ollama (`qwen2.5:7b` chat, `nomic-embed-text` 768d embeddings); planned upgrade to hosted API key later
- **Paid key in use:** no
- **Vector stores loaded since last restart:** not loaded (locked keys: `ge_poc_news_v1`, `ge_poc_filings_v1`)

### Workflows

| Workflow | n8n id | Issue | Last changed | Tested (execution) | Active | Exported |
|---|---|---|---|---|---|---|
| *(none built yet for final Design C — existing files in `n8n/` are HQ#73 feasibility checks)* | — | — | — | — | — | — |

### Blockers

- **Phase 0 verification (build gate):** Must run on local n8n `2.43.7` / AI Agent v3.x before building Phases 1–4 (verify MCP, `@langchain/core`, exact v3.x `intermediateSteps` shape, `Call n8n Sub-Workflow Tool` returning `score`, PDF `joinPages: false` vs `Split Pages`).
- **External sync (non-blocking for build, required for final deck benchmarks):**
  - Sync with Adam on exact wording of the 5 required questions (Q01–Q05) for the labelled evidence list (I1) and E2/E4/E6 benchmarks.
  - Chris's D4 output is suspended pending inspection (building self-contained on raw `data/` with `is_sample: true`).
  - Hosted 1M-context API key needed later for Feed-Everything benchmark (E6) and upgraded chat model run.

### Open questions for Leo

<!-- Conflicts, proposed interface or architecture changes, unclear specs. Leo removes an item once it's answered. -->

| # | Raised by | Date | Question | Level (design/spec/build) | Answer |
|---|---|---|---|---|---|
| *(none — all design questions Q1–Q8 resolved and logged in `docs/ARCHITECTURE.md` §11)* | — | — | — | — | — |

## Handoff
<!-- Overwrite with the format for your role from AGENTS.md. -->

From: Gemini   To: Claude   Date: 2026-11-24
Design: docs/ARCHITECTURE.md, sections 1–11 (v1.2, approved by Leo)
Changed since last version: Resolved Q2b–Q7 (Ollama `qwen2.5:7b` + `nomic-embed-text` initial baseline with hosted upgrade path; `Call n8n Sub-Workflow Tool` on AI Agent v3.x; self-contained ingestion on raw `data/` with deterministic regex/lookup table while Chris D4 is suspended; 4 deterministic `get_prices` ops with strict no-fabrication missing-data rule and cross-window gap disclosure; Option 1 ambiguity policy; E8 empirical score calibration note; `snake_case` `ge_evaluations` columns; 3-way E6 benchmark: Basic RAG vs. Agentic RAG vs. Feed Everything post-API-key). Recorded in Section 11 Decision Log.
Based on: component-interfaces-draft.md (interfaces unchanged)
Ready to split into tasks: `GE · phase 0 verification` (HQ#73, first!), `GE · ingestion` (HQ#63), `GE · search news` (HQ#63), `GE · search filings` (HQ#63), `GE · price tool` (HQ#70), `GE · agent query` (HQ#66/#69/#75), `GE · judge evaluation` (HQ#76), and E6 `Basic RAG` baseline.
Assumptions Leo should check:
- All design assumptions Q1–Q8 confirmed by Leo on 2026-11-24.
- Pending external items (non-blocking for Phase 0–4 build): inspect Chris's D4 when ready, confirm Q01–Q05 wording with Adam, and add hosted API key later for upgraded chat runs + E6 Feed-Everything.
- Files changed in working tree (not committed): `docs/ARCHITECTURE.md` (v1.2), `docs/meeting-summary-2026-11-24.md` (group meeting summary), `STATUS.md`.

## Log
<!-- Newest first, one line each. When this passes ~20 lines, move the oldest to docs/status-archive.md. -->

| Date | Agent | Task / issue | What changed | Verified? |
|---|---|---|---|---|
| 2026-11-24 | Gemini | Group meeting summary | Created plain-language team summary in `docs/meeting-summary-2026-11-24.md` covering settled n8n decisions, build order, score calibration vs. fine-tuning, and team sync notes | n/a (summary doc based on approved `ARCHITECTURE.md` v1.2) |
| 2026-11-24 | Gemini | Architecture design (HQ#74) | Finalized `docs/ARCHITECTURE.md` v1.2 with Leo's Q2b–Q7 decisions + E8 calibration note; cleared open design questions in `STATUS.md` and handed off to Claude for task splitting | unverified (design approved by Leo; awaits Phase 0 & build) |
| 2026-11-24 | Gemini | Architecture design (HQ#74) | Updated `docs/ARCHITECTURE.md` to v1.1 and `STATUS.md` with Leo's confirmed decisions (Q1 local-only, Q2 n8n `2.43.7`, Q8 `ge_poc_` prefix); elaborated Q3–Q7 for Leo | unverified (design draft; Phase 0 + Q2b/Q3–Q7 pending) |
| 2026-11-24 | Gemini | Architecture design (HQ#74) | Created `docs/ARCHITECTURE.md` v1.0 (Agentic Hybrid RAG, Design C) and recorded 8 open conflicts/questions + Claude handoff in `STATUS.md` | unverified (design draft; awaits Leo confirmation and Phase 0 checks) |
