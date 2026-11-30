# STATUS

Read before you start, update before you finish. The rules and handoff formats are in `AGENTS.md`.

## Current state
<!-- Overwrite this section on every update. -->

Updated: 2026-11-29 by Gemini

- **Phase:** task split (architecture v1.5 approved by Leo after Tristan's PR #4 review; handed off to Claude)
- **Active task:** Split `docs/ARCHITECTURE.md` v1.5 into task specs (`docs/tasks/*.md`), with Claude, pending start (begin with Phase 0 verification HQ#73 on n8n `3.4`)
- **n8n:** primary build/MCP/export target is **n8n `3.4`** at `http://127.0.0.1:5679` for all Design C workflows and `n8n/*.json` exports; **n8n `2.49`** remains available at `http://127.0.0.1:5678` as a secondary local instance (loopback only). MCP status & `@langchain/core` check pending Phase 0.
- **Models:** local Ollama (`qwen2.5:7b` chat, `nomic-embed-text` 768d embeddings) for `$0` baseline; OpenAI credential **`OpenAI account`** configured on n8n `3.4` for paid runs & E6 Feed-Everything (refer by name only; never put keys in files; log paid API call counts in handoffs).
- **Paid key in use:** yes (n8n `3.4` credential: `OpenAI account`)
- **Vector stores loaded since last restart:** not loaded (locked keys: `ge_poc_news_v1`, `ge_poc_filings_v1`)

### Workflows

| Workflow | n8n id | Issue | Last changed | Tested (execution) | Active | Exported |
|---|---|---|---|---|---|---|
| *(none built yet for final Design C — existing files in `n8n/` are HQ#73 feasibility checks)* | — | — | — | — | — | — |

### Blockers

- **Phase 0 verification (build gate):** Must run on the primary local target **n8n `3.4`** (`http://127.0.0.1:5679`) with AI Agent v3.x before building Phases 1–4 (verify MCP connection to `5679`, `@langchain/core`, exact v3.x `intermediateSteps` shape, `Call n8n Sub-Workflow Tool` returning `score`, PDF `joinPages: false` vs `Split Pages`, and Data Table CRUD).
- **External / setup items (non-blocking for Phase 0–4 build):**
  - **PR #2 (`HQ#74`):** Approved by Leo on 2026-11-24; awaiting `@richardp23` review and merge.
  - **PR #4 (`HQ#74`):** Tristan's 2026-11-29 review folded into `docs/ARCHITECTURE.md` `v1.5` and pushed to `leon/week-2-architectural-design` with reply to `@TristanH-88`. Note: `#68` formal acceptance remains blocked on `#67` (Q2) per Tristan (does not block Phase 0).
  - **Chris's D4 output:** Suspended pending inspection (building self-contained on raw `data/` with `is_sample: true`).

### Open questions for Leo

<!-- Conflicts, proposed interface or architecture changes, unclear specs. Leo removes an item once it's answered. -->

| # | Raised by | Date | Question | Level (design/spec/build) | Answer |
|---|---|---|---|---|---|
| — | — | — | *(none — Tristan's PR #4 review points resolved by Leo on 2026-11-29; additive `get_prices` fields `requested_date`, `actual_date`, `days_stale`, `exact_match` documented in `ARCHITECTURE.md` §5.4 without altering existing `component-interfaces-draft.md` fields)* | — | — |

## Handoff
<!-- Overwrite with the format for your role from AGENTS.md. -->

From: Gemini   To: Claude   Date: 2026-11-29
Design: docs/ARCHITECTURE.md, sections 1–11 (v1.5, approved by Leo; Tristan PR #4 review integrated)
Changed since last version: Integrated Tristan's 2026-11-29 PR #4 review (`HQ#72` / `HQ#68`) confirmed by Leo — (1) `get_prices` (§5.4) returns nearest earlier real row on missing exact dates with additive fields `requested_date`, `actual_date`, `days_stale`, `exact_match: false` (zero synthetic values; `insufficient_evidence` if no prior row or out-of-range); (2) locked **Option A** for Q05 Netflix (§6.5, §7.4): answer-level `status: "insufficient_evidence"` + `evidence_status: "none"` with explicit message that Netflix is missing from the dataset (tool-level `unsupported` kept in audit log); (3) upgraded §6.3 System Prompt to `agent-prompt-v1.1` (10 rules: fixed count typo, exact news cutoff `2026-04-22 12:28:08 UTC` + Apr 23 price note, `HQ#72` relative-date anchors, source mismatch disclosure & per-company 10-Q period ends, not-financial-advice note, no own verdict on *"is that realistic?"*, cross-outlet deduplication of J.P. Morgan `7,600`, clarified Option 1 ambiguity, added Rule 10 unsupported-period rule); (4) broadened E8 calibration probes (incl. borderline Tesla 3 rows & extra negatives), cross-logged `evidence_status = "none"` vs. judge `no_evidence_refusal`, and excluded pre-E8 runs from the deck.
Based on: component-interfaces-draft.md (existing fields/enums unchanged; additive `get_prices` staleness metadata noted for team alignment)
Ready to split into tasks: `GE · phase 0 verification` (HQ#73, first — target n8n `3.4` at `http://127.0.0.1:5679`), `GE · ingestion` (HQ#63), `GE · search news` (HQ#63), `GE · search filings` (HQ#63), `GE · price tool` (HQ#70), `GE · agent query` (HQ#66/#69/#75), `GE · judge evaluation` (HQ#76), and E6 `Basic RAG` / `Feed Everything` baselines.
Assumptions Leo should check:
- None open — `v1.5` committed and pushed to `leon/week-2-architectural-design` (PR #4) with Leo's authorization; ready for Claude to split `docs/tasks/` starting with Phase 0 verification (HQ#73).
- Files included in commit: `.gitignore`, `.env.example`, `AGENTS.md`, `STATUS.md`, `docs/ARCHITECTURE.md` (v1.5), `docs/meeting-summary-2026-11-24.md`, `docs/component-interfaces-draft.md` (plus `.DS_Store` untracked).

## Log
<!-- Newest first, one line each. When this passes ~20 lines, move the oldest to docs/status-archive.md. -->

| Date | Agent | Task / issue | What changed | Verified? |
|---|---|---|---|---|
| 2026-11-29 | Gemini | PR #4 Tristan review (`HQ#72`/`HQ#68`) | Updated `docs/ARCHITECTURE.md` to v1.5 and `STATUS.md` with Leo-confirmed updates: `get_prices` nearest-earlier-real-row + `actual_date`/`days_stale`/`exact_match`, Q05 Option A (`status: "insufficient_evidence"`), `agent-prompt-v1.1` (10 rules incl. `HQ#72` date anchors, claim deduplication, unsupported-period rule), and E8/Phase 4 cross-logging hardening | unverified (design approved by Leo; awaits commit, PR #4 reply, Phase 0 & build) |
| 2026-11-24 | Gemini | Local runtime sync | Locked primary n8n target to `3.4` (`http://127.0.0.1:5679`; `2.49` at `http://127.0.0.1:5678` secondary), recorded n8n `3.4` OpenAI credential `OpenAI account` (`Paid key in use: yes`), removed Open Question #9, and synced `STATUS.md`, `AGENTS.md`, and `docs/ARCHITECTURE.md` | unverified (confirmed by Leo; MCP & runtime to verify in Phase 0) |
| 2026-11-24 | Gemini | PR #2/#4 sync & hardening (HQ#74) | Updated `docs/ARCHITECTURE.md` to v1.4 with Adam's `Q01–Q05` wording & `snake_case` confirmation, Run 3/4 E0/search/Q05 hardening, local-only alignment in `docs/component-interfaces-draft.md`, and OpenAI API key `.gitignore` rules | unverified (docs approved by Leo; awaits Phase 0 & build) |
| 2026-11-24 | Gemini | n8n version update | Recorded local n8n `2.49` + parallel `3.4` instance across `AGENTS.md`, `STATUS.md`, `docs/ARCHITECTURE.md` (v1.3), and `docs/meeting-summary-2026-11-24.md`; added `.gitignore` | unverified (reported by Leo; ports/MCP to verify in Phase 0) |
| 2026-11-24 | Gemini | Group meeting summary | Created plain-language team summary in `docs/meeting-summary-2026-11-24.md` covering settled n8n decisions, build order, score calibration vs. fine-tuning, and team sync notes | n/a (summary doc based on approved `ARCHITECTURE.md` v1.2) |
| 2026-11-24 | Gemini | Architecture design (HQ#74) | Finalized `docs/ARCHITECTURE.md` v1.2 with Leo's Q2b–Q7 decisions + E8 calibration note; cleared open design questions in `STATUS.md` and handed off to Claude for task splitting | unverified (design approved by Leo; awaits Phase 0 & build) |
| 2026-11-24 | Gemini | Architecture design (HQ#74) | Updated `docs/ARCHITECTURE.md` to v1.1 and `STATUS.md` with Leo's confirmed decisions (Q1 local-only, Q2 n8n `2.43.7`, Q8 `ge_poc_` prefix); elaborated Q3–Q7 for Leo | unverified (design draft; Phase 0 + Q2b/Q3–Q7 pending) |
| 2026-11-24 | Gemini | Architecture design (HQ#74) | Created `docs/ARCHITECTURE.md` v1.0 (Agentic Hybrid RAG, Design C) and recorded 8 open conflicts/questions + Claude handoff in `STATUS.md` | unverified (design draft; awaits Leo confirmation and Phase 0 checks) |
