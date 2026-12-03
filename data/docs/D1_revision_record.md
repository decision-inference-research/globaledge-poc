# D1 — Data-profile revision record (HQ #59)

**Status:** HQ #59 closed · **Owner:** @Chriscoop05 · **Acceptance authority:** @richardp23 · **Reviewer:** _to be confirmed (must be independent of this work)_

This record is the authoritative correction of Chris's earlier data profile. Each item below says what the earlier profile claimed, what the source files actually show, and how the item is handled downstream.

## 1. Reviewed revision and source files

| File | Bytes | SHA-256 |
|---|---|---|
| `global_news.csv` | 338,803 | `a42c632ddebf32acbd02c64ee90bca8fe47bb053acf69d34f72ce488a321c5ba` |
| `stock_price_details.csv` | 101,236 | `a205cf6273890240e1f739e24bfaec26b67d299e69b21e0e2a8aaf131d5ed695` |
| `sec_filings_10q.pdf` (126 pp, PDF ModDate 2026-05-05) | 999,782 | `903907fa74ec61555a9556749891054b9989f8a262f5794c447114a17378212e` |

Files are the course-supplied datasets (Canvas, Week 11 "Project 2"). Tooling: Python 3.13, pandas 3.0.5, poppler `pdftotext` 24.02.0.
Reproduce (from `data/`): `python3 scripts/prepare_data.py source out && python3 scripts/validate.py source out` → `out/validation_report.json` (49/49 at the time of acceptance; 59/59 after the PR #5 review fixes, see §5).
Revision identifier for acceptance: the commit that adds this file, plus the hashes above and in `out/manifest.json`.

> **Evidence class.** Everything below is **author-reported**: Chris ran `validate.py` himself. It re-derives every fact from the raw files rather than reusing the preparation code, but it is not independent verification. The reviewer should rerun the two commands and confirm the hashes and the 49/49 result.

## 2. Corrections

| # | Item | Earlier profile said | Verified finding | Disposition |
|---|---|---|---|---|
| C1 | News source count | 114 sources | **Confirmed: 114.** Still 114 after trimming whitespace and case-folding, so there are no near-duplicate outlet names. 61 sources contribute only one article. | No change. |
| C2 | "First" Tencent close | Example row 0 shown as Tencent, close 546.5 | **546.5 is first in *file order* only** (row 0, 2026-03-12). The **chronologically first** Tencent record is row 73, **2025-10-23, close 633.0**. The file is not sorted by date. | Docs always say "file row" or "earliest date" explicitly. Consumers must sort by `date`; they must not rely on row order. |
| C3 | Where Apple's excerpt ends | Ends inside Part II Item 1A Risk Factors | **Wrong.** Apple continues past Risk Factors into **Part II Item 2 (Unregistered Sales of Equity Securities / share repurchases)** and ends on PDF p. 88 = printed p. 24. Items 3–6 and signatures are absent. | Recorded in `out/filing_manifest.csv`; Item 2 chunks are labelled. |
| C4 | Truncation estimate ("~4% of article text visible") | Unqualified ~4% | **Qualified:** 491/500 rows end in a `[+N chars]` marker. Visible text is **3.2% in aggregate** (sum of visible chars ÷ sum of visible + N) and **5.2% for the median row**. N is the news provider's own count of the remaining characters; it is **not verified** against the real articles and may include page furniture. The **9 rows without a marker are not complete articles**: their content is site boilerplate (Thefly ×4 "We couldn't find any Competitive Advantages.", CBS ×2 copyright line, Slashdot ×3 comment fine print). | `content_truncated`, `content_remaining_chars`, `content_is_boilerplate` flags. Boilerplate content is excluded from `embed_text`; the original `content` is kept. |
| C5 | Price coverage | "~20% of trading days" | **Quantified per ticker:** 12–28 rows each across about 6 months, which is **11.4% (MSFT) to 23.0% (BHP.AX)** of approximate sessions in each ticker's span. Median gap 4–10 days; max gap 43 days (GC=F). 141 distinct dates; no duplicate (ticker, date). Only 12 rows fall inside the news window (Apr 17–22). | `out/price_coverage_by_ticker.csv`. Session counts are **approximate**: weekdays for exchange-traded assets (exchange holidays ignored), calendar days for crypto. The data supports point lookups only, not returns, trends or "latest price" claims. |
| C6 | OHLC inconsistencies | "2 rows fail" (unidentified) | **Both are USD/JPY:** row 335 (2026-02-04) **close 155.7990 < low 155.8150**; row 348 (2026-03-30) **close 160.2340 > high 160.2310**. Both deviations are under 0.02 JPY. | **Retained unchanged**, flagged `ohlc_inconsistent=True` with `ohlc_issue` text. No correction is made, because the source cannot tell us which field is wrong. Answers quoting these rows should not present the high/low as bounds. |
| C7 | Zero volume | "FX has no volume" | **64 rows:** EURUSD=X 26, GBPUSD=X 21, USDJPY=X 16 (**all FX rows**: OTC FX has no consolidated volume, so 0 means *not reported*), plus **1 Tencent row** (row 420, 2025-12-24) with O=H=L=C=602.5. That is a flat bar consistent with a non-trading or placeholder day. | Retained; flagged `zero_volume`, plus `flat_bar` for row 420. FX `volume_unit` = "not reported (0)". Volume 0 must never be read as "no trading interest". Row 420's price should not be cited as a traded price without a caveat. |

## 3. Additional findings not in the earlier profile

| # | Finding | Disposition |
|---|---|---|
| A1 | **Duplicate news articles under different URLs.** 4 records are exact duplicates (same title, source and timestamp) of another record: N0211, N0230 → N0059; N0246 → N0117; N0495 → N0422. 21 records share a title with at least one other record (syndication across outlets). | Kept (all 500 accounted for); flagged `exact_duplicate_of`, `title_shared_with_n`. De-duplication at retrieval time is Adam's call. |
| A2 | **5 missing descriptions** (all Yahoo Entertainment). | `description_missing=True`; `embed_text` falls back to title + content. |
| A3 | **No filing date is present in any 10-Q excerpt** (signature pages are cut off). Bounds: on/after **Alphabet 2026-04-22, Amazon 2026-04-22, Apple 2026-04-30, Tesla 2026-04-21** (latest post-quarter date each excerpt reports), and on/before **2026-05-05** (PDF ModDate). Apple's filing therefore post-dates the whole news window. | `available_on_or_after` / `available_on_or_before` in `filing_manifest.csv`. The system must not claim a filing was "filed this week" relative to the news window. |
| A4 | **Alphabet and Amazon excerpts are partial** and contain **no Risk Factors text** (their "Risk Factors" appears only in the table of contents). Alphabet stops mid-notes (printed p. 28 of ~53); Amazon stops mid-MD&A (printed p. 32 of ~50). Tesla printed p. 2–3 are partly missing (PDF p. 90 = printed 1, p. 91 unnumbered, p. 92 = printed 4). | See D3 doc. Risk-factor questions can only be answered for AAPL and TSLA; for GOOGL/AMZN the system should abstain. |
| A5 | **Units are not stated in the price file.** Currencies/units are inferred from Yahoo ticker conventions (e.g. `.L` = GBp pence, `.T` = JPY). | `price_unit`, `volume_unit`, `unit_provenance="inferred from ticker convention; not stated in source"`. |

## 4. Acceptance (to be completed by reviewer / Richard)

| Field | Value |
|---|---|
| Reviewer | _name — independent of this implementation_ |
| Verification performed | _e.g. reran both scripts at commit `<sha>`; hashes match; 49/49_ |
| Decision | _Accepted / Changes requested_ |
| Date | _YYYY-MM-DD_ |
| Remaining limitations accepted | C4 estimate depends on the provider's unverified N; C5 session counts ignore exchange holidays; A3 filing dates are bounds, not dates; A5 units are inferred. |

With D1 closed, D2 (#60), D3 (#61) and D4 (#62) are submitted for review in the globaledge-poc pull request. They are not accepted until the reviewer and Richard sign off.

## 5. Addendum: corrections from the PR #5 review (2026-12-02)

An independent rebuild at `1d86da7` matched every hash and passed 49/49. The review then found problems the checks didn't cover. Two of them correct findings in this record:

| Item | Correction |
|---|---|
| A1 | **The duplicate direction was wrong for N0495/N0422.** The first row won, so the real Yahoo Finance excerpt N0495 was marked as a duplicate of N0422, which is a consent page. The representative is now chosen as a real article first, then the most visible text, then the earliest row: **N0422 → N0495**. Same-outlet re-headlined pairs (N0201→N0000, N0329→N0144, N0355→N0014) and syndicated copies across outlets now have documented handling (README, "How news duplicates are handled"). |
| A2 | **The 5 "missing descriptions" are Yahoo consent pages**, not ordinary articles: N0171, N0382, N0395, N0416, N0422. Their URL is `consent.yahoo.com` and their content is the cookie-consent banner. They are now `is_consent_page = true` and `retrievable = false`, with an empty `embed_text`. |

Also changed in the same revision: a PART II heading on Tesla PDF p. 125 was being carried to the wrong item (Item 5 instead of Item 1). The new ordered-text check caught it, and it is fixed. All other findings above are unchanged.

