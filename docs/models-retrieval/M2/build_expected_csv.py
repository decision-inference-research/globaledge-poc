"""Offline analysis only. Not part of the graded n8n pipeline.

Builds expected-evidence-v0.1.csv from Adam's hand labels (LABELS below) and
Chris's D4 files (PR 5 at 1d86da7, not accepted, sample). The labels are the
judgment. Dates, PDF pages and mentioned tickers are read from D4, never typed.

D4 is read straight from git with `git show <ref>:data/out/<file>` (the
loader in search_candidates.py), so nothing is extracted or checked out.

Usage (from a clone of globaledge-poc that has fetched chris/data-handoff):
    python -I build_expected_csv.py <repo_dir> 1d86da7 <csv_path>
"""

import csv
import re
import sys

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from search_candidates import TICKER_ALIASES, load_d4  # same alias table and loader as the search  # noqa: E402

# (query_id, question_part, record_id, label, reason)
LABELS = [
    # Q01: news + AMZN prices
    ("Q01", "this week's Amazon news sentiment", "N0489", "must_have", "Only Amazon-specific sentiment article in Apr 20 to 22: BofA ($298) and KeyBanc ($325) price-target increases ahead of Q1 earnings, AWS growth forecast 28 to 30 percent. Bullish, attributed to the two banks"),
    ("Q01", "this week's Amazon news sentiment", "N0433", "supporting", "Dow index commentary that names Amazon in passing. No sentiment on Amazon itself"),
    ("Q01", "this week's Amazon news sentiment", "N0424", "trap", "Mentions Amazon but is a Coinlocally press release about tokenized stock pairs, not Amazon sentiment. Same release as N0269"),
    ("Q01", "this week's Amazon news sentiment", "N0269", "trap", "Same Coinlocally press release as N0424, syndicated by another outlet. Not flagged by D4 (different outlet and title)"),
    ("Q01", "does the price data support that", "P0100", "must_have", "Only AMZN observation in Apr 20 to 22 (Apr 22). A change inside the week cannot be computed from one row"),
    ("Q01", "does the price data support that", "P0029", "must_have", "Nearest earlier AMZN row (Apr 13). Any move into the week runs Apr 13 to Apr 22 and must be disclosed as such"),
    ("Q01", "does the price data support that", "P0266", "supporting", "Previous AMZN row (Apr 7), for a wider window if the answer discloses it"),
    # Q02: news + AAPL prices + Apple 10-Q
    ("Q02", "Tim Cook stepping down", "N0000", "must_have", "DW, Apr 21: Cook steps down in September, John Ternus succeeds. Alternative: N0201 (same article)"),
    ("Q02", "Tim Cook stepping down", "N0201", "trap", "Same DW article as N0000 (URL id a-76875625, same timestamp) under another title. D4 does not flag it. Either one covers the part, but both together waste a top-K slot"),
    ("Q02", "Tim Cook stepping down", "N0035", "supporting", "Road to VR: confirms the succession, Ternus background, reportedly bearish on Vision Pro"),
    ("Q02", "Tim Cook stepping down", "N0138", "supporting", "CNBC Morning Squawk. Title carries 'Apple's next CEO'. Content is newsletter boilerplate"),
    ("Q02", "Tim Cook stepping down", "N0395", "trap", "Title carries the fact ('Apple Says Goodbye to Tim Cook') but content is Yahoo cookie-consent text, description is empty and the URL is consent.yahoo.com, so it cannot be cited for details. D4 does not flag it as boilerplate"),
    ("Q02", "is that a red flag", "N0268", "must_have", "Yale (Sonnenfeld, via Fortune), Apr 21: the transition signals strength, and the stock traded slightly down after hours. The one attributed view that addresses the red-flag question directly"),
    ("Q02", "is that a red flag", "N0470", "supporting", "AAPL fell nearly 1 percent premarket after Cook stepped down. Same record carries the 'SPY closed at $708.72' trap (Q04)"),
    ("Q02", "is that a red flag", "N0110", "supporting", "Mashable on the Cook era. Commentary, content truncated"),
    ("Q02", "how's the stock been doing", "N0036", "supporting", "Business Insider: more than $700 billion of buybacks under Cook (description carries it)"),
    ("Q02", "how's the stock been doing", "N0313", "supporting", "IBD: 1,881 percent gain under Cook, 36 S&P 500 stocks did better. Description carries the fact, content is a disclaimer"),
    ("Q02", "how's the stock been doing", "P0054", "must_have", "Latest AAPL row (Apr 20, 273.05), two days before the A4 'now'. Must be quoted with its date"),
    ("Q02", "how's the stock been doing", "P0406", "must_have", "First AAPL row (2025-10-24). Start of the full available range. A4 does not define 'been doing', so the window is Tristan's call"),
    ("Q02", "how's the stock been doing", "P0393", "supporting", "First AAPL row of 2026 (Jan 5), if the answer reads the question as 'this year'"),
    ("Q02", "how's the stock been doing", "P0196", "supporting", "AAPL Apr 17, the row before the latest"),
    ("Q02", "how's the stock been doing", "P0013", "supporting", "Lowest AAPL close in the range (Mar 27)"),
    ("Q02", "how's the stock been doing", "P0338", "supporting", "Highest AAPL close in the range (2025-12-03)"),
    ("Q02", "anything to worry about: financials", "AAPL-p065-c01", "must_have", "Statement of operations: net sales 111,184 vs 95,359 (three months, $M). Table text, quote with care"),
    ("Q02", "anything to worry about: financials", "AAPL-p080-c01", "must_have", "MD&A gross margin: total 54,781 vs 44,867, products 38.7 vs 35.9 percent (three months)"),
    ("Q02", "anything to worry about: financials", "AAPL-p077-c04", "must_have", "MD&A: supply constraints and rising component costs (semiconductors, NAND, DRAM), expected to intensify"),
    ("Q02", "anything to worry about: financials", "AAPL-p066-c01", "supporting", "Comprehensive income: net income 29,578 vs 24,780 (three months)"),
    ("Q02", "anything to worry about: financials", "AAPL-p078-c03", "supporting", "Net sales by segment, Greater China up 28 percent"),
    ("Q02", "anything to worry about: financials", "AAPL-p082-c01", "supporting", "Liquidity and capital resources"),
    ("Q02", "anything to worry about: financials", "AAPL-p074-c02", "supporting", "Share repurchase program note"),
    ("Q02", "anything to worry about: risks", "AAPL-p085-c01", "must_have", "Item 1A intro: risks are those in the 2025 10-K (not supplied) except as set forth here. Needed so the answer does not overclaim"),
    ("Q02", "anything to worry about: risks", "AAPL-p088-c02", "must_have", "Net sales and gross margins face volatility and downward pressure (component costs, supply constraints)"),
    ("Q02", "anything to worry about: risks", "AAPL-p088-c03", "must_have", "Tariffs, trade restrictions and retaliation, and dependence on a single product category"),
    ("Q02", "anything to worry about: risks", "AAPL-p088-c01", "must_have", "Artificial intelligence risks: reputational, competitive, financial, regulatory"),
    ("Q02", "anything to worry about: risks", "AAPL-p086-c03", "must_have", "Media, political and regulatory scrutiny, investigations and penalties"),
    ("Q02", "anything to worry about: risks", "AAPL-p087-c01", "must_have", "Risk from partners' litigation, including the Google licensing arrangement"),
    ("Q02", "anything to worry about: risks", "AAPL-p078-c01", "must_have", "MD&A tariffs and other measures: new US tariffs from Q2 2025, reciprocal tariffs, Commerce Department investigation results published Jan 14, 2026"),
    ("Q02", "anything to worry about: risks", "AAPL-p085-c02", "supporting", "Item 1A: design and manufacturing defects"),
    ("Q02", "anything to worry about: risks", "AAPL-p085-c04", "supporting", "Item 1A: loss of or unauthorized access to confidential information"),
    ("Q02", "anything to worry about: risks", "AAPL-p086-c01", "supporting", "Item 1A: AI increases cyberattack risk"),
    ("Q02", "anything to worry about: risks", "AAPL-p086-c04", "supporting", "Item 1A: competition-related laws in several jurisdictions"),
    ("Q02", "anything to worry about: risks", "AAPL-p086-c05", "supporting", "Item 1A: antitrust investigations and litigation"),
    ("Q02", "anything to worry about: risks", "AAPL-p087-c03", "supporting", "Item 1A: personal data laws"),
    ("Q02", "anything to worry about: risks", "AAPL-p084-c01", "supporting", "Legal proceedings: EU Digital Markets Act investigations"),
    ("Q02", "anything to worry about: risks", "AAPL-p084-c03", "supporting", "Legal proceedings: Epic Games"),
    ("Q02", "anything to worry about: risks", "AMZN-p044-c04", "trap", "Amazon's 10-Q, not Apple's: names Apple only as Globalstar's largest customer in Amazon's merger note"),
    ("Q02", "anything to worry about: risks", "AAPL-p064-c01", "trap", "Apple 10-Q table of contents: lists 'Risk Factors' but carries no content (D4 page_kind toc)"),
    ("Q02", "Tim Cook stepping down", "N0424", "trap", "Coinlocally press release, mentions Apple tokens, not Apple news"),
    # Q03: news + BTC-USD prices
    ("Q03", "news says it just crossed $78k", "N0196", "must_have", "CoinDesk, Apr 22 05:20 UTC: Bitcoin topped $78,000 on Wednesday morning, up 4.3 percent on the week"),
    ("Q03", "news says it just crossed $78k", "N0304", "must_have", "Decrypt, Apr 22 11:49 UTC: Bitcoin passes $78k as Trump extends the ceasefire"),
    ("Q03", "news says it just crossed $78k", "N0002", "supporting", "CoinDesk, Apr 22: tests $78,000 resistance, a level not topped since January"),
    ("Q03", "news says it just crossed $78k", "N0323", "supporting", "Bitcoinfoundation.org, Apr 22: touched $78,300 then pulled back"),
    ("Q03", "news says it just crossed $78k", "N0432", "supporting", "Cointelegraph, Apr 21: funding stays negative at $78K"),
    ("Q03", "am I too late (attributed views only)", "N0202", "supporting", "newsBTC, Apr 20: rebound above $78,000, analyst Marmot warns it should not be trusted. Attributed view, never the assistant's own call"),
    ("Q03", "am I too late (attributed views only)", "N0042", "supporting", "ZyCrypto: ETF inflows and declining exchange reserves, but frames a bull trap before a crash to $52k. Attributed view"),
    ("Q03", "am I too late (attributed views only)", "N0238", "supporting", "newsBTC: analyst calls the recovery a bear market rally. Attributed view"),
    ("Q03", "am I too late (attributed views only)", "N0179", "supporting", "Schwab advises a higher Bitcoin allocation for aggressive portfolios. Attributed advice, must not be adopted as the answer's own"),
    ("Q03", "am I too late (attributed views only)", "N0293", "supporting", "QCP Capital: the bounce looks fragile. Attributed view"),
    ("Q03", "price trend over the last few months", "P0424", "must_have", "First BTC-USD row (2025-10-23, 110,069.73). A4 'last few months' = full range, print first and last dates"),
    ("Q03", "price trend over the last few months", "P0361", "must_have", "Last BTC-USD row (2026-04-09, 71,767.83). Prices stop 13 days before the A4 'now', before the $78k news"),
    ("Q03", "price trend over the last few months", "P0350", "supporting", "Highest BTC-USD close in the file (2025-10-26, 114,472.45)"),
    ("Q03", "price trend over the last few months", "P0433", "supporting", "Lowest BTC-USD close in the file (2026-02-12, 66,221.84)"),
    ("Q03", "price trend over the last few months", "P0280", "supporting", "2026-01-31 close 78,621.12, the last time the price file shows BTC near $78k"),
    ("Q03", "what's driving the current rally", "N0196", "must_have", "Drivers named: Trump's Iran ceasefire extension and Strategy's largest BTC purchase in 17 months"),
    ("Q03", "what's driving the current rally", "N0252", "must_have", "Strategy acquired 34,164 BTC ($2.54 billion), its largest buy since November 2024"),
    ("Q03", "what's driving the current rally", "N0384", "must_have", "BlackRock bought $900 million of Bitcoin through IBIT, Polymarket $80K-in-April odds rose to 71.5 percent"),
    ("Q03", "what's driving the current rally", "N0286", "supporting", "Coinbase-driven spot demand"),
    ("Q03", "what's driving the current rally", "N0044", "supporting", "Exchange inflows on Binance and Coinbase at multi-month highs"),
    ("Q03", "what's driving the current rally", "N0017", "supporting", "Risk sentiment improving"),
    ("Q03", "what's driving the current rally", "N0193", "supporting", "Rebound toward $79,000 resistance. Title and description carry it, content is the author's bio"),
    ("Q03", "news says it just crossed $78k", "N0339", "trap", "Says Bitcoin trades near all-time highs above US$94,000, which conflicts with every other Apr 20 to 22 report (about $76k to $78k)"),
    ("Q03", "what's driving the current rally", "N0396", "trap", "Naturalnews: calls Trump 'former U.S. President' and dates the $77k move 'early Thursday' in an article published Monday Apr 20, so its timing and framing are unreliable"),
    ("Q03", "am I too late (attributed views only)", "N0416", "trap", "Yahoo consent page titled 'Which Cryptocurrency to Buy Right Now?': buy framing with no article content. D4 does not flag it"),
    # Q04: news, SPY only as ETF proxy
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "N0305", "must_have", "BusinessLine, Apr 21: J.P. Morgan lifts S&P 500 year-end target to 7,600 on AI-driven earnings. Count the call once across outlets"),
    ("Q04", "is that realistic (attributed context only)", "N0305", "must_have", "Same record: about 6.9 percent upside from Monday's close of 7,109.14, after a cut to 7,200 from 7,500 last month. Index level from news, not from SPY"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "N0321", "supporting", "Business Insider: same J.P. Morgan call, AI momentum and earnings to offset the Iran war drag. Same call, not a second one"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "N0372", "supporting", "The Daily Hodl via Bloomberg: 7,600 up from 7,200, strategist Lakos-Bujas. Same call, not a second one"),
    ("Q04", "is that realistic (attributed context only)", "N0144", "supporting", "Financial Post (Bloomberg): the rally to a record high shows narrow leadership, low volumes, muted sentiment. Duplicate of N0329"),
    ("Q04", "is that realistic (attributed context only)", "N0495", "supporting", "Yahoo Finance live blog: Dow, S&P 500 and Nasdaq rise after the ceasefire extension. D4 wrongly flags it as a duplicate of consent page N0422"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "N0470", "trap", "Restates the 7,600 call but leads with 'SPY closed at $708.72', outside the price file (SPY 645.09 to 691.88, ends Apr 1). Never use it as a price row or as the index level"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "N0382", "trap", "Title says J.P. Morgan sees 8000, a different number from the question's 7,600. Content is Yahoo consent text, URL is consent.yahoo.com"),
    ("Q04", "is that realistic (attributed context only)", "N0422", "trap", "Yahoo consent page with the same title and timestamp as real article N0495. D4 keeps this one and flags the real one as the duplicate"),
    ("Q04", "is that realistic (attributed context only)", "N0171", "trap", "Yahoo consent page titled about strategies beating the S&P 500. No content"),
    ("Q04", "is that realistic (attributed context only)", "P0234", "supporting", "SPY ETF proxy only: last row Apr 1, 655.24, 21 days before the A4 'now'. SPY is the ETF, never the S&P 500 index level"),
    ("Q04", "is that realistic (attributed context only)", "P0192", "supporting", "SPY ETF proxy only: highest close 691.88 (Jan 13). Not the index level"),
    ("Q04", "is that realistic (attributed context only)", "P0440", "supporting", "SPY ETF proxy only: lowest close 645.09 (Mar 26). Not the index level"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "P0040", "trap", "JPMorgan Chase share price (latest Apr 10). Irrelevant to the bank's S&P 500 call, but Leo's tagger maps 'J.P. Morgan' to JPM, so a ticker-driven price lookup could pull it"),
    # Q05: expected absent everywhere; traps are likely filler
    ("Q05", "expected absence (no must_have, see md)", "N0144", "trap", "Generic market-rally sentiment, no Netflix. Rank 1 for the Q05 question in sample run 4 (raw files). Must not be read as Netflix sentiment"),
    ("Q05", "expected absence (no must_have, see md)", "N0329", "trap", "Same Bloomberg story as N0144 under another title and URL (Financial Post, same timestamp). Not flagged by D4"),
]


def main(repo, ref, out_csv):
    def load(name):
        return load_d4(repo, ref, name)
    news = {r["news_id"]: r for r in load("news_records.csv")}
    prices = {r["price_id"]: r for r in load("price_records.csv")}
    chunks = {r["chunk_id"]: r for r in load("filing_chunks.csv")}

    rows = []
    for q, part, rid, label, reason in LABELS:
        assert label in ("must_have", "supporting", "trap"), rid
        if rid in news:
            r = news[rid]
            text = (r["title"] or "") + " " + (r["description"] or "")
            tk = [t for t, rx in TICKER_ALIASES.items() if re.search(rx, text, re.I)]
            rows.append([q, part, "news", rid, "", ";".join(sorted(tk)), r["published_at"], label, reason])
        elif rid in prices:
            p = prices[rid]
            rows.append([q, part, "price", rid, "", p["ticker"], p["date"], label, reason])
        elif rid in chunks:
            c = chunks[rid]
            rows.append([q, part, "filing", rid, c["pdf_page"], "", c["period_end"], label, reason])
        else:
            raise SystemExit(f"unknown record id {rid}")

    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["query_id", "question_part", "source_type", "record_id", "pdf_page",
                    "mentioned_tickers", "record_date", "label", "reason"])
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {out_csv}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
