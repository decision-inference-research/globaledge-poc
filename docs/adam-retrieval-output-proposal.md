# Retrieval output: Adam's proposal for I2 (moved)

**Superseded on 2026-11-23.** This file held Adam's v0.3 proposal (Nov 14), which Leo received by text on Nov 16. Adam wrote v0.3 before any lab run.

The current version is **v0.4**, at `docs/models-retrieval/interface/retrieval-output-proposal-v0.4.md`, sent in [PR #2](https://github.com/decision-inference-research/globaledge-poc/pull/2) on branch `adam/i2-retrieval-proposal`. Until that PR merges, the file exists only on that branch. v0.4 is still Adam's proposal, not the I2 agreement.

What v0.4 changes from v0.3, from Adam's Nov 16 to 17 sample runs in the lab:

- Clear Store stays off, and every ingest goes into a fresh memory key. With Clear Store on, sample run 2 kept only the last embedding batch.
- The observed result shape is `{ document: { pageContent, metadata }, score }`, with thin metadata: no company, title, date, URL or PDF page.
- The Question and Answer node returns only `response`.
- The Simple Vector Store has no metadata filters, so a source-specific search needs one store per source.
- `loc.lines` means lines within a record for CSV chunks and a document-wide offset for PDF chunks.

How the I2 draft uses these findings: `component-interfaces-draft.md`, section 2. The v0.3 text is in git history (commit `e5f4c0d`).
