# M1 lab checks, first run (Nov 16 to 17, 2026)

**Label:** live run in the n8n lab (n8n.i4ml.com, n8n 2.36.8 self hosted) on the **raw supplied files**, not Chris's D4 handoff. Sample config, author-reported by Adam, not independently verified.

**Workflow:** "Project-2 RAG [Template]_v_2 copy" (a duplicate of the template).

## How the data got in (deviation from the guide)

Manage Files could not be found in the lab. It is not in n8n's sidebar or Overview tabs. A Read/Write Files node pointed at a local `C:\` path fails with "No file(s) found", because that node reads the server's disk (screenshot [`2026-11-16_M1_FAILED_read-file-node-local-path-no-files-found.png`](2026-11-16_M1_FAILED_read-file-node-local-path-no-files-found.png)).

Workaround for this run: an **n8n Form Trigger** with three File fields (`news`, `filings`, `prices`) wired straight into Vector Store, with the three Read File nodes disconnected. The first attempt submitted the form with no files and stored nothing (screenshot [`..._FAILED_vector-store-empty-form-input.png`](2026-11-16_M1_FAILED_vector-store-empty-form-input.png)). The second attempt worked.

Open: find Manage Files (ask Chris or Leo) so the final build follows the guide. File ingestion in the lab is part of Leo's I1 (#73).

## Config used

| Setting | Value | Confirmed how |
| --- | --- | --- |
| Vector store | Simple Vector Store, Insert Documents | Screenshot 04 |
| Memory key | `financial_rag_store` (the guide's example name) | Screenshot 04 |
| Clear Store | Off | Screenshot 04 |
| Embedding batch size | 200 | Screenshot 04 |
| Embedding model, dimensions | Reported by Adam as text-embedding-3-small at 512. No screenshot yet | Not captured |
| Chunk size, overlap | Intended 2000 and 100. No screenshot yet. The item count below is consistent with 2000 | Not captured |
| Retreive Chunks limit | 10 | 10 items returned |

## Results

**Ingestion:** 1,253 items inserted in one run (screenshot 05). Expected from the offline data check: 500 news rows + 500 price rows + the 10-Q. That leaves 253 filing pieces. A news count of exactly 500 means no news row was split.

**Question 1, what a Retreive Chunks result looks like** (query: "What did Apple announce about its CEO?", screenshots 06 and 07):

- 10 items returned.
- Each item is `{ document: { pageContent, metadata }, score }`.
- **There is a score.** Top result 0.688 (the DW article "Apple switches CEO: What it means for the tech giant", news row line 202). The 10th result scored 0.520 and is a 10-Q piece, which is filler for this question.
- **News text carries its own citation fields:** `pageContent` is the row rendered as `title:`, `description:`, `content:`, `source:`, `url:`, `published_at:`, `query:` lines.
- **Metadata is thin.** For CSV rows: `source: "blob"`, `blobType: "text/csv"`, `line` (row number), `loc.lines.from/to`. Nothing distinguishes news from prices, and there is no company, title, date or URL in metadata.
- **For the PDF:** metadata has `pdf.info` (producer iLovePDF, ModDate 2026-05-05), `pdf.totalPages: 126` and `loc.lines.from/to` (for the 10th result, lines 2887 to 2904). **No page number and no company appeared in the part captured.** To re-check on a full PDF item: is there a `loc.pageNumber`?

**Tail of the JSON for the 10th item, as pasted by Adam:**

```json
        "IsLinearized": false,
        "IsAcroFormPresent": false,
        "IsXFAPresent": false,
        "IsCollectionPresent": false,
        "IsSignaturesPresent": false,
        "Producer": "iLovePDF",
        "ModDate": "D:20260505143443Z"
      },
      "metadata": null,
      "totalPages": 126
    },
    "loc": { "lines": { "from": 2887, "to": 2904 } }
  }
},
"score": 0.5201966409347815
```

## What this means

- The model can cite news from chunk text as it is. Only the 10-Q needs labels added (the ask to Chris).
- Scores exist, so weak evidence can be made visible (hit-list #8). No cutoff is proposed.
- Metadata alone cannot support citations or source filtering (hit-list #5).

## Risks seen in this run

- **Shared store.** The node warns the in-memory store is "accessible to all users of this instance". `financial_rag_store` is the guide's example key, so other students may write to the same store. Use a unique key (for example `globaledge_adam_v1`) and tell Leo. The 1,253 count is what this run inserted, not proof the store holds only these items.
- **Clear Store was off,** so a second run would duplicate everything (hit-list #3).
- **Possible duplicate at ranks 1 and 2.** Both start "Apple switches CEO: What it means...". The data has two versions of that DW article, so this is probably fine. To confirm: compare the `line` numbers of results 1 and 2.

## Questions 2 and 3 (added later the same night)

**Question 2, does the Q&A node expose its chunks: no.** With a test prompt and gpt-4o-mini in place, Question and Answer Generation returned one item containing only `response` ("Apple announced that CEO Tim Cook would step down in September and be succeeded by hardware engineer John Ternus."). The answer is correct. Screenshot 08. The Logs tab was not checked.

**Question 3, can Retreive Chunks filter: no.** Adam reports there is no Options or Add Option section on the node's Parameters tab. No screenshot.

Consequences: the judge must take its chunks from the Retreive Chunks branch and both searches must stay identical, unless the team retrieves once. A source-specific search needs a separate store per source.

## Still open

- Screenshots of the embedding node and text splitter settings (not captured, values are as Adam reports).
- A full 10-Q result item, to confirm there is no `loc.pageNumber`.
- `line` numbers of results 1 and 2, to rule out duplicates in the shared store.
- Re-run with a unique memory key and Clear Store on.
- Find Manage Files.
- Tell Tristan that Generation Model (gpt-4o-mini) and the Q&A system prompt hold test placeholders in the workflow copy.
