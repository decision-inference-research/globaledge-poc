# D3 — Filing text and page provenance (HQ #61)

**Status:** prepared and self-checked (59/59); in PR review, revised after the PR #5 review · **Owner:** @Chriscoop05 · **Requirements:** R02, R03, R10, R12

Outputs: `out/filing_pages.*` (one row per PDF page, 126), `out/filing_chunks.*` (361 retrieval chunks), `out/filing_manifest.csv` (one row per company).

## What the PDF is

`sec_filings_10q.pdf` is four separate Form 10-Q quarterly reports **concatenated**, several of them **truncated**. Company boundaries were found from the cover pages and are checked by `validate.py`:

| PDF pages | Company | Ticker | Commission file | Period ended | Printed pages present | Last section present | Complete? |
|---|---|---|---|---|---|---|---|
| 1–29 | Alphabet Inc. | GOOGL | 001-37580 | 2026-03-31 (Q1) | 1–28 of ~53 | Part I Item 1 (notes: legal matters) | **No.** No MD&A, no Part II, no Risk Factors |
| 30–61 | Amazon.com, Inc. | AMZN | 000-22513 | 2026-03-31 (Q1) | 2–32 of ~50 | Part I Item 2 MD&A | **No.** No Part II, no Risk Factors |
| 62–88 | Apple Inc. | AAPL | 001-36743 | **2026-03-28 (fiscal Q2)** | 1–24 of ~25 | **Part II Item 2** (share repurchases) | Nearly; Items 3–6 and signatures absent |
| 89–126 | Tesla, Inc. | TSLA | 001-34756 | 2026-03-31 (Q1) | 1–38 of ~40 (printed p. 2/3 partly missing) | Part II Item 5 | Nearly; Item 6 and signatures absent |

"of ~N" is the printed page of "Signatures" in each filing's table of contents, which approximates the full length.

## PDF page vs printed page

- `pdf_page`: 1–126, position in the supplied file. **Use this to open the PDF.**
- `printed_page`: the number printed in the page footer (Apple's footer reads `Apple Inc. | Q2 2026 Form 10-Q | N`), restarting at 1 for each company. Null on cover pages: PDF p. 1, 30, 62–64, 89, 91.
- Printed pages strictly increase within each company. One gap: Tesla goes from printed 1 (PDF 90) to printed 4 (PDF 92), with PDF 91 unnumbered.
- Every chunk's `citation` carries both, e.g. *Apple Inc. Form 10-Q (fiscal Q2 2026, period ended 2026-03-28), Part II, Item 1A: Risk Factors, PDF p. 85 (printed p. 21)*.

## Chunking rules

1. **No chunk crosses a company, a page or an Item boundary.** Every chunk therefore has exactly one company, one PDF page and one section to cite.
2. Text comes from `pdftotext -layout`. Repeated running headers ("Table of Contents", "Table of Contents Alphabet Inc.") and page-number footers are removed from chunks; they stay in `filing_pages.text_layout`. Checked token for token: each page's text comes back out of its chunks **in the original order with every number kept** (6,695 numbers across 126 pages). The earlier check only compared sets of words, which can't catch reordering or lost numbers.
3. Sections come from Part/Item headings and use the standard 10-Q item names. A PART heading is attached to the Item directly below it (fixed in the PR #5 revision: on Tesla p. 125 it was being carried down to Item 5). Text before a filing's first Item (cover, TOC, forward-looking statements) is labelled `Cover / front matter`.
4. Paragraphs are packed greedily up to **1,500 characters**. Blocks with no paragraph breaks are split at line breaks. Fragments under 100 characters are merged into a neighbouring chunk from the same page and section. Result: 361 chunks, 46–1,560 chars, median 1,161. The three sub-100 chunks are Tesla Part II Items 2–4 ("None." / "Not applicable."), which are real answers and kept on purpose.
5. `chunk_id` = `<TICKER>-p<pdf_page>-c<n>`, e.g. `AAPL-p085-c02`.

The 1,500-character target is a default. Adam can change `TARGET` in `prepare_data.py` without breaking provenance.

## `filing_chunks` schema

| Field | Meaning |
|---|---|
| `chunk_id` | stable key |
| `record_type` | `filing_chunk` |
| `company`, `ticker`, `form` | filer identity; `form` is always `10-Q` |
| `period_end`, `fiscal_label` | reporting period (Apple's period ends Mar 28 = fiscal Q2) |
| `pdf_page`, `printed_page` | provenance (see above); `printed_page` is a nullable int |
| `page_kind` | `cover`, `toc` or `body` |
| `part`, `item`, `section` | e.g. `II`, `1A`, `Part II, Item 1A: Risk Factors` |
| `citation` | ready-to-quote citation string |
| `chars`, `text` | chunk text exactly as extracted (verbatim; use for quoting and audit) |
| `embed_text` | `text` with PDF layout artefacts removed (separator rules of 3+ underscores, ☒/☐ check boxes, alignment spaces, indentation, blank-line runs). Same words, about 2% fewer characters. **Use this for embedding.** |

`filing_pages` adds `words`, `digit_share` and `table_heavy` (more than 25% of alphanumeric characters are digits; 8 pages: GOOGL 13; AMZN 32, 35, 43; AAPL 65, 68, 71, 76).

## Known limitations

- **Partial filings.** Risk-factor text exists only for **AAPL** (Part II Item 1A, PDF 85–88) and **TSLA** (PDF 125, which incorporates its 10-K by reference). For GOOGL and AMZN the system must say the excerpt contains no risk-factor section; it must not infer one. Alphabet has no MD&A at all.
- **Tables.** Financial statements come out as space-aligned columns. Numbers survive, but row/column association is fragile; balance-sheet and income-statement chunks retrieve and quote poorly compared with prose (MD&A, legal, risk factors). Treat numeric answers from `table_heavy` pages with caution and cite the page.
- **Availability date uncertainty.** No excerpt includes a filing date (signature pages are cut off). Bounds in `filing_manifest.csv`: earliest possible availability is **GOOGL 2026-04-22, AMZN 2026-04-22, AAPL 2026-04-30, TSLA 2026-04-21** (latest post-quarter event each reports); latest is **2026-05-05** (PDF ModDate). Relative to the news window (Apr 17–22), the filings are at best simultaneous and Apple's is strictly later. "Filed this week" style claims are not supported.
- **Incorporation by reference.** Apple and Tesla risk-factor sections point to their 2025 Form 10-K, which is not supplied.
