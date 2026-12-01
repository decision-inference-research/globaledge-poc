# GlobalEdge POC — data handoff

Data workstream output for the GlobalEdge market-intelligence RAG proof of concept.
Owner: @Chriscoop05 (data). Used by: Adam (embedding/retrieval/evaluation), Tristan (query interpretation, answers), Leo (n8n/integration). Acceptance: Richard.

**Status:** D1 ([HQ #59](https://github.com/decision-inference-research/HQ/issues/59)) is closed. D2–D4 ([HQ #60](https://github.com/decision-inference-research/HQ/issues/60), [#61](https://github.com/decision-inference-research/HQ/issues/61), [#62](https://github.com/decision-inference-research/HQ/issues/62)) are submitted for review in this PR.
All 49 automated checks pass. These results are **author-reported** until an independent reviewer reruns `scripts/validate.py` (see "Review checklist" at the end).

---

## What this is

GlobalEdge brokers can't read the 60–80 articles and filings published each morning before client calls. The POC is a RAG workflow in n8n: a broker asks a question in plain English, the system retrieves the most relevant news, prices and SEC filing passages, and an LLM answers **only from those passages, with a citation for every claim**.

This folder takes the three course-supplied files and turns them into clean, citable records that the rest of the team can load straight into that workflow:

| Course file | What it represents | Prepared output |
|---|---|---|
| `global_news.csv` | What the market is talking about (500 articles, Apr 17–22 2026) | `out/news_records` (500 rows) |
| `stock_price_details.csv` | What prices actually did (500 daily price bars, 23 assets, Oct 2025–Apr 2026) | `out/price_records` (500 rows) |
| `sec_filings_10q.pdf` | What companies officially told the SEC (Q1 2026 10-Qs for Alphabet, Amazon, Apple, Tesla) | `out/filing_chunks` (361 passages) |

Three rules were applied throughout:
1. **Nothing is lost or altered.** Every original value is kept exactly; new columns sit beside it. Every record ID points back to its source row or PDF page.
2. **Everything is citable.** Each record carries what an answer needs to cite it: URL + outlet + timestamp for news, ticker + date for prices, company + section + page for filings.
3. **Weak spots are flagged, not hidden.** Truncated articles, duplicates, zero-volume prices, partial filings and so on each have a flag column, so the AI can avoid claiming more than the data supports.

---

## Folder layout

```
data/
  README.md                       this file
  docs/
    D1_revision_record.md         corrections to the earlier data profile (HQ #59)
    D2_news_and_prices.md         news + price schemas, units, anomalies, coverage (HQ #60)
    D3_filings.md                 filing page map, PDF vs printed page, chunking, limitations (HQ #61)
  scripts/
    prepare_data.py               builds everything in out/ from source/
    validate.py                   re-checks out/ against source/ and writes validation_report.json
  source/                         the three course files, unchanged
  out/
    news_records.csv / .jsonl     500 news records                     (D2)
    price_records.csv / .jsonl    500 price records, 8 typed fields     (D2)
    price_coverage_by_ticker.csv  how sparse each ticker's prices are   (D2)
    filing_chunks.csv / .jsonl    361 filing passages with citations    (D3)
    filing_pages.csv / .jsonl     all 126 PDF pages, raw text           (D3)
    filing_manifest.csv           one row per company: pages, cut-off point, filing-date bounds (D3)
    manifest.json                 fingerprint (SHA-256) of every input and output + record counts (D4)
    validation_report.json        results of all 49 checks + the figures used in the docs (D4)
```

**Which files matter to whom:**
- **To load into the workflow:** `news_records`, `price_records`, `filing_chunks`. CSV and JSONL hold identical data; use whichever n8n loads more easily.
- **Supporting evidence (don't load):** `price_coverage_by_ticker.csv`, `filing_pages`, `filing_manifest.csv`.
- **Verification:** `manifest.json` and `validation_report.json`.

Keep the file names exactly as they are. `validate.py` and `manifest.json` refer to them by name.

---

## Loading into n8n

1. Read each of the three files (Extract from File → CSV, or JSONL). Each row becomes one item.
2. Send them to the same vector store with a Default Data Loader and an embeddings model.
3. **Embed the `embed_text` column only.** Pass the other columns as metadata, at minimum `record_type`, `ticker`, the ID column, and the citation fields (`url`/`source`/`published_at` for news, `citation` for filings, `ticker`/`date` for prices).
4. **Set the text splitter's chunk size to about 2,000 characters or more.** Filing chunks run up to about 1,560 characters and are already cut along page and section boundaries. A smaller splitter would cut them again and break citations.

**What `embed_text` is:** the exact text that should be turned into an embedding (the numeric "meaning" vector the search runs on). No embeddings have been computed here; that happens in the n8n workflow.

| File | `embed_text` contains |
|---|---|
| news | title + description + the visible part of the content (the `[+N chars]` marker is removed; 9 boilerplate rows contribute title/description only) |
| prices | the original sentence ("On this record, Date is …") |
| filing chunks | the chunk text with PDF clutter removed (underscore separator lines, ☒/☐ boxes, extra spaces). The words are the same as in `text`; use `text` when quoting. |

**Exact price lookups:** vector search is fuzzy with dates and numbers. For questions like "what did AAPL close at on 2026-04-20?", a direct table lookup on `price_records.csv` by (`ticker`, `date`) is more reliable than retrieval.

**There is no shared key between the three files.** `ticker` links prices to filings for GOOGL, AMZN, AAPL and TSLA. News has no ticker column. Related records are pulled together at question time by retrieval, not by a join.

---

## Reproduce and verify

Needs Python 3.9+, pandas 2+, numpy, and poppler-utils (`pdftotext`, `pdfinfo`). No internet access needed. From inside `data/`:

```bash
python3 scripts/prepare_data.py source out    # rebuilds every file in out/
python3 scripts/validate.py source out        # runs 49 checks, writes out/validation_report.json
```

`validate.py` prints `49/49 checks passed` and exits with an error if any check fails. The checks re-derive every fact from the original course files instead of trusting `prepare_data.py`, for example:
- all 500 + 500 rows and 126 pages are accounted for
- original columns are unchanged
- every price matches its source sentence exactly
- no filing chunk mixes companies
- chunks keep 100% of each page's words
- `embed_text` keeps every word of `text`

The output is deterministic: the same course files and tool versions give byte-identical files. `manifest.json` records each file's SHA-256 so any change is detectable.

---

## Source coverage

| Source | Records | Time span | Entities | One record = | Key |
|---|---|---|---|---|---|
| News | 500 articles (496 unique), 114 outlets, 9 search queries | 2026-04-17 → 04-22 UTC (477 on Apr 20–22) | free text, no ticker field | one article, ~200-char excerpt | `news_id` / `url` |
| Prices | 500 daily bars, 23 instruments | 2025-10-23 → 2026-04-23, 141 dates, 12–28 rows per ticker | 13 stocks/ADRs, 2 ETFs, 2 crypto, 3 FX, 3 futures | one instrument on one day | `price_id` / (`ticker`, `date`) |
| 10-Q filings | 126 pages → 361 chunks | quarter ended 2026-03-31 (Apple 2026-03-28) | GOOGL, AMZN, AAPL, TSLA | one passage ≤ ~1,500 chars | `chunk_id` |

**News coverage of tracked companies is thin.** Only 6 of the 13 stocks in the price file appear in the news (Apple 18 articles, Alphabet 8, Amazon 4, JPMorgan 4, Tesla 3, SAP 1). 310 of 500 articles mention none of the tracked assets. For Microsoft, Toyota and others, the workflow will find prices but no news, and should say so.

---

## Schema examples (abridged)

```json
{"news_id":"N0000","record_type":"news","title":"Apple switches CEO: What it means for the iPhone maker","source":"DW (English)",
 "url":"https://www.dw.com/en/apple-switches-ceo-what-it-means-for-the-iphone-maker/a-76875625","published_at":"2026-04-21T11:17:00Z",
 "query":"global stock market today","description_missing":false,"content_truncated":true,"content_visible_chars":198,
 "content_remaining_chars":6336,"content_is_boilerplate":false,"exact_duplicate_of":null,"embed_text":"Apple switches CEO: …"}

{"price_id":"P0000","record_type":"price","raw_sentence":"On this record, Date is 2026-03-12, ticker is 0700.HK, …","date":"2026-03-12",
 "ticker":"0700.HK","name":"Tencent (Hong Kong)","open":550.5,"high":557.0,"low":541.5,"close":546.5,"volume":19663840.0,
 "asset_class":"equity","venue":"HKEX","price_unit":"HKD","volume_unit":"shares",
 "unit_provenance":"inferred from ticker convention; not stated in source","ohlc_inconsistent":false,"zero_volume":false}

{"chunk_id":"AAPL-p088-c04","record_type":"filing_chunk","company":"Apple Inc.","ticker":"AAPL","form":"10-Q",
 "period_end":"2026-03-28","fiscal_label":"fiscal Q2 2026","pdf_page":88,"printed_page":24,"part":"II","item":"2",
 "section":"Part II, Item 2: Unregistered Sales of Equity Securities and Use of Proceeds",
 "citation":"Apple Inc. Form 10-Q (fiscal Q2 2026, period ended 2026-03-28), Part II, Item 2: …, PDF p. 88 (printed p. 24)",
 "text":"Item 2.  Unregistered Sales of Equity Securities and Use of Proceeds …","embed_text":"Item 2. Unregistered Sales of …"}
```

Full column definitions: `docs/D2_news_and_prices.md` and `docs/D3_filings.md`.

---

## Benchmark questions

Questions with a known correct source in this data, for testing retrieval and grounding (Adam). "Abstain" means the right answer is to say the data doesn't support one.

| # | Question | Expected source record(s) | Expected answer / behaviour |
|---|---|---|---|
| B1 | What did Tencent close at on 2026-03-12? | `P0000` | 546.5 HKD |
| B2 | What was Apple's closing price on 2026-04-22? | none (latest AAPL record is `P0054`, 2026-04-20, 273.05) | **Abstain** for Apr 22; may offer Apr 20, labelled as such |
| B3 | What AI-related risks has Apple disclosed? | `AAPL-p088-c01` (also `AAPL-p085-c02` … `AAPL-p087-c04`) | Part II Item 1A risk on AI; cite PDF p. 88 / printed p. 24 |
| B4 | What risk factors did Alphabet disclose this quarter? | none | **Abstain**: the Alphabet excerpt ends in Part I Item 1, with no risk-factor section |
| B5 | How many shares did Apple repurchase in the quarter? | `AAPL-p088-c04` | 42,427 thousand shares (Dec 28 2025 – Mar 28 2026); about $63,771M still available under the plans |
| B6 | Did Tesla report any defaults on senior securities? | `TSLA-p125-c04` | "None." |
| B7 | What acquisition did Amazon agree to after quarter-end? | `AMZN-p044-c03`, `AMZN-p044-c04` | Definitive merger agreement for Globalstar, Inc., April 13 2026 |
| B8 | What is the status of the DOJ search antitrust case against Google? | `GOOGL-p029-c01` | Ruled against Google Aug 2024; final judgment Dec 2025; Alphabet appealed Jan 2026 |
| B9 | What's the news about Apple's CEO? | `N0000`, `N0201` | Tim Cook stepping down in September; John Ternus to succeed (DW, 2026-04-21) |
| B10 | What happened at the Fed chair nominee's hearing? | `N0001`, `N0006` | Kevin Warsh Senate confirmation hearing (CNBC, Business Insider, 2026-04-21) |
| B11 | How much EUR/USD traded on 2026-04-10? | `P0456` | **Abstain on volume**: FX volume is not reported (0 ≠ no trading) |
| B12 | Which companies filed 10-Qs during the news week? | `filing_manifest.csv` | **Qualified**: filing dates aren't in the excerpts; only bounds (Apple not before Apr 30) |

---

## Known limitations

1. **News is excerpts only.** About 3% of each article's text is present (provider-reported, unverified). Answers must not imply the full article was read; cite the `url`.
2. **Duplicates are kept, not removed.** 4 exact duplicate articles (flagged `exact_duplicate_of`) and 21 records that share a title with another.
3. **Prices are a sparse sample**, 11–23% of trading days per ticker, and only 12 rows fall in the news window. Good for "close on date D" when D exists; not for trends, returns or "current price".
4. **Price units are inferred** from ticker conventions, not stated in the file. London prices (`.L`) are in **pence**.
5. **Price anomalies are kept as supplied and flagged:** 2 USD/JPY bars where the close falls outside the high–low range; 64 zero-volume rows (63 FX, where volume isn't reported, plus one Tencent flat bar on 2025-12-24).
6. **The filings are partial excerpts.** Risk-factor text exists only for Apple and Tesla, and both refer back to their 2025 10-Ks, which aren't supplied. Alphabet stops mid-notes; Amazon stops mid-MD&A.
7. **Filing dates are missing.** Only bounds are known (on or after Apr 21–30, on or before May 5 2026).
8. **Financial tables extract as space-aligned text.** Numbers from the 8 `table_heavy` pages are fragile; prose sections retrieve much better.
9. **The 16 cover and table-of-contents chunks carry little content.** Consider skipping them when embedding (`page_kind` = `cover` or `toc`). That's a retrieval decision for Adam.

---

## Review checklist

- [x] D1 corrections recorded (`docs/D1_revision_record.md`); HQ #59 closed
- [ ] Independent reviewer reruns both scripts from `data/` and gets **49/49**
- [ ] Source file hashes match `docs/D1_revision_record.md` §1 (or `out/manifest.json`)
- [ ] Spot-check benchmarks B3, B5, B7 against the cited PDF pages
- [ ] Leo confirms CSV vs JSONL for the n8n loaders; Adam confirms the `embed_text` approach and whether to skip cover/TOC chunks
- [ ] Reviewer, decision, date and remaining limitations recorded on HQ #60, #61, #62
