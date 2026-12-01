# D2 — News records and structured price fields (HQ #60)

**Status:** prepared and self-checked (49/49); in PR review · **Owner:** @Chriscoop05 · **Requirements:** R02, R03, R10, R11, R12

Outputs (CSV and JSONL are equivalent): `out/news_records.*`, `out/price_records.*`, `out/price_coverage_by_ticker.csv`.
Rule: **no original value is overwritten.** Every derived field sits next to the raw field it came from.

## Accounting

| | In | Out | Dropped |
|---|---|---|---|
| News rows | 500 | 500 (`N0000`–`N0499`) | 0 |
| Price rows | 500 | 500 (`P0000`–`P0499`), all parsed into 8 typed fields | 0 |

IDs come from the source row number (`source_row`), so every record traces back to its original line.

## `news_records` schema

| Field | Type | Origin | Meaning |
|---|---|---|---|
| `news_id` | str | derived | `N` + zero-padded source row. Stable record key. |
| `source_row` | int | derived | 0-based row in `global_news.csv` |
| `record_type` | str | derived | always `news` |
| `title`, `description`, `content`, `source`, `url`, `query` | str | **original, verbatim** | as supplied. `description` is null in 5 rows. |
| `published_at` | str | **original, verbatim** | ISO-8601 UTC string, e.g. `2026-04-21T11:17:00Z` |
| `published_at_utc` | datetime (UTC) | derived | parsed `published_at`; tz-aware |
| `description_missing` | bool | derived | 5 rows |
| `content_truncated` | bool | derived | content ends in `[+N chars]` (491 rows) |
| `content_visible_chars` | int | derived | length of content with the marker removed |
| `content_remaining_chars` | int/null | derived | **provider-reported** N from the marker; not verified |
| `content_is_boilerplate` | bool | derived | the 9 marker-less rows whose content is site boilerplate, not article text |
| `exact_duplicate_of` | str/null | derived | `news_id` of the first record with the same title + source + timestamp (4 rows) |
| `title_shared_with_n` | int | derived | number of *other* records with the same title (syndication) |
| `embed_text` | str | derived | `title` + `description` + visible `content`, blank-line separated; boilerplate content omitted. Intended for embedding. |

**Excerpt limits.** `content` is the provider's free-tier excerpt (about 200 visible characters). Visible text is 3.2% of the provider-reported article length in aggregate (5.2% for the median row). Answers must not imply the full article was read; cite `url` for the full text.

**Window.** 2026-04-17T00:00:00Z → 2026-04-22T12:28:08Z. Apr 17–19 hold only 23 of the 500 articles.

## `price_records` schema

| Field | Type | Origin | Meaning |
|---|---|---|---|
| `price_id` | str | derived | `P` + zero-padded source row |
| `source_row` | int | derived | 0-based row in `stock_price_details.csv` |
| `record_type` | str | derived | always `price` |
| `raw_sentence` | str | **original, verbatim** | the source `price_summary` sentence |
| `date` | date | parsed | trading date (no time zone given in source; local exchange date assumed) |
| `ticker` | str | parsed, **exact string** | Yahoo-style symbol (e.g. `0700.HK`, `EURUSD=X`, `GC=F`); never normalised |
| `name` | str | parsed | readable name incl. venue |
| `open`, `high`, `low`, `close` | float64 | parsed | first / highest / lowest / last price of the day, in `price_unit` |
| `volume` | float64 | parsed | units traded, in `volume_unit` |
| `asset_class` | str | derived | equity, equity (ADR), ETF, crypto, fx, futures |
| `venue` | str | derived | listing venue |
| `price_unit`, `volume_unit` | str | **inferred** | see the unit table below |
| `unit_provenance` | str | derived | always "inferred from ticker convention; not stated in source" |
| `ohlc_inconsistent` / `ohlc_issue` | bool / str | derived | 2 rows, both USD/JPY (see anomalies) |
| `zero_volume` | bool | derived | 64 rows |
| `flat_bar` | bool | derived | O=H=L=C (row 420 Tencent) |
| `weekend` | bool | derived | Saturday/Sunday date (crypto) |
| `embed_text` | str | derived | = `raw_sentence` |

Parsed numbers equal `float()` of the source tokens exactly (checked for all 500 rows × 5 fields). JSONL is written with full float precision.

### Unit provenance (inferred, not stated in the source)

| Pattern | Tickers | Price unit | Volume unit |
|---|---|---|---|
| US listing | AAPL, AMZN, GOOGL, MSFT, TSLA, JPM, SAP, SPY, QQQ | USD | shares |
| `.L` | SHEL.L, AZN.L | **GBp (pence)**: divide by 100 for GBP | shares |
| `.T` | 7203.T, 9984.T | JPY | shares |
| `.HK` | 0700.HK | HKD | shares |
| `.AX` | BHP.AX | AUD | shares |
| `-USD` | BTC-USD, ETH-USD | USD | USD traded (vendor-reported) |
| `=X` | EURUSD=X, GBPUSD=X | USD per EUR / GBP | not reported (0) |
| `=X` | USDJPY=X | JPY per USD | not reported (0) |
| `=F` | GC=F, SI=F / CL=F | USD per troy oz / per barrel | contracts |

## Anomalies and how they are handled

| Anomaly | Rows | Handling |
|---|---|---|
| OHLC inconsistency | P0335 USD/JPY 2026-02-04: close 155.7990 < low 155.8150. P0348 USD/JPY 2026-03-30: close 160.2340 > high 160.2310 | kept as supplied; flagged; not corrected |
| Zero volume | 63 FX rows (not reported) + P0420 Tencent 2025-12-24 (flat bar 602.5) | kept; flagged; treat as "not reported", not "no trading" |
| Missing description | 5 news rows | kept; flagged; embed text falls back |
| Boilerplate content | 9 news rows | original kept; excluded from `embed_text` |
| Duplicates | 4 exact news duplicates | kept; flagged |
| Weekend dates | 17 price rows (crypto) | kept; flagged |

## Sparse coverage

See `out/price_coverage_by_ticker.csv`: rows, first/last date, approximate sessions in span, coverage %, median/max gap, rows inside the news window. Coverage runs from **11.4% (MSFT) to 23.0% (BHP.AX)** of approximate sessions, and only 12 price rows fall inside Apr 17–22. **This is a sample of days, not a time series.** It supports "what was X's close on date D" when D is present. It does not support returns, trends, volatility, or "current price"; the system should say when a requested date is absent rather than use the nearest one silently.
