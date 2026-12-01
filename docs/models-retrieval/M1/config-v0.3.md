# M1 retrieval baseline: config record v0.3

HQ #63. Acceptance: record model/store, embedding dimensions, chunking and retrieval settings **with rationale**. Preserve metadata and expose retrieval through the agreed I2 interface. Label sample-based work.

**Version:** v0.3 (2026-11-17). Supersedes `config-v0.2.md` (Adam's local workspace) (Nov 17, earlier the same day), which stays unchanged, and through it `config-v0.1.md` (Adam's local workspace) (Nov 14). A later change gets a new file, `config-v0.4.md`, never an edit here, once this version is spent. A version number is spent when the file goes out or is cited outside this folder, not when it is edited (CLAUDE.md, Versioning, in Adam's local workspace). Until then it can be corrected in place with a dated note.
**Status:** baseline config with **one provisional sample run** (run 3) and no usable run yet. Run 3 becomes usable once its item count is logged and a price probe returns a price chunk (section 7). Everything here is author-reported by Adam and not independently verified.
**Label:** sample. The data is the **raw supplied files** in `source/` (Adam's local workspace), not Chris's D4 handoff. Once D4 is accepted, the store is rebuilt from D4 and results from that rebuild are labeled live.
**Interface:** retrieval output follows `work/interface/retrieval-output-proposal-v0.4.md` (Adam's local workspace), which is a proposal and not the I2 agreement.
**Sources for every number below:** [`evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md`](../../../evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md) (runs 2 and 3), [`evidence/M1/2026-11-17_M1-sample_lab-checks.md`](../../../evidence/M1/2026-11-17_M1-sample_lab-checks.md) with screenshots 01 to 08 (practice run), [`docs/models-retrieval/M1/data-check-2026-11-14.md`](data-check-2026-11-14.md) (offline analysis of the raw files) and `source/Project-2 RAG [Template]_v_2.json` (Adam's local workspace).

## 1. What changed from v0.2

| Setting | v0.2 (Nov 17, before runs 2 and 3) | v0.3 (after runs 2 and 3) |
| --- | --- | --- |
| Clear Store | On, for every ingest | **Off.** v0.2's rule is **disproved** by run 2 (below) |
| Memory key, Adam's sample copy | `globaledge_adam_v1`, not yet used | **`globaledge_adam_v2`**. `globaledge_adam_v1` is retired |
| Re-ingest rule | Clear Store on, then re-ingest into the same key | **New rule: every re-ingest uses a fresh key** (`globaledge_adam_v3`, `_v4` and so on), logged per run in section 5 |
| Load check | Compare the Vector Store item count to the expected count | The item count alone is **not** evidence the store is loaded. A retrieval check must also return all three source types |
| PDF page | "Not seen in the part captured" | **Confirmed absent.** Filing chunks carry no `loc.pageNumber` and no company field |

### Why v0.2's "Clear Store on for every ingest" is disproved

In run 2 (key `globaledge_adam_v1`, Clear Store on, every other setting as in run 3), the Vector Store node reported 1,253 items processed. Across four different queries, all 40 results were price rows with `line` values between 453 and 499. At an embedding batch size of 200, 1,253 items make seven batches with 53 in the last. With the load order news, then filings, then prices, and the inferred split of 500 news, 253 filing pieces and 500 prices, the last batch is chunks 1,201 to 1,253, which are price rows 448 to 500. The observed rows sit entirely inside that range. The inferred cause is that Clear Store fires once per batch, so each batch wipes the one before it and only the last batch survives. In this lab's template and n8n version, Clear Store is therefore not a safe way to de-duplicate a store. The full arithmetic and its two assumptions are in the evidence file.

### Why every re-ingest needs a fresh key

With Clear Store off, a second ingest into the same key adds every chunk again on top of the first (hit-list 3), and Clear Store on loses all but the last batch. A fresh key per ingest is the only way left on these nodes to guarantee the store holds exactly one copy of one ingest. The key has to change on Vector Store, Retreiver and Retreive Chunks together (hit-list 2), and the old key's store stays in memory until the instance restarts, so retired keys are never reused.

## 2. Settings

One line of rationale per setting. "Template" means the value is in the template JSON as supplied. TBD rows name who has to settle them.

| # | Setting | Value | Rationale | Status |
| --- | --- | --- | --- | --- |
| 1 | Vector store | Simple Vector Store (in-memory), as in the template | It is the provided node and needs no outside service, so the build stays on the lab canvas (hit-list 18) | Carried from v0.1 |
| 2 | Memory key, Adam's sample copy | `globaledge_adam_v2`, typed identically on Vector Store, Retreiver and Retreive Chunks | Unique to Adam's copy so no other lab user writes into the same store. `_v1` is retired because run 2 left it holding 53 price chunks | Changed in v0.3 |
| 3 | Memory key, integrated workflow | **TBD, Leo (I2/I3)** | Must be unique to the team and must not equal any of Adam's sample keys (hit-list 2). The fresh-key rule (row 4a) is proposed to Leo for the integrated workflow too | TBD |
| 4 | Clear Store | **Off** | On, it clears per embedding batch and leaves only the last batch (run 2, section 1) | Changed in v0.3, v0.2 rule disproved |
| 4a | Re-ingest rule | **Every re-ingest uses a fresh key** (`_v3`, `_v4`, ...), changed on all three nodes and logged in section 5 | With Clear Store off a repeat ingest duplicates into the same store, and Clear Store on is unsafe (row 4) | New in v0.3 |
| 5 | Embedding model | `text-embedding-3-small` | Matches the guide. The template leaves the model as a TODO. The lab dropdown also lists `-3-large` and `ada-002` (R1, confirmed Nov 17). Large stays a later comparison (section 6) | Carried from v0.1 |
| 6 | Embedding dimensions | 512 | Already set in the template's Embeddings OpenAI node. Changing it means a full re-ingest (hit-list 1). Of the three listed models, only the text-embedding-3 pair supports the `dimensions` parameter | Carried from v0.1 |
| 7 | Embeddings wiring | One Embeddings OpenAI node feeding Vector Store, Retreiver and Retreive Chunks, as in the template | One node means ingest and both searches cannot drift apart on model or dimensions | Confirmed from the template JSON |
| 8 | Text splitter | Recursive Character Text Splitter, as in the template | The template's only splitter. It cuts only text longer than the chunk size | Carried from v0.1 |
| 9 | Chunk size | 2000 characters, typed in explicitly | Rendered news rows run 499 to 1,084 characters, so 2000 keeps every row whole. The blank-field default of 1000 would split 7 rows | Carried from v0.2, used in runs 2 and 3 |
| 10 | Chunk overlap | 100, as in the template | It never touches news rows. It only applies to 10-Q pages, 94 of 126 of which are over 2000 characters | Carried from v0.1, used in runs 2 and 3 |
| 11 | Data loader | One Default Data Loader, binary mode, shared by all three files, as in the template | Kept as found. News and prices are both plain `text/csv` blobs in metadata. `loc.lines` counts lines within a record for CSV chunks (1 to 8) but is a document-wide offset for PDF chunks (for example 2887 to 3266), so it cannot be parsed one way for both | Confirmed in run 3 |
| 12 | 10-Q input | **Runs 2 and 3 used the raw PDF**, unlabeled. Adam's labeled sample split planned in v0.2 has not been used in a run. **Final: TBD, Chris (D3), now blocking** | Filing chunks carry no page number and no company field (run 3). Page-level citation is impossible from the loader alone, so the labels must arrive in the text | TBD, blocking |
| 13 | Price rows in the store | In the store for the sample (the template default). **Final: TBD, Leo (I2/A2)** | Price sentences are at most 213 characters, so each stays one chunk. They are never used for calculation (hit-list 9) | TBD |
| 14 | Store layout | **One shared store** for news, prices and filings. Revisit at M2. **Final: TBD, Leo and Tristan** | On the run 3 Apple CEO probe the top 10 held 8 news chunks, 2 filing chunks and no price rows, so one store did not crowd a source out on that query. Q03 (Bitcoin) is untested | Evidence added in v0.3, still TBD |
| 15 | Top-K, answer side (Chunk Limit) | 10, as in the template | Q02 needs Apple news and Apple 10-Q passages in one result set. Run 3's Apple CEO probe returned both in one top 10 | Carried from v0.1 |
| 16 | Top-K, judge side (Retreive Chunks) | 10, equal to Chunk Limit | The Q&A node returns only `response`, so the judge reads this search. It must return what the answer saw (hit-list 4) | Carried from v0.1 |
| 17 | Retreive Chunks query | The exact text the Q&A node receives. In the sample, the chat input. **Final mapping: TBD, Tristan (Q1/Q2)** | If routing rewrites the question, the judge-side search must use the rewritten text or the two searches diverge | TBD |
| 18 | Search mode | Retreive Chunks in `load` mode, as in the template | It returns `document` plus `score` per chunk, which the I2 output needs | Confirmed in the lab, screenshots 06 and 07 |
| 19 | Embedding batch size | 200, as found on the Vector Store node | Left unchanged. With Clear Store off the batch size no longer affects what the store holds | Observed, screenshot 04 |
| 20 | Score cutoff | None | One known-good spread exists (0.6884 to 0.5202, section 3). The known-empty contrast (Netflix) is **TBD, Adam**. The `weak` evidence rule is **TBD, Tristan (Q3)** after both are in | Carried from v0.1 |
| 21 | Ingestion route | Form Trigger with three file fields wired into Vector Store (Adam's workaround), used for runs 2 and 3. **Final: TBD, Leo (I1)** | Manage Files could not be found in the lab, and a Read File node cannot read a local `C:\` path | TBD |

Generation Model, the Q&A system prompt, Judge Model, the judge prompt and the eval table are not part of M1. Adam's workflow copy holds test placeholders in Generation Model (gpt-4o-mini) and the Q&A prompt, which are Tristan's to set.

## 3. Observed results (sample)

Everything in this section was observed in Adam's lab session on Nov 17. Nothing here is a tuning idea (those are in section 6). Details and the ranked list are in [`evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md`](../../../evidence/M1/2026-11-17_M1-sample_runs-2-and-3.md).

### Run 2 (`globaledge_adam_v1`, Clear Store on): not valid

The node reported 1,253 items processed, but the store held only the final batch of 53 price rows. All 40 results across four queries were price rows with `line` values 453 to 499. See section 1 for the cause.

### Run 3 (`globaledge_adam_v2`, Clear Store off): provisional

Run 3 does not yet meet section 4's standard. Its item count is unlogged, and no price chunk has been observed in the `_v2` store. Every result below was news or filings, so price rows are assumed present, not verified.

| Probe | Observed |
| --- | --- |
| "Tim Cook steps down" | Correct answer: Cook steps down in September 2026, succeeded by John Ternus |
| "What did Apple announce about its CEO?" | Same correct answer. Top 10: 8 news, 2 Apple 10-Q chunks, 0 price rows. Scores 0.6884 (rank 1) to 0.5202 (rank 10) |
| "What risk factors does Apple disclose in its quarterly filing" | Real Apple 10-Q content (antitrust litigation, EU App Store investigations, cybersecurity, compliance risks). Scores not captured |
| "How has Netflix stock performed this year?" | The answer refuses. Judge not running, placeholder generation model and prompt, so this is not a V2 result. Ranked scores **TBD, Adam** |

### What runs 2 and 3 showed about the nodes

These are facts about how the lab's nodes behave, and they hold regardless of what is in the store.

| Observation | Evidence |
| --- | --- |
| Clear Store on clears the store once per embedding batch, leaving only the last batch | Run 2, inferred from batch arithmetic |
| The Vector Store item count is items processed, not items resident | Run 2 reported 1,253 while holding 53 |
| Filing chunks have `loc.lines`, `pdf.info` and `totalPages: 126`, and no `loc.pageNumber` or company field | Run 3 |
| `loc.lines` is within-record for CSV chunks (1 to 8) and a document-wide offset for PDF chunks | Run 3 |
| The same article can occupy two top-K slots under two headlines (DW, ranks 1 and 2) | Run 3 |
| Non-article content is retrievable (Yahoo cookie-consent page, news line 396, rank 9) | Run 3 |
| The practice run's 0.688 on the DW article reproduces as 0.6884 in a store holding only this run's data | Practice run and run 3 |

## 4. Expected counts

| Source | Expected chunks | Basis |
| --- | --- | --- |
| News | 500 | 500 rows, longest rendered row 1,084 characters, so none is split at 2000 |
| Prices (if kept in the store) | 500 | 500 rows, longest sentence 213 characters |
| 10-Q, raw PDF (runs 2 and 3) | No independent prediction | The 253 is inferred from totals (1,253 minus 1,000), never counted per source |
| 10-Q, labeled pieces (Chris's D3 or Adam's sample split) | **TBD**, from the piece count | Pieces are cut no longer than the chunk size, so each should stay one chunk |

The item count is not proof the store is loaded (section 3). A run counts as valid only when its count matches and a probe returns news, filing and price chunks from the expected sources.

## 5. Ingestion log

| Run | Run time | Label | Memory key | Clear Store | Files | Chunks expected | Chunks reported | Settings screenshotted? | Usable? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 (practice) | Nov 16 to 17 | sample | `financial_rag_store` (shared) | Off | raw news, raw prices, raw 10-Q PDF | not set in advance | 1,253 | Vector Store only | **No** (shared store, see v0.2 section 3) |
| 2 | Nov 17 | sample | `globaledge_adam_v1` | On | raw news, raw prices, raw 10-Q PDF | 1,000 + raw 10-Q (no prediction) | 1,253 processed, 53 resident | **TBD, Adam** | **No** (store held only the last batch) |
| 3 | Nov 17 | sample | `globaledge_adam_v2` | Off | raw news, raw prices, raw 10-Q PDF | 1,000 + raw 10-Q (no prediction) | **TBD, Adam** | **TBD, Adam** | **Provisional** (count unlogged, no price chunk observed) |
| | | | `globaledge_adam_v3` (next) | Off | | | | | |

## 6. Ideas for later tuning (not tested, not part of v0.3)

None of these has been run. Each needs its own config version and a rerun of anything already captured.

- Compare `text-embedding-3-large` at 512 against small (living-doc research question D4).
- A small grid over chunk size and top-K on the five queries (living-doc research question D2).
- Smaller pieces for the 10-Q, if M2 shows long filing chunks bury the relevant passage (living-doc gotcha 7).
- De-duplicate news before ingest (by article ID, not title), so one story does not take two top-K slots. This is a data step for Chris's D2, not a retrieval setting.
- Drop non-article rows such as the Yahoo consent page before ingest (Chris's D2).
- Take price rows out of the store **only if** M2 shows crowding on Q03. Run 3's Apple probe showed none.
- One store per source, if Tristan's routing needs source-specific searches.
- Retrieve once and feed the same chunks to the answer and the judge (proposal v0.4, section 6).

## 7. Before the next run (Adam's sample copy)

1. Read run 3's item count from the Executions tab, add it and the settings screenshots to [`evidence/M1/`](../../../evidence/M1/), and fill section 5.
2. Run a price probe on `globaledge_adam_v2` ("AAPL closing price") and screenshot a returned price chunk. With step 1, this moves run 3 from provisional to usable.
3. Capture the Netflix query's ranked top 10 with scores on `globaledge_adam_v2` (the known-empty contrast).
4. For any re-ingest, switch all three nodes to `globaledge_adam_v3`, screenshot them, keep Clear Store off, and log the run in section 5.
5. After any lab restart, re-ingest under a fresh key before testing. The in-memory store is gone.

## 8. Conflicts with older files

- `config-v0.2.md` (Adam's local workspace) row 4 sets Clear Store on for every ingest. Disproved by run 2 (section 1). v0.2 was not edited.
- `config-v0.2.md` (Adam's local workspace) row 2 sets the memory key `globaledge_adam_v1`. Retired after run 2. v0.2 was not edited.
- `context/living-doc.md` (Adam's local workspace) (Nov 13 snapshot) lists the memory key as `financial_rag_store`. Its gotcha 4 does not mention that Clear Store clears per batch, and its data facts count "10 duplicate titles", which misses the DW pair under two headlines. The living doc was not edited.
