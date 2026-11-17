# Component interfaces, draft (HQ#74)

Date: 2026-11-17. Status: **proposal by Leo, not yet agreed** with Tristan, Adam or Chris. Section 2 now merges Adam's retrieval output proposal (`adam-retrieval-output-proposal.md`, v0.3) with checks run on the local n8n; see `lab-feasibility.md` for the evidence. All JSON examples are mock values, not real data.

Each component is an n8n sub-workflow or tool called with one JSON object and returning one JSON object. Field names use `snake_case` and defer to Chris's D4 schema wherever D4 already names a field. Dates are ISO 8601.

## Shared rules

- Every response carries `status`: `ok`, `insufficient_evidence`, `unsupported`, `ambiguous` or `error`.
- A failed call returns `status: "error"` plus `message`; it never returns a bare empty list.
- Anything built from sample inputs carries `is_sample: true`.

## 1. Router (Tristan, HQ#66)

Input:

```json
{ "question": "What did Apple report for the quarter ended March 2026, and how did the stock move?" }
```

Output:

```json
{
  "status": "ok",
  "route": ["filings", "prices"],
  "company": "Apple Inc.",
  "ticker": "AAPL",
  "retrieval_query": "Apple quarterly results March 2026",
  "date_from": "2026-01-01",
  "date_to": "2026-03-31",
  "price_operation": "pct_change",
  "clarification": null
}
```

- `route` is any subset of `news`, `filings`, `prices`.
- `retrieval_query` is the exact text sent to retrieval. Whatever rewrites the question, the judge must receive this text, not the raw question (Adam, section 2).
- `status: "ambiguous"` sets `clarification` to a question for the broker and leaves `route` empty.
- `status: "unsupported"` sets `message` to the reason.

## 2. Retrieval (Adam, HQ#63)

### 2.1 How retrieval runs, and which design keeps answer and judge on the same evidence

Checked on the local n8n (1.123.92); the provided lab and the course template JSON are still unchecked.

| Design | What the answer model sees | What reaches the judge | Same chunks for both? |
|---|---|---|---|
| A. Template: Question and Answer chain plus a separate Retrieve Chunks for the judge | Chunk text only: the chain's prompt held the 4 chunks with no page number, company or other metadata (run locally) | Retrieve Chunks: `document.pageContent`, `document.metadata`, `score` (run locally) | Yes while the query text, memory key, embeddings and top-K are identical: 4 of 4 chunks matched locally. Breaks as soon as anything rewrites the query. The chain outputs only `response`, so the match cannot be checked inside the workflow |
| B. Retrieve once (Adam's 2a): Retrieve Chunks, format each chunk with a metadata header, feed the same text to a plain LLM chain and to the judge | Chunk text with header | The same items | Yes, by construction |
| C. Agent with the vector store as a tool, "Return Intermediate Steps" on | `pageContent` plus metadata as JSON, no score (run locally) | `intermediateSteps`: the tool input and every chunk the agent saw (run locally) | Yes, if the judge reads `intermediateSteps` |

Evidence from the local runs: with the same question text, the template chain's prompt held exactly the chunks Retrieve Chunks returned (PDF pages 113, 112, 115, 125). Rewriting breaks it: the agent rewrote the question to "risk factors Tesla" and received PDF pages 111, 112, 112 and 113. A Retrieve Chunks call with the raw question returned pages 113, 112, 115 and 125, so only two pages overlapped.

**Recommendation (for Tristan and Adam to confirm):** do not use design A. Its chunk match holds only while nobody rewrites the query, and its model never sees page, company or date, so it cannot cite them: asked to cite PDF pages, it answered that it did not know. Use C if Tristan's routing is an agent, B if routing is fixed logic. Both give the judge exactly what the answer saw and let citations use metadata. Design A also crashes on n8n installed with npm unless the LangChain packages are aligned (see `lab-feasibility.md`, constraint 8), so it needs one run in the lab before anyone relies on it.

### 2.2 Request

| Field | Type | Notes |
|---|---|---|
| `query` | string | The router's `retrieval_query` |
| `source` | `news` \| `filings` | Selects the store. The Simple Vector Store has **no metadata filter**, so news and filings go in separate memory keys (verified: two keys in one workflow work) |
| `top_k` | integer | One value everywhere it is set |

Company and date limits cannot be applied inside the Simple Vector Store. If needed, a Code node filters on metadata after retrieval, which can return fewer than `top_k` items. Not assumed until the five questions show it is needed.

### 2.3 Response: one item per chunk, in rank order

| Field | Type | News | Filings |
|---|---|---|---|
| `chunk_id` | string | `news:<csv line>` | `filing:<pdf page>:<first line>` |
| `chunk_text` | string | Chunk text, starting with a citation header (2.4) | Same |
| `score` | number or null | Similarity, not a probability. Null on design C, where the tool output has no score | Same |
| `source_type` | `news` \| `filing` | Set once per file in the Default Data Loader | Same |
| `company` | string or null | Null unless tagged; never guessed | From the PDF page map (2.4) |
| `ticker` | string or null | As Chris's D4 publishes it | As D4 publishes it |
| `title` | string | `title` column | Company name plus "Form 10-Q" |
| `published_at` | ISO 8601 or null | `published_at` column | Null |
| `filing_period_end` | date or null | Null | 2026-03-31; Apple 2026-03-28. Period end, not filing date |
| `filing_page_pdf` | integer or null | Null | `metadata.loc.pageNumber` (verified) |
| `url` | string or null | `url` column | Null |
| `is_sample` | boolean | | |

Envelope, once per call:

| Field | Values | Meaning |
|---|---|---|
| `status` | `ok` \| `error` | `error` when the store is empty (restart wiped it, or ingest never ran). An empty store is a pipeline fault, not "no evidence" |
| `evidence_status` | `found` \| `weak` \| `none` | Similarity search always returns `top_k` items, so relevance is judged here, not by an empty list. Rule for `weak` and `none` to be agreed with Tristan (HQ#68) after looking at scores on the real data; no cutoff proposed yet |

### 2.4 Ingestion rules that make the fields above available

- **Load news per row.** Read the CSV, split it into one item per row (Extract from File), then use the Default Data Loader in JSON mode with metadata expressions. Tested both ways locally:
  - Per row: `title`, `url` and `published_at` land in metadata.
  - Whole file through the CSV loader: every column goes into the text as `column: value` lines, but metadata holds only `line`. The default splitter also cut 7 long rows in two, leaving 7 of 507 chunks with no title or URL.
- **Do not name a metadata field `source`.** The Default Data Loader always writes its own `source: "blob"`, so the news outlet goes in `outlet`.
- **Put a citation header in the chunk text as well as in metadata,** for example `[news | DW (English) | "Apple switches CEO…" | 2026-04-21 | url]` or `[filing | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 112]`. Then the citation survives whichever design in 2.1 is chosen.
- **Load the PDF page by page** with the Default Data Loader in binary mode, PDF loader, "Split Pages" on. This keeps `loc.pageNumber`. Extract from File, used in the 15 November test, returns one text blob and loses pages.
- **Company by page range,** confirmed from the cover pages:

  | PDF pages | Company |
  |---|---|
  | 1 to 29 | Alphabet |
  | 30 to 61 | Amazon |
  | 62 to 88 | Apple |
  | 89 to 126 | Tesla |

  This matches Adam's map.
- **Normalise whitespace before embedding.** Every Tesla page (89 to 126, 144 chunks) extracts with tabs between words. Some characters are also garbled, for example a dash in "Note 14 – Subsequent Events" comes out as `�C`.

## 3. Price tool (Leo, HQ#70)

Input:

```json
{ "operation": "pct_change", "tickers": ["AAPL"], "date_from": "2026-01-02", "date_to": "2026-03-31" }
```

Output:

```json
{
  "status": "ok",
  "tool": "get_prices",
  "results": [
    {
      "ticker": "AAPL",
      "operation": "pct_change",
      "value": 4.2,
      "unit": "percent",
      "formula": "(close_end - close_start) / close_start * 100",
      "start": { "date": "2026-01-05", "close": 100.0 },
      "end": { "date": "2026-03-27", "close": 104.2 },
      "observations_used": 2,
      "is_sample": true
    }
  ]
}
```

- Prices never go through retrieval or the vector store; calculations are deterministic code, never model output.
- Too few rows in the range returns `status: "insufficient_evidence"` with `observations_used`.
- The price file is sparse: 12 to 28 rows per ticker across six months, 23 tickers. A requested date will often have no row, so `start.date` and `end.date` report the rows actually used, and the tool needs an agreed rule for missing dates (nearest earlier row within N days, or fail).
- Tickers are the file's own symbols, including non-equities such as `BTC-USD`, `EURUSD=X` and `GC=F`. `SPY` is the S&P 500 ETF, not the index; answers must say so.

## 4. Answer composer (Tristan, HQ#69)

Input: the question, the router output, the retrieval items and the price results.

Output:

```json
{
  "status": "ok",
  "answer": "(mock answer text)",
  "citations": ["filing:112:1"],
  "calculations": [{ "ticker": "AAPL", "operation": "pct_change", "value": 4.2, "unit": "percent" }],
  "route": ["filings", "prices"],
  "evidence_status": "found"
}
```

- `citations` are `chunk_id` values from the retrieval items the answer actually used.
- If `evidence_status` is `none`, or the price tool returned `insufficient_evidence`, `status` is `insufficient_evidence` and `answer` says the data holds nothing on it.

## Runtime boundary

Based on the local checks in `lab-feasibility.md`; to be confirmed on the provided lab.

- Inside n8n: all four components, two Simple Vector Store keys (news, filings), price rows in a data table, deterministic calculations in a Code node, header formatting in a Set or Code node.
- Outside n8n: the chat model and the embedding model. The Simple Vector Store lives in n8n's memory and is lost on restart, so ingestion must be re-run after every restart and its chunk count logged.

## Mapping needed from Chris

Chris to confirm that the rules in 2.4 hold for the validated handoff, in particular:

- whether news rows will carry a ticker or company tag, and who adds it;
- whether D3 pre-splits the 10-Q into company-and-page-headed pieces no longer than the chunk size (Adam's recommended fix), or whether ingestion applies the page map in 2.4;
- whether whitespace normalisation of the Tesla pages happens in D3 or at ingestion;
- whether prices arrive as parsed columns or as the original `price_summary` sentences (a regex parsed 500 of 500 sample rows).

## Open questions

1. Retrieval design: B (retrieve once) or C (agent with intermediate steps)? Depends on whether routing is an agent. (Tristan, Adam, Leo)
2. Ambiguous question: ask the broker to clarify, or route on a best guess? (Tristan)
3. Who maps company names to tickers and relative dates to ranges: the router or each tool? (Tristan, Adam)
4. Rule for `evidence_status` `weak` and `none`, set from real scores. Scores from news and filings come from separate stores and are not assumed comparable. (Tristan, HQ#68; Adam)
5. Which price operations are required beyond lookup and percent change? Depends on the five required questions. (Tristan, Leo)
6. What is the rule when a requested price date has no row? (Leo, Tristan)
7. News covers 17 to 22 April 2026 while some tickers' prices stop earlier (GOOGL 6 April, TSLA 10 April). How should a question that joins news to a price move on the same day be answered? (Tristan)
8. Does evaluation (HQ#76) need extra fields, such as retrieval settings or model id, on every response? (Adam)
