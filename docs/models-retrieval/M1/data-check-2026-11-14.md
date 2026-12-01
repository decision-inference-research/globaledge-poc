# Data check against the raw source files (Nov 14, 2026)

Offline analysis (Python, pandas and pypdf) on the raw files in `source/` (Adam's local workspace). Not Chris's D4 handoff. Run from the claude.ai chat, not Claude Code. Counts are keyword matches over title + description + content, so small differences from the Nov 8 numbers come from the match pattern.

## Confirmed

| Fact | Nov 8 / board | Nov 14 check |
| --- | --- | --- |
| News rows, outlets, dates | 500, 114, Apr 17 to 22 | 500, 114, Apr 17 to Apr 22 12:28 UTC |
| Truncation markers | 491 | 491 (5 rows have no description, 0 have no content) |
| Price rows, assets, dates | 500, 23, Oct 23 2025 to Apr 23 2026 | Same. All 500 sentences parse into 8 fields |
| Netflix | 0 news, 0 prices | 0 and 0 |
| Amazon news rows | 4 | 4 |
| AMZN / AAPL price rows | 24 / 26 | 24 / 26 |
| Tim Cook rows | 9 | 9 |
| BTC last price date | Apr 9 | Apr 9 (23 rows from Oct 23, 2025) |
| Rows mentioning 7,600 | 3 | 3, all also mention J.P. Morgan |
| Apple 10-Q pages | PDF p62 to 88 | PDF p62 to 88 |
| USD/JPY OHLC inconsistencies, zero volumes | 2, some | 2 (Feb 4 and Mar 30, 2026), 64 zero-volume rows |

## Corrections and new facts

| Item | Was | Now |
| --- | --- | --- |
| SPY close range | about 655 to 680 | **645.09 to 691.88**, 21 rows, **last SPY price is Apr 1, 2026** |
| Apple news rows | 19 | 18 (word match on "apple") |
| Bitcoin news rows | 57 | 58 |
| J.P. Morgan rows | 5 | 6 |
| $78k Bitcoin news | Apr 21 | 7 rows, **Apr 20 to Apr 22** |
| BTC close range in the data | not recorded | 66,222 to 114,472. The supplied prices never show the move to 78k, since they stop Apr 9 |
| 10-Q company page ranges | only Apple known | **Alphabet p1 to 29, Amazon p30 to 61, Apple p62 to 88, Tesla p89 to 126** (PDF pages, from the cover pages) |
| 10-Q period ends | not recorded | Alphabet, Amazon, Tesla: Mar 31, 2026. Apple: Mar 28, 2026 |
| "Only Apple pages name the company" | stated | Not exact. Pages naming their company: Apple 26 of 27, Alphabet 20 of 29, Amazon 16 of 32, Tesla 16 of 38. So about 50 of 126 pages carry no company name (52 by company name only, 48 if "Google" counts as Alphabet. Corrected Nov 16) |
| Last price date varies by asset | "sparse" | AMZN Apr 22, AAPL Apr 20, SPY Apr 1, BTC Apr 9, GOOGL Apr 6, TSLA Apr 10, JPM Apr 10 |

## Chunk size

Each news row rendered as `column: value` lines is 499 to 1,084 characters (median 729, 7 rows over 1,000, none over 2,000). The 2,000 in config v0.1 keeps every row whole with a lot of headroom. Anything from about 1,200 up would also do it, to verify against how the lab's loader actually renders a row. Price sentences are at most 213 characters.

10-Q pages run 217 to 6,591 characters (median 2,931), and 94 of 126 pages are over 2,000. So most filing pages will be split, which is why the header has to be on every piece (note to Chris).

## Still missing from source/ (Adam's local workspace)

`Project-2 RAG [Template]_v_2.json`, `Project-2_Sample_Solution_Approach_v3.pdf`, the assignment brief, the Data Description .docx. Step 4 (V1 criteria) still waits on the template JSON.
