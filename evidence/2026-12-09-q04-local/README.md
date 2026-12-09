# Q04 · Local n8n integration evidence

**December 9, 2026 · local n8n 3.4.0 · execution 328 · PASS**

Leo confirmed the local instance as the target for this run. The published `GE · agent query (HQ#66/#69/#75)` workflow ran against the D4 project data on port 5679. Pre-calibration: score cutoffs not set, so every non-empty search counts as found. [Execution 328](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/328)

## Captures and records

| Evidence | File |
|---|---|
| Workflow canvas, prior editor capture | [01-workflow-canvas.jpg](screenshots/01-workflow-canvas.jpg) |
| Q04 chat panel, prior execution 311 on December 8 | [02-prior-q04-answer-execution-311.jpg](screenshots/02-prior-q04-answer-execution-311.jpg) |
| AAPL price-only smoke test, execution 334 | [03-simple-question-aapl-close-price.png](screenshots/03-simple-question-aapl-close-price.png) |
| Run configuration in the news and filing node views, execution 334 | [04-search-news-key-settings.png](screenshots/04-search-news-key-settings.png) · [05-search-filings-key-settings.png](screenshots/05-search-filings-key-settings.png) |
| Price lookup arguments for the AAPL smoke test | [07-get-price.png](screenshots/07-get-price.png) |
| Audit-node input for the separate AMZN lookup, execution 354 | [08-write-audit-row.png](screenshots/08-write-audit-row.png) |
| Published Chat Trigger, Agent, model, retrieval and execution-saving settings | [workflow-settings.json](workflow-settings.json) |
| Fresh Q04 execution 328, audit row 33 and returned answer | [q04-execution-328.json](q04-execution-328.json) |
| Exact HTTP request and broker response | [q04-request.json](q04-request.json) · [q04-response.json](q04-response.json) |
| CORS preflight and POST headers | [cors-preflight.headers.txt](cors-preflight.headers.txt) · [q04-response.headers.txt](q04-response.headers.txt) |

The prior canvas has an older prompt label in its sticky note. Execution 328 and the published settings record identify the active prompt as `agent-prompt-v1.7`.

## Verified run

| Check | Result |
|---|---|
| Production webhook | CORS preflight returned HTTP 204 and allowed POST with `Content-Type` from `http://localhost:3000`. The POST returned HTTP 200 and a JSON object with the same allowed origin. |
| Q04 behavior | `status: ok`. The answer attributed the 7,600 forecast once, declined a verdict and buy/wait advice, and distinguished SPY from the index. [Required Q04 checks](../../docs/ARCHITECTURE.md#74-score-calibration-e8--locked-required-questions-q01q05) |
| Grounding | The citation gate passed. News executions 329 and 332 returned both cited records, `N0305` and `N0296`. Price executions 330 and 331 confirmed the dates and values, including the 2026-04-01 SPY close of $655.24 and its 21-day staleness against 2026-04-22. |
| Saved result | `Write Audit Row` inserted `ge_audit_log` row 33 for execution 328 before `Return Broker Answer`. The saved reply matches the HTTP response. |
| Latency and cost | 19.46 s HTTP, 19.41 s n8n wall time, 19.37 s agent time. The run exceeded the 10 s target. It used 4 chat and 2 embedding calls. |

The price-range call selected `2026-01-01` as a start date for context and reported the actual first observation on `2026-01-06`. The run uses the published judge stub (execution 333). A restart clears the in-memory vector stores, so a rerun after restart requires the documented re-ingest with incremented keys. This run found no workflow or audit logging defect that required a PR. [Ingestion procedure](../../docs/ARCHITECTURE.md#4-ingestion-pipeline-ge--ingestion-hq63)

## Tamicia’s frontend test

Use the frontend from PR #11 on Leo’s Mac. Set this in `frontend/.env.local` and restart the dev server.

```dotenv
VITE_N8N_CHAT_URL=http://127.0.0.1:5679/webhook/de4d4682-8d87-420e-9e8f-a8e7f347729a/chat
```

The page must use `http://localhost:3000` or `http://127.0.0.1:3000`. Port 3000 was occupied at verification time. Coordinate a slot on Leo’s Mac or an approved reachable endpoint for a separate device. The live endpoint accepts the request shape in [q04-request.json](q04-request.json) and returns `output`, `answer`, `status`, `citations`, `calculations`, `tools_called`, and `evidence_status`. In the browser, check for the Answered badge, the actual Q04 response, D4 citation IDs, SPY calculations and tool labels. The CORS and response checks passed over HTTP. Browser rendering against the live endpoint remains pending. [Handoff to Tamicia](https://github.com/decision-inference-research/globaledge-poc/pull/11#issuecomment-7559341764)
