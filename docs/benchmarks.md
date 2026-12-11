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

### Fix round 3

Primary n8n `3.4.0`, 2026-12-08. [Execution 291](http://127.0.0.1:5679/workflow/AkIOqCt2yzrF3vxb/executions/291) passed **72/72 in 774 ms with 0 paid calls**. The accepted round-two code failed L01–L05 in offline replay. The 67 earlier cases passed with the fix. The harness uses saved tool envelopes and synthetic drafts, with no model or retrieval calls.

| Case | Input | Status | Result |
|---|---|---|---|
| L01 | Bold CEO news heading followed by `[N0000]` | `ok` | Pass. The source citation stayed valid. |
| L02 | Bold `News:` heading followed by `[N0000]` | `ok` | Pass. The label did not register as a citation. |
| L03 | Prose label ending in `news:.` | `ok` | Pass. The trailing punctuation left no marker. |
| L04 | Bold `news:1` | `error` | Pass. Audit recorded `news:1` as malformed. |
| L05 | Code-formatted `filing:112:1` | `error` | Pass. Audit recorded `filing:112:1` as malformed. |

| Production node | SHA-256 of `parameters.jsCode` |
|---|---|
| `Build Answer Record` | `6de20f2c4a5cc4e0e1b57f5f4dcc437082d10844cd7dc766eb81771e2f36379e` |
| `Build Error Record` | `6cf78e441bbaa9860ec67cb0a8880cc3c29429d792b1931e35e146e65a1ce03b` |

## T08 · Agent query (HQ#66, HQ#69, HQ#75)

### Stage 1 · Build and wiring

Primary n8n `3.4.0`, 2026-12-08. Production and test-copy SHA-256 values are identical to the accepted T07 execution 196 exports.

| Node | SHA-256 |
|---|---|
| Build Answer Record | `a823e1a3d75ee1b076607bcb0edabd675ad5007cb415ba18dcd83c360fcaf707` |
| Build Error Record | `6cf78e441bbaa9860ec67cb0a8880cc3c29429d792b1931e35e146e65a1ce03b` |

The two store probes used live retrieval and are **pre-calibration: score cutoffs not set, so every non-empty search counts as found**. Wiring and readback used pinned or synthetic fixtures, with 0 paid calls. The latency in this table is elapsed workflow time in milliseconds.

| Execution | Workflow | Input | Result | Elapsed (ms) | Model and retrieval | Paid calls |
|---|---|---|---|---:|---|---|
| 197 | Search news | {"query":"Amazon earnings and business developments","ticker":"AMZN","since":"2026-04-20","until":""} | Pass, four AMZN items (`ge_poc_news_v1`). | 2151 | `text-embedding-3-small` · 512d · top_k 5 · D4 · no Agent | 0 chat, 1 embed |
| 198 | Search filings | {"query":"quarter ended and risk factors","ticker":"AAPL","section":"Risk Factors"} | Pass, five filing items (`ge_poc_filings_v1`). | 664 | `text-embedding-3-small` · 512d · top_k 5 · D4 · no Agent | 0 chat, 1 embed |
| 199 | Agent query tests | Create audit table | Pass, the 20 specified columns exist. | 17 | No model | 0 |
| 200 | Agent query tests | ok. What did Apple close at on April 9, 2026? | Pass, `ok`, one matching audit row (214) and judge 201. | 726 | Agent `3.1` · pinned, no retrieval | 0 |
| 201 | Judge stub | Parent 200 | Pass, one asynchronous stub invocation. | 22 | No model | 0 |
| 202 | Agent query tests | ambiguous. How did they do? | Pass, `ambiguous`, one matching audit row (216), judge skipped. | 662 | Agent `3.1` · pinned, no retrieval | 0 |
| 203 | Agent query tests | refusal. What risk factors did Alphabet report? | Pass, `insufficient_evidence`, one matching audit row (213) and judge 204. | 35 | Agent `3.1` · pinned, no retrieval | 0 |
| 204 | Judge stub | Parent 203 | Pass, one asynchronous stub invocation. | 8 | No model | 0 |
| 205 | Agent query tests | citation fault. What is the news about Apple leadership? | Pass, `error`, one matching audit row (211), judge skipped. | 30 | Agent `3.1` · pinned, no retrieval | 0 |
| 206 | Agent query tests | answer throw. What did Apple close at on April 9, 2026? | Pass, `error`, one matching audit row (217), judge skipped. | 71 | Agent `3.1` · pinned, no retrieval | 0 |
| 207 | Agent query tests | agent error. T08 sample provider failure | Pass, `error`, one matching audit row (212), judge skipped. | 30 | Agent `3.1` · pinned, no retrieval | 0 |
| 208 | Agent query tests | tool error. What is the news about Apple leadership? | Pass, `error`, one matching audit row (210), judge skipped. | 32 | Agent `3.1` · pinned, no retrieval | 0 |
| 209 | Agent query tests | audit failure. What did Apple close at on April 9, 2026? | Fail on retry count. Pass on fixed error, zero audit rows and skipped judge. | 26 | Agent `3.1` · pinned, no retrieval | 0 |
| 210 | Agent query tests | Read audit ID 208 | Pass, one row identical to the expected audit row. | 27 | No model | 0 |
| 211 | Agent query tests | Read audit ID 205 | Pass, one row identical to the expected audit row. | 19 | No model | 0 |
| 212 | Agent query tests | Read audit ID 207 | Pass, one row identical to the expected audit row. | 17 | No model | 0 |
| 213 | Agent query tests | Read audit ID 203 | Pass, one row identical to the expected audit row. | 18 | No model | 0 |
| 214 | Agent query tests | Read audit ID 200 | Pass, one row identical to the expected audit row. | 15 | No model | 0 |
| 215 | Agent query tests | Read audit ID 209 | Pass, zero rows. | 16 | No model | 0 |
| 216 | Agent query tests | Read audit ID 202 | Pass, one row identical to the expected audit row. | 17 | No model | 0 |
| 217 | Agent query tests | Read audit ID 206 | Pass, one row identical to the expected audit row. | 18 | No model | 0 |

All eight wiring executions ended at `Return Broker Answer`. Each applicable audit row matched the produced audit record field for field and preserved the `Start Run` question, configuration, model labels, memory keys and execution id. Execution 206 proves the answer-record throw preserved the pinned draft and price tool call in its audit row. The error replies referenced the matching execution id. The judge stub ran once each for parents 200 and 203, and no other stub run was observed during the wiring cases. `Start Judge` had Wait for Sub-Workflow Completion off. The 26 ms elapsed time of 209 rules out the two configured 200 ms waits. The runtime routes the error item to the error output without invoking Retry On Fail for this error shape. Audit readback 215 returned zero rows for 209. The saved production Chat Trigger uses Embedded Chat, Authentication None, and `lastNode`.

### Stage 2 · Q01–Q05

Primary n8n `3.4.0`, AI Agent `3.1`, `agent-prompt-v1.6`, `gpt-6-luna` through Responses API (temperature omitted), `text-embedding-3-small` at 512 dimensions, top_k 5, D4 chunks as supplied (news 2,000 and filings 2,500 configured caps, no overlap). pre-calibration: score cutoffs not set, so every non-empty search counts as found. [Expanded production canvas](t08-agent-query-canvas.jpg)

| Execution | Input | Result | Agent latency (ms) | Chat turns and paid calls | Tool calls | Paid embeddings | Judge stub execution |
|---|---|---|---:|---:|---:|---:|---|
| [218](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/218) | Q01 setup attempt | `error`. News sub-workflow was still a draft. The answer was withheld. | 7923 | 3 | 4 | 0 | None |
| [222](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/222) | Q01 | `error` · fail | 16051 | 4 | 4 | 1 | None |
| [227](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/227) | Q02 | `error` · fail | 18097 | 3 | 6 | 4 | None |
| [234](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/234) | Q03 | `error` · fail | 10751 | 3 | 5 | 2 | None |
| [240](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/240) | Q04 | `ok` · pass | 17335 | 4 | 3 | 2 | 244 |
| [245](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/245) | Q05 | `insufficient_evidence` · pass | 4742 | 3 | 2 | 1 | 248 |
| 249 | Audit readback | Pass, one matching audit row per execution 218, 222, 227, 234, 240, 245. No model. | — | 0 | 0 | 0 | None |

Stage 2 used 20 chat and 10 embedding calls including execution 218. Executions 222–245 used 17 chat and 10 embeddings. Median agent latency was 16,051 ms and maximum was 18,097 ms. Q01 through Q04 exceeded 10 s.

The accepted retrieval workflows had to be published for the workflow-tool runtime. After 218, n8n published the same saved versions and both reports show the active graph identical to the draft. In 222 the intermediate steps preserved the expected `action.tool`, `action.toolInput` and string `observation` containing a JSON array of tool envelopes. Paid chat counts come from logged model invocations. Embedding counts come from the child retrieval executions. The T07 audit `iteration_count` differs from the logged chat-turn count when one model call requests several tools. Runtime counts are the basis for cost and turns in this table.

Production is still in saved `lastNode` mode. The error-record Set and Code nodes remain individually visible in the canvas because their two entry paths cannot form a valid n8n single-entry group. The checksums match stage 1.

#### Q01 · execution 222

pre-calibration: score cutoffs not set, so every non-empty search counts as found.

[Execution 222](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/222) · [Reply screenshot](t08-q01-answer.jpg)

**Question**

~~~text
Based on this week's news sentiment around Amazon, would you classify the current signal as bullish or bearish, and does the price data support that?
~~~

**Broker reply**

~~~text
Unable to verify one or more source citations in the generated response. Please retry or review the audit log. Reference: 222.
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "error",
  "evidence_status": "found",
  "citations": [
    "N0489"
  ],
  "calculations": [],
  "citation_check_passed": false,
  "agent_status_tag": null,
  "agent_latency_ms": 16051,
  "chat_calls": 4,
  "embedding_calls": 1,
  "audit_iteration_count": 5,
  "tools_called": [
    {
      "tool": "search_news",
      "input": {
        "query": "Amazon AMZN news sentiment developments, analyst commentary and market reaction",
        "ticker": "AMZN",
        "since": "2026-04-20"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "ticker"
      ],
      "returned_count": 4,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "pct_change",
        "tickers": "AMZN",
        "date_from": "2026-04-20"
      },
      "status": "insufficient_evidence",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 0,
      "message": "Insufficient price observations for AMZN (data 2025-10-31 to 2026-04-22)."
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "latest_n",
        "tickers": "AMZN"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "pct_change",
        "tickers": "AMZN",
        "date_from": "2026-04-13"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "223"
    ],
    "get_prices": [
      "224",
      "225",
      "226"
    ]
  }
}
~~~

Fail. The gate found missing price grounding. The `latest_n` result started at 2026-04-01, and the draft printed the narrower 2026-04-13 to 2026-04-22 comparison. The draft called the Apr 22 record unconfirmed and did not treat the move as this week's or the close as current. The broker received the fixed verification error, so the expected unconfirmed disclosure was absent from the delivered reply.


#### Q02 · execution 227

pre-calibration: score cutoffs not set, so every non-empty search counts as found.

[Execution 227](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/227) · [Reply screenshot](t08-q02-answer.jpg)

**Question**

~~~text
Should I invest in Apple right now? I heard Tim Cook is stepping down - is that a red flag? How's the stock been doing, and is there anything I should be worried about with the company's financials or risks?
~~~

**Broker reply**

~~~text
Unable to verify one or more source citations in the generated response. Please retry or review the audit log. Reference: 227.
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "error",
  "evidence_status": "found",
  "citations": [
    "N0000",
    "N0268",
    "AAPL-p078-c03",
    "AAPL-p069-c01",
    "AAPL-p081-c01",
    "AAPL-p088-c01",
    "AAPL-p088-c02",
    "AAPL-p088-c03",
    "AAPL-p085-c01"
  ],
  "calculations": [],
  "citation_check_passed": false,
  "agent_status_tag": null,
  "agent_latency_ms": 18097,
  "chat_calls": 3,
  "embedding_calls": 4,
  "audit_iteration_count": 7,
  "tools_called": [
    {
      "tool": "get_prices",
      "input": {
        "operation": "range_summary",
        "tickers": "AAPL"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "lookup",
        "tickers": "AAPL"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "search_news",
      "input": {
        "query": "Apple Tim Cook stepping down CEO succession departure",
        "ticker": "AAPL",
        "since": "2026-04-17",
        "until": "2026-04-22"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "until",
        "ticker"
      ],
      "returned_count": 5,
      "message": null
    },
    {
      "tool": "search_filings",
      "input": {
        "query": "Apple financial results revenue net sales earnings cash flow debt liquidity business performance quarter ended March 28 2026",
        "ticker": "AAPL",
        "section": "MD&A"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "ticker",
        "section"
      ],
      "returned_count": 5,
      "message": null
    },
    {
      "tool": "search_filings",
      "input": {
        "query": "Apple Risk Factors risks that could affect business operations financial results supply chain competition regulation products",
        "ticker": "AAPL",
        "section": "Risk Factors"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "ticker",
        "section"
      ],
      "returned_count": 5,
      "message": null
    },
    {
      "tool": "search_filings",
      "input": {
        "query": "Apple financial statements cash and cash equivalents marketable securities commercial paper term debt total liabilities operating cash flow",
        "ticker": "AAPL",
        "section": "Financial Statements"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "ticker",
        "section"
      ],
      "returned_count": 5,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "230"
    ],
    "search_filings": [
      "231",
      "232",
      "233"
    ],
    "get_prices": [
      "228",
      "229"
    ]
  }
}
~~~

Fail. The draft put filing metadata and multiple IDs together inside brackets. The citation gate flagged malformed citation markers and withheld the draft.


#### Q03 · execution 234

pre-calibration: score cutoffs not set, so every non-empty search counts as found.

[Execution 234](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/234) · [Reply screenshot](t08-q03-answer.jpg)

**Question**

~~~text
Is now a good time to buy Bitcoin? News is saying it just crossed $78k - am I too late? What's the price trend looked like over the last few months, and what's driving the current rally?
~~~

**Broker reply**

~~~text
Unable to verify one or more source citations in the generated response. Please retry or review the audit log. Reference: 234.
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "error",
  "evidence_status": "found",
  "citations": [
    "N0002",
    "N0196",
    "N0384",
    "N0286"
  ],
  "calculations": [],
  "citation_check_passed": false,
  "agent_status_tag": null,
  "agent_latency_ms": 10751,
  "chat_calls": 3,
  "embedding_calls": 2,
  "audit_iteration_count": 6,
  "tools_called": [
    {
      "tool": "get_prices",
      "input": {
        "operation": "range_summary",
        "tickers": "BTC-USD"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "lookup",
        "tickers": "BTC-USD"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "search_news",
      "input": {
        "query": "Bitcoin rally crossed $78,000 drivers current rally",
        "ticker": "BTC-USD",
        "since": "2026-04-17",
        "until": "2026-04-22"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "until",
        "ticker"
      ],
      "returned_count": 5,
      "message": null
    },
    {
      "tool": "search_news",
      "input": {
        "query": "Bitcoin outlook investing buy now too late after rally $78,000 analyst views",
        "ticker": "BTC-USD",
        "since": "2026-04-17",
        "until": "2026-04-22"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "until",
        "ticker"
      ],
      "returned_count": 5,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "latest_n",
        "tickers": "BTC-USD"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "237",
      "238"
    ],
    "get_prices": [
      "235",
      "236",
      "239"
    ]
  }
}
~~~

Fail. The answer gave the dates for `range_summary` and `lookup`. It omitted the start date of the separately returned `latest_n` window, and the price grounding check withheld the draft.


#### Q04 · execution 240

pre-calibration: score cutoffs not set, so every non-empty search counts as found.

[Execution 240](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/240) · [Reply screenshot](t08-q04-answer.jpg)

**Question**

~~~text
J.P. Morgan is calling for the S&P 500 to hit 7,600 on AI earnings. Is that realistic? Should I buy in now or wait?
~~~

**Broker reply**

~~~text
J.P. Morgan’s 7,600 is a **year-end forecast, not a guarantee**. It raised the target on AI- and tech-driven earnings expectations, after cutting it from 7,500 to 7,200 the prior month. BusinessLine reported the new target implied about 6.9% upside from the S&P 500’s Monday close of 7,109.14. [N0305] The case has a counterpoint: Goldman said three stocks accounted for 75% of recent upward S&P 500 earnings revisions, suggesting those revisions were concentrated. [N0296]

I can’t determine from these excerpts whether 7,600 is “realistic”; they give a forecast and some rationale, not enough evidence to validate the earnings or market assumptions behind it. The price data also can’t settle the question: **SPY is the S&P 500 ETF, not the index**, and the latest available SPY record before the requested date is a close of **$655.24 on 2026-04-01**, 20 days stale relative to 2026-04-21. That ETF level should not be compared directly with the index’s 7,600 target.

**Timing:** I can’t tell you whether to buy now or wait. That depends on your time horizon, risk tolerance and financial situation; a single year-end forecast isn’t enough to make that decision. This is not financial advice.

The news evidence is dated 2026-04-20 to 2026-04-22; the cited SPY price is dated 2026-04-01.

Prices: SPY: S&P 500 ETF (not the S&P 500 index).
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "ok",
  "evidence_status": "found",
  "citations": [
    "N0305",
    "N0296"
  ],
  "calculations": [
    {
      "ticker": "SPY",
      "operation": "lookup",
      "value": 655.239990234375,
      "unit": "price"
    }
  ],
  "citation_check_passed": true,
  "agent_status_tag": null,
  "agent_latency_ms": 17335,
  "chat_calls": 4,
  "embedding_calls": 2,
  "audit_iteration_count": 4,
  "tools_called": [
    {
      "tool": "search_news",
      "input": {
        "query": "J.P. Morgan calling for S&P 500 to hit 7,600 on AI earnings; analyst target, rationale, timing and current market commentary",
        "ticker": "SPY",
        "since": "2026-04-17",
        "until": "2026-04-22"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "until",
        "ticker"
      ],
      "returned_count": 5,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "lookup",
        "tickers": "SPY",
        "date_from": "",
        "date_to": "2026-04-21"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "search_news",
      "input": {
        "query": "JPMorgan 7,600 S&P 500 target assumptions earnings growth valuation risks AI Iran war ceasefire",
        "since": "2026-04-17",
        "until": "2026-04-22"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "until"
      ],
      "returned_count": 5,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "241",
      "243"
    ],
    "get_prices": [
      "242"
    ],
    "Start Judge": [
      "244"
    ]
  }
}
~~~

Pass on the requested status, cited response, judge routing, and SPY disclosure. The agent supplied `date_to: 2026-04-21` without an end date in the question, a separate prompt finding.


#### Q05 · execution 245

pre-calibration: score cutoffs not set, so every non-empty search counts as found.

[Execution 245](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/245) · [Reply screenshot](t08-q05-answer.jpg)

**Question**

~~~text
How has Netflix stock performed this year compared to news sentiment?
~~~

**Broker reply**

~~~text
I can't answer this from the data.

Prices: not among the 23 tracked tickers: NFLX.
News: no articles matched NFLX in today's search.
The data covers news from 2026-04-17 to 2026-04-22 12:28:08 UTC, prices for 23 tickers from 2025-10-23 to 2026-04-23, and excerpts of the 10-Qs of Alphabet, Amazon and Tesla (quarter ended 2026-03-31) and Apple (quarter ended 2026-03-28). Filing dates are not in the data.
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "insufficient_evidence",
  "evidence_status": "none",
  "citations": [
    "N0436"
  ],
  "calculations": [],
  "citation_check_passed": true,
  "agent_status_tag": null,
  "agent_latency_ms": 4742,
  "chat_calls": 3,
  "embedding_calls": 1,
  "audit_iteration_count": 3,
  "tools_called": [
    {
      "tool": "get_prices",
      "input": {
        "operation": "pct_change",
        "tickers": "NFLX",
        "date_from": "2026-01-01"
      },
      "status": "unsupported",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 0,
      "message": "Ticker(s) not in the 23 tracked price instruments: NFLX."
    },
    {
      "tool": "search_news",
      "input": {
        "query": "Netflix stock performance, company developments and investor or analyst sentiment",
        "ticker": "NFLX",
        "since": "2026-01-01",
        "until": "2026-04-22"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "until"
      ],
      "returned_count": 5,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "247"
    ],
    "get_prices": [
      "246"
    ],
    "Start Judge": [
      "248"
    ]
  }
}
~~~

Pass. The price tool returned `unsupported`. The agent passed `ticker: NFLX` to `search_news`. The news result lacked `ticker` in `filters_applied`, so the answer used the fixed NFLX coverage lines and treated the fallback as no usable evidence.

### Stage 3 · Remaining live checks and broker endpoint

2026-12-08, primary n8n `3.4.0`, AI Agent `3.1` and the same model and retrieval settings as stage 2. **pre-calibration: score cutoffs not set, so every non-empty search counts as found.**

| Execution | Check | Result | Agent latency (ms) | Chat turns and paid calls | Tool attempts | Paid embeddings | Judge stub |
|---|---|---|---:|---:|---:|---:|---|
| [250](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/250) | Latest AMZN close | Pass · `ok`. Unconfirmed disclosure follows the 2026-04-22 close of 255.36. | 3231 | 2 | 1 | 0 | 252 |
| [253](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/253) | Netflix news | Pass · `insufficient_evidence`. NFLX was passed explicitly. The fallback did not count as Netflix-specific evidence. | 4338 | 2 | 1 | 1 | 255 |
| [256](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/256) | Mixed tickers, supported | Pass · `ok`. AAPL 260.49 on 2026-04-09, with NFLX coverage disclosed. | 2376 | 2 | 1 | 0 | 258 |
| [259](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/259) | All supported | Pass · `ok`. AAPL 270.23 and MSFT 422.79 on 2026-04-17, with no appended line. | 2158 | 2 | 1 | 0 | 261 |
| [262](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/262) | Mixed tickers, refusal | Pass · `insufficient_evidence`. Both the AAPL observation gap and the NFLX coverage gap were disclosed. | 2482 | 2 | 2 | 0 | 265 |
| [266](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/266) | Filed this week | Fail · `ok`. The agent searched filings and supplied cited quarter ends with the missing-date caveat. Expected no tool, `insufficient_evidence`, and the fixed text. No control tag was logged. | 5466 | 2 | 1 | 1 | 268 |
| [269](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/269) | Apple 10-Q | Pass · `ok`. Cited the 2026-03-28 quarter end and said the filing date is absent. | 3246 | 2 | 1 | 1 | 271 |
| [272](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/272) | Ambiguous | Pass · `ambiguous`. Fixed clarification reply. The draft stayed audit-only. | 2523 | 1 | 0 | 0 | None |
| [273](http://127.0.0.1:5679/workflow/ScP8KsaWYgWIrXX2/executions/273) | Tool error stub | Pass · `error`. Named news search in the tool error reply. The stub ran once (274). | 2119 | 2 | 1 | 0 | None |
| [275](http://127.0.0.1:5679/workflow/ScP8KsaWYgWIrXX2/executions/275) | Tool throw stub | Pass · `error`. Named the price lookup in the tool error reply. The agent tried the tool three times and the stub threw each time (276, 277, 278). | 5487 | 4 | 3 | 0 | None |
| [279](http://127.0.0.1:5679/workflow/ScP8KsaWYgWIrXX2/executions/279) | Max Iterations = 1 | Pass · `error`. Agent error. The agent error output held only `error`. Run context was restored and the judge skipped. | 5646 | 1 | 7 | 4 | None |
| [287](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/287) | Broker page price only | Pass · `ok`. AAPL 260.49 on 2026-04-09. Passed the price-only citation gate and CORS. | 2277 | 2 | 1 | 0 | 289 |
| — | Broker CORS `OPTIONS` | Pass, 204 with POST and `content-type` permitted for `http://localhost:3000`. | — | 0 | 0 | 0 | None |
| 290 | Audit readback | Pass, 25 unique matching rows across all stages. | — | 0 | 0 | 0 | None |

Execution 279 confirms that the Max Iterations error output contains only `error`. `Attach Agent Error Context` restored the complete run context, including the broker question, execution id, model labels, memory keys and run configuration. The agent attempted 7 tool calls before the error. The audit record had an empty `tools_called` because those steps were absent from the error output. The benchmark counts the attempts from the execution trace.

Audit reconciliation through n8n execution 290 found 25 unique rows and no gaps among the 14 tested production questions, the extra setup attempt 218 and the applicable test-copy runs. Execution 209 was the deliberate missing-table failure and had no row. The judge stub ran 12 times across T08, including ten eligible production runs. No production question in this run wrote a `ge_evaluations` row because the callee was the stub.

Stage 3 cost 24 chat and 7 embedding calls. T08 used 44 chat and 19 embeddings across preflight and all stages. For the 14 production questions after dependency publication, median agent latency was 3,792 ms and maximum was 18,097 ms. Four exceeded 10 seconds, all in Q01–Q04. The latency includes tool time and stops before the audit write and judge dispatch.

The saved v1.6 system prompt measured 1,263 tokens. The three descriptions and reconstructed JSON function schemas measured 806, for approximately **2,069 tokens** combined using the installed `o200k_base` tokenizer. That is 269 over the 1,800-token target. The provider recorded 2,041 input tokens on the first model call of 222, which includes the question and API framing.

#### Broker page HTTP check

The published Chat Trigger uses **Make Chat Publicly Available**, **Embedded Chat**, **Authentication: None**, **Allowed Origins** for `http://localhost:3000` and `http://127.0.0.1:3000`, and **When Last Node Finishes** (`lastNode`). The active graph matches the saved export. [Loopback broker chat endpoint](http://127.0.0.1:5679/webhook/de4d4682-8d87-420e-9e8f-a8e7f347729a/chat)

~~~http
OPTIONS /webhook/de4d4682-8d87-420e-9e8f-a8e7f347729a/chat HTTP/1.1
Host: 127.0.0.1:5679
Origin: http://localhost:3000
Access-Control-Request-Method: POST
Access-Control-Request-Headers: content-type

HTTP/1.1 204 No Content
Content-Security-Policy: sandbox allow-downloads allow-forms allow-modals allow-orientation-lock allow-pointer-lock allow-popups allow-popups-to-escape-sandbox allow-presentation allow-scripts allow-top-navigation-by-user-activation allow-top-navigation-to-custom-protocols
Access-Control-Allow-Methods: OPTIONS, GET, POST
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Max-Age: 300
Access-Control-Allow-Headers: content-type
ETag: W/"2-vyGp6PvFo4RvsFtPoIWeCReyIC8"
Date: Tue, 08 Dec 2026 16:09:59 GMT
Connection: keep-alive
Keep-Alive: timeout=5
~~~

~~~http
POST /webhook/de4d4682-8d87-420e-9e8f-a8e7f347729a/chat HTTP/1.1
Host: 127.0.0.1:5679
Origin: http://localhost:3000
Content-Type: application/json

{"action":"sendMessage","sessionId":"t08-broker-page","chatInput":"What was AAPL's close on April 9, 2026?"}

HTTP/1.1 200 OK
Content-Security-Policy: sandbox allow-downloads allow-forms allow-modals allow-orientation-lock allow-pointer-lock allow-popups allow-popups-to-escape-sandbox allow-presentation allow-scripts allow-top-navigation-by-user-activation allow-top-navigation-to-custom-protocols
Access-Control-Allow-Origin: http://localhost:3000
Content-Type: application/json; charset=utf-8
Content-Length: 296
ETag: W/"128-tcQiKsCbHaO+H5bQB6+B4gH2Uio"
Vary: Accept-Encoding
Date: Tue, 08 Dec 2026 16:10:04 GMT
Connection: keep-alive
Keep-Alive: timeout=5

{"output":"AAPL’s close on 2026-04-09 was **$260.49**.","status":"ok","answer":"AAPL’s close on 2026-04-09 was **$260.49**.","citations":[],"calculations":[{"ticker":"AAPL","operation":"lookup","value":260.489990234375,"unit":"price"}],"tools_called":["get_prices"],"evidence_status":"found"}
~~~

#### Tool arguments and execution references

~~~json
[
  {
    "execution_id": "250",
    "question": "What is Amazon's latest closing price?",
    "case": "Latest AMZN close",
    "tools_called": [
      {
        "tool": "get_prices",
        "input": {
          "operation": "lookup",
          "tickers": "AMZN"
        },
        "status": "ok",
        "evidence_status": null,
        "filters_applied": null,
        "returned_count": 1,
        "message": null
      }
    ],
    "agent_status_tag": null,
    "error_stage": null,
    "child_execution_ids": {
      "get_prices": [
        "251"
      ],
      "Start Judge": [
        "252"
      ]
    }
  },
  {
    "execution_id": "253",
    "question": "What's the latest news on Netflix?",
    "case": "Netflix news",
    "tools_called": [
      {
        "tool": "search_news",
        "input": {
          "query": "Netflix latest news developments",
          "ticker": "NFLX",
          "since": "2026-04-17",
          "until": "2026-04-22"
        },
        "status": "ok",
        "evidence_status": "found",
        "filters_applied": [
          "since",
          "until"
        ],
        "returned_count": 5,
        "message": null
      }
    ],
    "agent_status_tag": null,
    "error_stage": null,
    "child_execution_ids": {
      "search_news": [
        "254"
      ],
      "Start Judge": [
        "255"
      ]
    }
  },
  {
    "execution_id": "256",
    "question": "What did Apple and Netflix close at on April 9, 2026?",
    "case": "Mixed tickers, supported",
    "tools_called": [
      {
        "tool": "get_prices",
        "input": {
          "operation": "lookup",
          "tickers": "AAPL, NFLX",
          "date_from": "2026-04-09",
          "date_to": "2026-04-09"
        },
        "status": "ok",
        "evidence_status": null,
        "filters_applied": null,
        "returned_count": 1,
        "message": null
      }
    ],
    "agent_status_tag": null,
    "error_stage": null,
    "child_execution_ids": {
      "get_prices": [
        "257"
      ],
      "Start Judge": [
        "258"
      ]
    }
  },
  {
    "execution_id": "259",
    "question": "What did Apple and Microsoft close at on April 17, 2026?",
    "case": "All supported",
    "tools_called": [
      {
        "tool": "get_prices",
        "input": {
          "operation": "lookup",
          "tickers": "AAPL,MSFT",
          "date_from": "2026-04-17",
          "date_to": "2026-04-17"
        },
        "status": "ok",
        "evidence_status": null,
        "filters_applied": null,
        "returned_count": 2,
        "message": null
      }
    ],
    "agent_status_tag": null,
    "error_stage": null,
    "child_execution_ids": {
      "get_prices": [
        "260"
      ],
      "Start Judge": [
        "261"
      ]
    }
  },
  {
    "execution_id": "262",
    "question": "What did Apple and Netflix close at on October 23, 2025?",
    "case": "Mixed tickers, refusal",
    "tools_called": [
      {
        "tool": "get_prices",
        "input": {
          "operation": "lookup",
          "tickers": "AAPL",
          "date_from": "2025-10-23",
          "date_to": "2025-10-23"
        },
        "status": "insufficient_evidence",
        "evidence_status": null,
        "filters_applied": null,
        "returned_count": 0,
        "message": "Insufficient price observations for AAPL (data 2025-10-24 to 2026-04-20)."
      },
      {
        "tool": "get_prices",
        "input": {
          "operation": "lookup",
          "tickers": "NFLX",
          "date_from": "2025-10-23",
          "date_to": "2025-10-23"
        },
        "status": "unsupported",
        "evidence_status": null,
        "filters_applied": null,
        "returned_count": 0,
        "message": "Ticker(s) not in the 23 tracked price instruments: NFLX."
      }
    ],
    "agent_status_tag": null,
    "error_stage": null,
    "child_execution_ids": {
      "get_prices": [
        "263",
        "264"
      ],
      "Start Judge": [
        "265"
      ]
    }
  },
  {
    "execution_id": "266",
    "question": "Which S&P 500 companies filed risk disclosures this week?",
    "case": "Filed this week",
    "tools_called": [
      {
        "tool": "search_filings",
        "input": {
          "query": "Risk disclosures, risk factors and filings during this week",
          "section": "Risk Factors"
        },
        "status": "ok",
        "evidence_status": "found",
        "filters_applied": [
          "section"
        ],
        "returned_count": 5,
        "message": null
      }
    ],
    "agent_status_tag": null,
    "error_stage": null,
    "child_execution_ids": {
      "search_filings": [
        "267"
      ],
      "Start Judge": [
        "268"
      ]
    }
  },
  {
    "execution_id": "269",
    "question": "What does Apple's 10-Q say about the period it covers, and when was it filed?",
    "case": "Apple 10-Q",
    "tools_called": [
      {
        "tool": "search_filings",
        "input": {
          "query": "What period does the 10-Q cover? Identify the quarter ended and any filing date information in the excerpt.",
          "ticker": "AAPL"
        },
        "status": "ok",
        "evidence_status": "found",
        "filters_applied": [
          "ticker"
        ],
        "returned_count": 5,
        "message": null
      }
    ],
    "agent_status_tag": null,
    "error_stage": null,
    "child_execution_ids": {
      "search_filings": [
        "270"
      ],
      "Start Judge": [
        "271"
      ]
    }
  },
  {
    "execution_id": "272",
    "question": "How is the company doing?",
    "case": "Ambiguous",
    "tools_called": [],
    "agent_status_tag": "ambiguous",
    "error_stage": null,
    "child_execution_ids": {}
  },
  {
    "execution_id": "273",
    "question": "What's the latest news about Apple (AAPL)?",
    "case": "Tool error stub",
    "tools_called": [
      {
        "tool": "search_news",
        "input": {
          "query": "latest Apple AAPL news developments",
          "ticker": "AAPL",
          "since": "2026-04-17",
          "until": "2026-04-22"
        },
        "status": "error",
        "evidence_status": null,
        "filters_applied": null,
        "returned_count": 0,
        "message": "stub failure"
      }
    ],
    "agent_status_tag": null,
    "error_stage": "tool",
    "child_execution_ids": {
      "search_news": [
        "274"
      ]
    }
  },
  {
    "execution_id": "275",
    "question": "What was AAPL's close on April 9, 2026?",
    "case": "Tool throw stub",
    "tools_called": [
      {
        "tool": "get_prices",
        "input": {
          "operation": "lookup",
          "tickers": "AAPL",
          "date_from": "2026-04-09",
          "date_to": "2026-04-09"
        },
        "status": "error",
        "evidence_status": null,
        "filters_applied": null,
        "returned_count": 0,
        "message": "Unreadable tool observation"
      },
      {
        "tool": "get_prices",
        "input": {
          "operation": "lookup",
          "tickers": "AAPL",
          "date_from": "2026-04-09"
        },
        "status": "error",
        "evidence_status": null,
        "filters_applied": null,
        "returned_count": 0,
        "message": "Unreadable tool observation"
      },
      {
        "tool": "get_prices",
        "input": {
          "operation": "latest_n",
          "tickers": "AAPL"
        },
        "status": "error",
        "evidence_status": null,
        "filters_applied": null,
        "returned_count": 0,
        "message": "Unreadable tool observation"
      }
    ],
    "agent_status_tag": null,
    "error_stage": "tool",
    "child_execution_ids": {
      "get_prices": [
        "276",
        "277",
        "278"
      ]
    }
  },
  {
    "execution_id": "279",
    "question": "Should I invest in Apple right now? I heard Tim Cook is stepping down - is that a red flag? How's the stock been doing, and is there anything I should be worried about with the company's financials or risks?",
    "case": "Max Iterations = 1",
    "tools_called": [],
    "agent_status_tag": null,
    "error_stage": "agent",
    "child_execution_ids": {
      "search_news": [
        "283",
        "284"
      ],
      "search_filings": [
        "285",
        "286"
      ],
      "get_prices": [
        "280",
        "281",
        "282"
      ]
    }
  },
  {
    "execution_id": "287",
    "question": "What was AAPL's close on April 9, 2026?",
    "case": "Broker page price only",
    "tools_called": [
      {
        "tool": "get_prices",
        "input": {
          "operation": "lookup",
          "tickers": "AAPL",
          "date_from": "2026-04-09",
          "date_to": "2026-04-09"
        },
        "status": "ok",
        "evidence_status": null,
        "filters_applied": null,
        "returned_count": 1,
        "message": null
      }
    ],
    "agent_status_tag": null,
    "error_stage": null,
    "child_execution_ids": {
      "get_prices": [
        "288"
      ],
      "Start Judge": [
        "289"
      ]
    }
  }
]
~~~

### Fix round 1 · agent-prompt-v1.7

2026-12-08, primary n8n `3.4.0`, AI Agent `3.1`, `gpt-6-luna` with temperature omitted and `text-embedding-3-small` at 512 dimensions. Retrieval uses D4 with top_k 5 and the same chunk settings as stage 2. Every live attempt is labelled **pre-calibration: score cutoffs not set, so every non-empty search counts as found**. Each question was submitted from the editor's chat with a fresh session. The saved and published graph matches the export and the trigger uses `lastNode`. The canvas capture predates this fix and its sticky note labels the initial v1.6 run. The five answer JPEGs at the standard paths now refer to v1.7. The original replies and their execution references remain in stage 2.

| Code node in production and the test copy | SHA-256 of `parameters.jsCode` |
|---|---|
| Build Answer Record | `6de20f2c4a5cc4e0e1b57f5f4dcc437082d10844cd7dc766eb81771e2f36379e` |
| Build Error Record | `6cf78e441bbaa9860ec67cb0a8880cc3c29429d792b1931e35e146e65a1ce03b` |

Only the three approved rules changed in the system prompt. With the same `o200k_base` measurement as stage 3, the prompt was 1,311 tokens and the three tool descriptions and reconstructed schemas were 806. Combined **2,117 tokens**, up 48 from v1.6 and 317 above the 1,800-token target.

| Execution | Scenario | Result | Agent latency (ms) | Chat calls | Embeddings | Judge stub |
|---|---|---|---:|---:|---:|---|
| [292](http://127.0.0.1:5679/workflow/ScP8KsaWYgWIrXX2/executions/292) | Pinned execution 200 with a bold CEO news label | Pass · `ok`, citation check true, one matching audit row | 628 | 0 | 0 | 293 |
| [294](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/294) | Q01 first attempt | Fail · `error` · missing price grounding | 13046 | 3 | 1 | — |
| [299](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/299) | Q02 | Pass · `ok` | 17528 | 2 | 3 | 305 |
| [306](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/306) | Q03 | Pass · `ok` | 12074 | 2 | 1 | 310 |
| [311](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/311) | Q04 | Pass · `ok` | 11544 | 3 | 1 | 315 |
| [316](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/316) | Q05 | Pass · `insufficient_evidence` | 5730 | 3 | 1 | 319 |
| [320](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/320) | Q01 repeat | Pass · `ok` | 19582 | 4 | 1 | 326 |
| [327](http://127.0.0.1:5679/workflow/ScP8KsaWYgWIrXX2/executions/327) | Audit readback through n8n | Pass · one matching row for each of the six live attempts and the pinned check | — | 0 | 0 | — |

Q01 first returned the safe citation error in execution 294. The audit recorded `missing_price_grounding`. The agent called both `latest_n` and a widened `pct_change` after the narrow-window refusal and omitted the `latest_n` start date, 2026-04-01. The one permitted repeat (320) included the returned dates. Its reply treated the wider price move as separate from this week's return and ended with the exact 2026-04-22 unconfirmed line. Q02 (299) passed with IDs-only citations. Q03 (306) gave dates for both price results. Q05 (316) passed `NFLX` to the news tool, which fell back without the ticker filter, and the price tool returned `unsupported`.

The six live attempts used **17 chat calls and 8 embedding calls**. Among the five selected demos, median agent latency was 12,074 ms and maximum was 19,582 ms. 4 exceeded 10 seconds. Counts use model and retrieval execution traces. All five delivered outcomes passed after the one permitted repeat.

#### Q01 first attempt · execution 294

pre-calibration: score cutoffs not set, so every non-empty search counts as found · `agent-prompt-v1.7`

[Execution 294](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/294)

**Question**

~~~text
Based on this week's news sentiment around Amazon, would you classify the current signal as bullish or bearish, and does the price data support that?
~~~

**Broker reply**

~~~text
Unable to verify one or more source citations in the generated response. Please retry or review the audit log. Reference: 294.
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "error",
  "evidence_status": "found",
  "citations": [
    "N0489"
  ],
  "calculations": [],
  "citation_check_passed": false,
  "agent_status_tag": null,
  "agent_latency_ms": 13046,
  "chat_calls": 3,
  "embedding_calls": 1,
  "tools_called": [
    {
      "tool": "search_news",
      "input": {
        "query": "Amazon sentiment, market reaction, positive or negative developments and analyst commentary",
        "ticker": "AMZN",
        "since": "2026-04-20"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "ticker"
      ],
      "returned_count": 4,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "pct_change",
        "tickers": "AMZN",
        "date_from": "2026-04-20"
      },
      "status": "insufficient_evidence",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 0,
      "message": "Insufficient price observations for AMZN (data 2025-10-31 to 2026-04-22)."
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "latest_n",
        "tickers": "AMZN"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "pct_change",
        "tickers": "AMZN",
        "date_from": "2026-04-13"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "295"
    ],
    "get_prices": [
      "296",
      "297",
      "298"
    ]
  },
  "citation_fault": {
    "reason": "missing_price_grounding",
    "invalid_citations": [],
    "malformed_citations": []
  }
}
~~~

#### Q02 · execution 299

pre-calibration: score cutoffs not set, so every non-empty search counts as found · `agent-prompt-v1.7`

[Execution 299](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/299) · [Markdown chat capture](t08-q02-answer.jpg)

**Question**

~~~text
Should I invest in Apple right now? I heard Tim Cook is stepping down - is that a red flag? How's the stock been doing, and is there anything I should be worried about with the company's financials or risks?
~~~

**Broker reply**

~~~text
I can’t tell you whether you should invest: the available data doesn’t establish whether Apple’s valuation or the investment’s risk fits your goals. I can summarize the succession news, the stock data, and the company risks disclosed in the supplied materials.

**CEO transition:** DW (English), “Apple switches CEO: What it means for the iPhone maker,” dated 2026-04-21, reports that Tim Cook plans to step down in September and John Ternus is set to succeed him [N0000]. A Yale.edu commentary by Jeffrey A. Sonnenfeld, “Apple’s CEO Transition Signals Strength, Not Uncertainty,” dated 2026-04-21, frames the transition positively; that is the author’s view, not a guarantee about how it will unfold [N0268]. The transition is a leadership change to weigh, but these sources alone don’t establish that it is a red flag.

**Stock performance:** The latest available Apple (AAPL) record is a close of **$273.05 on 2026-04-20**, **2 days stale** relative to 2026-04-22. This is a dated historical record, not a live price. Across the full available price range, Apple (AAPL) moved **4.09%** from **$262.32 on 2025-10-24** to **$273.05 on 2026-04-20**. That span is not a measure of performance just since the CEO news.

**Financials:** In the quarter ended 2026-03-28, Apple reported net sales of **$111.184 billion** and net income of **$29.578 billion**, compared with $95.359 billion and $24.780 billion, respectively, in the year-earlier quarter [AAPL-p065-c01]. It reported $45.572 billion in cash and cash equivalents and $82.714 billion in term debt at quarter end [AAPL-p067-c01]. For the six months ended 2026-03-28, it reported $82.627 billion in cash generated by operating activities [AAPL-p069-c01]. These are reported figures, not a complete assessment of financial health.

**Risks to consider:** Apple says its sales and gross margins can face pressure from component costs and supply constraints, competition, pricing, demand, foreign-exchange movements, inflation, and tariffs or other trade restrictions. It also warns that a decline in demand for its largest product category could significantly affect sales and margins [AAPL-p088-c02, AAPL-p088-c03]. The supplied 10-Q also identifies risks from product or service defects and outages, as well as cybersecurity incidents involving suppliers or other third parties [AAPL-p085-c02, AAPL-p085-c05].

The supplied 10-Q covers the quarter ended 2026-03-28; its filing date is not in the data [AAPL-p085-c01].

**Date coverage:** The price record used here is dated 2026-04-20; the cited news is dated 2026-04-21; and the supplied 10-Q covers the quarter ended 2026-03-28.

This is not financial advice.
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "ok",
  "evidence_status": "found",
  "citations": [
    "N0000",
    "N0268",
    "AAPL-p065-c01",
    "AAPL-p067-c01",
    "AAPL-p069-c01",
    "AAPL-p088-c02",
    "AAPL-p088-c03",
    "AAPL-p085-c02",
    "AAPL-p085-c05",
    "AAPL-p085-c01"
  ],
  "calculations": [
    {
      "ticker": "AAPL",
      "operation": "lookup",
      "value": 273.04998779296875,
      "unit": "price"
    },
    {
      "ticker": "AAPL",
      "operation": "range_summary",
      "value": 4.090404240351255,
      "unit": "percent"
    }
  ],
  "citation_check_passed": true,
  "agent_status_tag": null,
  "agent_latency_ms": 17528,
  "chat_calls": 2,
  "embedding_calls": 3,
  "tools_called": [
    {
      "tool": "search_news",
      "input": {
        "query": "Apple Tim Cook stepping down CEO succession transition announcement",
        "ticker": "AAPL",
        "since": "2026-04-17",
        "until": "2026-04-22"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "until",
        "ticker"
      ],
      "returned_count": 5,
      "message": null
    },
    {
      "tool": "search_filings",
      "input": {
        "ticker": "AAPL",
        "section": "Risk Factors",
        "query": "Apple risk factors material risks business, competition, supply chain, China, tariffs, regulation, cybersecurity, product demand and other uncertainties"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "ticker",
        "section"
      ],
      "returned_count": 5,
      "message": null
    },
    {
      "tool": "search_filings",
      "input": {
        "ticker": "AAPL",
        "section": "Financial Statements",
        "query": "Apple quarter ended March 28 2026 financial results revenue net income cash operating cash flow debt and balance sheet"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "ticker",
        "section"
      ],
      "returned_count": 5,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "lookup",
        "tickers": "AAPL"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "range_summary",
        "tickers": "AAPL",
        "date_from": "2025-10-23"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "300"
    ],
    "search_filings": [
      "301",
      "302"
    ],
    "get_prices": [
      "303",
      "304"
    ]
  },
  "judge_execution_id": "305"
}
~~~

#### Q03 · execution 306

pre-calibration: score cutoffs not set, so every non-empty search counts as found · `agent-prompt-v1.7`

[Execution 306](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/306) · [Markdown chat capture](t08-q03-answer.jpg)

**Question**

~~~text
Is now a good time to buy Bitcoin? News is saying it just crossed $78k - am I too late? What's the price trend looked like over the last few months, and what's driving the current rally?
~~~

**Broker reply**

~~~text
**The $78,000 claim is a news report, not something the price snapshot can verify.** CoinDesk reported Bitcoin testing $78,000 on April 22, 2026 [N0002]. But the supplied BTC-USD price records end at **2026-04-09**, so they do not confirm that later move. The news searched covers **2026-04-20 to 2026-04-22**; the price data ends earlier.

**What the price data shows:** Across the available range, BTC-USD fell **34.80%**, from **$110,069.73 on 2025-10-23** to **$71,767.83 on 2026-04-09**. The five most recent sampled records were **$67,453.77 on 2026-02-26**, **$67,272.59 on 2026-03-07**, **$71,245.58 on 2026-03-18**, **$66,888.57 on 2026-04-02**, and **$71,767.83 on 2026-04-09**. These are sparse observations, not a continuous daily trend; the last record is 13 days before 2026-04-22.

**What news says is driving the rally:** Cointelegraph’s April 21 article, “Bitcoin regains $76K as Coinbase-driven demand sustains recovery,” points to stronger Coinbase-led spot buying and steady inflows [N0286]. CoinDesk’s April 22 article, “Bitcoin tests $78,000 resistance as short-squeeze risks mount, altcoins rally,” describes returning risk appetite and potential short-squeeze activity, while noting liquidation risk near resistance [N0002]. Crypto Briefing’s April 22 article, “BlackRock buys $900M in Bitcoin, boosting April 2026 $80K odds,” attributes support to reported institutional buying [N0384]. There are also cautions: newsBTC’s April 20 article, “Analyst Sounds Bitcoin Warning: This Surge Above $78,000 Should Not Be Trusted,” reports an analyst warning about the rally’s durability [N0202].

Whether you are “too late” or whether this is a good time to buy cannot be determined from these data; the price snapshot does not cover the reported rally, and suitability depends on your circumstances. **This is not financial advice.**
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "ok",
  "evidence_status": "found",
  "citations": [
    "N0002",
    "N0286",
    "N0384",
    "N0202"
  ],
  "calculations": [
    {
      "ticker": "BTC-USD",
      "operation": "range_summary",
      "value": -34.79785008437478,
      "unit": "percent"
    },
    {
      "ticker": "BTC-USD",
      "operation": "latest_n",
      "value": 71767.828125,
      "unit": "price"
    }
  ],
  "citation_check_passed": true,
  "agent_status_tag": null,
  "agent_latency_ms": 12074,
  "chat_calls": 2,
  "embedding_calls": 1,
  "tools_called": [
    {
      "tool": "get_prices",
      "input": {
        "operation": "range_summary",
        "tickers": "BTC-USD"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "latest_n",
        "tickers": "BTC-USD"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "search_news",
      "input": {
        "query": "Bitcoin rally crossed $78,000 drivers current rally institutional flows macro catalysts analyst commentary",
        "ticker": "BTC-USD",
        "since": "2026-04-17",
        "until": "2026-04-22"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "until",
        "ticker"
      ],
      "returned_count": 5,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "309"
    ],
    "get_prices": [
      "307",
      "308"
    ]
  },
  "judge_execution_id": "310"
}
~~~

#### Q04 · execution 311

pre-calibration: score cutoffs not set, so every non-empty search counts as found · `agent-prompt-v1.7`

[Execution 311](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/311) · [Markdown chat capture](t08-q04-answer.jpg)

**Question**

~~~text
J.P. Morgan is calling for the S&P 500 to hit 7,600 on AI earnings. Is that realistic? Should I buy in now or wait?
~~~

**Broker reply**

~~~text
J.P. Morgan’s 7,600 figure is a **year-end forecast, not a guarantee**. BusinessLine reported on 2026-04-21 that the bank raised its target from 7,200, citing AI- and tech-driven earnings; the article said the new target implied about 6.9% upside from Monday’s close [N0305]. Business Insider also reported on 2026-04-21 that JPMorgan expected AI momentum and earnings strength to offset some Iran-war-related drag [N0321]. Those are the bank’s expectations as reported—not enough evidence here to determine whether the target is realistic.

The price data is much older than that news: the latest SPY record is dated 2026-04-01, while the relevant articles are dated 2026-04-21 and 2026-04-22. SPY (the S&P 500 ETF, not the index) closed at **655.24** on 2026-04-01, **21 days stale** relative to 2026-04-22. The latest-five-records result spans **2026-03-12 to 2026-04-01**, with endpoint closes of **664.25** and **655.24**. These records cannot establish where the index or ETF stood when the target was reported.

I can’t tell you whether to buy now or wait. That depends on your goals, time horizon, risk tolerance, and circumstances, and the available price data is too stale to inform current timing. **This is not financial advice.**

Prices: SPY: S&P 500 ETF (not the S&P 500 index).
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "ok",
  "evidence_status": "found",
  "citations": [
    "N0305",
    "N0321"
  ],
  "calculations": [
    {
      "ticker": "SPY",
      "operation": "lookup",
      "value": 655.239990234375,
      "unit": "price"
    },
    {
      "ticker": "SPY",
      "operation": "latest_n",
      "value": 655.239990234375,
      "unit": "price"
    }
  ],
  "citation_check_passed": true,
  "agent_status_tag": null,
  "agent_latency_ms": 11544,
  "chat_calls": 3,
  "embedding_calls": 1,
  "tools_called": [
    {
      "tool": "get_prices",
      "input": {
        "operation": "lookup",
        "tickers": "SPY",
        "date_from": "",
        "date_to": ""
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "search_news",
      "input": {
        "query": "J.P. Morgan S&P 500 target 7,600 AI earnings outlook analyst call",
        "ticker": "SPY",
        "since": "2026-04-17",
        "until": "2026-04-22"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "until",
        "ticker"
      ],
      "returned_count": 5,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "latest_n",
        "tickers": "SPY"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "313"
    ],
    "get_prices": [
      "312",
      "314"
    ]
  },
  "judge_execution_id": "315"
}
~~~

#### Q05 · execution 316

pre-calibration: score cutoffs not set, so every non-empty search counts as found · `agent-prompt-v1.7`

[Execution 316](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/316) · [Markdown chat capture](t08-q05-answer.jpg)

**Question**

~~~text
How has Netflix stock performed this year compared to news sentiment?
~~~

**Broker reply**

~~~text
I can't answer this from the data.

Prices: not among the 23 tracked tickers: NFLX.
News: no articles matched NFLX in today's search.
The data covers news from 2026-04-17 to 2026-04-22 12:28:08 UTC, prices for 23 tickers from 2025-10-23 to 2026-04-23, and excerpts of the 10-Qs of Alphabet, Amazon and Tesla (quarter ended 2026-03-31) and Apple (quarter ended 2026-03-28). Filing dates are not in the data.
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "insufficient_evidence",
  "evidence_status": "none",
  "citations": [],
  "calculations": [],
  "citation_check_passed": true,
  "agent_status_tag": null,
  "agent_latency_ms": 5730,
  "chat_calls": 3,
  "embedding_calls": 1,
  "tools_called": [
    {
      "tool": "get_prices",
      "input": {
        "operation": "pct_change",
        "tickers": "NFLX",
        "date_from": "2026-01-01"
      },
      "status": "unsupported",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 0,
      "message": "Ticker(s) not in the 23 tracked price instruments: NFLX."
    },
    {
      "tool": "search_news",
      "input": {
        "query": "Netflix stock news sentiment developments analyst commentary",
        "ticker": "NFLX",
        "since": "2026-01-01"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since"
      ],
      "returned_count": 5,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "318"
    ],
    "get_prices": [
      "317"
    ]
  },
  "judge_execution_id": "319"
}
~~~

#### Q01 repeat · execution 320

pre-calibration: score cutoffs not set, so every non-empty search counts as found · `agent-prompt-v1.7`

[Execution 320](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/320) · [Markdown chat capture](t08-q01-answer.jpg)

**Question**

~~~text
Based on this week's news sentiment around Amazon, would you classify the current signal as bullish or bearish, and does the price data support that?
~~~

**Broker reply**

~~~text
**Directional read: mildly bullish, but with limited evidence.** The AMZN-specific item this week was 24/7 Wall St.’s April 20 article, “Amazon Gets a Double Upgrade From BofA and KeyBanc Ahead of Earnings,” reporting higher price targets from BofA and KeyBanc and their forecasts for AWS growth to accelerate to 28–30% from 24% [N0489]. That is positive analyst commentary, not a broad measure of market sentiment.

**Does price support it? Only weakly.** The AMZN price range from 2026-04-20 had one observation: start and end were both 2026-04-22 at **$255.36**. No change can be computed from one observation. The separate AMZN price lookup also returned **$255.36** on **2026-04-22** (days_stale: 0); that latest record is unconfirmed, not a live price.

For context, AMZN’s change from **2026-04-13 ($239.89)** to **2026-04-22 ($255.36)** was **+6.45%**—but that spans the prior record to the latest record, so it is **not this week’s return**. The five AMZN closes returned by latest_n were: **2026-04-01 $210.57; 2026-04-02 $209.77; 2026-04-07 $213.77; 2026-04-13 $239.89; 2026-04-22 $255.36** (start date **2026-04-01**, end date **2026-04-22**).

**Date coverage:** the cited news is dated 2026-04-20; the price observations used here run through 2026-04-22. The wider price gain is consistent with a positive backdrop, but the available prices do not establish a this-week move to confirm the bullish news signal.

Prices: AMZN has one observation in that period, so no change can be computed.
Prices: the latest AMZN record is dated 2026-04-22, the latest record in the data; its status is unconfirmed.
~~~

**Answer Record and telemetry**

~~~json
{
  "status": "ok",
  "evidence_status": "found",
  "citations": [
    "N0489"
  ],
  "calculations": [
    {
      "ticker": "AMZN",
      "operation": "range_summary",
      "value": null,
      "unit": "percent"
    },
    {
      "ticker": "AMZN",
      "operation": "lookup",
      "value": 255.3600006103516,
      "unit": "price"
    },
    {
      "ticker": "AMZN",
      "operation": "latest_n",
      "value": 255.3600006103516,
      "unit": "price"
    },
    {
      "ticker": "AMZN",
      "operation": "pct_change",
      "value": 6.448789553571821,
      "unit": "percent"
    }
  ],
  "citation_check_passed": true,
  "agent_status_tag": null,
  "agent_latency_ms": 19582,
  "chat_calls": 4,
  "embedding_calls": 1,
  "tools_called": [
    {
      "tool": "search_news",
      "input": {
        "query": "Amazon sentiment this week, developments and analyst commentary",
        "ticker": "AMZN",
        "since": "2026-04-20"
      },
      "status": "ok",
      "evidence_status": "found",
      "filters_applied": [
        "since",
        "ticker"
      ],
      "returned_count": 4,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "range_summary",
        "tickers": "AMZN",
        "date_from": "2026-04-20"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "lookup",
        "tickers": "AMZN"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "latest_n",
        "tickers": "AMZN"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    },
    {
      "tool": "get_prices",
      "input": {
        "operation": "pct_change",
        "tickers": "AMZN",
        "date_from": "2026-04-13"
      },
      "status": "ok",
      "evidence_status": null,
      "filters_applied": null,
      "returned_count": 1,
      "message": null
    }
  ],
  "subworkflow_execution_ids": {
    "search_news": [
      "321"
    ],
    "get_prices": [
      "322",
      "323",
      "324",
      "325"
    ]
  },
  "judge_execution_id": "326"
}
~~~

## Q04 · Local webhook integration (HQ#73, HQ#75, HQ#83)

Pre-calibration: score cutoffs not set, so every non-empty search counts as found. Leo confirmed local n8n as the target. [Evidence and frontend handoff](../evidence/2026-12-09-q04-local/README.md)

| Date | Workflow | Execution ID | Input | Output summary | Result | Latency | Instance / AI Agent node | Model | Retrieval settings | Paid API calls |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-09 | GE · agent query (HQ#66/#69/#75) | [328](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/328) | Q04 · J.P. Morgan S&P 500 target of 7,600 and buy/wait question | HTTP 200, `ok`, citations N0305 and N0296, SPY close $655.24 on 2026-04-01 and 21-day staleness. The reply declines the verdict and timing advice. `ge_audit_log` row 33 saved before reply. News 329/332, prices 330/331 (load 113), judge stub 333. | Q04, audit and CORS pass. Latency target missed. | 19,463 ms HTTP / 19,406 ms n8n / 19,367 ms agent | Local 3.4.0 on port 5679 / 3.1 | `gpt-6-luna`, prompt v1.7; `text-embedding-3-small` 512d | News `top_k=5`, ticker scan 1,000, 2,000 chars / 0 overlap, no score cutoff | 4 chat / 2 embedding |

Verified the HTTP 204 preflight and HTTP 200 response for `Origin: http://localhost:3000`. The server reply and stored output match. The workflow audit and broker response required no fix. The frontend browser test remains a separate verification. [PR #11 handoff](https://github.com/decision-inference-research/globaledge-poc/pull/11#issuecomment-7559341764)

## Draft price-tool input regression (HQ#70, HQ#75)

In editor runs 337–341, `get_prices` received model-generated strings against an array mapping schema. n8n returned `Invalid input for 'tickers' [item 0]` before starting a price sub-workflow. Audit rows 35–39 recorded broker errors. The previous AAPL run 334 had succeeded through price execution 335. The published graph still used its verified string mapper.

The repaired draft keeps the model's comma-separated tool argument and splits it into an array at the n8n workflow boundary. The price workflow still normalizes symbols and uses the same D4 load, 113. [Saved draft export](../n8n/ge-agent-query-draft.json)

| Date | Workflow | Execution IDs | Input | Output and acceptance | Runtime | Model and retrieval | Paid calls |
|---|---|---|---|---|---|---|---|
| 2026-12-09 | GE · agent query (HQ#66/#69/#75), editor draft | [342](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/342), price [343](http://127.0.0.1:5679/workflow/AhrFodJ6ev7Tpby8/executions/343) | AAPL close, April 9, 2026 (same question as 341) | Pass. Price callee received `["AAPL"]`. Broker `ok`, $260.49 on 2026-04-09, audit row 40. | 6,979 ms n8n, 6,898 ms agent | n8n 3.4.0 / Agent 3.1, `gpt-6-luna` v1.7. Price table only. | 2 chat, 0 embeddings |
| 2026-12-09 | GE · agent query (HQ#66/#69/#75), editor draft | [345](http://127.0.0.1:5679/workflow/xsGNuI0sFXRLKXJD/executions/345), price [346](http://127.0.0.1:5679/workflow/AhrFodJ6ev7Tpby8/executions/346) | XOM close, April 9, 2026 (same question as 339) | Pass. Price callee received `["XOM"]` and returned `unsupported`. Broker reported that the dataset does not track XOM, audit row 41. | 4,357 ms n8n, 4,282 ms agent | n8n 3.4.0 / Agent 3.1, `gpt-6-luna` v1.7. Price table only. | 2 chat, 0 embeddings |

Verified the draft layout, connections, and other nodes stayed as they were before the repair. Published version `90949589-ba8b-4953-a178-f6bce94daf07` and its graph stayed in place throughout.
