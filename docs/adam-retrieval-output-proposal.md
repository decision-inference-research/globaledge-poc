# Retrieval output: Adam's proposal for I2

**Status: DRAFT proposal from Adam, v0.3 (Nov 14, 2026), not agreed.** v0.3 adds the retrieve-once option (section 2a). Leo owns the interface agreement (I2, HQ #74). Once I2 records the agreed shape, replace this file with a pointer to it.

**Verification status:** written without the template JSON (`source/` was empty on Nov 13). The "n8n native path" column below comes from how the stock n8n LangChain nodes normally behave and has **not** been checked against `Project-2 RAG [Template]_v_2.json` or the lab. Every row marked *unverified* needs a check in I1 or on the first sample ingest.

Consumers: Tristan's routing and cited answers (Q2 #67, A1 #69), Leo's integration (I3 #75) and Adam's evaluation (V1 #76). Hit-list items 4, 5, 8, 9, 10 and 12 depend on this shape.

## 1. What retrieval serves

- News articles and 10-Q filing passages, through semantic search over one Simple Vector Store.
- **Not price calculations.** Prices go through Leo's deterministic A2 tool (#70). If price rows are embedded at all, they carry `source_type: price` and are never used for math. SPY is the ETF, not the S&P 500 index.

## 2. The constraint that shapes everything

The template retrieves twice for each question:

| Path | Node | Who reads it | What it exposes downstream |
| --- | --- | --- | --- |
| Answer path | Question and Answer chain + Vector Store Retriever (Chunk Limit = top-K) | Generation model | Only the answer text. The retrieved documents and scores stay inside the chain (*unverified*, but standard for this node) |
| Judge path | Retrieve Chunks (vector store, get-many mode, top-K) then Chunk Text and Combine Chunks | Judge | One item per chunk with `document.pageContent`, `document.metadata` and `score` (*unverified*) |

Two consequences:

1. **The generation model only sees chunk text.** The chain's default document prompt inserts `pageContent` and drops metadata (*unverified*). Anything the answer must cite (title, published date, URL, outlet, company, PDF page) therefore has to be **inside the chunk text**, not only in metadata. For CSV news rows this is likely already true, because the CSV loader writes each row as `column: value` lines. For 10-Q pages it is not, so a company and page header has to be part of the text (a D3 question for Chris).
2. **The structured contract below is the judge-path output**, and it only means anything if the judge path retrieves the same chunks as the answer path: same query text, same memory key, same embedding model and dimensions, and Chunk Limit equal to Retrieve Chunks top-K (hit-list 4). If Tristan's routing rewrites the query before the chain, the judge path must receive the rewritten query, not raw `chatInput`.

## 2a. Option, not a decision: retrieve once, feed both

An alternative to the template's two retrievals:

1. Retrieve once (Retrieve Chunks, get-many mode, top-K).
2. Format each chunk as text with its metadata on top, for example `[news | Apple | "Title" | 2026-04-21 | url]` or `[filing | Amazon | PDF page 34]`, followed by the chunk text. This can be done with a Set or Code node, which stay inside n8n, so hit-list 18 is not affected.
3. Send those same formatted chunks to the generation step and to the judge.

What it buys:

- **It guarantees hit-list 4** instead of relying on two separate retrievals returning the same top-K. The judge scores exactly the context the answer saw.
- **It gets metadata to the generation model**, so Tristan's citations (A1) don't depend on the fields happening to be in the chunk text.
- `chunk_id` and `score` come along for free in the structured output, so `evidence_status` can be computed before generation.

What it costs:

- The template's Question and Answer chain node gets replaced by a plain LLM chain fed the formatted context, which means rewiring Part B and changing the prompt. Both are **Leo's (I3) and Tristan's (A1, Q2) call**, not Adam's.
- The canvas moves further from the template, which needs a sentence of rationale in the deck (R05).
- If Tristan's routing uses an agent that calls retrieval as a tool, the pattern has to fit inside that design. To check with him.

If the team stays with the template's two retrievals, sections 3 to 5 still apply as written and hit-list 4 is guarded by keeping query, key, model and top-K identical on both paths.

## 3. Proposed request

| Field | Type | Notes |
| --- | --- | --- |
| `query` | string | The exact text the answer path retrieved with |
| `top_k` | integer | One value, set on both Chunk Limit and Retrieve Chunks |
| `filters` | object, optional | `source_type` or `company`, only if I1 shows the Simple Vector Store supports metadata filters. Not assumed |

## 4. Proposed response (one item per chunk, in rank order)

| Contract field | Type | n8n native path (*unverified*) | Why |
| --- | --- | --- | --- |
| `chunk_text` | string | `document.pageContent` | What the answer and the judge read |
| `score` | number | `score` | Makes weak evidence visible (hit-list 8). Similarity, not a probability |
| `source_type` | `news` \| `filing` \| `price` | `document.metadata.source_type`, set per file in the Default Data Loader | Citation format differs by source |
| `company` | string or null | `document.metadata.company` | Company boundaries (hit-list 6). Null when not confirmed, never guessed |
| `ticker` | string or null | `document.metadata.ticker` | Exactly as Chris's D4 publishes it (hit-list 10) |
| `title` | string or null | `document.metadata.title`, or in chunk text | R03 |
| `published_at` | ISO 8601 or null | `document.metadata.published_at`, or in chunk text | R03, R12 |
| `url` | string or null | `document.metadata.url`, or in chunk text | Locatable citation |
| `filing_page_pdf` | integer or null | `document.metadata.loc.pageNumber` from the PDF loader | Hit-list 7. PDF page, labeled as PDF page |
| `filing_period_end` | date or null | `document.metadata.filing_period_end` | Period-end is not the filing date (R12) |
| `chunk_id` | string | Derived, e.g. source file + CSV `line` or PDF page + `loc.lines` | Lets answer-path and judge-path chunks be compared |

Envelope field, set once per query:

| Field | Values | Meaning |
| --- | --- | --- |
| `evidence_status` | `found` \| `weak` \| `none` | `none` when nothing relevant comes back (Netflix, Q05). The rule for `weak` is to be agreed with Tristan and documented with its rationale. It is a behavior rule, not a performance threshold, and no cutoff is proposed until scores from the real data have been looked at |

Field names defer to Chris's D4 schema wherever D4 already names a field (for example if D4 uses `publishedAt`, the contract follows D4).

**Metadata reality check (*unverified*):** `source_type` per file looks easy, because it needs one metadata value per file in the Default Data Loader. Per-row fields (`title`, `published_at`, `url`, `ticker`) only land in metadata if the CSV rows reach the loader as separate items, and per-page `company` needs a page-to-company map (Alphabet p1 to 29, Amazon p30 to 61, Apple p62 to 88, Tesla p89 to 126 per the Nov 8 profile, to re-check). Otherwise those fields live only in chunk text, and the judge-path output carries them as null. Either outcome is acceptable as long as I2 records which one we have.

**10-Q company attribution, recommended fix:** metadata alone does not reach the generation model under the template design, because the Q&A chain passes only chunk text (section 2). A company map in metadata therefore helps only if the retrieve-once option (section 2a) is adopted. The fix that works under either design is for Chris's D3 to pre-split the 10-Q text into pieces no longer than the chunk size, each starting with a company and PDF page header, so the splitter never cuts a piece and every chunk carries its company and page as text. A page-to-company map stays as the alternative if retrieve-once is chosen. Request drafted in `work/interface/note-to-chris.md`.

## 5. Explicit empty and failure outcomes

| Situation | What retrieval returns |
| --- | --- |
| Store empty (restart wiped it, or ingest never ran) | Zero items. Treated as a pipeline error, not as "no evidence". Ingest chunk count is logged each session (hit-list 3) |
| Nothing relevant (Netflix) | top-K items will still come back, because similarity search always fills K. `evidence_status` says `none` or `weak`, and the answer says the data holds nothing on it |
| Duplicate chunks in top-K | Sign of a double ingest. Re-ingest into a clean store before any capture |

## 6. Open points for Leo (and Tristan)

1. **I1:** confirm what Retrieve Chunks actually outputs in the lab (paste one item), whether it includes `score`, and whether the Simple Vector Store supports metadata filters.
2. **I1:** confirm that the Question and Answer chain does not expose its retrieved documents. If it does, the judge should read those directly, which removes hit-list 4 entirely. If it doesn't, decide between keeping two retrievals and the retrieve-once option in section 2a.
3. Does Combine Chunks stay one string for the judge? Fine either way, as long as it is built from the same top-K chunks and keeps each chunk's title, date and page in the string.
4. Who sets the `weak` rule (Tristan, Q3 #68) and on what evidence.
5. Whether CSV rows are split into items before the loader (that's Leo's wiring and Chris's data call). It decides whether citation fields live in metadata or only in text.
