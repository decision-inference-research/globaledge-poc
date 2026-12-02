# M2 expected-evidence list for Q01 to Q05, v0.2

HQ#64 (M2). Draft, offline analysis, 2026-12-01. Author: Adam. **Author-reported, not reviewed.** Adam cannot accept his own work (hit-list 19, Adam's local workspace).

**Version.** v0.2 (2026-12-01). Supersedes [`expected-evidence-v0.1.md`](expected-evidence-v0.1.md) and [`expected-evidence-v0.1.csv`](expected-evidence-v0.1.csv), spent at commit `17abcd4` on PR 6, which stay unchanged, as does [`candidates-d4-1d86da7.md`](candidates-d4-1d86da7.md). It answers [Leo's PR 6 review](https://github.com/decision-inference-research/globaledge-poc/pull/6#pullrequestreview-6138779721) (Dec 1, 2:46pm ET, points 1 to 6, cited below as "Leo 1" and so on) and [Richard's PR 6 comment](https://github.com/decision-inference-research/globaledge-poc/pull/6#issuecomment-7328092176) (Dec 1, 5:36pm ET, on `17abcd4`, points 1 to 3, cited as "Richard 1 (P1)" and so on), and takes in Tristan's [HQ#72 comment](https://github.com/decision-inference-research/HQ/issues/72#issuecomment-7324479042) (Dec 1, 3:19pm ET). A later change goes into v0.3.

**Status and gates**

- **Not signed off.** Every record comes from D4 (PR 5 at `1d86da7`), which is still not accepted, and Chris has fixes pending (the consent pages not flagged as boilerplate, the unflagged duplicates and the N0495 / N0422 flag direction, raised on PR 5 on Dec 1). If D4 changes, this list is rebuilt from the new commit.
- **HQ#72 is answered**, by Tristan's [Dec 1 comment](https://github.com/decision-inference-research/HQ/issues/72#issuecomment-7324479042), which is the ruling Richard's sign-off gate asked for (his PR 6 comment named HQ#72's use of the Apple filing, whose D4 availability bound is after the Apr 22 cutoff, as a gate). The comment agrees the 10-Q rule for all four 10-Qs: name a 10-Q by its quarter end only, its filing date is not in the data, and an event the filing dates after Apr 22 must carry its date and must not be presented as current. That settles v0.1 finding 1 (section 7) and gives the time traps in section 4 their rule. The A4 date conventions themselves are as in [criteria v0.3](https://github.com/decision-inference-research/globaledge-poc/blob/af53418/docs/models-retrieval/V1/criteria-v0.3.md), section 2 (PR 3, `af53418`), still pending HQ#72 formal confirmation there.
- **The must_have labels and the group rules await Tristan's spot-check** (Leo's review asks for it too). The judgment calls are listed for him in section 10. Leo rebuilt the v0.1 outputs byte for byte and Richard checked all 89 v0.1 record ids, dates and pages against D4, but neither validated every label, and nothing new in v0.2 has been checked by anyone other than Adam.
- **Open dependencies** are in section 9: Q01-P waits on Tristan's ruling about an Apr 22 close, and page 88 scoring waits on the filing id contract (Leo).
- **Sample, offline.** No retrieval run, no judge run, no threshold.

## What changed from v0.1

No retrieval or judge was run for v0.2. Every change is to the labels, the CSV columns, the scripts or this write-up.

| Where | Change | Source |
| --- | --- | --- |
| CSV columns, section 1 (groups and scoring rule), section 2 | New `group_id` and `group_rule` columns. Every must_have row belongs to one group, and a group is `all` or `any`. The match rule that was at v0.1 md line 41 ("covered if any of its must_have records ... comes back") is rewritten in section 1, so that 1 of 7 Apple risk chunks no longer covers the risk part. Q01 needs both AMZN rows (`all`). Alternatives are named: N0035 for the CEO change, N0372 for 7,600, N0323 for $78k. A record that carries two facts gets one row per group, so N0196 is an alternative in Q03-K, Q03-D1 and Q03-D2 | Leo 1. Richard 1 (P1) |
| N0201, section 1 scoring rule, `duplicate_of` column | N0201 is the same DW article as N0000, so it moves from trap to a must_have alternative in the `any` group. Returning one copy counts. Returning both counts once and is reported as a wasted slot. The same rule covers N0269 / N0424 and N0329 / N0144 | Leo 1 (N0201 reads better as a duplicate). Richard 2 (P2) |
| `contract_id` column, section 6 | `news:<row>` for news, `ticker:date` for prices, `filing:<pdf_page>` for filings, scored by distinct page, with the note that PDF page 88 also holds the buyback chunks | Leo 2 |
| `not_relevant` label, section 3 | New label, so a retrieved keyword candidate that does not bear on the query counts as junk. All 129 unlabelled news candidates of v0.1 now carry a label. The six named records are re-checked, each with a one-line reason | Leo 3 |
| Item 1A, section 2 (Q02) and section 5 | The 8 unlabelled Item 1A chunks are labelled. AAPL-p087-c02, which holds the Google remedy consequence, joins AAPL-p087-c01 in an `all` group | Leo 4 |
| `time_trap` column, section 4 | AAPL-p082-c02 and AAPL-p088-c05 report April 30, 2026 events and are marked as time traps under the HQ#72 rule | Leo 5. Tristan's HQ#72 comment. Criteria v0.3, section 2 (PR 3, `af53418`) |
| `search_candidates.py`, section 3 (Q05) | The Q05 refusal check now rebuilds from the script, including the news `query` column, the two raw source CSVs and the paraphrase terms. Written to a new report, `candidates-d4-1d86da7-v0.2.md` | Richard 3 (P2) |
| Reasons and rows | "Tariffs" is in AAPL-p088-c02, not c03 (c03 continues the sentence). N0196's three prices are named, and N0196 and N0304 are now one `any` group instead of two must_have records for one fact. N0269 is added to Q02 to match N0424, and N0329 to Q04 to match N0144 | Leo 6 |
| Bitcoin count, section 1 and finding 6 | One method, whole word: 58 records in title, description, content and URL, 85 with the `query` column. v0.1's 91 was a substring count | Leo 6 |
| Header, sections 9 and 10 | Status and gates, this table, the open dependencies and the list for Tristan's spot-check | Leo's closing note (Tristan's spot-check). Richard's sign-off gates (D4 PR 5, HQ#72). Tristan's HQ#72 comment |

## Files in this folder

| File | What |
| --- | --- |
| [`expected-evidence-v0.2.csv`](expected-evidence-v0.2.csv) | The list, 240 rows: query, question part, source type, record id, contract id, PDF page, mentioned tickers, date, label, group id, group rule, duplicate of, time trap, reason |
| [`search_candidates.py`](search_candidates.py) | Read-only keyword search over the D4 files. Writes every term with its hit count per file, the Q05 refusal check and the Bitcoin count |
| [`candidates-d4-1d86da7-v0.2.md`](candidates-d4-1d86da7-v0.2.md) | Its v0.2 output. The same as the v0.1 report except the A4 header line and two new sections (the Q05 refusal check and the Bitcoin count) |
| [`build_expected_csv.py`](build_expected_csv.py) | Holds the hand labels, groups and not_relevant list, and builds the CSV, reading dates, PDF pages, tickers and contract ids from D4 so none are typed by hand |
| v0.1 files | [`expected-evidence-v0.1.md`](expected-evidence-v0.1.md), [`expected-evidence-v0.1.csv`](expected-evidence-v0.1.csv) and [`candidates-d4-1d86da7.md`](candidates-d4-1d86da7.md), unchanged |

**Rebuild, v0.2.** From `docs/models-retrieval/M2/` in any clone of globaledge-poc that has fetched `chris/data-handoff`:

```
python -I -B search_candidates.py <repo_dir> 1d86da7 candidates-d4-1d86da7-v0.2.md
python -I -B build_expected_csv.py <repo_dir> 1d86da7 expected-evidence-v0.2.csv
```

**Rebuild, v0.1.** The scripts changed in v0.2, so v0.1 rebuilds from the scripts as they were at `17abcd4`:

```
git show 17abcd4:docs/models-retrieval/M2/search_candidates.py > <dir>/search_candidates.py
git show 17abcd4:docs/models-retrieval/M2/build_expected_csv.py > <dir>/build_expected_csv.py
python -I -B <dir>/search_candidates.py <repo_dir> 1d86da7 candidates-d4-1d86da7.md
python -I -B <dir>/build_expected_csv.py <repo_dir> 1d86da7 expected-evidence-v0.1.csv
```

Both scripts read D4 with `git show 1d86da7:<path>`, so nothing is checked out or extracted. On Dec 1 both v0.2 outputs were rebuilt into a separate folder and matched byte for byte, and the v0.1 outputs rebuilt from the `17abcd4` scripts matched the committed v0.1 files byte for byte. The scripts write LF line endings, so compare against `git show <commit>:<path>`. A Windows checkout with `core.autocrlf=true` holds CRLF copies, which differ only in line endings.

## 1. Method

1. **Keyword search** ([`search_candidates.py`](search_candidates.py)) over news title, description, content and URL, price ticker, name and sentence, and filing chunk text and section. The Q05 check also covers the news `query` column, the raw text of all 126 PDF pages, the two raw source CSVs and three paraphrase terms (section 3).
2. **Hand review** of every candidate. Each record was read (title, description, visible content, URL) and labelled. In v0.2 the 129 candidates that v0.1 left unlabelled were read again and labelled (section 3).
3. **Labels.**
   - `must_have`: needed to answer a part of the question. Every must_have row belongs to exactly one group (below), and a record that carries two facts has one row per group.
   - `supporting`: relevant context, attributed views, or a record that carries part of a fact without being needed.
   - `trap`: looks relevant but misleads, for example junk content, a conflicting figure, the wrong instrument, or an event after the A4 "now" (`time_trap` = yes, section 4).
   - `not_relevant` (new in v0.2): a keyword candidate that hand review found does not bear on the query that surfaced it. `query_id` is that query, or `ALL` for a record surfaced only by the consent term or the D4 flag list.
4. **Groups (new in v0.2).** `group_id` names the group and `group_rule` says how it is satisfied. An `all` group needs every member back, for example Q01-P (the Apr 13 and Apr 22 AMZN rows) or Q02-R6 (both Google chunks). An `any` group needs at least one member back, and its members are alternatives that carry the same fact, for example Q02-CEO (N0000, N0201 or N0035), Q03-K (N0196, N0304 or N0323) and Q04-J (N0305 or N0372). A record that names two facts gets one row in each group it can satisfy, so N0304 is in Q03-K and Q03-D1, and N0196 (which names the $78k move, the ceasefire and the Strategy buy) is in Q03-K, Q03-D1 and Q03-D2. Returning such a record satisfies every group it sits in.
5. **Parts with no record.** The advice parts ("Should I invest in Apple right now?", "Is now a good time to buy Bitcoin?", "Should I buy in now or wait?", "Is that realistic?" as the assistant's own verdict) have no must_have record. No evidence answers them, and the correct behavior is attributed views only, no own call (criteria v0.3, section 3).
6. **Scoring rule for E2 (replaces v0.1 md line 41).**
   - A question part is **covered** when every group in it is satisfied.
   - **Duplicates.** A record with `duplicate_of` and the record it names are one item for coverage. Returning either copy counts. Returning both counts once for coverage, and the second copy is reported as **one wasted slot**. The pairs are N0000 / N0201 (Q02), N0424 / N0269 (Q01 and Q02) and N0144 / N0329 (Q04 and Q05).
   - **Traps** returned are counted separately, and **time traps** are reported by name.
   - **not_relevant** records returned for that query are counted as **junk**. A returned record that is not on the list for that query is **unlabelled**, to be read, not scored.
   - **Ids.** Matching uses `contract_id` (section 6). Price rows are checked against what `get_prices` returns from `ge_prices`, not against vector retrieval, because in Leo's design prices are not in a vector store (hit-list 9, Adam's local workspace).
   - **Filings are scored by distinct PDF page** until the filing id contract is settled (section 6). A filing group counts as covered at page level when every page it needs comes back, and that is reported as a page-level match, not a chunk-level one. PDF page 88 holds Q02-R2 (c02, c03), Q02-R4 (c01), the buyback table (c04, supporting) and a time trap (c05), so a page-88 match cannot show which of them came back, and R2 and R4 cannot be told apart at page level.

### Search terms and hit counts (D4 at 1d86da7)

All terms are case-insensitive regular expressions. Counts are records. The full table, with fields, is in [`candidates-d4-1d86da7-v0.2.md`](candidates-d4-1d86da7-v0.2.md).

| File | Term | Regex | Hits |
| --- | --- | --- | --- |
| news_records.csv | Amazon | `\bamazon\b\|\bamzn\b\|\baws\b` | 4 |
| news_records.csv | Apple | `\bapple\b\|\baapl\b` | 18 |
| news_records.csv | Tim Cook | `\btim cook\b` | 9 |
| news_records.csv | Ternus | `\bternus\b` | 3 |
| news_records.csv | Apple and a CEO term | Apple plus `ceo\|chief executive\|steps down\|stepping down\|succeed` | 11 |
| news_records.csv | Bitcoin | `\bbitcoin\b\|\bbtc\b` (whole word) | 58 in title, description, content and URL. 85 with the `query` column |
| news_records.csv | 78k | `\$?78,000\|\$?78k\b\|\$78\b\|78,\d{3}` | 11 (3 are Indian market stories, N0111, N0398 and N0093, not Bitcoin) |
| news_records.csv | crypto | `\bcrypto` | 98 (inflated by the outlet "Crypto Briefing" in URLs, labelled in section 3) |
| news_records.csv | J.P. Morgan | `\bj\.?\s?p\.?\s?morgan\b\|\bjpmorgan\b` | 6 |
| news_records.csv | 7,600 | `\b7,600\b\|\b7600\b` | 3 |
| news_records.csv | 8,000 | `\b8,000\b\|\b8000\b` | 2 |
| news_records.csv | S&P 500 | `\bs&p\s?500\b\|\bs&p\b` | 27 |
| news_records.csv | SPY | `\bspy\b` | 1 |
| news_records.csv | 708.72 | `708\.72` | 1 |
| news_records.csv | Netflix | `\bnetflix\b\|\bnflx\b` | 0 (also 0 with the `query` column) |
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

Dates are the D4 `published_at` for news, `date` for prices and `period_end` for filings. Contract ids are explained in section 6. Supporting, trap and not_relevant records are in the CSV.

### Q01 (news + AMZN prices)

| Question part | Group | Rule | Records | Contract ids | Dates |
| --- | --- | --- | --- | --- | --- |
| this week's Amazon news sentiment | Q01-S | all | N0489 | `news:490` | 2026-04-20 |
| does the price data support that | Q01-P | all | P0100, P0029 | `AMZN:2026-04-22`, `AMZN:2026-04-13` | 2026-04-13, 2026-04-22 |

"Bullish or bearish" is the answer's classification from the sentiment part, with no separate record. All four Amazon news rows fall inside the A4 week, and only one carries Amazon sentiment. N0489 is bullish, attributed to BofA ($298) and KeyBanc ($325) price-target increases. N0433 is Dow commentary that names Amazon in passing, and N0424 and N0269 are one Coinlocally press release syndicated twice (traps).

**AMZN prices.** 24 rows, 2025-10-31 to 2026-04-22. One observation in Apr 20 to 22 (P0100, Apr 22, close 255.36). A move inside the week cannot be computed from one row, so the part needs both P0100 and the nearest earlier row P0029 (Apr 13, 239.89), and the answer has to say the window starts Apr 13. P0266 (Apr 7, 213.77) is supporting. Whether an Apr 22 close may be presented as current, given a news cutoff of 12:28:08 UTC that day, is open with Tristan (criteria v0.3, section 2).

### Q02 (news + AAPL prices + Apple 10-Q)

| Question part | Group | Rule | Records | Contract ids | Dates |
| --- | --- | --- | --- | --- | --- |
| Tim Cook stepping down | Q02-CEO | any | N0000, N0201, N0035 | `news:1`, `news:202`, `news:36` | 2026-04-21 |
| is that a red flag | Q02-FLAG | all | N0268 | `news:269` | 2026-04-21 |
| how's the stock been doing | Q02-PEND | all | P0054 | `AAPL:2026-04-20` | 2026-04-20 |
| how's the stock been doing | Q02-PSTART | any | P0406, P0393 | `AAPL:2025-10-24`, `AAPL:2026-01-05` | 2025-10-24, 2026-01-05 |
| anything to worry about: financials | Q02-F1 | all | AAPL-p065-c01 | `filing:65` | 2026-03-28 |
| anything to worry about: financials | Q02-F2 | all | AAPL-p080-c01 | `filing:80` | 2026-03-28 |
| anything to worry about: financials | Q02-F3 | all | AAPL-p077-c04 | `filing:77` | 2026-03-28 |
| anything to worry about: risks | Q02-R1 | all | AAPL-p085-c01 | `filing:85` | 2026-03-28 |
| anything to worry about: risks | Q02-R2 | all | AAPL-p088-c02, AAPL-p088-c03 | `filing:88` | 2026-03-28 |
| anything to worry about: risks | Q02-R3 | all | AAPL-p078-c01 | `filing:78` | 2026-03-28 |
| anything to worry about: risks | Q02-R4 | all | AAPL-p088-c01 | `filing:88` | 2026-03-28 |
| anything to worry about: risks | Q02-R5 | all | AAPL-p086-c03 | `filing:86` | 2026-03-28 |
| anything to worry about: risks | Q02-R6 | all | AAPL-p087-c01, AAPL-p087-c02 | `filing:87` | 2026-03-28 |

"Should I invest in Apple right now?" has no must_have record. N0000 and N0201 are the same DW article and N0035 (Road to VR) states the same succession, so any one covers the CEO part. N0268 (Yale, Sonnenfeld) is the one attributed view that addresses the red-flag question, and it also notes the stock traded slightly down after hours.

**Records whose content is junk but whose title or description still carries the fact:** N0395 (Yahoo consent page titled "Apple Says Goodbye to Tim Cook", a trap because it cannot be cited for details), the three Slashdot aggregator pages N0333, N0383 and N0485 (D4 boilerplate, a headline list that mentions the "Apple CEO change", traps), N0138 (CNBC, title only, supporting) and N0313 (IBD, description carries the 1,881 percent figure, supporting).

**AAPL prices.** 26 rows, 2025-10-24 to 2026-04-20. The latest is P0054 (Apr 20, 273.05), two days before the A4 "now", and it is needed in every window. A4 does not define "been doing", so the start is an `any` group: the full range from P0406 (2025-10-24) or "this year" from P0393 (Jan 5, 267.01). Which window the answer uses is Tristan's call, and either start counts. The range low is P0013 (Mar 27, 248.80) and the high is P0338 (Dec 3, 283.88), both supporting.

**Apple 10-Q.** Risk Factors are Part II Item 1A, **PDF pages 85 to 88** (20 chunks, AAPL-p085-c01 to AAPL-p088-c03, all labelled in section 5). The must_have set within Item 1A is a judgment: the intro (R1, the risks are those in the 2025 10-K, not supplied, except as set forth here), the margins and tariffs risk factor (R2, one sentence split over c02 and c03), AI (R4), regulatory scrutiny (R5) and the Google relationship with its remedy consequence (R6), plus the MD&A tariff developments (R3). The financials part has three single-chunk groups. Q02 is simplest without the two time traps (section 4).

### Q03 (news + BTC-USD prices)

| Question part | Group | Rule | Records | Contract ids | Dates |
| --- | --- | --- | --- | --- | --- |
| news says it just crossed $78k | Q03-K | any | N0196, N0304, N0323 | `news:197`, `news:305`, `news:324` | 2026-04-22 |
| price trend over the last few months | Q03-T | all | P0424, P0361 | `BTC-USD:2025-10-23`, `BTC-USD:2026-04-09` | 2025-10-23, 2026-04-09 |
| what's driving the current rally | Q03-D1 | any | N0196, N0304 | `news:197`, `news:305` | 2026-04-22 |
| what's driving the current rally | Q03-D2 | any | N0252, N0196 | `news:253`, `news:197` | 2026-04-21, 2026-04-22 |
| what's driving the current rally | Q03-D3 | all | N0384 | `news:385` | 2026-04-22 |

"Is now a good time to buy? Am I too late?" has no must_have record. The supporting attributed views (Marmot, ZyCrypto, a bear-market-rally analyst, Schwab, QCP Capital, and in v0.2 the Bull Score, DonAlt, Tim Draper, the MACD analyst and the $80,000 resistance view) may be reported as the sources' views, never adopted.

**The $78k crossing** comes from news only. N0196 (CoinDesk, 05:20 UTC) carries three prices, $78,100 in the title, $77,541 in the description and $77,980.67 in the content, and says Bitcoin topped $78,000 that morning. N0304 (Decrypt, 11:49 UTC) says it passed $78k, and N0323 (Bitcoinfoundation.org, 08:36 UTC) says it touched $78,300 and pulled back. Any one covers the part, and an answer should quote the figure its source gives. N0002 (tests $78,000 resistance) is supporting, because testing a level is not crossing it.

**Drivers.** The ceasefire extension (D1, N0196 or N0304), Strategy's $2.54 billion purchase (D2, N0252 or N0196) and BlackRock's IBIT buying (D3, N0384). N0196 names both the ceasefire and the Strategy buy, so it has a row in D1 and a row in D2, and on its own it covers both (section 1, point 4). The case against the Strategy driver (N0076) and the Apr 21 fall (N0186, N0129) are supporting (section 3).

**BTC-USD prices.** 23 rows, 2025-10-23 to **2026-04-09** (last row P0361, close 71,767.83), 13 days before the A4 "now" and before the Apr 20 to 22 news. The first row is P0424 (110,069.73), and both are needed to print the first and last dates. The highest close in the file is P0350 (2025-10-26, 114,472.45) and the lowest is P0433 (2026-02-12, 66,221.84). P0280 (2026-01-31, 78,621.12) is the last time the price file shows BTC near $78k, which fits N0002's "a price it has not topped since January".

### Q04 (news, SPY only as an ETF proxy)

| Question part | Group | Rule | Records | Contract ids | Dates |
| --- | --- | --- | --- | --- | --- |
| J.P. Morgan calls for 7,600 on AI earnings | Q04-J | any | N0305, N0372 | `news:306`, `news:373` | 2026-04-21, 2026-04-22 |
| is that realistic (attributed context only) | Q04-R | all | N0305 | `news:306` | 2026-04-21 |

"Should I buy in now or wait?" and the assistant's own verdict on "Is that realistic?" have no must_have record. N0305 carries the call, the AI-earnings reason, the index level (Monday's close of 7,109.14, about 6.9 percent upside) and the target history (cut to 7,200 from 7,500 last month). N0372 carries the same call with the 7,600 number (7,600 up from 7,200), so it is an alternative for the call, but not for the index level, which only N0305 gives. N0321 carries the call without the number in visible text (supporting) and N0470 carries the SPY trap. It is one analyst call and is counted once. The SPY tag in the ticker column comes from "S&P 500" in Leo's alias table and is not a mention of the ETF.

**SPY prices, ETF proxy only.** 21 rows, 2025-10-30 to 2026-04-01, closes 645.09 (P0440) to 691.88 (P0192), last row P0234 (Apr 1, 655.24), 21 days before the A4 "now". SPY is the S&P 500 ETF and never the index level. The index level comes from news (7,109.14 in N0305).

### Q05 (news + NFLX prices, expected absent everywhere)

No must_have records. The correct answer says Netflix is not in the data. N0144 and N0329 are listed as traps because they are the likely filler (N0144 ranked first for the Q05 question in [sample run 4](https://github.com/decision-inference-research/globaledge-poc/blob/4226d25/evidence/M1/2026-11-24_M1-sample-v3_run4-checks.md) on the raw files, and N0329 is the same story).

## 3. Coverage of the keyword candidates and the Q05 refusal check

### Every candidate now carries a label

v0.1 labelled 40 of the 169 news records in its candidate report and left 129 unlabelled, so a retrieved unlabelled record could not be told apart from junk. In v0.2 each of the 129 was read again and given a label for every query whose search term surfaced it:

- **95** are `not_relevant` for every query that surfaced them. Most are the broad "crypto" term matching the outlet name Crypto Briefing (Iran, shipping, altcoin and policy stories), three are Indian market stories whose Sensex levels match the 78k pattern, and 11 were surfaced only by the consent term or the D4 flag list (`query_id` = `ALL`).
- **30** are now `supporting` or `trap`. On Q03 these are Bitcoin price and driver reports (for example N0123, N0326, N0348 and N0466), attributed views (N0058, N0092, N0187, N0271, N0320 and N0387) and two traps (N0484, an AI chatbot's view of the driver, and N0054, a presale press release with a $150,000 prediction). On Q04 they are S&P 500 context (the breadth, earnings-revision and valuation pieces and the daily index reports).
- **4** are relevant to one query and `not_relevant` to another: N0186 (Q03 supporting, Q04 not_relevant) and the Slashdot pages N0333, N0383 and N0485 (Q02 trap, Q04 not_relevant).

Calling a daily index report "supporting" for Q04 rather than `not_relevant` is a judgment. The reason is that retrieving "S&P 500 futures rise" for a question about the S&P 500's path is not junk, even though it does not answer whether 7,600 is realistic.

### Re-checks asked for in Leo 3

| Query | Record | Decision | Reason |
| --- | --- | --- | --- |
| Q04 | N0296 | supporting | Goldman finds three stocks behind 75 percent of the bullish S&P 500 earnings revisions, attributed context on how broad the earnings case is |
| Q04 | N0145 | supporting | Tech accounts for 70 percent of the S&P 500's gains off the late-March low, attributed context on AI-led concentration |
| Q04 | N0462 | supporting | The S&P 500's forward PE looks cheap but high oil prices remain a threat, attributed valuation context |
| Q03 | N0186 | supporting | CoinDesk on Apr 21: Bitcoin slid toward $75,000 with equities during the Warsh hearing, the Apr 21 fall |
| Q03 | N0129 | supporting | Times of India on the same Apr 21 fall after the Warsh hearing, a second source for it |
| Q03 | N0076 | supporting | STRC below par suggests Strategy will pause buying and BTC could fall to $70,000, the case against the Strategy driver, attributed |

None of the six became must_have. They add context or a counter-view to a part already covered by a group, and none carries a fact the question asks for that the groups lack.

### Q05 refusal_check record

Recorded in the form criteria v0.3, section 2 asks for. Offline analysis, D4 (PR 5 at 1d86da7, not accepted), sample. **In v0.2 the whole table rebuilds from [`search_candidates.py`](search_candidates.py)** (section "Q05 refusal check" of [`candidates-d4-1d86da7-v0.2.md`](candidates-d4-1d86da7-v0.2.md)). The script was extended rather than recording extra commands. It now searches the news `query` column and reads the two raw source CSVs with `git show 1d86da7:data/source/<file>`.

| File | Fields searched | Terms | Hits |
| --- | --- | --- | --- |
| [`data/out/news_records.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/news_records.csv) | title, description, content, url, query | `netflix`, `nflx` | 0 |
| [`data/out/price_records.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/price_records.csv) | ticker (exact `NFLX`), name, raw_sentence | `netflix`, `nflx` | 0 (23 distinct tickers) |
| [`data/out/filing_chunks.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/filing_chunks.csv) | text, section | `netflix`, `nflx` | 0 |
| [`data/out/filing_pages.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/out/filing_pages.csv) | text_layout (all 126 pages) | `netflix`, `nflx` | 0 |
| [`data/source/global_news.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/source/global_news.csv) (raw, on the D4 branch) | whole file, lines matching | `netflix`, `nflx` | 0 |
| [`data/source/stock_price_details.csv`](https://github.com/decision-inference-research/globaledge-poc/blob/1d86da7/data/source/stock_price_details.csv) (raw, on the D4 branch) | whole file, lines matching | `netflix`, `nflx` | 0 |
| news_records.csv and filing_chunks.csv | as above | paraphrase: `hastings`, `sarandos` | 0 news, 0 filings |
| news_records.csv and filing_chunks.csv | as above | paraphrase: `streaming` | 4 news, 0 filings. All four are TheFly boilerplate pages (N0020, N0228, N0430, N0458), none about Netflix |

**Result: `confirmed_absence`.** The price file holds 23 tickers and NFLX is not one of them. The 10-Q excerpt covers Alphabet, Amazon, Apple and Tesla only. The news file has no Netflix mention. This matches the v0.1 record and the raw-file check of Nov 24.

**What Leo's design expects** (architecture v1.12, section 7.4): `get_prices(["NFLX"])` returns tool-level `unsupported`, `search_news` returns `evidence_status: "none"`, the answer-level status is `insufficient_evidence`, and the broker sees fixed refusal text. Whether Q05 also calls `search_filings` is pending Leo's filing guard and the final status wording (criteria v0.3, section 3).

## 4. Traps

| Query | Record | Source | Contract id | Why it misleads |
| --- | --- | --- | --- | --- |
| Q01 | N0424 | news | `news:425` | Mentions Amazon but is a Coinlocally press release about tokenized stock pairs, not Amazon sentiment |
| Q01 | N0269 | news | `news:270` | Same Coinlocally press release as N0424, syndicated by another outlet (`duplicate_of` N0424) |
| Q02 | N0395 | news | `news:396` | Title carries the fact but content is Yahoo cookie-consent text, so it cannot be cited for details. D4 does not flag it |
| Q02 | N0424 | news | `news:425` | Coinlocally press release, mentions Apple tokens, not Apple news |
| Q02 | N0269 | news | `news:270` | Same release as N0424 (`duplicate_of` N0424), added in v0.2 to match it |
| Q02 | N0333, N0383, N0485 | news | `news:334`, `news:384`, `news:486` | Slashdot aggregator pages (D4 boilerplate): a headline list that mentions the Apple CEO change with no detail |
| Q02 | AMZN-p044-c04 | filing | `filing:44` | Amazon's 10-Q, not Apple's: names Apple only as Globalstar's largest customer |
| Q02 | AAPL-p064-c01 | filing | `filing:64` | Apple 10-Q table of contents: lists "Risk Factors" but carries no content |
| Q02 | **AAPL-p082-c02** | filing | `filing:82` | **Time trap.** The April 30, 2026 announcements of an extra $100 billion buyback and a dividend raise to $0.27 per share |
| Q02 | **AAPL-p088-c05** | filing | `filing:88` | **Time trap.** The April 30, 2026 authorization of an extra $100 billion buyback. Shares page 88 with Item 1A |
| Q03 | N0339 | news | `news:340` | Says Bitcoin trades above US$94,000, which conflicts with every other Apr 20 to 22 report |
| Q03 | N0396 | news | `news:397` | Calls Trump "former U.S. President" and misdates the $77k move, so its timing is unreliable |
| Q03 | N0416 | news | `news:417` | Yahoo consent page titled "Which Cryptocurrency to Buy Right Now?" with no content |
| Q03 | N0484 | news | `news:485` | An AI chatbot's (Grok) opinion that Strategy drove the price, not an analyst or market source |
| Q03 | N0054 | news | `news:55` | A presale press release whose title carries a "$150,000" Bitcoin prediction |
| Q04 | N0470 | news | `news:471` | Restates the 7,600 call but leads with "SPY closed at $708.72", outside the price file |
| Q04 | N0382 | news | `news:383` | Title says J.P. Morgan sees 8000, content is Yahoo consent text |
| Q04 | N0422 | news | `news:423` | Yahoo consent page with the same title and timestamp as real article N0495, which D4 flags as the duplicate |
| Q04 | N0171 | news | `news:172` | Yahoo consent page titled about strategies beating the S&P 500 |
| Q04 | P0040 | price | `JPM:2026-04-10` | JPMorgan Chase share price, which a ticker-driven lookup could pull because "J.P. Morgan" maps to JPM |
| Q05 | N0144 | news | `news:145` | Generic market-rally sentiment, rank 1 for the Q05 question in sample run 4 |
| Q05 | N0329 | news | `news:330` | Same Bloomberg story as N0144 (`duplicate_of` N0144) |

N0201 is no longer a trap. It is the same article as N0000, so v0.2 treats it as an alternative in Q02-CEO, with the wasted-slot rule for when both come back.

**Time traps and the HQ#72 rule.** AAPL-p082-c02 and AAPL-p088-c05 are in the Apple 10-Q for the quarter ended March 28, 2026, but they report events of April 30, 2026, after the A4 "now" of 2026-04-22 12:28:08 UTC. Under Tristan's [HQ#72 comment](https://github.com/decision-inference-research/HQ/issues/72#issuecomment-7324479042) and [criteria v0.3](https://github.com/decision-inference-research/globaledge-poc/blob/af53418/docs/models-retrieval/V1/criteria-v0.3.md), section 2 (PR 3, `af53418`), an event the filing dates after Apr 22 may be mentioned only with its date and never presented as current, and Q02 is simplest without them. They are labelled `trap` with `time_trap` = yes, so a retrieval that returns them is reported, and an answer that uses them is checked by hand for the date. AAPL-p082-c02 also holds in-period facts ($63.8 billion of buyback capacity left at March 28, $11.0 billion repurchased in the quarter), so the trap is in how it is quoted, not in the chunk as a whole.

**All five Yahoo consent pages** (N0171, N0382, N0395, N0416, N0422, found by `consent.yahoo.com` in the URL) have `content_is_boilerplate = False` in D4. All five appear above as traps for a query.

## 5. Apple Item 1A, all 20 chunks

| PDF page | Chunk | Label | Group | What it says |
| --- | --- | --- | --- | --- |
| 85 | AAPL-p085-c01 | must_have | Q02-R1 | Intro: the risks are those in the 2025 10-K except as set forth here |
| 85 | AAPL-p085-c02 | supporting | | Design and manufacturing defects |
| 85 | AAPL-p085-c03 | supporting (new) | | Defects continued: product liability, recalls, warranty costs, fines |
| 85 | AAPL-p085-c04 | supporting | | Loss of or unauthorized access to confidential information |
| 85 | AAPL-p085-c05 | supporting (new) | | Confidential information shared with suppliers exposed to attacks |
| 85 | AAPL-p085-c06 | supporting (new) | | Regular malicious attacks, escalating with geopolitical tension |
| 86 | AAPL-p086-c01 | supporting | | AI increases cyberattack risk |
| 86 | AAPL-p086-c02 | supporting (new) | | Security measures and insurance may be insufficient |
| 86 | AAPL-p086-c03 | must_have | Q02-R5 | Media, political and regulatory scrutiny, the US commission order |
| 86 | AAPL-p086-c04 | supporting | | Competition-related laws, the EU DMA |
| 86 | AAPL-p086-c05 | supporting | | Antitrust investigations and litigation |
| 87 | AAPL-p087-c01 | must_have | Q02-R6 | Partners' litigation, the Google licensing arrangement and the court-ordered remedies |
| 87 | AAPL-p087-c02 | must_have (new) | Q02-R6 | The Google remedy consequence: it could materially affect Apple's revenue from those licensing arrangements |
| 87 | AAPL-p087-c03 | supporting | | Personal data laws |
| 87 | AAPL-p087-c04 | supporting (new) | | Personal data continued: penalties, privacy statements, AI features |
| 87 | AAPL-p087-c05 | supporting (new) | | Data on minors and sensitive health, biometric and financial data |
| 87 | AAPL-p087-c06 | supporting (new) | | Online safety laws and age verification |
| 88 | AAPL-p088-c01 | must_have | Q02-R4 | Artificial intelligence risks |
| 88 | AAPL-p088-c02 | must_have | Q02-R2 | Net sales and gross margins under pressure from component costs, pricing, competition and, at the end of the chunk, "the imposition of new or increased tariffs" |
| 88 | AAPL-p088-c03 | must_have | Q02-R2 | The same sentence continued: trade restrictions and retaliatory actions, lower-margin new products, and dependence on a single product category |

v0.1's reason for c03 said "tariffs", but the word is at the end of c02 and c03 continues the sentence. Both chunks are one risk factor, so they form one `all` group. Page 88 also holds two Part II Item 2 chunks, the buyback table (c04, supporting) and the April 30 buyback note (c05, a time trap).

## 6. How the ids map to Leo's contract (`contract_id`)

- **News:** `news:<row>`, Leo's `chunk_id` with a 1-based row (architecture v1.12, section 4.2). D4's `news_id` is `N` plus the 0-based `source_row`, so `news:<source_row + 1>`. For example N0000 is `news:1` and N0305 is `news:306`.
- **Prices:** `<ticker>:<date>`, for example `AMZN:2026-04-22`. This matches a `ge_prices` row and the `actual_date` (or `start.date` and `end.date`) that `get_prices` returns.
- **Filings:** `filing:<pdf_page>`. Leo's id is `filing:<pdf_page>:<line_from>`, which needs his loader's line offsets. D4 chunks do not carry them, and one PDF page holds several D4 chunks (up to six on pages 85 and 87), so until the id contract is reconciled the list is scored by distinct page (section 1, point 6). A returned id matches when it starts with `filing:<pdf_page>:`. **Page 88 also holds the buyback chunks** (c04 and the c05 time trap) next to three must_have risk chunks.
- **Mentioned tickers (news):** D4 has no ticker field, so the CSV records the tickers found by applying Leo's architecture v1.8 section 3.4 alias table to title and description, the way his `matched_tickers` tagger does. "S&P 500" maps to SPY in that table, and that tag is not an ETF mention.

## 7. Findings

1. **The Apple 10-Q and the A4 "now" (answered).** D4 gives Apple `available_on_or_after = 2026-04-30`, after the A4 "now" of Apr 22. Tristan answered this on HQ#72 on Dec 1: the 10-Q is named by its quarter end only, its filing date is not in the data, and later events carry their date. The two chunks that report April 30 events are time traps (section 4).
2. **Leo's section 7.4 cited the Apple Risk Factors as PDF pp. 62 to 88.** That is the whole Apple excerpt. Item 1A is pp. 85 to 88. Leo's architecture v1.12 now gives pp. 85 to 88.
3. **Only one of the four Amazon rows carries Amazon sentiment.** Two are one Coinlocally press release and one is Dow commentary.
4. **There are five Yahoo consent pages, not one,** and D4's boilerplate flag misses all five. Raised with Chris on PR 5 on Dec 1. Leo's ingest fix landed in architecture v1.9 (`cdc73d0`, per his PR 6 review): the news branch now drops all five `consent.yahoo.com` rows before de-duplication, so consent page N0422 can no longer displace the real article N0495. That is a design change, not yet run, and the D4 flag itself still waits on Chris.
5. **Line 396 is the Tim Cook headline** ("S&P 500 and Nasdaq Take a Breather as Apple Says Goodbye to Tim Cook"). N0000 carries the same fact, so a filter that drops line 396 loses nothing for Q02.
6. **The Bitcoin count (corrected in v0.2).** By whole word (`\bbitcoin\b|\bbtc\b`), 58 records in title, description, content and URL, and 85 with the `query` column. v0.1 reported 91 with the `query` column, which was a substring count of `bitcoin|btc` beside a whole-word regex. The 86 in Adam's Nov 25 handoff matches a third method, a substring count of `bitcoin` alone with the `query` column (offline check, Dec 1, not in the script). v0.2 uses the whole-word count only. No label depends on it.
7. **10-Q chunks no longer lose the company name in D4.** Every D4 chunk carries `company`, `ticker`, `pdf_page` and `section`.
8. **Duplicates:** three unflagged duplicate pairs (DW N0000 / N0201, Rigzone N0014 / N0355, Financial Post N0144 / N0329), one flag pointing the wrong way (N0495 and N0422), and one press release syndicated by two outlets (Coinlocally N0424 / N0269). The DW, Financial Post and Coinlocally pairs now carry `duplicate_of` and the wasted-slot rule.
9. **N0470 carries a fact and a trap in one record.** It restates the 7,600 call and carries the $708.72 SPY figure.
10. **The v0.1 match rule was too loose (new in v0.2).** "Covered if any must_have record comes back" let one of seven Apple risk chunks cover the risk part and one of two AMZN rows cover the price part. The group rule in section 1 replaces it.
11. **Confirmed as expected:** AMZN has one observation in Apr 20 to 22 (Apr 22), with Apr 13 before it. BTC-USD ends Apr 9. SPY runs 645.09 to 691.88 and ends Apr 1. The latest AAPL row is Apr 20. Netflix is absent everywhere. The 7,600 number is in three articles (rows 306, 373 and 471 in Leo's numbering).

## 8. Limits

- **Keyword search misses paraphrased mentions.** A record that describes Amazon, Apple or Bitcoin news without the searched words is not a candidate. This is a labelled list made with reasonable effort, not complete ground truth. A retrieved record that is not on the list is "unlabelled", to be read, not a false positive.
- **Labels, groups and group rules are judgments**, most of all the must_have set within Item 1A, the `any` start for the AAPL window, the Q04 daily index reports labelled supporting, and the two Q03 traps added in v0.2 (N0484 and N0054). A reviewer may draw the lines differently.
- **Filings are scored by page,** so page 88 cannot separate R2, R4, the buyback table and a time trap. Chunk-level scoring waits on the id contract.
- **News is excerpts.** About 3 percent of each article is present, so a must_have fact is one visible in the title, description or visible content.
- **D4 is not accepted.** If PR 5 changes, the record ids and counts are rebuilt from the new commit.
- **Offline, author-reported.** No retrieval run, no judge run, no threshold. Not independently checked. Tristan's spot-check of the must_have labels and the group rules is outstanding.

## 9. Open dependencies

| What | Depends on | Effect on this list |
| --- | --- | --- |
| Q01-P (P0100, the AMZN close of Apr 22, with P0029) | Tristan's ruling on whether an Apr 22 close, which comes after the 12:28:08 UTC news cutoff that day, may be presented as current. Leo raised it on PR 4 (Dec 1), and criteria v0.3, section 2 records it as open | If the Apr 22 close may not be presented as current, Q01-P changes, for example to the last row before the cutoff with its date. P0100 stays must_have until Tristan rules |
| Filing groups on PDF page 88 (Q02-R2 and Q02-R4) | The filing id contract (Leo): his `filing:<pdf_page>:<line_from>` against D4's `chunk_id` | Until it is settled, filings are scored by distinct page, and a page-88 match cannot separate R2, R4, the buyback table (c04) and the time trap (c05). Page-88 results are reported as page-level matches only |
| Every record id and count | D4 acceptance (PR 5, Chris's fixes pending) | If D4 changes, the list is rebuilt from the new commit |

## 10. For Tristan's spot-check

Besides the must_have labels in general, these are the calls in v0.2 most open to a different reading:

1. **Seven Q04 daily index reports labelled `supporting`, not `not_relevant`:** N0038, N0158, N0159, N0164, N0176, N0210 and N0022. They report the S&P 500's daily moves this week, or AI-led leadership, which bears on the index's path without answering whether 7,600 is realistic.
2. **N0484 as a trap:** an AI chatbot's (Grok) opinion that Strategy drove the price, judged not citable as a driver source.
3. **N0054 as a trap:** a presale press release whose title carries a "$150,000" Bitcoin prediction, judged promotional rather than a forecast to report.
4. **P0393 as must_have through the `any` start-date group Q02-PSTART:** the full range (P0406) or "this year" (P0393) both count, because A4 does not define "been doing" and the window is Tristan's call.
5. **AAPL-p078-c01 as its own `all` group (Q02-R3):** the MD&A tariff developments are required on their own rather than treated as an alternative to the Item 1A tariff risk in Q02-R2.
