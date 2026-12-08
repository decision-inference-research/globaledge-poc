# Benchmarks

| Date | Workflow | Execution ID | Input or check | Output summary | Result | Workflow latency | Instance / AI Agent node | Model | Retrieval settings (top_k, chunk size) | Paid API calls |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-01 | GlobalEdge lab check: retrieval open points (HQ#73/#74), Report | n/a | T00 stubbed Node.js test of the Report JS, no n8n execution. Node.js v20.14.0, unchanged spec harness, baseline `3880bbb`. | 22/22 passed. Different texts on page 42 shared the page and had zero chunks in common. Unknown pages had no overlap. Empty or keyless inputs returned null parity. Baseline alone failed 19/22. | Pass | n/a | n/a / 1.7 in file | n/a | n/a | 0 |
| 2026-12-01 | GlobalEdge lab check: retrieval open points (HQ#73/#74) (temporary) | n/a | Import on primary n8n 3.4.0 (port 5679), then export by workflow ID `Wc8NcJtQDjiibYTO`. | Imported inactive. Saved Report JS matched the repo byte for byte. Deleted the copy and verified its absence with the workflow list. | Pass | n/a | 3.4.0 / 1.7 | n/a | n/a | 0 |

## T01 · Phase 0 verification (HQ#73)

**12 of 12 gates passed.** Live harness execution 7 and probe executions 8–24 supplied the evidence. After those executions closed, execution 25 evaluated the corrected Report against their saved outputs and measurements. Execution 25 made zero provider calls. The first live attempt (1–6) is included below.

| Check | Execution(s) | Observation |
|---|---|---|
| P0-1 · versions | Preflight, 7 | Primary n8n 3.4.0 RC, AI Agent 3.1, workflow tool 2.2, OpenAI chat 1.3, embeddings 1.2, Simple Vector Store 1.4, Default Data Loader 1.1, Extract from File 1.1, Data Table 1.1. |
| P0-2 · MCP | Preflight, before workflow creation | Codex OAuth MCP discovery at `http://localhost:5679` returned 15 tools. Authenticated workflow search returned 0 workflows. Docker mapped loopback 5679 to the 3.4.0 container and 5678 to 2.49.5. The MCP server identifies its own version as 1.2.0. |
| P0-3 · AI nodes | 7, 8–24 | Agent, chat, embeddings, loader, vector store and workflow tool executed successfully together. |
| P0-4 · mounted PDF | 7 | Read `/home/node/.n8n-files/data/sec_filings_10q.pdf` and measured 999,782 bytes. |
| P0-5 · join pages off | 7 | 126 strings, all nonempty, each containing a newline. Covers matched Alphabet (1), Amazon (30), Apple (62) and Tesla (89). Tesla pages contained 0 tabs. The pages contain 382,370 characters. Adding 125 two-character page separators gives 382,620, matching the earlier joined-text total. |
| P0-6 · binary Split Pages | 7 | 472 chunks, 126 distinct pages, 0 missing page numbers and 0 IDs shared by different texts. The older instance reported 468 chunks. |
| P0-7 · shared store | 7, 8–10 | Exact normalized body matches for GOOGL (insert index 0, p. 1), AAPL (224, p. 62) and TSLA (400, p. 110). No duplicate chunk within any of these three responses. Clear Store off in both attempts. |
| P0-8 · scored tool | 7, 11, 13–18, 25 | Contract input returned exactly `["ticker"]`. Six agent observations contained contract envelopes, with numeric scores on every returned item. Five searches returned five items each. The sixth returned a valid empty `ok/none` envelope. |
| P0-9 · step shape | 7 | Each step contains `action` and `observation`. The six action keys appear below. The actual step omits the expected `itemIndex`. Parse the observation string once to obtain an array of envelopes. |
| P0-10 · exact replay | 7, 13–24 | All 17 distinct IDs matched. Exclusive counts 0 and 0, keyless counts 0 and 0. Shared pages: 90, 125, 91, 89, 117, 122, 116, 118, 92, 112. |
| P0-11 · raw comparison (measurement) | 7, 12–18 | Compared by ID. Three shared chunks, two raw-only, 14 agent-only, zero keyless on either side. Shared pages: 90, 89, 92. |
| P0-12 · Data Table | 7 | Created `ge_phase0_crud_temporary`, inserted 3, retrieved `0700.HK` and `USDJPY=X` as strings with boolean flags. FX volume was numeric 0, updated to 1, then upserted back to 0. Deleted 3, read back 0, dropped table successfully. |
| P0-13 · latency (measurement) | 7, 8–10 | Known-chunk caller 876 ms. Child executions 246, 229 and 362 ms. Combined dispatch overhead 39 ms (13 ms mean). Agent wall time was 14,587 ms (14.6 s), above the 10 s target. In execution 7, the first chat call started at 06:17:00.981 UTC and the final agent segment ended at 06:17:15.568 UTC. Execution 25’s supplied `agent_ms` (5,508 ms) measured only the final segment. |
| P0-14 · model stack | 1, 7–24, 25 | Temperature 0 returned HTTP 400. Execution 7 omitted temperature and used the Responses API, zero chat retries, no built-in tools. Returned chat model ID `gpt-6-luna`. All 472 insert vectors and 17 query vectors in the successful run contained exactly 512 finite numbers. Self-scores 0.99997825, 0.99999525 and 0.99997498. The Embeddings node records vectors and its configured model name but exposes no separate provider-returned model ID. |

### Execution ledger

All rows are dated 2026-12-01. Harness and probe refer to the two Phase 0 workflows on n8n 3.4.0 RC. The probe has no agent of its own. Embedding tokens were unavailable in saved node outputs. Chat tokens are prompt / completion. Each embedding-node or chat-node run counts once, including the rejected chat request. Internal embedding retries are invisible to n8n.

| Execution | Workflow | Instance / caller Agent | Input and result | Wall ms | Chat model / temp | Embedding model / dims | top_k · split / overlap | Embedding / chat calls | Chat tokens |
|---:|---|---|---|---:|---|---|---|---:|---|
| 1 | Harness | 3.4.0 / 3.1 | Incomplete · 472 chunks inserted, chat rejected temperature 0 (HTTP 400). | 9,582 | gpt-6-luna / 0 | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 3 / 1 | unavailable |
| 2 | Probe | 3.4.0 / 3.1 | Pass · GOOGL known chunk, ok/found, 5 items | 279 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 3 | Probe | 3.4.0 / 3.1 | Pass · AAPL known chunk, ok/found, 5 items | 543 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 4 | Probe | 3.4.0 / 3.1 | Pass · TSLA known chunk, ok/found, 5 items | 560 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 5 | Probe | 3.4.0 / 3.1 | Pass · contract input, ok/found, 5 items | 227 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 6 | Probe | 3.4.0 / 3.1 | Pass · raw question, ok/found, 5 items | 557 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 7 | Harness | 3.4.0 / 3.1 | Live run · 6 tool calls and 6 replays. Original Report flagged the valid empty envelope and deferred saved metrics. | 22,257 | gpt-6-luna / omitted | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 3 / 5 | 24,716 / 1,094 |
| 8 | Probe | 3.4.0 / 3.1 | Pass · GOOGL known chunk, ok/found, 5 items | 246 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 9 | Probe | 3.4.0 / 3.1 | Pass · AAPL known chunk, ok/found, 5 items | 229 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 10 | Probe | 3.4.0 / 3.1 | Pass · TSLA known chunk, ok/found, 5 items | 362 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 11 | Probe | 3.4.0 / 3.1 | Pass · contract input, ok/found, 5 items | 276 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 12 | Probe | 3.4.0 / 3.1 | Pass · raw question, ok/found, 5 items | 252 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 13 | Probe | 3.4.0 / 3.1 | Pass · agent call 1, ok/found, 5 items | 248 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 14 | Probe | 3.4.0 / 3.1 | Pass · agent call 2, ok/found, 5 items | 268 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 15 | Probe | 3.4.0 / 3.1 | Pass · agent call 3, ok/found, 5 items | 305 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 16 | Probe | 3.4.0 / 3.1 | Pass · agent call 4, ok/found, 5 items | 220 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 17 | Probe | 3.4.0 / 3.1 | Pass · agent call 5, ok/found, 5 items | 261 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 18 | Probe | 3.4.0 / 3.1 | Pass · agent call 6, ok/none, 0 items. All 15 candidates came from Apple filings, so the TSLA filter removed all 15. | 237 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 19 | Probe | 3.4.0 / 3.1 | Pass · exact replay 1, ok/found, 5 items | 284 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 20 | Probe | 3.4.0 / 3.1 | Pass · exact replay 2, ok/found, 5 items | 395 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 21 | Probe | 3.4.0 / 3.1 | Pass · exact replay 3, ok/found, 5 items | 572 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 22 | Probe | 3.4.0 / 3.1 | Pass · exact replay 4, ok/found, 5 items | 243 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 23 | Probe | 3.4.0 / 3.1 | Pass · exact replay 5, ok/found, 5 items | 339 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 24 | Probe | 3.4.0 / 3.1 | Pass · exact replay 6, ok/none, 0 items. The replay also retrieved 15 Apple chunks, all removed by the TSLA filter. | 241 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 1 / 0 | n/a |
| 25 | Harness | 3.4.0 / 3.1 | Pass · corrected Report replay using execution 7 and child records. All 12 gates pass. | 911 | n/a | text-embedding-3-small / 512 | 15 → 5 · 1000 / 100 | 0 / 0 | n/a |

**Calls recorded by n8n: 34 (28 text-embedding-3-small, 6 gpt-6-luna).** The first attempt used 8 embedding calls and 1 failed chat call. The successful live run used 3 insert batches (200, 200, 72) and 17 query embeddings (3 known, 1 contract, 1 raw, 6 agent, 6 replay), plus 5 chat turns. Several tool calls occurred within one turn. Chat tokens reported for the successful run total 25,810.

| Stub check | Execution ID | Result | Instance / model / retrieval / latency | Paid calls |
|---|---|---|---|---:|
| Node.js v20.14.0, exported Compare Chunks | n/a | Byte diff against the T00 Report was empty. Both helper bodies have SHA-256 `d379409ee5b15619a96aa3382c9910ad24363aff416c3afd350179c5af2bf500`. All 16 T00 a–f scenarios passed on both replay and raw paths, including the mapping from contract items. | n/a (stubbed Node.js test) | 0 |

### Phase 0 captured shapes

These excerpts retain the field structure from the primary instance. Each `chunk_text` is limited to its first 200 characters. The observation remains a JSON string in the step. The complete unabridged step is saved in live execution 7.

**One agent step.** Execution 7, `Phase 0 Agent.intermediateSteps[0]`.

```json
{
  "action": {
    "tool": "search_filings_probe",
    "toolInput": {
      "query": "Tesla risk factors described in quarterly filing, including business, operations, financial, regulatory and market risks",
      "ticker": "TSLA",
      "section": "Risk Factors"
    },
    "log": "Calling search_filings_probe",
    "messageLog": [
      {
        "lc_serializable": true,
        "lc_kwargs": {
          "content": [],
          "tool_calls": [
            {
              "id": "call_9a923b547ccc4c05abd33da9b3b37b1c",
              "name": "search_filings_probe",
              "args": {
                "query": "Tesla risk factors described in quarterly filing, including business, operations, financial, regulatory and market risks",
                "ticker": "TSLA",
                "section": "Risk Factors"
              },
              "type": "tool_call"
            }
          ],
          "invalid_tool_calls": [],
          "additional_kwargs": {},
          "response_metadata": {}
        },
        "lc_namespace": [
          "langchain_core",
          "messages"
        ],
        "content": [],
        "additional_kwargs": {},
        "response_metadata": {},
        "type": "ai",
        "tool_calls": [
          {
            "id": "call_9a923b547ccc4c05abd33da9b3b37b1c",
            "name": "search_filings_probe",
            "args": {
              "query": "Tesla risk factors described in quarterly filing, including business, operations, financial, regulatory and market risks",
              "ticker": "TSLA",
              "section": "Risk Factors"
            },
            "type": "tool_call"
          }
        ],
        "invalid_tool_calls": []
      }
    ],
    "toolCallId": "call_9a923b547ccc4c05abd33da9b3b37b1c",
    "type": "tool_call"
  },
  "observation": "[{\"status\":\"ok\",\"evidence_status\":\"found\",\"filters_applied\":[\"ticker\"],\"items\":[{\"chunk_id\":\"filing:90:1\",\"chunk_text\":\"[filing:90:1 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 90]\\nTESLA, INC. FORM 10-Q FOR THE QUARTER ENDED MARCH 31, 2026 INDEX Page PART I. FINANCIAL INFORMATION Item 1. Financial Statement\",\"score\":0.5981178051500295,\"source_type\":\"filing\",\"company\":\"Tesla, Inc.\",\"ticker\":\"TSLA\",\"title\":\"Tesla, Inc. Form 10-Q\",\"outlet\":null,\"published_at\":null,\"filing_period_end\":\"2026-03-31\",\"filing_page_pdf\":90,\"url\":null,\"is_sample\":true},{\"chunk_id\":\"filing:125:1\",\"chunk_text\":\"[filing:125:1 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 125]\\nTable of Contents PART II. OTHER INFORMATION ITEM 1. LEGAL PROCEEDINGS For a description of our material pending legal procee\",\"score\":0.5936459450628699,\"source_type\":\"filing\",\"company\":\"Tesla, Inc.\",\"ticker\":\"TSLA\",\"title\":\"Tesla, Inc. Form 10-Q\",\"outlet\":null,\"published_at\":null,\"filing_period_end\":\"2026-03-31\",\"filing_page_pdf\":125,\"url\":null,\"is_sample\":true},{\"chunk_id\":\"filing:91:15\",\"chunk_text\":\"[filing:91:15 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 91]\\nfilings with the Securities and Exchange Commission (the “SEC”). The discussion of such risks is not an indication that any su\",\"score\":0.5901364403165165,\"source_type\":\"filing\",\"company\":\"Tesla, Inc.\",\"ticker\":\"TSLA\",\"title\":\"Tesla, Inc. Form 10-Q\",\"outlet\":null,\"published_at\":null,\"filing_period_end\":\"2026-03-31\",\"filing_page_pdf\":91,\"url\":null,\"is_sample\":true},{\"chunk_id\":\"filing:89:1\",\"chunk_text\":\"[filing:89:1 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 89]\\nUNITED STATES SECURITIES AND EXCHANGE COMMISSION Washington, D.C. 20549 FORM 10-Q (Mark One) x QUARTERLY REPORT PURSUANT TO SEC\",\"score\":0.5618172028077935,\"source_type\":\"filing\",\"company\":\"Tesla, Inc.\",\"ticker\":\"TSLA\",\"title\":\"Tesla, Inc. Form 10-Q\",\"outlet\":null,\"published_at\":null,\"filing_period_end\":\"2026-03-31\",\"filing_page_pdf\":89,\"url\":null,\"is_sample\":true},{\"chunk_id\":\"filing:91:1\",\"chunk_text\":\"[filing:91:1 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 91]\\nTable of Contents Forward-Looking Statements The discussions in this Quarterly Report on Form 10-Q contain forward-looking stat\",\"score\":0.5545948835650588,\"source_type\":\"filing\",\"company\":\"Tesla, Inc.\",\"ticker\":\"TSLA\",\"title\":\"Tesla, Inc. Form 10-Q\",\"outlet\":null,\"published_at\":null,\"filing_period_end\":\"2026-03-31\",\"filing_page_pdf\":91,\"url\":null,\"is_sample\":true}]}]"
}
```

**Direct probe response.** Execution 11, contract input `demand and pricing risks`, ticker `TSLA`, section `Risk Factors`.

```json
{
  "status": "ok",
  "evidence_status": "found",
  "filters_applied": [
    "ticker"
  ],
  "items": [
    {
      "chunk_id": "filing:117:28",
      "chunk_text": "[filing:117:28 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 117]\nbanks in developed countries raised interest rates rapidly and substantially, which impacted the affordability of vehicle le",
      "score": 0.5424575355990182,
      "source_type": "filing",
      "company": "Tesla, Inc.",
      "ticker": "TSLA",
      "title": "Tesla, Inc. Form 10-Q",
      "outlet": null,
      "published_at": null,
      "filing_period_end": "2026-03-31",
      "filing_page_pdf": 117,
      "url": null,
      "is_sample": true
    },
    {
      "chunk_id": "filing:117:34",
      "chunk_text": "[filing:117:34 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 117]\nChanges in government and economic policies, incentives or tariffs may also impact our production, cost structure and the co",
      "score": 0.5002722062266202,
      "source_type": "filing",
      "company": "Tesla, Inc.",
      "ticker": "TSLA",
      "title": "Tesla, Inc. Form 10-Q",
      "outlet": null,
      "published_at": null,
      "filing_period_end": "2026-03-31",
      "filing_page_pdf": 117,
      "url": null,
      "is_sample": true
    },
    {
      "chunk_id": "filing:124:1",
      "chunk_text": "[filing:124:1 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 124]\nTable of Contents ITEM 3. QUANTITATIVE AND QUALITATIVE DISCLOSURES ABOUT MARKET RISK Foreign Currency Risk We transact busine",
      "score": 0.482698607560638,
      "source_type": "filing",
      "company": "Tesla, Inc.",
      "ticker": "TSLA",
      "title": "Tesla, Inc. Form 10-Q",
      "outlet": null,
      "published_at": null,
      "filing_period_end": "2026-03-31",
      "filing_page_pdf": 124,
      "url": null,
      "is_sample": true
    },
    {
      "chunk_id": "filing:116:11",
      "chunk_text": "[filing:116:11 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 116]\nrisks to our global supply chain and cost structure which could have a meaningfully adverse impact on demand for our product",
      "score": 0.4659128885783221,
      "source_type": "filing",
      "company": "Tesla, Inc.",
      "ticker": "TSLA",
      "title": "Tesla, Inc. Form 10-Q",
      "outlet": null,
      "published_at": null,
      "filing_period_end": "2026-03-31",
      "filing_page_pdf": 116,
      "url": null,
      "is_sample": true
    },
    {
      "chunk_id": "filing:101:1",
      "chunk_text": "[filing:101:1 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 101]\nTable of Contents Concentration of Risk Credit Risk Financial instruments that potentially subject us to a concentration of c",
      "score": 0.4513594269232541,
      "source_type": "filing",
      "company": "Tesla, Inc.",
      "ticker": "TSLA",
      "title": "Tesla, Inc. Form 10-Q",
      "outlet": null,
      "published_at": null,
      "filing_period_end": "2026-03-31",
      "filing_page_pdf": 101,
      "url": null,
      "is_sample": true
    }
  ]
}
```

### How the final report was verified

The Code node can inspect upstream main outputs. Completed execution records supply the AI-port vectors, chat model metadata, and child timings. The live Report in execution 7 therefore left P0-13 and P0-14 pending. It also imposed an extra nonempty requirement on every agent search, which caused a false P0-8 failure. The corrected check accepts an empty `ok/none` envelope and requires that the agent actually received scored evidence on at least one call.

Execution 25 used MCP `test_workflow` with the 25 upstream main outputs pinned from execution 7. On the manual trigger, `saved_execution_measurements` identified source execution 7, the embedding counts and distinct observed vector lengths from the harness and each child, the returned chat model, and the caller/child timings. Only the final Report ran against those measurements. For a fresh live run, increment the memory key in both workflows first and republish the probe.

[Harness canvas](t01-verification-canvas.jpg) · [Search probe canvas](t01-search-probe-canvas.jpg)

## T03 · Deterministic price tool (HQ#70)

Local primary n8n 3.4.0, 2026-12-06. The temporary harness called the published price tool against sample rows parsed from the 500 raw CSV sentences. All runs used zero paid calls. Model, AI Agent version, retrieval, top_k and chunk size are inapplicable.

| Harness execution | Input | Outcome | Wall time |
|---|---|---|---:|
| 26 | Initial table setup | Created or located the three §3.3 tables so MCP could resolve their names during workflow creation | 35 ms |
| 27 | P01–P35, G1–G6 including G2a and G2b | 42/42 passed against spec constants. Final prices, log and lock counts were 0/0/0 | 4,734 ms |
| 70 | Same suite with a labeled erroneous reply pinned at Call string input | Cleanup test passed. The report flagged P32 alone, scored 41/42 and read back 0/0/0 | 3,719 ms |

Child wall time for the 36 specified calls (P01–P35 and G3) was **42 ms median, 51 ms maximum**, from the child execution start and stop timestamps in run 27. The injected run is excluded.

| Case | Input | Child execution | Observed result | Check | Wall time (ms) |
|---|---|---:|---|---|---:|
| P01 | `lookup ["AAPL"] 2026-04-09 /` | 31 | ok · AAPL 260.489990234375 | Pass | 47 |
| P02 | `lookup ["TSLA"] 2026-04-08 /` | 32 | ok · TSLA 352.82000732421875 | Pass | 42 |
| P03 | `lookup ["0700.HK"]  /` | 33 | ok · 0700.HK 495.2000122070313 | Pass | 41 |
| P04 | `lookup ["0700.HK"]  / 2026-04-22` | 34 | ok · 0700.HK 504.5 | Pass | 40 |
| P05 | `lookup ["0700.HK"]  / 2026-04-23` | 35 | ok · 0700.HK 495.2000122070313 | Pass | 44 |
| P06 | `lookup ["NFLX"]  /` | 36 | unsupported · Ticker(s) not in the 23 tracked price instruments: NFLX. | Pass | 43 |
| P07 | `lookup ["AAPL", "NFLX"]  / 2025-10-23` | 37 | insufficient_evidence · Insufficient price observations for AAPL (data 2025-10-24 to 2026-04-20); ticker(s) not in the 23 tracked price instruments: NFLX. | Pass | 51 |
| P08 | `lookup ["AAPL", "NFLX"]  / 2026-04-09` | 38 | ok · AAPL 260.489990234375 | Pass | 42 |
| P09 | `lookup ["AAPL", "MSFT"]  / 2026-04-17` | 39 | ok · AAPL 270.2300109863281, MSFT 422.7900085449219 | Pass | 41 |
| P10 | `pct_change ["AAPL"] 2026-01-02 / 2026-03-31` | 40 | ok · AAPL -6.820024804017743 | Pass | 42 |
| P11 | `pct_change ["AMZN"] 2026-04-20 / 2026-04-22` | 41 | insufficient_evidence · Insufficient price observations for AMZN (data 2025-10-31 to 2026-04-22). | Pass | 41 |
| P12 | `pct_change ["AMZN"] 2026-04-13 /` | 42 | ok · AMZN 6.448789553571821 | Pass | 43 |
| P13 | `pct_change ["AMZN", "SAP"] 2026-04-20 / 2026-04-22` | 43 | insufficient_evidence · Insufficient price observations for AMZN (data 2025-10-31 to 2026-04-22), SAP (data 2025-10-27 to 2026-04-22). | Pass | 42 |
| P14 | `range_summary ["GC=F"] 2026-01-01 / 2026-03-31` | 44 | ok · GC=F 2.0081610948487643 | Pass | 43 |
| P15 | `range_summary ["TSLA"] 2026-04-13 / 2026-04-22` | 45 | insufficient_evidence · Insufficient price observations for TSLA (data 2025-11-13 to 2026-04-10). | Pass | 41 |
| P16 | `latest_n ["BTC-USD"]  /` | 46 | ok · BTC-USD 5 | Pass | 42 |
| P17 | `latest_n ["MSFT"]  / 2026-03-31` | 47 | ok · MSFT 5 | Pass | 40 |
| P18 | `lookup ["GOOG"]  / 2026-04-06` | 48 | ok · GOOGL 299.989990234375 | Pass | 41 |
| P19 | `lookup ["BTC", "GOLD", "OIL"]  / 2026-03-25` | 49 | ok · BTC-USD 71245.578125, GC=F 4399.2998046875, CL=F 90.31999969482422 | Pass | 43 |
| P20 | `lookup ["SPY"]  / 2026-04-01` | 50 | ok · SPY 655.239990234375 | Pass | 40 |
| P21 | `lookup ["USDJPY=X"]  / 2026-02-04` | 51 | ok · USDJPY=X 155.7989959716797 | Pass | 43 |
| P22 | `lookup ["AAPL"]  / 2026-12-31` | 52 | insufficient_evidence · Insufficient price observations for AAPL (data 2025-10-24 to 2026-04-20). | Pass | 42 |
| P23 | `lookup ["AAPL"]  / 2025-06-30` | 53 | insufficient_evidence · Insufficient price observations for AAPL (data 2025-10-24 to 2026-04-20). | Pass | 41 |
| P24 | `pct_change ["AAPL"] 2026-01-01 /` | 54 | ok · AAPL 2.2620208108246187 | Pass | 41 |
| P25 | `lookup ["SPY"]  /` | 55 | ok · SPY 655.239990234375 | Pass | 41 |
| P26 | `lookup [" aapl "]  / 2026-04-09` | 56 | ok · AAPL 260.489990234375 | Pass | 39 |
| P27 | `forecast ["AAPL"]  /` | 57 | error · Invalid operation. | Pass | 38 |
| P28 | `lookup ["AAPL"]  / April 9` | 58 | error · Invalid date_to. | Pass | 39 |
| P29 | `pct_change ["AAPL"] 2026-03-31 / 2026-01-02` | 59 | error · date_from is later than date_to. | Pass | 40 |
| P30 | `pct_change ["AMZN", "TSLA"] 2026-04-13 / 2026-04-22` | 60 | ok · AMZN 6.448789553571821 | Pass | 41 |
| P31 | `range_summary ["AMZN"] 2026-04-20 / 2026-04-22` | 61 | ok · AMZN None | Pass | 42 |
| P32 | `lookup "AAPL, NFLX"  / 2026-04-09` | 66 | ok · AAPL 260.489990234375 | Pass | 45 |
| P33 | `lookup ["0700.HK"]  /` | 62 | ok · 0700.HK 495.2000122070313 | Pass | 42 |
| P34 | `lookup ["AAPL"]  / 2026-02-30` | 63 | error · Invalid date_to. | Pass | 43 |
| P35 | `range_summary ["USDJPY=X"] 2026-01-01 / 2026-03-31` | 64 | ok · USDJPY=X 2.268318241402079 | Pass | 43 |
| G1 | `lookup ["AAPL"] 2026-04-09 /` | 28 | error · Price snapshot is missing or incomplete. Re-run GE · ingestion. | Pass | 32 |
| G2a | `lookup ["AAPL"] 2026-04-09 /` | 29 | error · Price snapshot is missing or incomplete. Re-run GE · ingestion. | Pass | 58 |
| G2b | `lookup ["AAPL"] 2026-04-09 /` | 30 | error · Price snapshot is missing or incomplete. Re-run GE · ingestion. | Pass | 45 |
| G3 | `lookup ["AAPL"] 2026-04-09 /` | 65 | ok · AAPL 260.489990234375 | Pass | 43 |
| G4 | `lookup ["AAPL"] 2026-04-09 /` | 67 | error · Price snapshot maintenance is in progress. Please retry shortly. | Pass | 13 |
| G5 | `lookup ["AAPL"] 2026-04-09 /` | 68 | ok · AAPL 260.489990234375 | Pass | 43 |
| G6 | `lookup ["AAPL"] 2026-04-09 /` | 69 | ok · AAPL 260.489990234375 | Pass | 40 |

**Observed on n8n 3.4.0.** Child 31 received an array on the declared array trigger input. Child 66 (P32) received the literal string `AAPL, NFLX` on that same input through Execute Workflow. The Code node parsed it and the result matched P08. The caller's tickers mapping allowed either type, with conversions disabled. Phase 3's agent-tool caller is outside this test.

Child 65 (G3) returned just the older verified log and the good verified log through the two-column filter. Select Active Load picked the newer ID. Read ge_prices Table returned 500 rows, all with `load_id = t03-fixture-good`. The AAPL close was 260.489990234375. Children 28, 65 and 67 each returned one item to the parent from Missing Load Error, Compute Deterministic Price Metrics and Maintenance Error respectively. Child 67 stopped before both the ingestion log and price reads.

The harness remained unpublished for manual testing. MCP created and updated both workflows. The local n8n CLI published the callee and exported both workflows. Read-only inspection of the primary's T03 execution records supplemented MCP when it rate-limited evidence reads. The harness uses the raw-sentence regex from architecture v1.16 §4.4 as referenced by T03. Production ingestion uses the v1.17 design. The harness canvas is a full overview with small group labels. [Price tool canvas](t03-price-tool-canvas.jpg) · [Harness canvas](t03-price-tool-tests-canvas.jpg)

## T02 · D4 ingestion (HQ#63)

| Date | Workflow | Execution ID | Input | Result | Latency | Model and retrieval settings | Paid calls |
|---|---|---|---|---|---|---|---|
| 2026-12-06 | `GE · ingestion (HQ#63)` preflight, n8n `3.4.0` | None | D4 `news_records.jsonl`, `filing_chunks.jsonl`, `price_records.csv` | All three files readable in the primary container. The fixed E0 query for `N0489` differs from the exact D4 title in the working copy and merge `a2916a5`. Build and acceptance runs pending [question 35](../STATUS.md#open-questions-for-leo). | Not measured | None used. No AI Agent node. | 0 embedding, 0 chat |
| 2026-12-06 | `GE · ingestion (HQ#63)` free checks, n8n `3.4.0` | 112 | D4 files with both inserts and all E0 nodes disabled | Pass. Both content checks matched D4. Appended 500 verified resident price rows under load `112` and closed its log as `aborted` without publishing. | Total 1,424 ms. News 265 ms, filings 227 ms, prices 195 ms. | No model used. No AI Agent node. | 0 embedding, 0 chat |
| 2026-12-06 | `GE · ingestion (HQ#63)` live, n8n `3.4.0` | 113 | D4 files with E0 enabled and fresh `v1` keys | Pass. 489 news and 345 filing outputs preserved the headers and metadata. All five sentinels were in their top 5. E0 verified 500 prices across 23 tickers and activated load `113`. | Total 8,865 ms. News 3,909 ms, filings 1,682 ms, prices 159 ms, E0 2,375 ms. | `text-embedding-3-small`, 512 dimensions, batch size 200, chunk sizes 2,000 and 2,500 with overlap 0, E0 `top_k=5`. No AI Agent node. | 10 embedding, 0 chat |
| 2026-12-06 | `GE · price tool (HQ#70)` acceptance read, n8n `3.4.0` | 114 | AAPL `lookup`, `date_from=2026-04-09`, blank `date_to` | Pass. Selected load `113` and returned `260.489990234375`, `is_sample=false`, `exact_match=true`. The MCP manual test supplied the trigger input. | Total 820 ms. | No model or retrieval. No AI Agent node. | 0 embedding, 0 chat |

**Free-check acceptance**

| Execution | Checks passed |
|---|---|
| 112 | 489 news kept, 11 exact exclusions, 9 URL decodes, all seven two-row story groups and max length 1,229 (`N0488`). Entity counts were 371 untagged, 95 single, 23 multiple, with every ticker total and named row matching the spec. Filings kept 345 of 361, matched company, page and period counts, preserved sections and had max length 1,638 (`GOOGL-p016-c03`). The resident price load had 500 unique ticker-date pairs, 23 tickers, 26 AAPL rows, 64 numeric zero volumes, both expected USD/JPY anomaly dates and unchanged symbols `0700.HK` and `EURUSD=X`. Load `112` remained at 500 rows after execution `113`. |

**E0 retrieval in execution 113**

| Store | Expected sentinel | Rank | Returned chunk IDs |
|---|---|---:|---|
| News | `N0000` | 1 | `N0000`, `N0268`, `N0036`, `N0110`, `N0035` |
| News | `N0305` | 1 | `N0305`, `N0321`, `N0372`, `N0470`, `N0022` |
| News | `N0489` (full D4 title) | 1 | `N0489`, `N0305`, `N0372`, `N0321`, `N0234` |
| Filings | `GOOGL-p029-c01` | 1 | `GOOGL-p029-c01`, `GOOGL-p028-c04`, `GOOGL-p029-c02`, `GOOGL-p029-c04`, `AAPL-p087-c01` |
| Filings | `TSLA-p125-c02` | 2 | `AAPL-p085-c01`, `TSLA-p125-c02`, `AAPL-p077-c01`, `AMZN-p054-c02`, `AAPL-p083-c03` |

Each probe returned five unique chunks with citation metadata matching the checked input. Stored `filing_page_pdf` was an integer-valued number, `is_sample` a boolean, and `matched_tickers` a JSON-encoded string. The embedding sub-node records show 3 news and 2 filing insert batches plus 3 news and 2 filing query embeddings. All 834 insert vectors and 5 query vectors contained 512 finite numbers each. SQLite inspection returned aggregate lengths and counts only.

**Verified `ge_ingestion_log` row for execution 113**

```json
{
  "id": 2,
  "timestamp": "2026-12-07T02:23:47.767Z",
  "execution_id": "113",
  "state": "verified",
  "data_revision": "live",
  "news_key": "ge_poc_news_v1",
  "filings_key": "ge_poc_filings_v1",
  "embedding_model": "text-embedding-3-small",
  "embedding_dimensions": 512,
  "news_chunk_settings": "{\"chunk_size\":2000,\"chunk_overlap\":0,\"batch_size\":200}",
  "filings_chunk_settings": "{\"chunk_size\":2500,\"chunk_overlap\":0,\"batch_size\":200}",
  "news_rows_processed": 489,
  "news_rows_dropped": 11,
  "filings_chunks_processed": 345,
  "prices_load_id": "113",
  "prices_rows_resident": 500,
  "prices_tickers_resident": 23,
  "probe_news_sample_ok": true,
  "probe_filings_sample_ok": true,
  "probe_prices_exact_ok": true,
  "ingestion_ok": true
}
```

The final export matches the tested graph with position-only changes for the deck. The expanded overview shows the full workflow, and the detail views retain the node labels for separate slides. [Expanded canvas](t02-ingestion-canvas.jpg) · [Readiness](t02-ingestion-readiness.jpg) · [News](t02-ingestion-news.jpg) · [Filings](t02-ingestion-filings.jpg) · [Prices](t02-ingestion-prices.jpg) · [E0](t02-ingestion-e0.jpg)

## T04 · Search news (HQ#63)

2026-12-06 · `GE · search news (HQ#63)` (`s58Yqta7cWouasms`), primary n8n `3.4.0`. All runs are **pre-E8** and excluded from the deck. Live embedding model `text-embedding-3-small`, 512 dimensions, 2,000-character ingestion splitter with zero overlap. Vector Store 1.4, Embeddings 1.2, no AI Agent node. The retrieval settings column shows `top_k/pool_k`.

**17 of 18 criteria passed.** Execution 117 missed Q01's multi-entity requirement. [Open question 36](../STATUS.md#open-questions-for-leo)

| Execution | Input | Key and retrieval settings | Result | Returned chunk IDs and scores | Wall time (ms) | Paid calls |
|---|---|---|---|---|---:|---:|
| 115 | Apple CEO change Tim Cook John Ternus | `ge_poc_news_v1` · 5/15 | Pass. `ok/found` · filters `[]`. Five unique articles, with `N0000` first. | `N0000 0.7523264516791338`, `N0268 0.6403978212458332`, `N0035 0.6383224310272031`, `N0036 0.6071265037348339`, `N0110 0.6023675542839605` | 1995 | 1 |
| 116 | Bitcoin price rally above 78,000 | `ge_poc_news_v1` · 5/15 | Pass. `ok/found` · filters `[]`. Five unique articles, with `N0193` first. | `N0193 0.6413228400227518`, `N0202 0.6259429905761884`, `N0396 0.6251256090974879`, `N0002 0.6108541124568847`, `N0286 0.6036152029553463` | 1306 | 1 |
| 117 | Amazon analyst upgrades and earnings sentiment · `ticker=AMZN`, `since=2026-04-20` | `ge_poc_news_v1` · 5/15 | **Fail Q01.** `ok/found` · filters `[since, ticker]`. Only `N0489` passed the date and ticker filters. The three expected multi-entity chunks were outside the pool. | `N0489 0.6602576307625617` | 259 | 1 |
| 118 | S&P 500 eyes Apple's changing of the guard and AI tailwinds · `ticker=AAPL` | `ge_poc_news_v1` · 5/15 | Pass. `ok/found` · filters `[ticker]`. All five outputs are in the AAPL list. `N0470` ranks first and has null `ticker` and `company`. | `N0470 0.8332990541340813`, `N0313 0.6767536963031459`, `N0268 0.6153296938732962`, `N0138 0.5927892652283113`, `N0327 0.5857600289028781` | 556 | 1 |
| 119 | J.P. Morgan S&P 500 year-end target 7,600 · `ticker=JPM` | `ge_poc_news_v1` · 5/15 | Pass. `ok/found` · filters `[ticker]`. `N0305`, `N0372` and `N0321` passed the JPM filter. | `N0305 0.7916027388271464`, `N0372 0.6978160801165609`, `N0321 0.6506121356737524` | 602 | 1 |
| 120 | Netflix subscriber growth and earnings · `ticker=NFLX` | `ge_poc_news_v1` · 5/15 | Pass. `ok/found` · filters `[]`. Fallback returned five articles. | `N0373 0.45233496662273953`, `N0055 0.4441402801736174`, `N0465 0.42927438098848025`, `N0377 0.4099362841261344`, `N0369 0.407248351616174` | 1312 | 1 |
| 121 | crude oil inventories and OPEC supply · `ticker=TSLA` | `ge_poc_news_v1` · 5/15 | Pass. `ok/found` · filters `[]`. No TSLA tag was present in the pool. Fallback returned five articles. | `N0127 0.5706360789493029`, `N0066 0.556671817294618`, `N0496 0.5239265226876544`, `N0080 0.5205692350103415`, `N0266 0.5143063336083521` | 269 | 1 |
| 122 | Bitcoin rally and ETF inflows · `ticker=BTC` | `ge_poc_news_v1` · 5/15 | Pass. `ok/found` · filters `[ticker]`. All five stored `matched_tickers` arrays include `BTC-USD`. | `N0273 0.5990411923667579`, `N0284 0.5486906254209278`, `N0384 0.5326198512497685`, `N0042 0.5316901813484511`, `N0286 0.5315971891663843` | 602 | 1 |
| 123 | Federal Reserve interest rate outlook · `until=2026-04-18` | `ge_poc_news_v1` · 5/15 | Pass. `ok/none` · filters `[until]`. No pool article survived the date bound. Exact date-filter diagnostic. | — | 290 | 1 |
| 124 | Federal Reserve interest rate outlook · `since=2026-04-22` | `ge_poc_news_v1` · 5/15 | Pass. `ok/found` · filters `[since]`. `N0095` published at `2026-04-22T10:00:00Z`. | `N0095 0.4765005243017432` | 321 | 1 |
| 125 | Apple CEO · `ticker=AAPL`, `since=2026-05-01` | `ge_poc_news_v1` · 5/15 (pinned) | Pass. `ok/none` · filters `[since]`. Date filter stopped the pipeline before the ticker filter. Exact date-filter diagnostic. | — | 709 | 0 |
| 126 | Apple CEO · `since=April 20` | `ge_poc_news_v1` · 5/15 (pinned) | Pass. `ok/found` · filters `[]`. Non-ISO `since` was ignored. | `N0000 0.7523264516791338`, `N0268 0.6403978212458332`, `N0035 0.6383224310272031`, `N0036 0.6071265037348339`, `N0110 0.6023675542839605` | 12 | 0 |
| 127 | Apple CEO · `since=""` | `ge_poc_news_v1` · 5/15 (pinned) | Pass. `ok/found` · filters `[]`. Blank `since` was omitted. Null cutoffs returned `found`. | `N0000 0.7523264516791338`, `N0268 0.6403978212458332`, `N0035 0.6383224310272031`, `N0036 0.6071265037348339`, `N0110 0.6023675542839605` | 28 | 0 |
| 128 | Apple CEO · `until=2026-02-30` | `ge_poc_news_v1` · 5/15 (pinned) | Pass. `ok/found` · filters `[]`. Invalid calendar date was ignored. | `N0000 0.7523264516791338`, `N0268 0.6403978212458332`, `N0035 0.6383224310272031`, `N0036 0.6071265037348339`, `N0110 0.6023675542839605` | 15 | 0 |
| 129 | Apple CEO · `until=2026-04-21` | `ge_poc_news_v1` · 5/15 (pinned) | Pass. `ok/found` · filters `[until]`. All three April 21 articles survived, including `N0268` at `18:56:51Z`. | `N0000 0.7523264516791338`, `N0268 0.6403978212458332`, `N0035 0.6383224310272031` | 12 | 0 |
| 130 | Apple CEO | `ge_poc_news_v1` · 5/15 (pinned) | Pass. `ok/none` · filters `[]`. Both cutoffs set to `2`. Five items retained with the cutoff diagnostic. | `N0000 0.7523264516791338`, `N0268 0.6403978212458332`, `N0035 0.6383224310272031`, `N0036 0.6071265037348339`, `N0110 0.6023675542839605` | 708 | 0 |
| 131 | Apple CEO | `ge_poc_news_v1` · 5/15 (pinned) | Pass. `ok/weak` · filters `[]`. Cutoffs `found=2`, `weak=-1`. Five items and no diagnostic. | `N0000 0.7523264516791338`, `N0268 0.6403978212458332`, `N0035 0.6383224310272031`, `N0036 0.6071265037348339`, `N0110 0.6023675542839605` | 28 | 0 |
| 132 | Apple CEO change Tim Cook John Ternus | `ge_t04_empty_never_loaded` · 5/15 | Pass. `error` · filters omitted. One empty placeholder reached the formatter. Exact empty-store diagnostic. | — | 1402 | 1 |
| 133 | Apple CEO change Tim Cook John Ternus | `ge_poc_news_v1` · 5/15 | Pass. `ok/found` · filters `[]`. Production key restored. Five items, same order as 115. | `N0000 0.7523264516791338`, `N0268 0.6403978212458332`, `N0035 0.6383224310272031`, `N0036 0.6071265037348339`, `N0110 0.6023675542839605` | 258 | 1 |
| 150 | Apple CEO · `since=" 2026-04-22 "`, `until=2026-04-21` | `ge_poc_news_v1` · 5/15 (pinned) | Pass. `ok/found` · filters `[until]`. Ignored the padded date and retained three April 21 rows. | `N0000 0.7523264516791338`, `N0268 0.6403978212458332`, `N0035 0.6383224310272031` | 759 | 0 |

Wall time from saved executions. All 20 runs: median 438.5 ms, maximum 1995 ms. Twelve live retrievals, including the unloaded-key check: median 579 ms, maximum 1995 ms. **12 embedding calls, 0 chat calls.** The date-empty check reused the Apple retrieval from 115, and the unloaded-key and restored-key runs each embedded once. All pinned runs used the first five saved documents from 115 with zero embedding calls.

The saved embedding inputs match the live queries. Production runs retrieved 15 documents from `ge_poc_news_v1`. Execution 132 used `ge_t04_empty_never_loaded`; execution 133 used the restored production key. All 71 returned items passed the exact field, type, citation header and uniqueness checks. Diagnostics matched the expected branches.

**Q01 raw pool in execution 117**

`N0489` ranked first. `N0269`, `N0424` and `N0433` were absent from the 15-item pool. The result records the limit of the approved pool at this query. The production key and pool remained as specified.

| Rank | Chunk ID | Similarity |
|---:|---|---:|
| 1 | `N0489` | 0.6602576307625617 |
| 2 | `N0321` | 0.5334596250677406 |
| 3 | `N0435` | 0.5058619208893004 |
| 4 | `N0305` | 0.494794174404158 |
| 5 | `N0104` | 0.49065733671573375 |
| 6 | `N0303` | 0.4847326790136335 |
| 7 | `N0251` | 0.4831681311056673 |
| 8 | `N0234` | 0.4827920518838146 |
| 9 | `N0430` | 0.47003337962187597 |
| 10 | `N0369` | 0.4682362486082978 |
| 11 | `N0458` | 0.4652322780938243 |
| 12 | `N0497` | 0.46450873910738594 |
| 13 | `N0365` | 0.4636243499567207 |
| 14 | `N0296` | 0.46033154156067213 |
| 15 | `N0271` | 0.45978860464222326 |

MCP created, updated and tested the workflow. The export uses the MCP workflow graph. A read-only SQLite check verified the saved graph, settings, version and empty pin data against the file and counted embedding batches. [Canvas](t04-search-news-canvas.jpg)

### T04 rework · Whole-store ticker search (question 36)

2026-12-06 · `GE · search news (HQ#63)` (`s58Yqta7cWouasms`), primary n8n `3.4.0`. **7 of 7 requested cases passed.** All runs are pre-E8. `text-embedding-3-small` at 512 dimensions, 2,000-character ingestion splitter with zero overlap, Vector Store 1.4, Embeddings 1.2, no AI Agent node.

| Execution | Input | Key and retrieval settings (`top_k/topK`) | Result | Returned chunk IDs and scores | Wall time (ms) | Paid calls |
|---|---|---|---|---|---:|---:|
| 151 | Amazon analyst upgrades and earnings sentiment · `ticker=AMZN`, `since=2026-04-20` | `ge_poc_news_v1` · 5/1,000 · 489 retrieved | Pass. `ok/found` · filters `[since, ticker]`. Exactly four AMZN chunks in score order. All three multi-entity chunks have null ticker and company. | `N0489 0.6602576307625617`, `N0433 0.3991857091172659`, `N0269 0.37906651192026153`, `N0424 0.34780816919370655` | 1711 | 1 |
| 152 | J.P. Morgan S&P 500 year-end target 7,600 · `ticker=JPM` | `ge_poc_news_v1` · 5/1,000 · 489 retrieved | Pass. `ok/found` · filters `[ticker]`. Exactly the three JPM chunks, led by `N0305`. | `N0305 0.7916027388271464`, `N0372 0.6978160801165609`, `N0321 0.6506121356737524` | 281 | 1 |
| 153 | S&P 500 eyes Apple's changing of the guard and AI tailwinds · `ticker=AAPL` | `ge_poc_news_v1` · 5/1,000 · 489 retrieved | Pass. `ok/found` · filters `[ticker]`. All five entries were AAPL-tagged. `N0470` ranked first with null ticker and company. | `N0470 0.8332990541340813`, `N0313 0.6767536963031459`, `N0268 0.6153296938732962`, `N0138 0.5927892652283113`, `N0327 0.5857600289028781` | 613 | 1 |
| 154 | Apple CEO change Tim Cook John Ternus | `ge_poc_news_v1` · 5/15 · 15 retrieved | Pass. `ok/found` · filters `[]`. Returned the same five items in the same order with the same scores as execution 115. | `N0000 0.7523264516791338`, `N0268 0.6403978212458332`, `N0035 0.6383224310272031`, `N0036 0.6071265037348339`, `N0110 0.6023675542839605` | 590 | 1 |
| 155 | Netflix subscriber growth and earnings · `ticker=NFLX` | `ge_poc_news_v1` · 5/1,000 · 489 retrieved | Pass. `ok/found` · filters `[]`. Ticker fallback returned five items with no filters applied. | `N0373 0.45236894465679567`, `N0055 0.44413455238525257`, `N0465 0.4291981526386129`, `N0377 0.40990068458536927`, `N0369 0.4071780394733113` | 460 | 1 |
| 156 | Bitcoin rally and ETF inflows · `ticker=BTC` | `ge_poc_news_v1` · 5/1,000 · 489 retrieved | Pass. `ok/found` · filters `[ticker]`. The stored tags on all five items include `BTC-USD`. | `N0273 0.5990411923667579`, `N0284 0.5486906254209278`, `N0384 0.5326198512497685`, `N0042 0.5316901813484511`, `N0286 0.5315971891663843` | 268 | 1 |
| 157 | Amazon earnings preview · `ticker=AMZN`, `until=2026-04-19` | `ge_poc_news_v1` · 5/1,000 · 489 retrieved | Pass. `ok/found` · filters `[until]`. Ticker fallback kept only the date filter. All five items were published by April 19. | `N0494 0.3417242148733756`, `N0390 0.3278742408111055`, `N0111 0.32624841615141653`, `N0463 0.3253156019112278`, `N0366 0.30800060933084983` | 267 | 1 |

Whole-store searches loaded all 489 chunks in six executions (median 370.5 ms, maximum 1711 ms). The 15-item pool took 590 ms (one run). Saved execution results for whole-store calls were about 703 kB each. All 32 returned items met the item schema, citation header, score order and uniqueness checks. **7 embedding calls, 0 chat calls.**

**Q01 candidate ranks in the whole-store scan (execution 151)**

| Rank | Chunk ID | Similarity |
|---:|---|---:|
| 1 | `N0489` | 0.6602576307625617 |
| 77 | `N0433` | 0.3991857091172659 |
| 119 | `N0269` | 0.37906651192026153 |
| 176 | `N0424` | 0.34780816919370655 |

MCP applied the two parameter changes and ran the seven cases. Read-only SQLite inspection verified retrieval counts, Q01 ranks, returned BTC tags, per-execution calls and that the export matches the saved graph, version, settings and empty pin data. Node positions, names and connections are identical to the first build. [Canvas](t04-search-news-canvas.jpg)

## T05 · Search filings (HQ#63)

2026-12-06 · `GE · search filings (HQ#63)` (`CtjTZRy5cmfOpzZd`), primary n8n `3.4.0`. **18 of 18 criteria passed.** All runs are **pre-E8** and excluded from the deck. Live embedding model `text-embedding-3-small`, 512 dimensions, 2,500-character ingestion splitter with zero overlap. Vector Store 1.4, Embeddings 1.2, no AI Agent node. The retrieval settings column shows `top_k/topK` and actual retrieved documents. The formatter column shows Code node time and serialized execution result size for full store runs.

| Execution | Input | Key and retrieval settings | Result | Returned chunk IDs and scores | Wall time (ms) | Formatter ms / result bytes | Paid calls |
|---|---|---|---|---|---:|---:|---:|
| 134 | Tesla risk factors cybersecurity data privacy information technology disruption · `ticker=TSLA` | `ge_poc_filings_v1` · 5/1,000 · 345 loaded | Pass. `ok/found` · filters `[ticker]`. Used the exact query from T01 execution 18. Returned five Tesla excerpts, led by `TSLA-p125-c02`. | `TSLA-p125-c02 0.5261783291242171`, `TSLA-p112-c05 0.5013619746559974`, `TSLA-p117-c04 0.49058140536686096`, `TSLA-p091-c02 0.47921702776805875`, `TSLA-p113-c01 0.4589160921980552` | 1307 | 26 / 554,068 | 1 |
| 135 | Netflix earnings · `ticker=NFLX` | `ge_poc_filings_v1` · 5/— · skipped | Pass. `unsupported/none` · filters `[ticker]`. Exact coverage refusal. Retrieval skipped. | — | 744 | — | 0 |
| 136 | Apple share repurchase program | `ge_poc_filings_v1` · 5/15 · 15 loaded | Pass. `ok/found` · filters `[]`. Five unique excerpts. `AAPL-p088-c05` first. | `AAPL-p088-c05 0.7252500794647208`, `AAPL-p074-c02 0.6640437929767485`, `AAPL-p088-c04 0.6638576277586342`, `AAPL-p082-c02 0.657748130056831`, `AAPL-p068-c02 0.5319446893728892` | 386 | — | 1 |
| 137 | Microsoft earnings · `ticker=MSFT` | `ge_poc_filings_v1` · 5/— · skipped | Pass. `unsupported/none` · filters `[ticker]`. Exact coverage refusal. Retrieval skipped. | — | 15 | — | 0 |
| 138 | Tesla vehicle deliveries and production | `ge_poc_filings_v1` · 5/15 · 15 loaded | Pass. `ok/found` · filters `[]`. Five unique excerpts. `TSLA-p116-c02` first. | `TSLA-p116-c02 0.6414878814931145`, `TSLA-p117-c01 0.6295982901601048`, `TSLA-p117-c02 0.6262299246341597`, `TSLA-p118-c01 0.6155126126112552`, `TSLA-p117-c03 0.6124445536423258` | 322 | — | 1 |
| 139 | Tesla risk factors · `ticker=TSLA`, `section=Part II, Item 1A: Risk Factors` | `ge_poc_filings_v1` · 5/1,000 · 345 loaded | Pass. `ok/found` · filters `[ticker, section]`. Full D4 section name returned only `TSLA-p125-c02`. | `TSLA-p125-c02 0.5918558259364666` | 265 | 18 / 552,933 | 1 |
| 140 | risk factors · `ticker=GOOGL`, `section=Risk Factors` | `ge_poc_filings_v1` · 5/1,000 · 345 loaded | Pass. `ok/none` · filters `[ticker, section]`. Recognized Risk Factors and ran both filters. Exact empty-filter diagnostic. | — | 286 | 27 / 553,106 | 1 |
| 141 | risks to demand and supply chain · `ticker=AAPL`, `section=risk factors` | `ge_poc_filings_v1` · 5/1,000 · 345 loaded | Pass. `ok/found` · filters `[ticker, section]`. Case-insensitive short section name returned five Apple Risk Factors excerpts on pages 85–88. | `AAPL-p088-c03 0.4368577025860467`, `AAPL-p088-c02 0.42893824609077785`, `AAPL-p085-c05 0.4055865301851747`, `AAPL-p085-c02 0.40087514518500067`, `AAPL-p085-c01 0.38160271287595204` | 275 | 25 / 554,138 | 1 |
| 142 | Alphabet revenue by segment · `ticker=GOOG` | `ge_poc_filings_v1` · 5/1,000 · 345 loaded | Pass. `ok/found` · filters `[ticker]`. Normalized `GOOG` to `GOOGL`. All returned pages were in Alphabet's range. | `GOOGL-p011-c02 0.6107582014558077`, `GOOGL-p006-c01 0.5775402198932524`, `GOOGL-p007-c01 0.5172876986800647`, `GOOGL-p010-c01 0.5142612224285089`, `GOOGL-p025-c02 0.5124813188577687` | 363 | 21 / 554,224 | 1 |
| 143 | Apple share repurchase program · `section=Liquidity` | `ge_poc_filings_v1` · 5/15 · 5 loaded (pinned) | Pass. `ok/found` · filters `[]`. Ignored `Liquidity`. Same five excerpts as 136. | `AAPL-p088-c05 0.7252500794647208`, `AAPL-p074-c02 0.6640437929767485`, `AAPL-p088-c04 0.6638576277586342`, `AAPL-p082-c02 0.657748130056831`, `AAPL-p068-c02 0.5319446893728892` | 652 | — | 0 |
| 144 | Apple share repurchase program · `ticker=""`, `section=""` | `ge_poc_filings_v1` · 5/15 · 5 loaded (pinned) | Pass. `ok/found` · filters `[]`. Both arguments omitted. Null cutoffs returned `found`. | `AAPL-p088-c05 0.7252500794647208`, `AAPL-p074-c02 0.6640437929767485`, `AAPL-p088-c04 0.6638576277586342`, `AAPL-p082-c02 0.657748130056831`, `AAPL-p068-c02 0.5319446893728892` | 14 | — | 0 |
| 145 | Apple share repurchase program | `ge_poc_filings_v1` · 5/15 · 5 loaded (pinned) | Pass. `ok/none` · filters `[]`. Both cutoffs set to `2`. Five excerpts retained with the cutoff diagnostic. | `AAPL-p088-c05 0.7252500794647208`, `AAPL-p074-c02 0.6640437929767485`, `AAPL-p088-c04 0.6638576277586342`, `AAPL-p082-c02 0.657748130056831`, `AAPL-p068-c02 0.5319446893728892` | 19 | — | 0 |
| 146 | Apple share repurchase program | `ge_poc_filings_v1` · 5/15 · 5 loaded (pinned) | Pass. `ok/weak` · filters `[]`. Cutoffs `found=2`, `weak=-1`. Five excerpts and no diagnostic. | `AAPL-p088-c05 0.7252500794647208`, `AAPL-p074-c02 0.6640437929767485`, `AAPL-p088-c04 0.6638576277586342`, `AAPL-p082-c02 0.657748130056831`, `AAPL-p068-c02 0.5319446893728892` | 18 | — | 0 |
| 147 | Apple risk factors · `ticker=AAPL` | `ge_t05_empty_never_loaded` · 5/1,000 · 0 loaded | Pass. `error` · filters omitted. One empty placeholder reached the formatter. Exact empty-store diagnostic. | — | 1118 | — | 1 |
| 148 | Netflix earnings · `ticker=NFLX` | `ge_t05_empty_never_loaded` · 5/— · skipped | Pass. `unsupported/none` · filters `[ticker]`. Exact coverage refusal with the unloaded key. Retrieval skipped. | — | 34 | — | 0 |
| 149 | drivers of revenue growth · `ticker=AMZN`, `section=md&a` | `ge_poc_filings_v1` · 5/1,000 · 345 loaded | Pass. `ok/found` · filters `[ticker, section]`. Production key restored. `md&a` returned five excerpts from Amazon's MD&A section. | `AMZN-p057-c03 0.49266609357934354`, `AMZN-p058-c01 0.46941162745410564`, `AMZN-p055-c03 0.4685623558544592`, `AMZN-p060-c02 0.45095955221524237`, `AMZN-p057-c01 0.4397194843275328` | 372 | 27 / 554,116 | 1 |

Wall time from saved executions. Whole store (6 live runs, 345 documents each): median 324.5 ms, maximum 1307 ms. Pool of 15 (2 live runs): median 354 ms, maximum 386 ms. **9 embedding calls, 0 chat calls.** Execution 147 embedded once on the unloaded key. Execution 148 refused before retrieval on that same key. Execution 149 proves the restored key and also covers MD&A. The four pinned runs used the first five saved documents from 136 with zero embedding calls.

All 51 returned items matched the field order, types, D4 ID and header prefix, source fields, company page and period bounds, and uniqueness checks. All 11 section-filtered excerpts matched the D4 section tags. Both terminal paths produced one reply item per manual execution with supplied trigger input. Saved embedding inputs match the live query strings.

MCP created, updated and tested the workflow. The export uses the MCP workflow graph. A read-only SQLite check verified the final version, graph, settings and empty pin data against the file and counted embedding batches. The final canvas spaces the embeddings and refusal nodes apart. [Canvas](t05-search-filings-canvas.jpg)

## T02b · Ingestion robustness (HQ#63)

2026-12-06 · Primary n8n `3.4.0`, loopback port 5679. **8 of 8 acceptance criteria passed.** The default workflow below is `GE · ingestion tests (HQ#63, temporary)` (`38WRWfauXSUeUOmH`). The two production workflow runs are named in the input column. Every run kept load `113` active and preserved the digest of its 500 ordered rows. No other execution was queued, running or waiting at preflight. The status handoff listed no benchmark scheduled for this window.

The three flags are the saved E0 news, filings and price checks. A dash means E0 did not run. Wall times come from saved n8n execution timestamps. The only live embeddings were in 167, using `text-embedding-3-small`, 512 dimensions, batch size 200, E0 `top_k=5`, and 2,000-character news and 2,500-character filings splitters with zero overlap. Vector Store 1.4 and Embeddings 1.2. No AI Agent node or chat calls.

| Execution | Input | Result and ingestion log state | E0 news / filings / prices | Prices before → after | Log before → after | Locks before → after | Wall time (ms) | Paid embeddings |
|---|---|---|---|---:|---:|---:|---:|---:|
| 158 | `v1`, fail before price insert | Pass. Error after registration. `in_progress`, then operator-marked `aborted` after confirming n8n was idle. `ingestion_ok=false`. | — | 1,000 → 1,000 | 2 → 3 | 0 → 0 | 1,799 | 0 |
| 159 | `v2`, drop one price row after validation | Pass. `failed`, `ingestion_ok=false`. Exactly 499 rows inserted under `159`. | true / true / false | 1,000 → 1,499 | 3 → 4 | 0 → 0 | 1,889 | 0 |
| 160 | `v3`, first hidden-sentinel replay | Test setup needed correction. The test node read reindexed input links and affected all three news query groups. `failed`, `ingestion_ok=false`. Added 500 rows under `160`. | false / true / true | 1,499 → 1,999 | 4 → 5 | 0 → 0 | 1,870 | 0 |
| 161 | `v4`, hide `N0000` | Pass. Only the `N0000` query failed after the test node preserved the saved query indexes. `failed`, `ingestion_ok=false`. Added 500 rows under `161`. | false / true / true | 1,999 → 2,499 | 5 → 6 | 0 → 0 | 1,882 | 0 |
| 162 | `GE · ingestion (HQ#63)`, reused production `v1` | Pass. `Check Fresh Keys and Lock` refused the used keys before any file read. No log row. | — | 2,499 → 2,499 | 6 → 6 | 0 → 0 | 65 | 0 |
| 163 | `v5`, active unexpired lock at start | Pass. Initial guard refused before any file read. No log row. | — | 2,499 → 2,499 | 6 → 6 | 1 → 1 | 682 | 0 |
| 164 | `v6`, lock immediately after registration | Pass. The pre-insert recheck stopped the run. `aborted`, `ingestion_ok=false`. Zero added price rows. | — | 2,499 → 2,499 | 6 → 7 | 0 → 1 | 1,680 | 0 |
| 165 | `v7`, lock immediately before publish recheck | Pass. E0 passed and the publish gate marked `aborted`, `ingestion_ok=false`. Added 500 unreferenced rows under `165`. | true / true / true | 2,499 → 2,999 | 7 → 8 | 0 → 1 | 1,859 | 0 |
| 166 | `v8`, expired lock only | Pass. Reached `Finalize Ingestion Log`. Replayed the probes and ran the insert summaries with the vector inserts off. E0 left 500 rows under `166` in `failed`, `ingestion_ok=false`. | false / false / true | 2,999 → 3,499 | 8 → 9 | 1 → 1 | 2,913 | 0 |
| 167 | `v9`, skip positions 0–199 in both lanes | Pass. 289 news and 145 filing insert outputs. Both missing-batch sentinels missed, and all three retained-batch sentinels passed. `failed`, `ingestion_ok=false`. Added 500 rows under `167`. | false / false / true | 3,499 → 3,999 | 9 → 10 | 0 → 0 | 6,571 | 8 |
| 168 | `GE · price tool (HQ#70)`, AAPL lookup on 2026-04-09 | Pass. Selected load `113` with 500 rows and 23 tickers. Returned `260.489990234375` on the exact requested date, `is_sample=false`. No ingestion log row. | — | 3,999 → 3,999 | 10 → 10 | 0 → 0 | 702 | 0 |

### Live missing-batch evidence, execution 167

| Probe sentinel | Returned chunk IDs | Sentinel present |
|---|---|---|
| `N0000` | `N0268`, `N0470`, `N0313`, `N0327`, `N0259` | No |
| `N0305` | `N0305`, `N0321`, `N0372`, `N0470`, `N0489` | Yes |
| `N0489` | `N0489`, `N0305`, `N0372`, `N0321`, `N0234` | Yes |
| `GOOGL-p029-c01` | `AAPL-p087-c01`, `AAPL-p084-c02`, `AAPL-p084-c01`, `AAPL-p084-c03`, `AAPL-p084-c04` | No |
| `TSLA-p125-c02` | `AAPL-p085-c01`, `TSLA-p125-c02`, `AAPL-p083-c03`, `TSLA-p091-c02`, `TSLA-p124-c01` | Yes |

The switch forwarded news positions 200–488 and filings positions 200–344. The eight calls were two news insert batches, one filings insert batch, three news queries and two filings queries. The inherited summary counts upstream validated records, so the 489 and 345 shown there precede the fault. The two live test keys, `ge_t02b_news_v9` and `ge_t02b_filings_v9`, are retired.

### End-state checks

- The table counts were `ge_prices` 1,000 → 3,999, `ge_ingestion_log` 2 → 10, and `ge_maintenance_lock` 0 → 0. The four `t02b-fixture-` rows were deleted after their cases. The final read found zero locks and no stale `in_progress` test rows.
- Load `113` remained the newest verified load. Every before/after read matched its 500-row SHA-256 digest `a98042d07f3df54fe2f1139c5deb811e30de44785484d812951e6fc3ec7d4901` and its 2026-04-09 AAPL close. Test loads retained for pruning are `159` (499, failed), `160` (500, failed), `161` (500, failed), `165` (500, aborted), `166` (500, failed), and `167` (500, failed). Pre-existing load `112` still holds 500 aborted rows.
- The production `n8n/ge-ingestion.json` SHA-256 was `0571ef824df54f2f5c4cdbda97571c9e868ad3928972a41fc9d79c38779411a6` both before and after. MCP readback matched the original version, nodes, connections, settings, groups and activation state.

MCP built and ran the temporary copy. Execution 113 supplied vector-free probe pins. Free E0 cases also replayed its insert summaries to isolate each fault. Execution 166 ran the insert summaries with the vector inserts off so the expired-lock case reached the finalizer without publishing a test load. Scoped SQLite reads through Docker supplied evidence and the draft export. Guarded SQLite transactions created the startup and expired fixtures, removed four exact fixture IDs and closed execution 158's stale log. The draft has both vector inserts off, all faults off, retired `v9` selected and no persisted pins. [Temporary workflow export](../n8n/ge-ingestion-tests.json)

## T02c · Interlocked price load prune (HQ#63)

2026-12-06 · Primary n8n `3.4.0` on loopback port 5679. **C1–C10 passed**, followed by the production dry run, one real prune and the AAPL smoke check. All executions used deterministic Code and Data Table nodes where applicable. AI Agent version, model, retrieval `top_k` and chunk size are not applicable. Paid API calls were 0 throughout.

**Test** is `GE · prune price loads tests (HQ#63, temporary)` (`BThxCHxJS0TvUtEl`). **Prune** is `GE · prune price loads (HQ#63)` (`JddbvxPkNbHA3gn8`). **Price tool** is `GE · price tool (HQ#70)` (`AhrFodJ6ev7Tpby8`). Each fixture ID below carries a `t02c-` prefix and has three sample price rows. The `Test Evidence` output includes the before/after load counts, log rows, lock rows and full prune summary. Times are elapsed milliseconds from saved n8n execution timestamps.

| Execution | Workflow and input | Price rows and load IDs before → after | Log rows before → after | Lock rows before → after | Result | Wall time (ms) |
|---|---|---|---:|---|---|---:|
| 169 | Test · C1, One verified load | 9 (`F1`, `O1`, `V1`) → 3 (`V1`) | 2 → 2 | 0 → 1. Lock `169` inactive. | Pass. Kept `V1`. Deleted `F1`, `O1` (6 rows). | 1,084 |
| 170 | Test · C2, Newest two verified loads | 12 (`V1`, `V2`, `V3`, `V4`) → 6 (`V3`, `V4`) | 4 → 4 | 0 → 1. Lock `170` inactive. | Pass. Kept the two newest verified loads, `V3` and `V4`. Deleted `V1`, `V2` (6 rows). | 891 |
| 171 | Test · C3, Recently superseded verified load | 12 (`V1`, `V2`, `V3`, `V4`) → 9 (`V2`, `V3`, `V4`) | 4 → 4 | 0 → 1. Lock `171` inactive. | Pass. Kept `V2` because `V3` superseded it within 15 minutes. Deleted `V1` (3 rows). | 242 |
| 172 | Test · C4, Recent or invalid price timestamps | 15 (`U1`, `U2`, `U3`, `U4`, `V1`) → 12 (`U1`, `U3`, `U4`, `V1`) | 1 → 1 | 0 → 1. Lock `172` inactive. | Pass. Kept recent `U1`, blank timestamp `U3`, invalid timestamp `U4`, and verified `V1`. Deleted old `U2` (3 rows). | 207 |
| 173 | Test · C5, Ingestion in progress | 9 (`F1`, `O1`, `V1`) → 9 (`F1`, `O1`, `V1`) | 3 → 3 | 0 → 1. Lock `173` inactive. | Pass. Aborted with `in_progress_ingestion` and deleted 0 rows. | 214 |
| 174 | Test · C6, Competing prune lock | 9 (`F1`, `O1`, `V1`) → 9 (`F1`, `O1`, `V1`) | 2 → 2 | 1 → 1. Competing lock active and unchanged. | Pass. Aborted with `another_lock` before acquiring a lease. The competing lock row matched byte for byte. | 144 |
| 175 | Test · C7, Publication after snapshot | 12 (`V1`, `V2`, `V3`, `V4`) → 15 (`N1`, `V1`, `V2`, `V3`, `V4`) | 4 → 7 | 0 → 1. Lock `175` inactive. | Fixture failure. The test fault inserted three `N1` log rows where the case called for one. The prune aborted with `log_changed`, deleted 0 rows, and preserved all `N1` prices. | 241 |
| 176 | Test · C7, Publication after snapshot | 12 (`V1`, `V2`, `V3`, `V4`) → 15 (`N1`, `V1`, `V2`, `V3`, `V4`) | 4 → 5 | 0 → 1. Lock `176` inactive. | Pass. The corrected fixture published `N1` with exactly one new verified log row and 3 prices. Aborted with `log_changed` and deleted 0 rows. `N1` became the active fixture load. | 1,003 |
| 177 | Test · C8, Expired lease | 12 (`V1`, `V2`, `V3`, `V4`) → 12 (`V1`, `V2`, `V3`, `V4`) | 4 → 4 | 0 → 1. Lock `177` inactive. | Pass. Aborted with `lease_expired` before any delete. The fixture moved the expiry before the acquisition timestamp. | 356 |
| 178 | Test · C9, Publication after first delete | 15 (`F1`, `V1`, `V2`, `V3`, `V4`) → 12 (`V1`, `V2`, `V3`, `V4`) | 5 → 6 | 0 → 1. Lock `178` inactive. | Pass. Deleted `F1` (3 rows). The next recheck saw a new log row, returned `log_changed`, and preserved the other eligible loads `V1` and `V2`. | 341 |
| 179 | Test · C10, Compute node exception | 9 (`F1`, `O1`, `V1`) → 9 (`F1`, `O1`, `V1`) | 2 → 2 | 0 → 1. Lock `179` inactive. | Pass. Aborted with `error: T02c forced compute failure [line 1]` and deleted 0 rows. | 238 |
| 180 | Test · `CLEANUP` | 9 → 0 | 2 → 0 | 1 → 0 | Pass. Data Table nodes cleared all fixture rows and read back three empty tables. | 51 |
| 181 | Prune · `dry_run: true` | 3,999 → 3,999 | 10 → 10 | 0 → 1. Lock `181` inactive. | Pass. Protected `113`. Eligible `112`, `159`, `160`, `161`, `165`, `166`, `167` (3,499 rows). Issued zero deletes. | 1,081 |
| 182 | Prune · `dry_run: false` | 3,999 → 500 (`113`) | 10 → 10 | 1 → 2. Both locks inactive. | Pass. All four checks passed immediately before each of seven exact-ID deletes. Removed 499 rows from `159` and 500 rows from each of the other six eligible loads. | 1,498 |
| 183 | Price tool · AAPL exact lookup on 2026-04-09 | 500 → 500 | 10 → 10 | 2 → 2. Both locks inactive. | Pass. Selected verified load `113` and returned close `260.489990234375` with `exact_match: true` and `is_sample: false`. | 70 |

The dry run started 34 minutes after the newest load was written. Immediately before the real prune, n8n had zero new, running or waiting executions. The ordered SHA-256 aggregate for the 10 ingestion log rows matched before the dry run, after the dry run and after the real prune (`99139807e46cc3404b74320c0d1cd36360dcf2d8708edf71f896554d6dff37c2`). The 500 ordered price rows for load `113` also matched at all three reads (`284c9d13e851f6c43d22b5a5fcd56107fc51e383d12cd8b4390e06204d6a96be`). The two inactive lock rows record executions 181 and 182. The saved production workflow and its export have `dry_run: true`. [Production export](../n8n/ge-prune-price-loads.json) · [Test export](../n8n/ge-prune-price-loads-tests.json) · [Production canvas](t02c-prune-price-loads-canvas.jpg)

## T07 answer and error records · 2026-12-07

Verified on primary n8n `3.4.0`, [GE · answer record tests (HQ#69, temporary), execution 186](http://127.0.0.1:5679/workflow/AkIOqCt2yzrF3vxb/executions/186). The complete `Test Report` item recorded **52/52 passed, 814 ms wall time, 0 paid calls**. Model, retrieval `top_k` and chunk size are not applicable. The fixture context carries Agent node version `3.1` for audit-field checks. The workflow has no Agent or tool nodes.

The editor canvas shows all six runnable nodes, the two fixture branches and the workflow guide. [T07 editor canvas](t07-answer-record-tests-canvas.jpg).

Fixture envelopes came from saved n8n outputs. Price executions 31, 36–39 and 41 supplied lookup, unsupported and insufficient-observation cases. News executions 123, 132, 151, 152 and 154 supplied `none`, empty-store error and retrieved results. Filing executions 134, 135 and 140 supplied found, unsupported and `none` results. G04 reuses the date-filtered `none` envelope for its synthetic Netflix fixture. The headline, price and filing IDs are the saved values. Synthetic prompts and results are fixture-only.

The four full audit assertions covered all 20 columns in A01, F01, H03 and I01. I05 and I06 exercised the input-only error builder. The temporary n8n error route keeps their fixture context under `details` because a native error item replaces the JSON with its error message. The error builder also reads the flat input shape and uses `error_stage: "answer_record"` for the Build Answer Record exception path. `iteration_count` is the number of steps plus one, an upper bound when a turn calls multiple tools. D04 exercises the approved §6.5 price-grounding proxy.

| Case | Expected status | Actual status | Result |
|---|---|---|---|
| A01 | `ok` | `ok` | Pass |
| A02 | `ok` | `ok` | Pass |
| A03 | `ok` | `ok` | Pass |
| A04 | `ok` | `ok` | Pass |
| B01 | `error` | `error` | Pass |
| B02 | `error` | `error` | Pass |
| B03 | `error` | `error` | Pass |
| B04 | `error` | `error` | Pass |
| B05 | `error` | `error` | Pass |
| B06 | `error` | `error` | Pass |
| B07 | `error` | `error` | Pass |
| B08 | `error` | `error` | Pass |
| B09 | `error` | `error` | Pass |
| B10 | `error` | `error` | Pass |
| B11 | `error` | `error` | Pass |
| B12 | `error` | `error` | Pass |
| B13 | `error` | `error` | Pass |
| C01 | `error` | `error` | Pass |
| D01 | `ok` | `ok` | Pass |
| D02 | `error` | `error` | Pass |
| D03 | `error` | `error` | Pass |
| D04 | `ok` | `ok` | Pass |
| E01 | `ok` | `ok` | Pass |
| E02 | `ok` | `ok` | Pass |
| F01 | `insufficient_evidence` | `insufficient_evidence` | Pass |
| F02 | `ok` | `ok` | Pass |
| F03 | `ok` | `ok` | Pass |
| F04 | `ok` | `ok` | Pass |
| F05 | `ok` | `ok` | Pass |
| G01 | `insufficient_evidence` | `insufficient_evidence` | Pass |
| G02 | `insufficient_evidence` | `insufficient_evidence` | Pass |
| G03 | `unsupported` | `unsupported` | Pass |
| G04 | `insufficient_evidence` | `insufficient_evidence` | Pass |
| G05 | `insufficient_evidence` | `insufficient_evidence` | Pass |
| H01 | `insufficient_evidence` | `insufficient_evidence` | Pass |
| H02 | `insufficient_evidence` | `insufficient_evidence` | Pass |
| H03 | `ambiguous` | `ambiguous` | Pass |
| H04 | `ok` | `ok` | Pass |
| H05 | `error` | `error` | Pass |
| H06 | `error` | `error` | Pass |
| H07 | `error` | `error` | Pass |
| H08 | `error` | `error` | Pass |
| H09 | `error` | `error` | Pass |
| H10 | `error` | `error` | Pass |
| H11 | `error` | `error` | Pass |
| H12 | `insufficient_evidence` | `insufficient_evidence` | Pass |
| I01 | `error` | `error` | Pass |
| I02 | `error` | `error` | Pass |
| I03 | `error` | `error` | Pass |
| I04 | `error` | `error` | Pass |
| I05 | `error` | `error` | Pass |
| I06 | `error` | `error` | Pass |

SHA-256 of UTF-8 `parameters.jsCode` in the [MCP-verified workflow export](../n8n/ge-answer-record-tests.json).

| Production node | SHA-256 |
|---|---|
| `Build Answer Record` | `9b8a5a5e4ea4b64627659789b6a3fc10b2685b1f1180be4cb188ee5035b11806` |
| `Build Error Record` | `6cf78e441bbaa9860ec67cb0a8880cc3c29429d792b1931e35e146e65a1ce03b` |

### Fix round 1

Verified on primary n8n `3.4.0`, [execution 187](http://127.0.0.1:5679/workflow/AkIOqCt2yzrF3vxb/executions/187). The complete report passed **57/57 cases in 771 ms with 0 paid calls**. All 52 baseline expectations were preserved. The harness has no model or retrieval nodes. The fixture run context still records Agent node version `3.1`.

| Case | Expected status | Actual status | Result | Observed |
|---|---|---|---|---|
| A05 | `ok` | `ok` | Pass | Counted `N0000` after a URL and kept the answer. |
| C02 | `error` | `error` | Pass | Rejected `N0499` after a URL in square brackets and retained `N0000`. |
| C03 | `error` | `error` | Pass | Rejected `N0499` after a URL in `【…】` and retained `N0000`. |
| G06 | `insufficient_evidence` | `insufficient_evidence` | Pass | Emitted the news line once. The audit retained both searches. |
| G07 | `unsupported` | `unsupported` | Pass | Emitted the NFLX line once before the filing coverage line. The audit retained all three calls. |

SHA-256 of UTF-8 `parameters.jsCode` in the [fix round export](../n8n/ge-answer-record-tests.json).

| Production node | SHA-256 |
|---|---|
| `Build Answer Record` | `a20494d04fe52a2637942e58c26f65b036250fe9dd04858e4f6fb49aae338242` |
| `Build Error Record` | `6cf78e441bbaa9860ec67cb0a8880cc3c29429d792b1931e35e146e65a1ce03b` |

### Fix round 2

Verified on primary n8n `3.4.0`, [execution 196](http://127.0.0.1:5679/workflow/AkIOqCt2yzrF3vxb/executions/196). The complete report passed **67/67 cases in 736 ms with 0 paid calls**. All 57 earlier fixtures and expectations were preserved. The harness has no Agent, model, or retrieval nodes. Its fixture run context records Agent node version `3.1`.

The eight price envelopes came from saved executions of `GE · price tool (HQ#70)`. MCP pinned only the trigger inputs, and the price tool read the active load and computed each response. The synthetic fallback fixture combines the envelope shape from T04 execution `155` with the real `N0000` item from execution `154`. J04 uses the date-filtered `none` envelope from T04 execution `125` for its synthetic input.

| Case | Expected status | Actual status | Result | Price-tool execution | Observed |
|---|---|---|---|---:|---|
| J01 | `insufficient_evidence` | `insufficient_evidence` | Pass | `188` | Refused with the price gap first and the ticker-specific news line second. |
| J02 | `ok` | `ok` | Pass | `189` | Kept the grounded MSFT price and disclosed that any news was general context. |
| J03 | `insufficient_evidence` | `insufficient_evidence` | Pass | — | Refused while preserving `N0000` as a valid citation and retaining the draft in the audit. |
| J04 | `insufficient_evidence` | `insufficient_evidence` | Pass | — | Kept the existing no-matching-news line for `ok` / `none` after a date filter. |
| K01 | `ok` | `ok` | Pass | `190` | Kept the null AMZN change and disclosed the single observation. |
| K02 | `ok` | `ok` | Pass | `192` | Disclosed that SPY is the S&P 500 ETF. |
| K03 | `ok` | `ok` | Pass | `195` | Included the source-row anomaly warning verbatim. |
| K04 | `ok` | `ok` | Pass | `191` | Marked the April 22 AMZN record unconfirmed. |
| K05 | `ok` | `ok` | Pass | `193` | Marked the April 23 0700.HK record unconfirmed. |
| K06 | `ok` | `ok` | Pass | `194` | Kept the order of the SPY, AMZN, NFLX and fallback lines. |

SHA-256 of UTF-8 `parameters.jsCode` in the [round-two workflow export](../n8n/ge-answer-record-tests.json).

| Production node | SHA-256 |
|---|---|
| `Build Answer Record` | `a823e1a3d75ee1b076607bcb0edabd675ad5007cb415ba18dcd83c360fcaf707` |
| `Build Error Record` | `6cf78e441bbaa9860ec67cb0a8880cc3c29429d792b1931e35e146e65a1ce03b` |
