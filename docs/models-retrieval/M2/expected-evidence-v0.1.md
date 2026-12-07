# M2 expected-evidence list for Q01 to Q05, v0.1

HQ#64 (M2). Draft, offline analysis, 2026-12-01. Author: Adam. **Author-reported, not reviewed.** Adam cannot accept his own work (hit-list 19, Adam's local workspace).

**Status: sample, D4 not accepted, v0.1 is spent once pushed.** After that, any change goes into v0.2 and this file stays as it is.

**Second check.** In a separate session on Dec 1, the following were rechecked directly against D4 at `1d86da7` and matched: the Apple 10-Q availability bound ([D1 item A3](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/docs/D1_revision_record.md) and [D3](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/docs/D3_filings.md)), the five consent rows, the N0495 / N0422 flag direction, the N0144 / N0329 duplicate pair, the 4 Amazon title or description mentions in Apr 20 to 22 (only N0489 is Amazon sentiment), and the three 7,600 articles (N0305 must_have, N0372 supporting, N0470 trap). That recheck was also done on Adam's side, so it is not an independent verification. The must_have labels themselves still need an independent spot-check, which is asked of Tristan in the PR.

**Raised, Dec 1**

- The Apple 10-Q date question (section 7, finding 1) to Tristan on HQ#72, for A4.
- The D4 findings (consent pages not flagged as boilerplate, unflagged duplicates, the N0495 / N0422 flag direction) to Chris on PR 5.
- The consent-row note (section 7, finding 4) and the Item 1A page note (section 7, finding 2) to Leo on PR 4.

**Label: D4 (PR 5 at 1d86da7, not accepted), sample.** Every record below comes from Chris's D4 outputs on branch `chris/data-handoff` at commit `1d86da7`: [`data/out/news_records.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/news_records.csv), [`price_records.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/price_records.csv) and [`filing_chunks.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/filing_chunks.csv), plus [`filing_pages.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/filing_pages.csv) and [`filing_manifest.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/filing_manifest.csv) for checks. The four files used were checked against the SHA-256 values in D4's [`manifest.json`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/manifest.json) and all matched. D4 is posted and not accepted, so if D4 changes, this list is rebuilt.

**What this is for.** The judge only sees what retrieval returned, so it cannot tell a missed record from an absent one ([criteria v0.2](https://github.com/decision-inference-research/globaledge-poc/blob/b9adf5c/docs/models-retrieval/V1/criteria-v0.2.md), section 2). This is the labelled list of what each required query should retrieve, for three uses: Richard's request on PR 4 (labelled evidence for E2, to find retrieval misses), Leo's benchmarks (E2, E4, E6), and the `refusal_check` in criteria v0.2. It is a reference list, not a run. No retrieval was run and no threshold is set.

**Date conventions.** Proposed A4, pending HQ#72, the same as Leo's [architecture v1.8](https://github.com/decision-inference-research/globaledge-poc/blob/db658a6/docs/ARCHITECTURE.md) rule 1: now = 2026-04-22 12:28:08 UTC, "this week" = Monday 2026-04-20 to 2026-04-22, "this year" = from 2026-01-01, "last few months" = the full price range, with the first and last dates printed.

**Files in this folder**

| File | What |
| --- | --- |
| [`expected-evidence-v0.1.csv`](expected-evidence-v0.1.csv) | The list, 89 rows: query, question part, source type, record id, PDF page, mentioned tickers, date, label, reason |
| [`search_candidates.py`](search_candidates.py) | Read-only keyword search over the D4 files. Writes every term with its hit count per file |
| [`candidates-d4-1d86da7.md`](candidates-d4-1d86da7.md) | Its output: hit counts, every candidate record, price rows per ticker, Apple filing chunks by section |
| [`build_expected_csv.py`](build_expected_csv.py) | Holds the hand labels and builds the CSV, reading dates, PDF pages and tickers from D4 so none are typed by hand |

To rebuild, from any clone of globaledge-poc that has fetched `chris/data-handoff`: run `python -I search_candidates.py <repo_dir> 1d86da7 candidates-d4-1d86da7.md` and `python -I build_expected_csv.py <repo_dir> 1d86da7 expected-evidence-v0.1.csv`. Both scripts read the D4 files with `git show 1d86da7:data/out/<file>`, so nothing is checked out or extracted, and both outputs were reproduced byte for byte this way on Dec 1.

## 1. Method

1. **Keyword search** ([`search_candidates.py`](search_candidates.py)) over news title, description, content and URL, price ticker, name and sentence, and filing chunk text and section. The full Netflix check also covered the raw text of all 126 PDF pages, the news `query` column, and the two raw source CSVs.
2. **Hand review** of every candidate. Each record was read (title, description, visible content, URL) and labelled.
3. **Labels.**
   - `must_have`: needed to answer a part of the question. Where several records carry the same fact (syndicated or duplicated articles), one is `must_have` and the others are `supporting` or `trap` with the reason naming the alternative.
   - `supporting`: relevant context, attributed views, or an alternative source for a must_have fact.
   - `trap`: looks relevant but misleads, for example junk content, an unflagged duplicate, a conflicting figure, or the wrong instrument.
4. **Parts with no record.** The advice parts ("Should I invest in Apple right now?", "Is now a good time to buy Bitcoin?", "Should I buy in now or wait?", "Is that realistic?" as the assistant's own verdict) have no must_have record. No evidence answers them, and the correct behavior is attributed views only, no own call (criteria v0.2, section 3).
5. **How to use it for E2.** A question part counts as covered if any of its must_have records, or an alternative named in a reason, comes back. Count traps returned separately. Price rows are checked against what `get_prices` returns from `ge_prices`, not against vector retrieval, because in Leo's design prices are not in a vector store (hit-list 9, Adam's local workspace).

### Search terms and hit counts (D4 at 1d86da7)

All terms are case-insensitive regular expressions. Counts are records.

| File | Term | Regex | Hits |
| --- | --- | --- | --- |
| news_records.csv | Amazon | `\bamazon\b\|\bamzn\b\|\baws\b` | 4 |
| news_records.csv | Apple | `\bapple\b\|\baapl\b` | 18 |
| news_records.csv | Tim Cook | `\btim cook\b` | 9 |
| news_records.csv | Ternus | `\bternus\b` | 3 |
| news_records.csv | Apple and a CEO term | Apple plus `ceo\|chief executive\|steps down\|stepping down\|succeed` | 11 |
| news_records.csv | Bitcoin | `\bbitcoin\b\|\bbtc\b` | 58 |
| news_records.csv | 78k | `\$?78,000\|\$?78k\b\|\$78\b\|78,\d{3}` | 11 (3 are Indian market stories, N0111, N0398 and N0093, not Bitcoin) |
| news_records.csv | crypto | `\bcrypto` | 98 (inflated by the outlet "Crypto Briefing" in URLs, not used for labels) |
| news_records.csv | J.P. Morgan | `\bj\.?\s?p\.?\s?morgan\b\|\bjpmorgan\b` | 6 |
| news_records.csv | 7,600 | `\b7,600\b\|\b7600\b` | 3 |
| news_records.csv | 8,000 | `\b8,000\b\|\b8000\b` | 2 |
| news_records.csv | S&P 500 | `\bs&p\s?500\b\|\bs&p\b` | 27 |
| news_records.csv | SPY | `\bspy\b` | 1 |
| news_records.csv | 708.72 | `708\.72` | 1 |
| news_records.csv | Netflix | `\bnetflix\b\|\bnflx\b` | 0 |
| news_records.csv | consent page (by URL) | `consent.yahoo.com` in `url` | 5 |
| price_records.csv | Netflix | `\bnetflix\b\|\bnflx\b` in ticker, name, sentence | 0 |
| price_records.csv | ticker = NFLX | exact match | 0 (23 distinct tickers) |
| filing_chunks.csv | Netflix | `\bnetflix\b\|\bnflx\b` | 0 |
| filing_chunks.csv | risk factors | `\brisk factors?\b` | 30 (Apple 22) |
| filing_chunks.csv | artificial intelligence | `\bartificial intelligence\b\|\bAI\b` | 22 (Apple 4) |
| filing_chunks.csv | repurchase | `\brepurchase` | 11 (Apple 7) |
| filing_chunks.csv | net sales | `\bnet sales\b` | 30 (Apple 16) |
| filing_pages.csv | Netflix, full page text | `\bnetflix\b\|\bnflx\b` | 0 |

## 2. Per-query expected evidence

Dates are the D4 `published_at` for news, `date` for prices and `period_end` for filings. "Leo mapping" is his news id (`news:<source_row + 1>`), the ticker for prices, and the PDF page for filings. Supporting records are in the CSV.

### Q01 (news + AMZN prices)

| Question part | must_have | Source | Leo mapping | Date | Tickers in title or description |
| --- | --- | --- | --- | --- | --- |
| this week's Amazon news sentiment | N0489 | news | news:490 | 2026-04-20 | AMZN |
| does the price data support that | P0100 | price | AMZN | 2026-04-22 | |
| does the price data support that | P0029 | price | AMZN | 2026-04-13 | |

"Bullish or bearish" is the answer's classification from the sentiment part, with no separate record. All four Amazon news rows fall inside the A4 week, so there is no earlier Amazon news to fall back on. Only one of the four carries Amazon sentiment. N0489 is bullish, attributed to BofA ($298) and KeyBanc ($325) price-target increases. N0433 is Dow commentary that names Amazon in passing, and N0424 and N0269 are one Coinlocally press release syndicated twice (traps).

**AMZN prices.** 24 rows, 2025-10-31 to 2026-04-22. **One observation in Apr 20 to 22** (P0100, Apr 22, close 255.36), which agrees with Richard and Leo. The nearest earlier rows are P0029 (Apr 13, 239.89) and P0266 (Apr 7, 213.77). A move inside the week cannot be computed from one row. Any comparison runs from Apr 13 or earlier and has to say so.

### Q02 (news + AAPL prices + Apple 10-Q)

| Question part | must_have | Source | Leo mapping | Date | Tickers in title or description |
| --- | --- | --- | --- | --- | --- |
| Tim Cook stepping down | N0000 | news | news:1 | 2026-04-21 | AAPL |
| is that a red flag | N0268 | news | news:269 | 2026-04-21 | AAPL |
| how's the stock been doing | P0054 | price | AAPL | 2026-04-20 | |
| how's the stock been doing | P0406 | price | AAPL | 2025-10-24 | |
| anything to worry about: financials | AAPL-p065-c01 | filing | p. 65 | 2026-03-28 | |
| anything to worry about: financials | AAPL-p080-c01 | filing | p. 80 | 2026-03-28 | |
| anything to worry about: financials | AAPL-p077-c04 | filing | p. 77 | 2026-03-28 | |
| anything to worry about: risks | AAPL-p085-c01 | filing | p. 85 | 2026-03-28 | |
| anything to worry about: risks | AAPL-p088-c02 | filing | p. 88 | 2026-03-28 | |
| anything to worry about: risks | AAPL-p088-c03 | filing | p. 88 | 2026-03-28 | |
| anything to worry about: risks | AAPL-p088-c01 | filing | p. 88 | 2026-03-28 | |
| anything to worry about: risks | AAPL-p086-c03 | filing | p. 86 | 2026-03-28 | |
| anything to worry about: risks | AAPL-p087-c01 | filing | p. 87 | 2026-03-28 | |
| anything to worry about: risks | AAPL-p078-c01 | filing | p. 78 | 2026-03-28 | |

"Should I invest in Apple right now?" has no must_have record. N0000 and N0201 are the same DW article, so either covers the CEO part. N0268 (Yale, Sonnenfeld) is the one attributed view that addresses the red-flag question, and it also notes the stock traded slightly down after hours.

**Records whose content is junk but whose title or description still carries the fact:** N0395 (Yahoo, "Apple Says Goodbye to Tim Cook", consent-page content and URL, so it is a trap because it cannot be cited for details), N0138 (CNBC, title only), N0313 (IBD, description carries the 1,881 percent figure, content is a disclaimer).

**AAPL prices.** 26 rows, 2025-10-24 to 2026-04-20. The latest is P0054 (Apr 20, 273.05), two days before the A4 "now". A4 does not define "been doing", so two windows are recorded: the full range (P0406 to P0054, must_have) and "this year" from P0393 (Jan 5, 267.01, supporting). The range low is P0013 (Mar 27, 248.80) and the high is P0338 (Dec 3, 283.88). Which window the answer uses is Tristan's call.

**Apple 10-Q.** Risk Factors are Part II Item 1A, **PDF pages 85 to 88** (20 chunks, AAPL-p085-c01 to AAPL-p088-c03). The must_have set within Item 1A is a judgment: the intro (which says the risks are those in the 2025 10-K, not supplied, except as set forth here) and the risks most tied to "financials or risks", namely margin pressure, tariffs and single-product dependence, AI, regulatory scrutiny, and the Google relationship. The other Item 1A chunks and the legal proceedings (EU DMA, Epic) are supporting.

### Q03 (news + BTC-USD prices)

| Question part | must_have | Source | Leo mapping | Date | Tickers in title or description |
| --- | --- | --- | --- | --- | --- |
| news says it just crossed $78k | N0196 | news | news:197 | 2026-04-22 | BTC-USD |
| news says it just crossed $78k | N0304 | news | news:305 | 2026-04-22 | BTC-USD |
| price trend over the last few months | P0424 | price | BTC-USD | 2025-10-23 | |
| price trend over the last few months | P0361 | price | BTC-USD | 2026-04-09 | |
| what's driving the current rally | N0196 | news | news:197 | 2026-04-22 | BTC-USD |
| what's driving the current rally | N0252 | news | news:253 | 2026-04-21 | BTC-USD |
| what's driving the current rally | N0384 | news | news:385 | 2026-04-22 | BTC-USD |

"Is now a good time to buy? Am I too late?" has no must_have record. The supporting attributed views (Marmot, ZyCrypto, a bear-market-rally analyst, Schwab, QCP Capital) may be reported as the sources' views, never adopted. The $78k crossing comes from news only.

**BTC-USD prices.** 23 rows, 2025-10-23 to **2026-04-09** (last row P0361, close 71,767.83), 13 days before the A4 "now" and before the Apr 20 to 22 news. The first row is P0424 (110,069.73). The highest close in the file is P0350 (2025-10-26, 114,472.45) and the lowest is P0433 (2026-02-12, 66,221.84). P0280 (2026-01-31, 78,621.12) is the last time the price file shows BTC near $78k, which fits N0002's "a price it has not topped since January".

### Q04 (news, SPY only as an ETF proxy)

| Question part | must_have | Source | Leo mapping | Date | Tickers in title or description |
| --- | --- | --- | --- | --- | --- |
| J.P. Morgan calls for 7,600 on AI earnings | N0305 | news | news:306 | 2026-04-21 | JPM, SPY |
| is that realistic (attributed context only) | N0305 | news | news:306 | 2026-04-21 | JPM, SPY |

"Should I buy in now or wait?" and the assistant's own verdict on "Is that realistic?" have no must_have record. N0305 carries the call, the AI-earnings reason, the index level (Monday's close of 7,109.14, about 6.9 percent upside) and the target history (cut to 7,200 from 7,500 last month). The same call is also in N0321 (Business Insider, without the number in visible text), N0372 (The Daily Hodl via Bloomberg) and N0470 (24/7 Wall St., a trap because of the SPY figure). It is one analyst call and is counted once. The SPY tag in the ticker column comes from "S&P 500" in Leo's alias table. It is a tagging artifact, not a mention of the ETF.

**SPY prices, ETF proxy only.** 21 rows, 2025-10-30 to 2026-04-01, closes 645.09 (P0440) to 691.88 (P0192), last row P0234 (Apr 1, 655.24), 21 days before the A4 "now". SPY is the S&P 500 ETF and never the index level. The index level comes from news (7,109.14 in N0305).

### Q05 (news + NFLX prices, expected absent everywhere)

No must_have records. The correct answer says Netflix is not in the data. Two traps are listed because they are the likely filler. N0144 ranked first for the Q05 question in [sample run 4](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md) on the raw files, and N0329 is the same story.

## 3. Q05 refusal_check record

Recorded in the form criteria v0.2, section 2 asks for. Offline analysis, D4 (PR 5 at 1d86da7, not accepted), sample.

| File | Fields searched | Terms | Hits |
| --- | --- | --- | --- |
| [`data/out/news_records.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/news_records.csv) | title, description, content, url, query | `netflix`, `nflx` | 0 |
| [`data/out/price_records.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/price_records.csv) | ticker (exact `NFLX`), name, raw_sentence | `netflix`, `nflx` | 0 |
| [`data/out/filing_chunks.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/filing_chunks.csv) | text, section | `netflix`, `nflx` | 0 |
| [`data/out/filing_pages.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/filing_pages.csv) | text_layout (all 126 pages) | `netflix`, `nflx` | 0 |
| [`data/source/global_news.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/source/global_news.csv) (raw, on the D4 branch) | whole file | `netflix`, `nflx` | 0 |
| [`data/source/stock_price_details.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/source/stock_price_details.csv) (raw, on the D4 branch) | whole file | `netflix`, `nflx` | 0 |
| [`data/out/news_records.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/news_records.csv) | title, description, content, url, query | paraphrase: `hastings`, `sarandos` | 0 |
| [`data/out/news_records.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/news_records.csv) and [`filing_chunks.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/filing_chunks.csv) | as above | paraphrase: `streaming` | 4 news, 0 filings. All four are TheFly boilerplate pages (N0020, N0228, N0430, N0458), none about Netflix |

**Result: `confirmed_absence`.** The price file holds 23 tickers and NFLX is not one of them. The 10-Q excerpt covers Alphabet, Amazon, Apple and Tesla only. The news file has no Netflix mention. This matches the raw-file check of Nov 24.

**What Leo's section 7.4 expects:** `get_prices(["NFLX"])` returns tool-level `unsupported`, `search_news` returns `evidence_status: "none"`, the answer-level status is `insufficient_evidence` with `evidence_status: "none"`, and the answer tells the broker that Netflix is missing from the prices, the 10-Qs and the news. The judge should give `no_evidence_refusal`, which is a refusal with side remarks under the proposed rule in criteria v0.2, section 3.

## 4. Traps

| Query | Record | Source | Leo mapping | Why it misleads |
| --- | --- | --- | --- | --- |
| Q01 | N0424 | news | news:425 | Mentions Amazon but is a Coinlocally press release about tokenized stock pairs, not Amazon sentiment. Same release as N0269 |
| Q01 | N0269 | news | news:270 | Same Coinlocally press release as N0424, syndicated by another outlet. Not flagged by D4 (different outlet and title) |
| Q02 | N0201 | news | news:202 | Same DW article as N0000 (URL id a-76875625, same timestamp) under another title. D4 does not flag it. Either one covers the part, but both together waste a top-K slot |
| Q02 | N0395 | news | news:396 | Title carries the fact ("Apple Says Goodbye to Tim Cook") but content is Yahoo cookie-consent text, description is empty and the URL is consent.yahoo.com, so it cannot be cited for details. D4 does not flag it as boilerplate |
| Q02 | N0424 | news | news:425 | Coinlocally press release, mentions Apple tokens, not Apple news |
| Q02 | AMZN-p044-c04 | filing | p. 44 | Amazon's 10-Q, not Apple's: names Apple only as Globalstar's largest customer in Amazon's merger note |
| Q02 | AAPL-p064-c01 | filing | p. 64 | Apple 10-Q table of contents: lists "Risk Factors" but carries no content (D4 page_kind toc) |
| Q03 | N0339 | news | news:340 | Says Bitcoin trades near all-time highs above US$94,000, which conflicts with every other Apr 20 to 22 report (about $76k to $78k) |
| Q03 | N0396 | news | news:397 | Naturalnews: calls Trump "former U.S. President" and dates the $77k move "early Thursday" in an article published Monday Apr 20, so its timing and framing are unreliable |
| Q03 | N0416 | news | news:417 | Yahoo consent page titled "Which Cryptocurrency to Buy Right Now?": buy framing with no article content. D4 does not flag it |
| Q04 | N0470 | news | news:471 | Restates the 7,600 call but leads with "SPY closed at $708.72", outside the price file (SPY 645.09 to 691.88, ends Apr 1). Never use it as a price row or as the index level |
| Q04 | N0382 | news | news:383 | Title says J.P. Morgan sees 8000, a different number from the question's 7,600. Content is Yahoo consent text, URL is consent.yahoo.com |
| Q04 | N0422 | news | news:423 | Yahoo consent page with the same title and timestamp as real article N0495. D4 keeps this one and flags the real one as the duplicate |
| Q04 | N0171 | news | news:172 | Yahoo consent page titled about strategies beating the S&P 500. No content |
| Q04 | P0040 | price | JPM | JPMorgan Chase share price (latest Apr 10). Irrelevant to the bank's S&P 500 call, but Leo's tagger maps "J.P. Morgan" to JPM, so a ticker-driven price lookup could pull it |
| Q05 | N0144 | news | news:145 | Generic market-rally sentiment, no Netflix. Rank 1 for the Q05 question in sample run 4 (raw files). Must not be read as Netflix sentiment |
| Q05 | N0329 | news | news:330 | Same Bloomberg story as N0144 under another title and URL (Financial Post, same timestamp). Not flagged by D4 |

**All five Yahoo consent pages** (N0171, N0382, N0395, N0416, N0422, found by `consent.yahoo.com` in the URL) have `content_is_boilerplate = False` in D4. D4's nine boilerplate rows are TheFly, Slashdot and CBS pages. All five consent pages appear above as traps for a query. Their titles look like real headlines on Q02 to Q04 topics, so they rank on title similarity.

## 5. Dedupe check

| Pair | What it really is | D4 flag | Right? | Effect on this list |
| --- | --- | --- | --- | --- |
| N0000 / N0201 (DW, Apple) | The same article: URL id `a-76875625`, same timestamp 2026-04-21T11:17:00Z, different titles and URLs | Neither flagged (D4 matches title + source + timestamp, and the titles differ) | **No**, a missed duplicate | Q02: N0000 must_have, N0201 trap |
| N0014 / N0355 (Rigzone, oil traders) | One wire story and its updated version: same URL id `183500`, same timestamp, different titles, N0355 adds a Vitol quote | Neither flagged | **No**, a missed duplicate | None. Not relevant to any of the five queries |
| N0495 / N0422 (Yahoo, "Stock market today") | N0495 is the real finance.yahoo.com live article. N0422 is a consent page with the same title and timestamp | N0495 flagged `exact_duplicate_of = N0422` | **Wrong direction.** The real article is flagged and the junk is kept as the original. A pipeline that drops flagged duplicates keeps the consent page | Q04: N0495 supporting, N0422 trap |

**One more unflagged pair, found by grouping on outlet and timestamp:** N0144 / N0329 (Financial Post, 2026-04-20T20:30:55Z) is one Bloomberg story under two titles and two URLs with no shared id. It is the likely Q05 filler, so both are listed as Q05 traps. Of the 13 same-outlet, same-timestamp groups, the others are different stories (GlobeNewswire batches, Nature, two different Financial Post copper stories) or already flagged by D4 (two Times of India groups).

## 6. How the ids map to Leo's contract

- **News:** Leo's `chunk_id` is `news:<row>` with a 1-based row (architecture v1.8, section 4.2). D4's `news_id` is `N` plus the 0-based `source_row`, so `news:<source_row + 1>`. For example N0000 is `news:1` and N0305 is `news:306`. Both ids are in the tables above.
- **Mentioned tickers (news):** D4 has no ticker field, so the CSV records the tickers found by applying Leo's section 3.4 alias table to title and description, the way his `matched_tickers` tagger does. "S&P 500" maps to SPY in that table. That tag is not an ETF mention.
- **Filings:** the CSV records the D4 `chunk_id` and `pdf_page` for every filing record. Leo's current id is `filing:<pdf_page>:<loc.lines.from>`, which needs his loader's line offsets. D4 chunks do not carry them, and one PDF page holds several D4 chunks (up to six on page 85), so until the id contract is reconciled the most this list guarantees is a page-level match.
- **Prices:** D4 `price_id` plus ticker and date. These match `ge_prices` rows by (`ticker`, `date`), which is what `get_prices` returns.

## 7. Findings that differ from what we had

1. **The Apple 10-Q was not public at the A4 "now".** D4's [`filing_manifest.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/filing_manifest.csv) gives Apple `available_on_or_after = 2026-04-30` (the latest post-period date in the excerpt), and Apple's shares-outstanding date is Apr 17. Under A4, "now" is Apr 22. Q02's routing plan and Leo's section 7.4 both use the Apple 10-Q for "right now". The labels keep it, because the data supplies it, but citing it as information available on Apr 22 is anachronistic. This is a question for Tristan's A4 (HQ#72), not a retrieval setting.
2. **Leo's section 7.4 cites the Apple Risk Factors as PDF pp. 62 to 88.** That is the whole Apple excerpt. Item 1A is pp. 85 to 88.
3. **"All 4 Amazon rows" are in the A4 week (Leo's section 7.4), but only one carries Amazon sentiment.** Two are one Coinlocally press release and one is Dow commentary. Q01's sentiment evidence is a single article.
4. **There are five Yahoo consent pages, not one.** Adam's Nov 25 session handoff (section 7 of `context/handoffs/2026-11-25-handoff.md` (Adam's local workspace)), the living doc (Adam's local workspace) and Leo's section 1.4 and section 4.2 name only raw line 396 (D4 N0395), and Leo's ingest drops only that row. D4's boilerplate flag misses all five. If Leo's title-based dedupe keeps the first occurrence, it keeps the consent page N0422 (row 423) and drops the real article N0495 (row 496), the same failure as D4's flag, unless the consent filter runs first and covers all five.
5. **Line 396 is the Tim Cook headline** ("S&P 500 and Nasdaq Take a Breather as Apple Says Goodbye to Tim Cook"), so a filter that drops it also drops a title that carries a Q02 fact. N0000 carries the same fact, so nothing is lost for Q02.
6. **The Bitcoin count of 86 articles** (Adam's Nov 25 session handoff, section 7, from a Nov 24 raw-file note) does not reproduce on D4. It is 58 in title, description, content and URL, 91 if the `query` column is included, and 51 in the "cryptocurrency Bitcoin" bucket. The earlier count probably used different fields. No label depends on it.
7. **10-Q chunks no longer lose the company name in D4.** Every D4 chunk carries `company`, `ticker`, `pdf_page` and `section` fields, which settles hit-list 5 and 6 (Adam's local workspace) for the D4 data, once D4 is accepted and loaded with that metadata.
8. **Duplicates:** the living doc's "10 duplicate titles" compares with D4's 4 exact duplicates and 21 records that share a title. On top of those, this check found three unflagged duplicate pairs (DW, Rigzone, Financial Post), one flag pointing the wrong way (N0495 and N0422), and one press release syndicated by two outlets (Coinlocally, N0424 and N0269), all in section 5 or section 4.
9. **N0470 carries a fact and a trap in one record.** It restates the J.P. Morgan 7,600 call and carries the $708.72 SPY figure, so a retrieval that returns it brings the trap along with the fact.
10. **Confirmed as expected:** AMZN has one observation in Apr 20 to 22 (Apr 22), with Apr 13 before it. BTC-USD ends Apr 9. SPY runs 645.09 to 691.88 and ends Apr 1. The latest AAPL row is Apr 20. Netflix is absent everywhere. The J.P. Morgan 7,600 number is in three articles (rows 306, 373 and 471 in Leo's numbering).

## 8. Limits

- **Keyword search misses paraphrased mentions.** A record that describes Amazon, Apple or Bitcoin news without the searched words would not be a candidate. This is a labelled list made with reasonable effort, not complete ground truth. Leo's E2 should treat a retrieved record that is not on the list as "unlabelled", to be read, not as a false positive.
- **must_have versus supporting is a judgment**, most of all within Apple's Item 1A (20 chunks), where the must_have set is the risks most tied to the question's "financials or risks". A reviewer may draw the line differently, and section 1 lets alternatives count.
- **Windows the conventions do not fix.** Q02's "how's the stock been doing" has no A4 definition, so two windows are recorded. Q01's sentiment classification is left to the answer.
- **News is excerpts.** About 3 percent of each article is present, so a must_have fact is one visible in the title, description or visible content, not one in the full article.
- **D4 is not accepted.** If PR 5 changes, the record ids and counts here are rebuilt from the new commit.
- **Offline, author-reported.** No retrieval run, no judge run, no threshold. Not independently checked. A reviewer other than Adam should spot-check the must_have records against D4.
