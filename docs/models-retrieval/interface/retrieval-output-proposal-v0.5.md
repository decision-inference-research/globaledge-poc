# Retrieval output: Adam's proposal for I2, v0.5

**Status: DRAFT proposal from Adam, v0.5 (Dec 1, 2026), not agreed, for PR 2.** Leo owns the interface agreement (I2, HQ#74). Leo approved v0.4 as I2 owner on Nov 24 ([his review on PR 2](https://github.com/decision-inference-research/globaledge-poc/pull/2#pullrequestreview-6049178437)), and his review records how Design C answers open points 1 to 8. Approving the PR is not the I2 agreement, which is not recorded yet (HQ#74 stays open for acceptance). Once I2 records the agreed shape, replace this file with a pointer to it.

**Label: sample.** Every observation below comes from Adam's lab runs on the **raw supplied files** (not Chris's D4 handoff), in his own copy of the template: the Nov 16 to 17 practice run in the guide's shared memory key with Clear Store off, and runs 2 and 3 on Nov 17 in unique keys. The dated v0.5 pointers also cite run 4 (Nov 24, unique key `globaledge_adam_v3`). Chris posted the D4 handoff as PR 5 on Nov 30 and it is not accepted yet, so this is still the raw-file sample. Author-reported by Adam, not independently verified. Sources: [`evidence/M1/2026-11-17_M1-sample_lab-checks.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-17_M1-sample_lab-checks.md) with screenshots 04 to 08 in [`evidence/M1/`](https://github.com/decision-inference-research/globaledge-poc/tree/4226d25/evidence/M1), and [`evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md). Later evidence and its limits: [`evidence/M1/2026-11-24_M1-sample_run3-checks.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-24_M1-sample_run3-checks.md) (run 3 checks), [`evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md) (run 4 checks) and [`docs/models-retrieval/M1/config-v0.5.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/docs/models-retrieval/M1/config-v0.5.md) (the qualified config record). Node names and parameters were also checked against `source/Project-2 RAG [Template]_v_2.json` (Adam's local workspace).

**Version note:** v0.5 (Dec 1) supersedes v0.4 (Nov 17, spent when pushed to PR 2 on Nov 23, commit `f01c839`), which stays unchanged. **v0.5 changes no proposed field and no proposed rule.** It only carries Richard's three review points on PR 2 (Nov 30) and two status updates, listed in the table below. A later change goes into v0.6. v0.4 in turn superseded v0.3 (`work/interface/retrieval-output-proposal-v0.3.md` (Adam's local workspace), Nov 14), which is the version Leo received by text on Nov 16. v0.3 is kept unchanged.

## What changed from v0.4

| Where in v0.4 | Was | Now | Reason |
| --- | --- | --- | --- |
| Run 2, wherever it appears: the Nov 17 correction note below, section 1 (Clear Store row), section 3 (point 6, the per-source split) and section 4 (the Clear Store rule) | "Only the last batch survives", "53 resident", "53 of 1,253", the 500 + 500 + 253 split given as a count, and v0.2's Clear Store rule called "disproved" | Observed and inferred are kept apart. **Observed:** 1,253 items processed, and every returned result was a price row with `line` 453 to 499. **Inferred:** exactly 53 resident chunks and Clear Store clearing once per embedding batch, from the batch arithmetic and the load-order and per-source split assumptions. The split was never counted per source, and the four run 2 probes may have been one fixed query. Clear Store off and a fresh key per ingest stay as the precaution, with a link to the qualified record (config v0.5 on PR 1) | Richard, PR 2 review, line 82 |
| Open point 12 | Run 3 "provisional until its item count is logged and a price probe returns a price chunk" | A dated Dec 1 pointer: run 3's count is not recoverable and `_v2` was retired after duplicates were found, though its price probe did return a row. Run 4 retrieved all three source types across three probes, only prices were checked for repeats, and run 4 is sample and not accepted. Links to the run 4 update on PR 1 and to config v0.5 | Richard, PR 2 review, line 182 |
| Section 3 (point 5 and a new dated note) and section 8 (the `evidence_status` row) | Scores described as coming from "a shared store", and the `weak` rule waiting on "a clean-store baseline" | Dated Dec 1 notes: later runs used unique keys, which qualifies the shared-store wording, but run 3's store was retired and run 4 is sample, unaccepted and only partly checked. This does not settle the `weak` evidence rule, which is still open (E8, with Tristan) | Richard, PR 2 review, line 182 |
| Every link into `evidence/M1/` or `docs/models-retrieval/M1/` (repo copy) | Relative links that only resolve once PR 1 merges | Permalinks pinned to commit `4226d25` on PR 1's branch, so they resolve whatever the merge order | Richard, PR 2 review, line 5 |
| Status line | Status of v0.4 only | Still "not agreed". Leo approved v0.4 as I2 owner on Nov 24, with a link to his review, which records how Design C answers open points 1 to 8. Approving the PR is not the I2 agreement, which is not recorded yet (HQ#74 stays open for acceptance). Design C is not folded into this file and the open points are left as v0.4 wrote them | Status update |
| Label line | Runs 2 and 3 only, no D4 status | D4 posted as PR 5 on Nov 30, not accepted, so this is still the raw-file sample. The run 3 checks, run 4 checks and config v0.5 are added as sources | Status update |
| Status line, Consumers line and section 2 (six HQ issue references) | Bare issue numbers | Bare issue numbers linked to PRs in this repo, now written HQ#N | Link fix |

## Notes carried from v0.4

**Corrected in place on Nov 17, after the lab session (sample runs 2 and 3).** v0.4 had not been sent or cited outside this folder, so its version number was not spent and the corrections go into this file rather than a v0.5. What changed: (1) the `loc.lines` correction below. (2) **"Clear Store on for every ingest" is removed** from sections 1, 4 and 9 and open point 2. Run 2's observed result (1,253 items processed, every returned result a price row with `line` 453 to 499) shows Clear Store on is not safe to rely on. The per-batch clearing that would explain it is inferred, not observed (section 4, wording qualified in v0.5), so **sending the old rule to Leo could recreate run 2 in the integrated workflow.** It is replaced by Clear Store off plus a fresh memory key for every ingest, as in config v0.3. (3) Section 4 no longer names `globaledge_adam_v1`, which is retired. (4) Section 8 no longer says Adam is writing a labeled 10-Q split, because it was never written. (5) Open points 10, 11 and 12 are closed with their answers, and section 1's PDF page row and section 9's duplicate row now carry the same answers. (6) The config pointers in sections 3 and 7 moved from config v0.2 to config v0.3, because v0.2's Clear Store rule is not safe to rely on (v0.4 said "disproved", qualified in v0.5). Evidence: [`evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md). The sample label still applies to every observation.

**Corrected in place on 2026-11-23, before it was sent.** The status line said "not yet sent" and now says "sent via PR on 2026-11-23", because this version goes to the team repo (`decision-inference-research/globaledge-poc`) as a pull request that day. That push is the send and spends the v0.4 number, so any later change goes into a v0.5. Nothing else was changed.

## Correction (added Nov 17, after sample runs 2 and 3)

**`loc.lines` does not mean the same thing for every source.** For CSV chunks (news and prices) it counts lines within that one record, for example 1 to 8. For PDF chunks it is a document-wide line offset across the whole 10-Q, for example 2887 to 3266. Anything that parses `loc_lines` as one field with one meaning will be wrong for one of the two source types. For the contract this means: `loc_lines` is interpreted per `source_type` and never compared across types. For news and prices the locator is `row_line` (`metadata.line`), not `loc_lines`. For filings `loc_lines` is a position inside the PDF, not a page, and is never cited as a page (hit-list 7). Section 3's table and the `loc_lines` row in section 8 carry this correction. Source: [`evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md), finding (d). Sample, raw files, author-reported.

Consumers: Tristan's routing and cited answers (Q2 HQ#67, A1 HQ#69), Leo's integration (I3 HQ#75) and Adam's evaluation (V1 HQ#76). Hit-list items 2, 3, 4, 5, 6, 7, 8, 9 and 12 depend on this shape.

## 1. What changed since the version Leo has

| Topic | v0.3 (written before any lab run) | v0.4 (after the Nov 17 sample run) |
| --- | --- | --- |
| Search result shape | Assumed `pageContent`, `metadata`, `score`, all *unverified* | **Observed:** `{ document: { pageContent, metadata }, score }`. Metadata holds only `source`, `blobType`, `line` and `loc` (plus `pdf` info for the PDF). No company, title, date, URL or PDF page |
| Citation fields | Hoped some would land in metadata | **News is citable from the chunk text.** Each news row's text carries `title:`, `url:` and `published_at:` lines. Filings are not citable yet |
| Q&A node | Expected to hide its chunks (*unverified*) | **Confirmed:** Question and Answer Generation returns one item with only `response`. The judge must use the Retreive Chunks branch |
| Metadata filters | Asked whether they exist | **Not available:** no Options section on Retreive Chunks. A news-only or filings-only search needs a separate store per source |
| Memory key | `financial_rag_store` (the guide's example) | **A unique key.** The in-memory store is shared by every user of the lab instance, so the guide's example key may already hold other students' data |
| Clear Store | "Turn it on if the option exists" | **Exists, and stays off as a precaution.** With it on, sample run 2 processed 1,253 items and every returned result was a price row with `line` 453 to 499 (observed). That only the last embedding batch of 53 survived is inferred (section 4). Every ingest goes into a **fresh memory key** instead (section 4) |
| PDF page from the loader | Expected `loc.pageNumber` | **Confirmed absent** (sample run 3). Filing chunks carry no `loc.pageNumber` and no company field |

## 2. What retrieval serves

- News articles and 10-Q filing passages, through semantic search over the Simple Vector Store.
- **Not price calculations.** Prices go through Leo's deterministic A2 tool (HQ#70). In the sample run the 500 price rows were embedded in the same store as news and filings, which is the template's default. If they stay there, retrieval may return them as text evidence, but they are never used for math. SPY is the ETF (closes 645.09 to 691.88 in the data, last price Apr 1, 2026), not the S&P 500 index level. Whether price rows stay in the store at all is Leo's call (I2/A2) and M2 will report how many top-K slots they take.

## 3. What a search result actually contains (observed, sample)

One probe ("What did Apple announce about its CEO?") returned 10 items from Retreive Chunks. Each item:

```
{ "document": { "pageContent": "...", "metadata": { ... } }, "score": 0.688 }
```

| Part | News row (CSV) | Price row (CSV) | 10-Q piece (PDF) |
| --- | --- | --- | --- |
| `pageContent` | The row as `column: value` lines: `title:`, `description:`, `content:`, `source:` (the outlet), `url:`, `published_at:`, `query:` | The `price_summary` sentence, which names date, ticker, asset name, open, high, low, close and volume | Raw page text. Company named on only some pages (Apple 26 of 27, Alphabet 20 of 29, Amazon 16 of 32, Tesla 16 of 38, per the Nov 14 data check) |
| `metadata.source` | `"blob"` | `"blob"` | not recorded in the capture |
| `metadata.blobType` | `"text/csv"` | `"text/csv"` | not recorded in the capture |
| `metadata.line` | CSV row number | CSV row number | none |
| `metadata.loc` | `lines.from/to`, lines **within the record** (for example 1 to 8) | `lines.from/to`, lines within the record | `lines.from/to`, a **document-wide offset** (2887 to 2904 for the item captured). See the correction at the top |
| `metadata.pdf` | none | none | `info` (producer, dates), `totalPages: 126`. No page number seen |
| `score` | present | present | present |

What follows from this:

1. **News and prices cannot be told apart by metadata.** Both are `text/csv` blobs. They can be told apart by their text (a news chunk has a `title:` line, a price chunk is one sentence), or by putting them in separate stores (section 5).
2. **News can be cited from the text as it is.** Title, URL and published date are inside `pageContent`, which is what the generation model reads. The outlet is the `source:` line in the text. In the contract it is called `outlet`, because `metadata.source` already means something else (`"blob"`).
3. **The `query:` line is the collection topic bucket** (for example "stock market", "cryptocurrency Bitcoin"), not a company and not the broker's question. It must not be read as a company label.
4. **Filings cannot be cited or attributed yet.** No company and no PDF page reach either the metadata or, for about half the pages, the text. That is the part that depends on Chris (section 7).
5. **Scores exist.** On the one probe, the top result scored 0.688 and the 10th scored 0.520 (a 10-Q piece with nothing to do with the question). Higher meant closer on that probe. This is one sample query in a shared store, so it describes what was seen, not a scale or a cutoff. Later runs in unique keys qualify this, but do not give a clean baseline (dated note below).
6. **The 500 news rows are expected not to be split.** The longest rendered news row is 1,084 characters, under the 2000 chunk size (config v0.3, from the Nov 14 offline data check). The run reported 1,253 items, but the per-source split (500 news, 500 prices, 253 filing pieces) was never counted per source: 500 and 500 are the row counts of the two CSV files, and 253 is inferred from the total. Each news chunk is expected to be a whole row, so title, date and URL are never separated from the body. This holds only with chunk size set explicitly to 2000 (config v0.3).

**Dated note, Dec 1 (v0.5).** The observations above come from the practice run in the guide's shared key. Later runs used unique keys, which qualifies the shared-store wording in point 5 but does not replace it with a clean-store baseline. Run 3 (`globaledge_adam_v2`, Nov 17) returned the Apple CEO probe's rank 1 at 0.6884, but its item count is not recoverable and `_v2` was retired after duplicates were found. Run 4 (`globaledge_adam_v3`, Nov 24) returned the same rank 1 score of 0.6884 on that probe, with only rank 1 captured. Run 4 is sample and not accepted, and only its price probe was checked for repeats (open point 12, and [`evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md)). None of this settles the `weak` evidence rule (section 8).

## 4. The two searches, now confirmed

The template searches the store twice for each question:

| Path | Nodes (template names) | What comes out |
| --- | --- | --- |
| Answer path | Question and Answer Generation, with Chunk Limit (`topK: 10`) over Retreiver | One item with only `response`. The chunks the model read are not exposed (screenshot 08. The Logs tab was not checked) |
| Judge path | Retreive Chunks (`mode: load`, `topK: 10`), then Chunk Text, Combine Chunks, Merge Answer + Chunks | One item per chunk with `document` and `score` (screenshots 06 and 07) |

Because the answer path hides its chunks, **the judge can only score the Retreive Chunks output**, and that output only matches what the answer saw if all of these hold:

- **One memory key**, typed identically on Vector Store, Retreiver and Retreive Chunks. In the template all three are `<< TODO >>`.
- **Same top-K** on Chunk Limit and Retreive Chunks. Both are 10 in the template. If either changes, both change.
- **Same query text.** Retreive Chunks' prompt is `<< TODO: Map the user's chat question >>` in the template. It must receive exactly the text the Q&A node receives. If Tristan's routing rewrites the question before the answer step, the rewritten text goes to Retreive Chunks too, not raw `chatInput`.
- **Same embeddings.** The template already wires one Embeddings OpenAI node into all three store nodes, so this holds unless someone adds a second embeddings node.

Two store hygiene rules that came out of the run:

- **Use a unique memory key, not `financial_rag_store`.** The node warns that the in-memory store is "accessible to all users of this instance". If other students use the guide's example key, their chunks share our store and can appear in our top-K. The 1,253 items counted in the practice run are what that run inserted, not proof the store held only our data. The integrated workflow's key is Leo's to set (I3). Whatever it is, it must be unique to the team and must differ from every key Adam uses in his sample copy.
- **Clear Store off, and a fresh memory key for every ingest, as a precaution.** Clear Store on is not safe to rely on. **Observed** in sample run 2 (Clear Store on): the node processed 1,253 items, and every returned result was a price row with `line` 453 to 499. **Inferred, not observed:** that the store then held exactly 53 chunks, the last embedding batch, because Clear Store clears once per batch. That rests on the batch arithmetic (batch size 200, so 53 items in the seventh batch) and two assumptions: the load order news, filings, prices, and a per-source split of 500 news, 253 filing pieces and 500 prices that was never counted per source. The later run 3 checks could not establish that the four run 2 probes used different queries, so they may have been one fixed query seen four times. The qualified record is config v0.5, section 1, on PR 1 ([`docs/models-retrieval/M1/config-v0.5.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/docs/models-retrieval/M1/config-v0.5.md)). With Clear Store off, a second ingest into the same key doubles every chunk (hit-list 3). So each ingest goes into a new key (for example the team key with a `_v2`, `_v3` suffix), changed on Vector Store, Retreiver and Retreive Chunks together, logged per run, and never reused. The Vector Store item count is items processed and is not proof of what the store holds, so after each ingest log the count **and** run a probe that returns news, filing and price chunks.

## 5. No filters, so one store per source if routing needs it

Retreive Chunks has no metadata filter option in the lab. A search over one store therefore always ranks news, prices and filings together. If Tristan's routing needs to search only news or only filings (for example "risks in Apple's 10-Q" without news crowding it out), the only way on these nodes is **a separate store per source**: separate memory keys (for example `<team key>_news`, `<team key>_filings`), each with its own insert and its own search nodes.

What that costs and who decides:

- Each answer-path store needs a matching judge-path search with the **same key and same top-K**, or the judge again scores different chunks. With two sources the judge input is the union of both searches.
- It adds nodes to the canvas and moves it further from the template, which needs one sentence of rationale in the deck (R05).
- It is **Leo's wiring (I3) and Tristan's routing design (Q1, Q2)**, not Adam's. Adam's side can supply one store or several. Adam's recommendation is to start with one store and measure crowding in M2 before splitting, because one store keeps the two-search alignment simplest.

## 6. Option, not a decision: retrieve once, feed both

Unchanged in intent from the earlier proposal, and the lab result makes it more relevant, since the Q&A node is now confirmed to hide its chunks.

1. Search once (Retreive Chunks, `mode: load`, top-K).
2. Format each chunk as text for the model, with whatever labels exist on top.
3. Send those same formatted chunks to the generation step and to the judge.

What it buys: the judge scores exactly what the answer saw (hit-list 4 guaranteed rather than relied on), and `score` reaches the answer step so weak evidence can be flagged before generation.

What changed with the lab result: metadata is thin, so the label on top could only add source type and row or line, not company, title or page. News titles and dates are already in the text. **Filing labels still have to come from Chris's 10-Q labels**, so retrieve-once does not remove the dependency on Chris.

What it costs: the Question and Answer Generation node gets replaced by a plain LLM chain fed the formatted context, which rewires Part B and changes the prompt. That is **Leo's (I3) and Tristan's (A1, Q2) call**.

## 7. Proposed request

| Field | Type | Notes |
| --- | --- | --- |
| `query` | string | The exact text the answer path searched with |
| `top_k` | integer | One value, set on both Chunk Limit and Retreive Chunks. 10 in the template and in config v0.3 |
| `store` | string, optional | Which memory key to search. Only used if the team adopts one store per source (section 5). Replaces the `filters` field in the earlier proposal, since the store cannot filter |

## 8. Proposed response (one item per chunk, in rank order)

The last column is the point of this version: what Adam can supply **today** from the raw files, what needs a **derivation node** (a Set or Code node on the canvas that parses existing text or metadata, which is Leo's wiring), and what **depends on Chris labeling the 10-Q pieces**.

| Contract field | Type | Where it comes from in the lab | Supply status |
| --- | --- | --- | --- |
| `chunk_text` | string | `document.pageContent` | **Today**, all sources |
| `score` | number | `score` | **Today**, all sources. Similarity, not a probability |
| `source_type` | `news` \| `price` \| `filing` | `filing` vs CSV from `blobType` or the presence of `metadata.pdf`. News vs price only from the text, or trivially from the store if stores are split | **Derivation node needed** for a structured field. Separate stores would make it free |
| `row_line` | integer or null | `document.metadata.line` | **Today** for news and prices. Null for filings |
| `loc_lines` | `{from, to}` | `document.metadata.loc.lines` | **Today**, all sources. **Meaning differs by source** (correction at the top): within-record lines for CSV, document-wide offset for the PDF. Interpret per `source_type` only |
| `chunk_id` | string | `source_type` + `row_line` for CSV rows (both CSVs number their rows, so the type is needed to keep ids unique). For filings, company + PDF page + piece number once labeled. Until then `loc_lines` | **Today for news and prices once `source_type` exists.** Filings: provisional until Chris's labels |
| `title` | string or null | News: the `title:` line in `chunk_text` | **Today in the text**, which is enough for the generation model to cite. As a separate field: derivation node. Null for prices and filings |
| `published_at` | ISO 8601 or null | News: the `published_at:` line | Same as `title` |
| `url` | string or null | News: the `url:` line | Same as `title` |
| `outlet` | string or null | News: the `source:` line in the text (not `metadata.source`, which is `"blob"`) | Same as `title` |
| `company` | string or null | Filings: none today. News: no company field exists, the company is only mentioned in the text. The `query:` line is a topic bucket, not a company | **Filings: depends on Chris's 10-Q labels (D3).** News: null, never guessed |
| `filing_page_pdf` | integer or null | None seen in the loader output | **Depends on Chris's 10-Q labels (D3).** Labeled PDF page, not printed page (hit-list 7) |
| `filing_period_end` | date or null | None in the loader output. The values are known from the Nov 14 data check (Alphabet, Amazon, Tesla Mar 31, 2026, Apple Mar 28, 2026) but can only be attached once each piece has a company | **Depends on Chris's 10-Q labels (D3).** Period-end, not filing date (R12) |
| `ticker` | string or null | Prices: in the `price_summary` sentence. News and filings: none | Not served by retrieval for calculation (prices go through A2). Null unless D4 publishes one, then used exactly as published (hit-list 10) |

**In plain terms:** today Adam can supply chunk text, score, row and line positions, and fully citable news (title, URL, published date and outlet, all inside the text). Telling news from prices as a structured field needs a small derivation node or separate stores. **Company, PDF page and period-end for 10-Q pieces all wait on Chris labeling the 10-Q pieces.** Until then, filing chunks can be retrieved and scored but not attributed to a company or located by page, so no answer should cite a filing passage by company from them.

**No interim stand-in exists.** Sample runs 2 and 3 used the raw, unlabeled PDF. Until Chris's D3 labels arrive, filing chunks carry no company or page in metadata, and only some pages name their company in the text (the Nov 14 page ranges are Alphabet 1 to 29, Amazon 30 to 61, Apple 62 to 88, Tesla 89 to 126).

**Field names** defer to Chris's D4 schema wherever D4 names a field (for example if D4 uses `publishedAt`, the contract follows D4).

Envelope field, set once per query:

| Field | Values | Meaning |
| --- | --- | --- |
| `evidence_status` | `found` \| `weak` \| `none` | `none` when nothing relevant comes back (Netflix, Q05). The rule for `weak` is to be agreed with Tristan (Q3) and documented with its rationale. It is a behavior rule, not a performance threshold. No score cutoff is proposed. One sample probe is not enough to set one, and the shared store makes those scores unreliable anyway. TBD, rule to come from Tristan after a clean-store baseline including a Netflix probe. **Dated Dec 1 (v0.5):** run 4 (unique key `globaledge_adam_v3`, Nov 24) adds one known-good rank 1 (0.6884, Apple CEO probe) and a Q05 Netflix rank 1 of 0.4902, with Netflix ranks 2 to 10 not captured. Run 4 is sample and not accepted, and only its price probe was checked for repeats, so this qualifies the shared-store wording above but is not the clean-store baseline this row asks for. It does not settle the `weak` evidence rule, which is still open (E8, with Tristan) |

## 9. Explicit empty and failure outcomes

| Situation | What retrieval returns |
| --- | --- |
| Store empty (restart wiped it, or ingest never ran, or a form submitted with no files, as happened on Nov 16) | Zero items. Treated as a pipeline error, not as "no evidence". The item count is logged after every ingest (hit-list 3) |
| Nothing relevant (Netflix) | top-K items still come back, because similarity search always fills K. `evidence_status` says `none` or `weak`, and the answer says the data holds nothing on it |
| Duplicate chunks in top-K | Either a pipeline fault or a data fault. **Pipeline:** a repeat ingest into the same key, or another user writing to a shared key. Re-ingest into a fresh, unique key before any capture (section 4), never with Clear Store on. **Data:** the same article under two headlines, as in sample run 3, where the DW article at news lines 202 and 1 took ranks 1 and 2 (same date and article ID). That is a D2 de-duplication item for Chris (hit-list 21), not an ingest fault |
| Retrieved chunk from another user's data | Possible only with a shared key. Prevented by the unique key in section 4 |

## 10. Open points

For Leo:

1. Find Manage Files in the lab, or agree the Form Trigger upload as the ingestion route (Adam's workaround in the sample run). Part of I1.
2. The team's unique memory key for the integrated workflow, with Clear Store off and a fresh key for every ingest (section 4).
3. One store or one per source (section 5), with Tristan.
4. Template's two searches or retrieve-once (section 6), with Tristan.
5. Whether price rows stay in the store (section 2).
6. Whether a derivation node for `source_type` and the news fields is worth adding, or whether text-only is enough for the agreed shape.

For Chris:

7. 10-Q labels in D3: company and PDF page on every piece, in the text, with pieces no longer than the chunk size. The earlier note is in `work/interface/note-to-chris.md` (Adam's local workspace) and still stands.

For Tristan:

8. The `weak` evidence rule (Q3), after a clean-store baseline.
9. Whether routing rewrites the question before the answer step, because Retreive Chunks must then get the rewritten text.

Checked in the lab (Adam), closed Nov 17:

10. ~~A full 10-Q result item, to confirm there is no `loc.pageNumber`.~~ **Closed:** filing chunks carry no page number and no company field in metadata (sample run 3).
11. ~~The `line` numbers of results 1 and 2 on the Apple CEO probe.~~ **Closed:** news lines 202 and 1, the DW duplicate pair (same article under two headlines, section 9).
12. ~~A rerun with a unique key and Clear Store on.~~ **Closed:** runs 2 and 3 were the rerun. Run 2 (Clear Store on) failed. Run 3 (fresh key, Clear Store off) is provisional until its item count is logged and a price probe returns a price chunk. **Dated pointer, Dec 1 (v0.5):** run 3's item count is not recoverable (execution 704 kept no Vector Store output), and `_v2` was retired after duplicates were found, although its price probe did return a price row on Nov 24. Run 4 (Nov 24, `globaledge_adam_v3`, execution 1356) retrieved news, filing and price chunks across three probes from one ingest. Only the price probe was checked for repeats, and run 4 is sample and not accepted. See the [run 4 update on PR 1](https://github.com/decision-inference-research/globaledge-poc/pull/1#issuecomment-7145494038) and config v0.5 ([`docs/models-retrieval/M1/config-v0.5.md`](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/docs/models-retrieval/M1/config-v0.5.md)). This does not settle the `weak` evidence rule (open point 8), which is still open (E8, with Tristan).
