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
