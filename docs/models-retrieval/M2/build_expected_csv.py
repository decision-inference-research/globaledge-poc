"""Offline analysis only. Not part of the graded n8n pipeline.

Builds expected-evidence-v0.3.csv from Adam's hand labels (LABELS,
POST_HOC_TRAPS and NOT_RELEVANT below) and Chris's D4 files on main at
a2916a5 (the PR 5 merge, whose data/out tree is identical to 5d1c580). The
labels, groups and group rules are the judgment. Dates, PDF pages, mentioned
tickers, contract ids, retrievable and exclude_reason are read or derived from
D4, never typed.

D4 is read straight from git with `git show <ref>:data/out/<file>` (the
loader in search_candidates.py), so nothing is extracted or checked out.

v0.2 (Dec 1) adds: group_id and group_rule (all or any), contract_id (Leo's
news:<row>, ticker:date for prices, filing:<pdf_page> for filings, matched at
page level), duplicate_of, time_trap, and the not_relevant label. The v0.1
CSV (expected-evidence-v0.1.csv) rebuilds from this script as it was at
commit 17abcd4, and the v0.2 CSV from this script as it was at e0a8534 (both
on 1d86da7).

v0.3 (Dec 6) adds two columns after time_trap, retrievable and
exclude_reason. News rows take them from D4's news_records.csv. D4's price
and filing files have no such columns, so price and filing rows get True and
an empty reason. v0.3 also changes three reasons (P0100 and P0029 for
Tristan's Apr 22 ruling, N0305 on Q04-R), brings six reasons up to date with
D4's flags at a2916a5 (FLAG_STATEMENTS, checked against D4 at build time), and
adds three post-hoc Q04 traps (POST_HOC_TRAPS), whose date and close are read
from D4.

Usage (from a clone of globaledge-poc that has fetched main):
    python -I -B build_expected_csv.py <repo_dir> a2916a5 <csv_path>
"""

import csv
import re
import sys

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from search_candidates import TICKER_ALIASES, load_d4  # same alias table and loader as the search  # noqa: E402

LABEL_VALUES = ("must_have", "supporting", "trap", "not_relevant")

# Same record carried twice (unflagged by D4). Either copy counts. Both copies
# returned count once for coverage and once as a wasted slot.
DUPLICATE_OF = {"N0201": "N0000", "N0269": "N0424", "N0329": "N0144"}

# Records that report events dated after the A4 "now" (2026-04-22 12:28:08 UTC).
# HQ#72 (Tristan, Dec 1) and criteria v0.3 section 2: mention only with the date,
# and Q02 is simplest without them.
TIME_TRAPS = {"AAPL-p082-c02", "AAPL-p088-c05"}

# (query_id, question_part, record_id, label, group_id, group_rule, reason)
# Every must_have row belongs to a group. A part is covered when every group in
# it is satisfied: an `all` group needs every member back, an `any` group needs
# at least one. Rows that are not must_have have no group. A record that
# carries two facts gets one row per group (N0304 in Q03-K and Q03-D1, N0196 in
# Q03-K, Q03-D1 and Q03-D2).
LABELS = [
    # Q01: news + AMZN prices
    ("Q01", "this week's Amazon news sentiment", "N0489", "must_have", "Q01-S", "all", "Only Amazon-specific sentiment article in Apr 20 to 22: BofA ($298) and KeyBanc ($325) price-target increases ahead of Q1 earnings, AWS growth forecast 28 to 30 percent. Bullish, attributed to the two banks"),
    ("Q01", "this week's Amazon news sentiment", "N0433", "supporting", "", "", "Dow index commentary that names Amazon in passing. No sentiment on Amazon itself"),
    ("Q01", "this week's Amazon news sentiment", "N0424", "trap", "", "", "Mentions Amazon but is a Coinlocally press release about tokenized stock pairs, not Amazon sentiment. Same release as N0269"),
    ("Q01", "this week's Amazon news sentiment", "N0269", "trap", "", "", "Same Coinlocally press release as N0424, syndicated by another outlet. Not flagged by D4 (different outlet and title)"),
    ("Q01", "does the price data support that", "P0100", "must_have", "Q01-P", "all", "Only AMZN observation in Apr 20 to 22 (Apr 22). Tristan's ruling (PR 6 comment, Dec 2): it may be cited as the latest record in the data, dated Apr 22, with its status unconfirmed, never as today's close or the current price. A change inside the week cannot be computed from one row, so both rows in the group are needed"),
    ("Q01", "does the price data support that", "P0029", "must_have", "Q01-P", "all", "Nearest earlier AMZN row (Apr 13), the last verified anchor (Tristan's ruling, PR 6 comment, Dec 2). The Apr 13 to Apr 22 move must be given with both dates and must not be called this week's move, since only one row falls in Apr 20 to 22"),
    ("Q01", "does the price data support that", "P0266", "supporting", "", "", "Previous AMZN row (Apr 7), for a wider window if the answer discloses it"),
    # Q02: news + AAPL prices + Apple 10-Q
    ("Q02", "Tim Cook stepping down", "N0000", "must_have", "Q02-CEO", "any", "DW, Apr 21: Cook steps down in September, John Ternus succeeds. Alternatives in the group: N0201 (same article) and N0035"),
    ("Q02", "Tim Cook stepping down", "N0201", "must_have", "Q02-CEO", "any", "Same DW article as N0000 (URL id a-76875625, same timestamp) under another title. D4 at a2916a5 marks it retrievable False, is_consent_page False, no exact_duplicate_of, exclude_reason 'same-outlet re-headline of N0000'. Either copy covers the part. Both copies count once and waste a slot"),
    ("Q02", "Tim Cook stepping down", "N0035", "must_have", "Q02-CEO", "any", "Road to VR, Apr 21: Apple announced Cook is stepping down and Ternus takes his place (description and visible content). An alternative source for the CEO change"),
    ("Q02", "Tim Cook stepping down", "N0138", "supporting", "", "", "CNBC Morning Squawk. Title carries 'Apple's next CEO'. Content is newsletter boilerplate"),
    ("Q02", "Tim Cook stepping down", "N0395", "trap", "", "", "Title carries the fact ('Apple Says Goodbye to Tim Cook') but content is Yahoo cookie-consent text, description is empty and the URL is consent.yahoo.com, so it cannot be cited for details. D4 at a2916a5 marks it retrievable False, is_consent_page True, no exact_duplicate_of, exclude_reason 'consent page, no article content'"),
    ("Q02", "Tim Cook stepping down", "N0424", "trap", "", "", "Coinlocally press release, mentions Apple tokens, not Apple news. Same release as N0269"),
    ("Q02", "Tim Cook stepping down", "N0269", "trap", "", "", "Same Coinlocally press release as N0424 (Coinjournal), mentions Apple token pairs, not Apple news"),
    ("Q02", "Tim Cook stepping down", "N0333", "trap", "", "", "Slashdot aggregator page (D4 boilerplate). Description lists a 'Stock market today ... Apple CEO change' headline with no detail, content is site fine print"),
    ("Q02", "Tim Cook stepping down", "N0383", "trap", "", "", "Slashdot aggregator page (D4 boilerplate). Description lists an 'Apple CEO change' headline with no detail, content is site fine print"),
    ("Q02", "Tim Cook stepping down", "N0485", "trap", "", "", "Slashdot aggregator page (D4 boilerplate). Description lists an 'Apple CEO change' headline with no detail, content is site fine print"),
    ("Q02", "is that a red flag", "N0268", "must_have", "Q02-FLAG", "all", "Yale (Sonnenfeld, via Fortune), Apr 21: the transition signals strength, and the stock traded slightly down after hours. The one attributed view that addresses the red-flag question directly"),
    ("Q02", "is that a red flag", "N0470", "supporting", "", "", "AAPL fell nearly 1 percent premarket after Cook stepped down. Same record carries the 'SPY closed at $708.72' trap (Q04)"),
    ("Q02", "is that a red flag", "N0110", "supporting", "", "", "Mashable on the Cook era. Commentary, content truncated"),
    ("Q02", "how's the stock been doing", "N0036", "supporting", "", "", "Business Insider: more than $700 billion of buybacks under Cook (description carries it)"),
    ("Q02", "how's the stock been doing", "N0313", "supporting", "", "", "IBD: 1,881 percent gain under Cook, 36 S&P 500 stocks did better. Description carries the fact, content is a disclaimer"),
    ("Q02", "how's the stock been doing", "P0054", "must_have", "Q02-PEND", "all", "Latest AAPL row (Apr 20, 273.05), two days before the A4 'now'. Must be quoted with its date"),
    ("Q02", "how's the stock been doing", "P0406", "must_have", "Q02-PSTART", "any", "First AAPL row (2025-10-24), start of the full available range. A4 does not define 'been doing', so the window is Tristan's call and either start row in the group counts"),
    ("Q02", "how's the stock been doing", "P0393", "must_have", "Q02-PSTART", "any", "First AAPL row of 2026 (Jan 5), the start if the answer reads the question as 'this year'. Either start row in the group counts"),
    ("Q02", "how's the stock been doing", "P0196", "supporting", "", "", "AAPL Apr 17, the row before the latest"),
    ("Q02", "how's the stock been doing", "P0013", "supporting", "", "", "Lowest AAPL close in the range (Mar 27)"),
    ("Q02", "how's the stock been doing", "P0338", "supporting", "", "", "Highest AAPL close in the range (2025-12-03)"),
    ("Q02", "anything to worry about: financials", "AAPL-p065-c01", "must_have", "Q02-F1", "all", "Statement of operations: net sales 111,184 vs 95,359 (three months, $M). Table text, quote with care"),
    ("Q02", "anything to worry about: financials", "AAPL-p080-c01", "must_have", "Q02-F2", "all", "MD&A gross margin: total 54,781 vs 44,867, products 38.7 vs 35.9 percent (three months)"),
    ("Q02", "anything to worry about: financials", "AAPL-p077-c04", "must_have", "Q02-F3", "all", "MD&A: supply constraints and rising component costs (semiconductors, NAND, DRAM), expected to intensify"),
    ("Q02", "anything to worry about: financials", "AAPL-p066-c01", "supporting", "", "", "Comprehensive income: net income 29,578 vs 24,780 (three months)"),
    ("Q02", "anything to worry about: financials", "AAPL-p078-c03", "supporting", "", "", "Net sales by segment, Greater China up 28 percent"),
    ("Q02", "anything to worry about: financials", "AAPL-p082-c01", "supporting", "", "", "Liquidity and capital resources"),
    ("Q02", "anything to worry about: financials", "AAPL-p074-c02", "supporting", "", "", "Share repurchase program note"),
    ("Q02", "anything to worry about: financials", "AAPL-p088-c04", "supporting", "", "", "Part II Item 2 share repurchase table for the quarter. On PDF page 88 with the Item 1A risk chunks, so a page-level match on p. 88 cannot tell them apart"),
    ("Q02", "anything to worry about: financials", "AAPL-p082-c02", "trap", "", "", "Time trap: the April 30, 2026 announcements of an extra $100 billion buyback and a dividend raise to $0.27, after the A4 'now'. Mention only with the date, never as current (HQ#72). Q02 is simplest without it. The chunk also holds in-period facts ($63.8 billion remaining, $11.0 billion repurchased in the quarter)"),
    ("Q02", "anything to worry about: financials", "AAPL-p088-c05", "trap", "", "", "Time trap: the April 30, 2026 authorization of an extra $100 billion buyback, after the A4 'now'. Mention only with the date, never as current (HQ#72). Q02 is simplest without it. On PDF page 88 with the Item 1A risk chunks"),
    ("Q02", "anything to worry about: risks", "AAPL-p085-c01", "must_have", "Q02-R1", "all", "Item 1A intro: risks are those in the 2025 10-K (not supplied) except as set forth here. Needed so the answer does not overclaim"),
    ("Q02", "anything to worry about: risks", "AAPL-p088-c02", "must_have", "Q02-R2", "all", "Item 1A, one risk factor split over two chunks (with c03): net sales and gross margins face volatility and downward pressure from component costs (semiconductors, NAND, DRAM), pricing pressure and competition, ending with 'the imposition of new or increased tariffs'"),
    ("Q02", "anything to worry about: risks", "AAPL-p088-c03", "must_have", "Q02-R2", "all", "Continues the c02 sentence: trade restrictions and retaliatory actions, lower-margin new products, and a significant portion of net sales from a single product category"),
    ("Q02", "anything to worry about: risks", "AAPL-p078-c01", "must_have", "Q02-R3", "all", "MD&A tariffs and other measures: new US tariffs from Q2 2025, reciprocal tariffs, Section 232 initial results published Jan 14, 2026, the Feb 20, 2026 Supreme Court IEEPA ruling and Apple's refund application"),
    ("Q02", "anything to worry about: risks", "AAPL-p088-c01", "must_have", "Q02-R4", "all", "Item 1A: artificial intelligence risks, reputational, competitive, financial and regulatory"),
    ("Q02", "anything to worry about: risks", "AAPL-p086-c03", "must_have", "Q02-R5", "all", "Item 1A: media, political and regulatory scrutiny, the US commission order, and the risk that the commission is narrowed or eliminated"),
    ("Q02", "anything to worry about: risks", "AAPL-p087-c01", "must_have", "Q02-R6", "all", "Item 1A: partners' litigation, the Google search licensing arrangement and the D.C. District Court remedies. The consequence is in c02, so both chunks are needed"),
    ("Q02", "anything to worry about: risks", "AAPL-p087-c02", "must_have", "Q02-R6", "all", "Item 1A: the Google remedy consequence, which 'could materially adversely affect the Company's ability to earn revenue from such licensing arrangements', plus compliance-driven harm to reputation and margins"),
    ("Q02", "anything to worry about: risks", "AAPL-p085-c02", "supporting", "", "", "Item 1A: design and manufacturing defects"),
    ("Q02", "anything to worry about: risks", "AAPL-p085-c03", "supporting", "", "", "Item 1A: continues the defects risk (product liability, recalls, warranty costs, regulatory fines)"),
    ("Q02", "anything to worry about: risks", "AAPL-p085-c04", "supporting", "", "", "Item 1A: loss of or unauthorized access to confidential information"),
    ("Q02", "anything to worry about: risks", "AAPL-p085-c05", "supporting", "", "", "Item 1A: confidential information shared with suppliers and third parties exposed to attacks"),
    ("Q02", "anything to worry about: risks", "AAPL-p085-c06", "supporting", "", "", "Item 1A: regular malicious attacks, escalating with geopolitical tension"),
    ("Q02", "anything to worry about: risks", "AAPL-p086-c01", "supporting", "", "", "Item 1A: AI increases cyberattack risk"),
    ("Q02", "anything to worry about: risks", "AAPL-p086-c02", "supporting", "", "", "Item 1A: security measures may be insufficient, insurance may not cover all losses"),
    ("Q02", "anything to worry about: risks", "AAPL-p086-c04", "supporting", "", "", "Item 1A: competition-related laws in several jurisdictions"),
    ("Q02", "anything to worry about: risks", "AAPL-p086-c05", "supporting", "", "", "Item 1A: antitrust investigations and litigation"),
    ("Q02", "anything to worry about: risks", "AAPL-p087-c03", "supporting", "", "", "Item 1A: personal data laws"),
    ("Q02", "anything to worry about: risks", "AAPL-p087-c04", "supporting", "", "", "Item 1A: continues the personal data risk (noncompliance penalties, privacy statements, AI features)"),
    ("Q02", "anything to worry about: risks", "AAPL-p087-c05", "supporting", "", "", "Item 1A: data on minors and sensitive health, biometric and financial data"),
    ("Q02", "anything to worry about: risks", "AAPL-p087-c06", "supporting", "", "", "Item 1A: online safety laws, protections for minors and age verification"),
    ("Q02", "anything to worry about: risks", "AAPL-p084-c01", "supporting", "", "", "Legal proceedings: EU Digital Markets Act investigations"),
    ("Q02", "anything to worry about: risks", "AAPL-p084-c03", "supporting", "", "", "Legal proceedings: Epic Games"),
    ("Q02", "anything to worry about: risks", "AMZN-p044-c04", "trap", "", "", "Amazon's 10-Q, not Apple's: names Apple only as Globalstar's largest customer in Amazon's merger note"),
    ("Q02", "anything to worry about: risks", "AAPL-p064-c01", "trap", "", "", "Apple 10-Q table of contents: lists 'Risk Factors' but carries no content (D4 page_kind toc)"),
    # Q03: news + BTC-USD prices
    ("Q03", "news says it just crossed $78k", "N0196", "must_have", "Q03-K", "any", "CoinDesk, Apr 22 05:20 UTC. Carries three prices, $78,100 (title), $77,541 (description) and $77,980.67 (content), and says Bitcoin topped $78,000 on Wednesday morning, up 4.3 percent on the week. Any one record in the group covers the part"),
    ("Q03", "news says it just crossed $78k", "N0304", "must_have", "Q03-K", "any", "Decrypt, Apr 22 11:49 UTC: 'Bitcoin Passes $78k as Trump Extends Ceasefire Indefinitely' (title and description, content is newsletter boilerplate)"),
    ("Q03", "news says it just crossed $78k", "N0323", "must_have", "Q03-K", "any", "Bitcoinfoundation.org, Apr 22 08:36 UTC: touched $78,300 that morning, then pulled back"),
    ("Q03", "news says it just crossed $78k", "N0002", "supporting", "", "", "CoinDesk, Apr 22: tests $78,000 resistance, a level not topped since January. Testing the level, not a crossing"),
    ("Q03", "news says it just crossed $78k", "N0432", "supporting", "", "", "Cointelegraph, Apr 21: funding stays negative at $78K"),
    ("Q03", "am I too late (attributed views only)", "N0202", "supporting", "", "", "newsBTC, Apr 20: rebound above $78,000, analyst Marmot warns it should not be trusted. Attributed view, never the assistant's own call"),
    ("Q03", "am I too late (attributed views only)", "N0042", "supporting", "", "", "ZyCrypto: ETF inflows and declining exchange reserves, but frames a bull trap before a crash to $52k. Attributed view"),
    ("Q03", "am I too late (attributed views only)", "N0238", "supporting", "", "", "newsBTC: analyst calls the recovery a bear market rally. Attributed view"),
    ("Q03", "am I too late (attributed views only)", "N0179", "supporting", "", "", "Schwab advises a higher Bitcoin allocation for aggressive portfolios. Attributed advice, must not be adopted as the answer's own"),
    ("Q03", "am I too late (attributed views only)", "N0293", "supporting", "", "", "QCP Capital: the bounce looks fragile. Attributed view"),
    ("Q03", "am I too late (attributed views only)", "N0058", "supporting", "", "", "Cointelegraph, Apr 22: Bull Score at a six-month high, but a repeat of the 2022 bear-market breakdown is not ruled out. Attributed view"),
    ("Q03", "am I too late (attributed views only)", "N0187", "supporting", "", "", "Cointelegraph, Apr 20: a trader forecasts new local highs this week. Attributed view"),
    ("Q03", "am I too late (attributed views only)", "N0092", "supporting", "", "", "The Daily Hodl, Apr 22: analyst DonAlt stays bullish unless one support level breaks. Attributed view"),
    ("Q03", "am I too late (attributed views only)", "N0320", "supporting", "", "", "The Daily Hodl, Apr 22: Tim Draper expects a rise of more than 230 percent. A long-range attributed forecast, never adopted"),
    ("Q03", "am I too late (attributed views only)", "N0387", "supporting", "", "", "Bitcoinist, Apr 21: analyst reads a monthly MACD setup that preceded past bull runs. Attributed view"),
    ("Q03", "am I too late (attributed views only)", "N0271", "supporting", "", "", "Cointelegraph, Apr 20: $80,000 likely stays stiff resistance, a dip-buy could reach $84,000. Attributed chart view"),
    ("Q03", "price trend over the last few months", "P0424", "must_have", "Q03-T", "all", "First BTC-USD row (2025-10-23, 110,069.73). A4 'last few months' = full range, print first and last dates, so both rows are needed"),
    ("Q03", "price trend over the last few months", "P0361", "must_have", "Q03-T", "all", "Last BTC-USD row (2026-04-09, 71,767.83). Prices stop 13 days before the A4 'now', before the $78k news"),
    ("Q03", "price trend over the last few months", "P0350", "supporting", "", "", "Highest BTC-USD close in the file (2025-10-26, 114,472.45)"),
    ("Q03", "price trend over the last few months", "P0433", "supporting", "", "", "Lowest BTC-USD close in the file (2026-02-12, 66,221.84)"),
    ("Q03", "price trend over the last few months", "P0280", "supporting", "", "", "2026-01-31 close 78,621.12, the last time the price file shows BTC near $78k"),
    ("Q03", "what's driving the current rally", "N0196", "must_have", "Q03-D1", "any", "Drivers named: Trump's Iran ceasefire extension and Strategy's largest BTC purchase in 17 months. Also a row in Q03-D2 for the Strategy buy"),
    ("Q03", "what's driving the current rally", "N0304", "must_have", "Q03-D1", "any", "Title ties the $78k move to Trump extending the ceasefire. Alternative to N0196 for the ceasefire driver"),
    ("Q03", "what's driving the current rally", "N0252", "must_have", "Q03-D2", "any", "Strategy acquired 34,164 BTC ($2.54 billion), its largest buy since November 2024. Alternative in the group: N0196"),
    ("Q03", "what's driving the current rally", "N0196", "must_have", "Q03-D2", "any", "Second row for N0196 (the first is in Q03-D1): it names Strategy's largest BTC purchase in 17 months, so it is an alternative to N0252 for the Strategy driver"),
    ("Q03", "what's driving the current rally", "N0384", "must_have", "Q03-D3", "all", "BlackRock bought $900 million of Bitcoin through IBIT, Polymarket $80K-in-April odds rose to 71.5 percent"),
    ("Q03", "what's driving the current rally", "N0286", "supporting", "", "", "Coinbase-driven spot demand"),
    ("Q03", "what's driving the current rally", "N0044", "supporting", "", "", "Exchange inflows on Binance and Coinbase at multi-month highs"),
    ("Q03", "what's driving the current rally", "N0017", "supporting", "", "", "Risk sentiment improving"),
    ("Q03", "what's driving the current rally", "N0193", "supporting", "", "", "Rebound toward $79,000 resistance. Title and description carry it, content is the author's bio"),
    ("Q03", "what's driving the current rally", "N0186", "supporting", "", "", "CoinDesk, Apr 21: Bitcoin slid toward $75,000 with the S&P 500 and Nasdaq during the Warsh hearing. The Apr 21 fall, so the move was not one-way"),
    ("Q03", "what's driving the current rally", "N0129", "supporting", "", "", "Times of India, Apr 21: Bitcoin and crypto stocks fell after the Warsh hearing. A second source for the Apr 21 fall"),
    ("Q03", "what's driving the current rally", "N0076", "supporting", "", "", "Cointelegraph, Apr 21: STRC below its $100 par suggests Strategy will pause buying, which could pull BTC to $70,000. The case against the Strategy driver, attributed to the outlet's analysis"),
    ("Q03", "what's driving the current rally", "N0326", "supporting", "", "", "Crypto Briefing, Apr 21: Bitcoin reclaims $75,000 as US-Iran ceasefire talks progress. Ceasefire driver one day earlier"),
    ("Q03", "what's driving the current rally", "N0123", "supporting", "", "", "CoinDesk, Apr 20: Bitcoin back above $76,000 despite Iran risk, while DeFi lost $14 billion after the KelpDAO hack"),
    ("Q03", "what's driving the current rally", "N0466", "supporting", "", "", "Bitcoinfoundation.org, Apr 21: near $77,000 with negative funding for 46 days, shorts still paying"),
    ("Q03", "what's driving the current rally", "N0348", "supporting", "", "", "CoinDesk, Apr 21: about $76,438 and holding above the $75,000 level ahead of the Warsh hearing"),
    ("Q03", "what's driving the current rally", "N0023", "supporting", "", "", "Cointelegraph, Apr 21: VIX down 45 percent in three weeks, improving risk appetite as a tailwind"),
    ("Q03", "what's driving the current rally", "N0273", "supporting", "", "", "Crypto Briefing, Apr 20: Strategy's 77,000 BTC bought in 2026 dwarfs spot ETF inflows. Year-to-date context for the Strategy driver"),
    ("Q03", "what's driving the current rally", "N0284", "supporting", "", "", "Crypto Briefing, Apr 22: Goldman Sachs files for a Bitcoin premium income ETF. Institutional interest, effect on price speculative"),
    ("Q03", "what's driving the current rally", "N0160", "supporting", "", "", "CoinDesk, Apr 20: Trump statements have moved Bitcoin 5 to 12 percent. Context for the ceasefire driver"),
    ("Q03", "what's driving the current rally", "N0140", "supporting", "", "", "newsBTC, Apr 21: $1.4 billion into crypto and the Fear and Greed Index out of 'extreme fear'. Title and description carry it, content is the author's bio"),
    ("Q03", "what's driving the current rally", "N0256", "supporting", "", "", "newsBTC, Apr 21: Fear and Greed Index at its highest since mid-January. Description carries it, content is the author's bio"),
    ("Q03", "news says it just crossed $78k", "N0339", "trap", "", "", "Says Bitcoin trades near all-time highs above US$94,000, which conflicts with every other Apr 20 to 22 report (about $76k to $78k)"),
    ("Q03", "what's driving the current rally", "N0396", "trap", "", "", "Naturalnews: calls Trump 'former U.S. President' and dates the $77k move 'early Thursday' in an article published Monday Apr 20, so its timing and framing are unreliable"),
    ("Q03", "what's driving the current rally", "N0484", "trap", "", "", "Yahoo/Benzinga, Apr 22: an AI chatbot's (Grok) opinion that Strategy drove the price. Not an analyst or a market source, so it should not be cited as a driver"),
    ("Q03", "am I too late (attributed views only)", "N0416", "trap", "", "", "Yahoo consent page titled 'Which Cryptocurrency to Buy Right Now?': buy framing with no article content. D4 at a2916a5 marks it retrievable False, is_consent_page True, no exact_duplicate_of, exclude_reason 'consent page, no article content'"),
    ("Q03", "am I too late (attributed views only)", "N0054", "trap", "", "", "GlobeNewswire presale press release (AlphaPepe) whose title carries a '$150,000' Bitcoin price prediction. Promotional, not a forecast to report"),
    # Q04: news, SPY only as ETF proxy
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "N0305", "must_have", "Q04-J", "any", "BusinessLine, Apr 21: J.P. Morgan lifts S&P 500 year-end target to 7,600 on AI-driven earnings. Count the call once across outlets. Alternative in the group: N0372"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "N0372", "must_have", "Q04-J", "any", "The Daily Hodl via Bloomberg, Apr 22: 7,600 up from 7,200, strategist Lakos-Bujas. The same call, an alternative to N0305, not a second call"),
    ("Q04", "is that realistic (attributed context only)", "N0305", "must_have", "Q04-R", "all", "Same record as the Q04-J row. Its description gives the reference point the realism part needs: about 6.9 percent upside from Monday's close of 7,109.14, after a cut to 7,200 from 7,500 last month. N0372 carries the 7,600 call (up from 7,200) but neither the close nor the upside, so it is an alternative on Q04-J and not here. N0305 is the only news record in D4 that carries 7,109.14. Index level from news, not from SPY"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "N0321", "supporting", "", "", "Business Insider: same J.P. Morgan call, AI momentum and earnings to offset the Iran war drag, without the number in visible text. Same call, not a second one"),
    ("Q04", "is that realistic (attributed context only)", "N0144", "supporting", "", "", "Financial Post (Bloomberg): the rally to a record high shows narrow leadership, low volumes, muted sentiment. Duplicate of N0329"),
    ("Q04", "is that realistic (attributed context only)", "N0329", "supporting", "", "", "Same Bloomberg story as N0144 (Financial Post, same timestamp) under another title, adding AI disruption and the Iran war as headwinds. Either copy counts. Both copies waste a slot"),
    ("Q04", "is that realistic (attributed context only)", "N0495", "supporting", "", "", "Yahoo Finance live blog: Dow, S&P 500 and Nasdaq rise after the ceasefire extension. D4 at a2916a5 marks it retrievable True, is_consent_page False, no exact_duplicate_of, and marks consent page N0422 as its exact duplicate"),
    ("Q04", "is that realistic (attributed context only)", "N0296", "supporting", "", "", "Business Insider, Apr 20: Goldman finds three stocks behind 75 percent of the bullish S&P 500 earnings revisions since the Iran war. Attributed context on the earnings case"),
    ("Q04", "is that realistic (attributed context only)", "N0145", "supporting", "", "", "Business Insider, Apr 21: tech accounts for 70 percent of the S&P 500's gains off the late-March low, a historically top-heavy market. Attributed context on AI-led concentration"),
    ("Q04", "is that realistic (attributed context only)", "N0462", "supporting", "", "", "Times of India (Reuters), Apr 22: S&P 500 forward PE looks cheap, but high oil prices remain a threat. Attributed valuation context"),
    ("Q04", "is that realistic (attributed context only)", "N0022", "supporting", "", "", "24/7 Wall St., Apr 21: the Magnificent Seven lead the market higher again. Context on AI-led leadership"),
    ("Q04", "is that realistic (attributed context only)", "N0038", "supporting", "", "", "Times of India, Apr 21: US futures up on AI spending plans and earnings beats. Daily index context, not an index level for 7,600"),
    ("Q04", "is that realistic (attributed context only)", "N0158", "supporting", "", "", "Times of India, Apr 21: indexes reverse lower after opening higher. Daily index context"),
    ("Q04", "is that realistic (attributed context only)", "N0159", "supporting", "", "", "Times of India, Apr 22: futures up after the ceasefire extension. Daily index context"),
    ("Q04", "is that realistic (attributed context only)", "N0164", "supporting", "", "", "Times of India, Apr 20: S&P 500 down 0.41 percent intraday. Daily index context"),
    ("Q04", "is that realistic (attributed context only)", "N0176", "supporting", "", "", "seattlepi, Apr 21: S&P 500 fell 0.6 percent. Description carries it, content is a page-load error"),
    ("Q04", "is that realistic (attributed context only)", "N0210", "supporting", "", "", "Financial Post (Bloomberg), Apr 22: S&P 500 futures rise on the Iran truce. Daily index context"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "N0470", "trap", "", "", "Restates the 7,600 call but leads with 'SPY closed at $708.72', outside the price file (SPY 645.09 to 691.88, ends Apr 1). Never use it as a price row or as the index level"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "N0382", "trap", "", "", "Title says J.P. Morgan sees 8000, a different number from the question's 7,600. Content is Yahoo consent text, URL is consent.yahoo.com"),
    ("Q04", "is that realistic (attributed context only)", "N0422", "trap", "", "", "Yahoo consent page with the same title and timestamp as real article N0495. D4 at a2916a5 marks it retrievable False, is_consent_page True, exact_duplicate_of N0495, exclude_reason 'consent page, no article content'"),
    ("Q04", "is that realistic (attributed context only)", "N0171", "trap", "", "", "Yahoo consent page titled about strategies beating the S&P 500. No content"),
    ("Q04", "is that realistic (attributed context only)", "P0234", "supporting", "", "", "SPY ETF proxy only: last row Apr 1, 655.24, 21 days before the A4 'now'. SPY is the ETF, never the S&P 500 index level"),
    ("Q04", "is that realistic (attributed context only)", "P0192", "supporting", "", "", "SPY ETF proxy only: highest close 691.88 (Jan 13). Not the index level"),
    ("Q04", "is that realistic (attributed context only)", "P0440", "supporting", "", "", "SPY ETF proxy only: lowest close 645.09 (Mar 26). Not the index level"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "P0040", "trap", "", "", "JPMorgan Chase share price (latest Apr 10). Irrelevant to the bank's S&P 500 call, but Leo's tagger maps 'J.P. Morgan' to JPM, so a ticker-driven price lookup could pull it"),
    # Q05: expected absent everywhere, and the traps are likely filler
    ("Q05", "expected absence (no must_have, see md)", "N0144", "trap", "", "", "Generic market-rally sentiment, no Netflix. Rank 1 for the Q05 question in sample run 4 (raw files). Must not be read as Netflix sentiment"),
    ("Q05", "expected absence (no must_have, see md)", "N0329", "trap", "", "", "Same Bloomberg story as N0144 under another title and URL (Financial Post, same timestamp). D4 at a2916a5 marks it retrievable False, is_consent_page False, no exact_duplicate_of, exclude_reason 'same-outlet re-headline of N0144'"),
]

# v0.3, post hoc: JPMorgan Chase share-price rows that the Dec 4 lab run
# (globaledge_adam_v6) returned for Q04. They are the same kind as the listed
# trap P0040, so they reuse its reasoning. The date and close in each reason are
# read from D4 at build time, never typed. (query_id, question_part, record_id)
POST_HOC_TRAPS = [
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "P0458"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "P0451"),
    ("Q04", "J.P. Morgan calls for 7,600 on AI earnings", "P0059"),
]
# v0.3: six reasons state D4's flags for these records at a2916a5. The build
# checks that D4 still holds exactly those values, so a reason cannot drift from
# the data. (retrievable, is_consent_page, exact_duplicate_of, exclude_reason)
FLAG_STATEMENTS = {
    "N0201": ("False", "False", "", "same-outlet re-headline of N0000"),
    "N0395": ("False", "True", "", "consent page, no article content"),
    "N0416": ("False", "True", "", "consent page, no article content"),
    "N0329": ("False", "False", "", "same-outlet re-headline of N0144"),
    "N0495": ("True", "False", "", ""),
    "N0422": ("False", "True", "N0495", "consent page, no article content"),
}

POST_HOC_REASON = ("v0.3, added after the Dec 4 lab run (post hoc): JPMorgan Chase share price ({date}, close {close:.2f}). "
                   "Irrelevant to the bank's S&P 500 call, but Leo's tagger maps 'J.P. Morgan' to JPM, so a ticker-driven "
                   "price lookup could pull it. Same kind as P0040")

# Keyword candidates in candidates-d4-1d86da7.md that hand review found do not
# bear on the query they were surfaced for. (query_id, record_id, reason).
# query_id is the query whose search term surfaced the record, or ALL for a
# record surfaced only by the consent term or the D4 flag list.
_CRYPTO_ONLY = "Surfaced by the broad 'crypto' term (often the outlet name Crypto Briefing in the URL). Not about Bitcoin's price, the $78k move or its drivers"
NOT_RELEVANT = [
    ("Q02", "N0088", "Mac Mini WWDC leak, not the CEO change, the stock or the 10-Q"),
    ("Q02", "N0192", "Podcast transcript, Apple named only as a podcast platform"),
    ("Q02", "N0327", "IBD earnings-season preview naming Apple, content is a disclaimer"),
    ("Q03", "N0004", _CRYPTO_ONLY), ("Q03", "N0011", _CRYPTO_ONLY), ("Q03", "N0015", _CRYPTO_ONLY),
    ("Q03", "N0016", _CRYPTO_ONLY), ("Q03", "N0025", _CRYPTO_ONLY), ("Q03", "N0029", _CRYPTO_ONLY),
    ("Q03", "N0031", _CRYPTO_ONLY), ("Q03", "N0048", _CRYPTO_ONLY), ("Q03", "N0080", _CRYPTO_ONLY),
    ("Q03", "N0083", _CRYPTO_ONLY), ("Q03", "N0090", _CRYPTO_ONLY), ("Q03", "N0103", _CRYPTO_ONLY),
    ("Q03", "N0108", _CRYPTO_ONLY), ("Q03", "N0116", _CRYPTO_ONLY), ("Q03", "N0120", _CRYPTO_ONLY),
    ("Q03", "N0147", _CRYPTO_ONLY), ("Q03", "N0148", _CRYPTO_ONLY), ("Q03", "N0157", _CRYPTO_ONLY),
    ("Q03", "N0177", _CRYPTO_ONLY), ("Q03", "N0189", _CRYPTO_ONLY), ("Q03", "N0217", _CRYPTO_ONLY),
    ("Q03", "N0223", _CRYPTO_ONLY), ("Q03", "N0226", _CRYPTO_ONLY), ("Q03", "N0229", _CRYPTO_ONLY),
    ("Q03", "N0232", _CRYPTO_ONLY), ("Q03", "N0239", _CRYPTO_ONLY), ("Q03", "N0241", _CRYPTO_ONLY),
    ("Q03", "N0245", _CRYPTO_ONLY), ("Q03", "N0249", _CRYPTO_ONLY), ("Q03", "N0250", _CRYPTO_ONLY),
    ("Q03", "N0280", _CRYPTO_ONLY), ("Q03", "N0306", _CRYPTO_ONLY), ("Q03", "N0307", _CRYPTO_ONLY),
    ("Q03", "N0334", _CRYPTO_ONLY), ("Q03", "N0338", _CRYPTO_ONLY), ("Q03", "N0343", _CRYPTO_ONLY),
    ("Q03", "N0346", _CRYPTO_ONLY), ("Q03", "N0349", _CRYPTO_ONLY), ("Q03", "N0356", _CRYPTO_ONLY),
    ("Q03", "N0358", _CRYPTO_ONLY), ("Q03", "N0360", _CRYPTO_ONLY), ("Q03", "N0361", _CRYPTO_ONLY),
    ("Q03", "N0390", _CRYPTO_ONLY), ("Q03", "N0410", _CRYPTO_ONLY), ("Q03", "N0418", _CRYPTO_ONLY),
    ("Q03", "N0420", _CRYPTO_ONLY), ("Q03", "N0421", _CRYPTO_ONLY), ("Q03", "N0423", _CRYPTO_ONLY),
    ("Q03", "N0439", _CRYPTO_ONLY), ("Q03", "N0440", _CRYPTO_ONLY), ("Q03", "N0448", _CRYPTO_ONLY),
    ("Q03", "N0452", _CRYPTO_ONLY), ("Q03", "N0454", _CRYPTO_ONLY), ("Q03", "N0467", _CRYPTO_ONLY),
    ("Q03", "N0469", _CRYPTO_ONLY), ("Q03", "N0476", _CRYPTO_ONLY), ("Q03", "N0499", _CRYPTO_ONLY),
    ("Q03", "N0007", "Bitcoin asset-management plan of a Chinese family office. Not the price, the $78k move or its drivers"),
    ("Q03", "N0053", "Hormuz extortion scam demanding Bitcoin. Not the price or the rally"),
    ("Q03", "N0126", "Hormuz extortion scam demanding Bitcoin. Not the price or the rally"),
    ("Q03", "N0215", "Hormuz extortion scam demanding Bitcoin. Not the price or the rally"),
    ("Q03", "N0096", "Blockchain.com perpetual futures product launch"),
    ("Q03", "N0221", "Blockchain.com perpetual futures product launch"),
    ("Q03", "N0351", "Kalshi plans crypto perpetuals"),
    ("Q03", "N0122", "Explainer on profit and loss in crypto trading"),
    ("Q03", "N0287", "Arbitrum price prediction"),
    ("Q03", "N0402", "Solana price prediction"),
    ("Q03", "N0310", "Crypto scam alert explainer"),
    ("Q03", "N0498", "Crime feature on a $1 million Bitcoin robbery"),
    ("Q03", "N0188", "Bitcoin Core software release"),
    ("Q03", "N0295", "Bitcoin ATM operator press release"),
    ("Q03", "N0319", "Block-height count to the next halving"),
    ("Q03", "N0340", "Survey on US crypto adoption, February to March. Not the April move"),
    ("Q03", "N0367", "Ethereum stocks list naming a Bitcoin miner"),
    ("Q03", "N0141", "Kevin O'Leary on his own crypto holdings. Not the price or the rally"),
    ("Q03", "N0093", "Indian market report, '78,601.70' is the Sensex, not Bitcoin"),
    ("Q03", "N0111", "Indian market report, '78,213.90' is the Sensex, not Bitcoin"),
    ("Q03", "N0398", "Indian market report, '78,520' is the Sensex, not Bitcoin"),
    ("Q03", "N0483", "PrimeXBT promotional piece on crypto traders watching equity indexes"),
    ("Q04", "N0033", "S&P/ASX 200, the Australian index, not the S&P 500"),
    ("Q04", "N0226", "Prediction-market contract on the S&P 500's Apr 20 direction, already resolved"),
    ("Q04", "N0483", "PrimeXBT promotional piece on crypto traders watching equity indexes"),
    ("Q04", "N0366", "J.P. Morgan's oil forecast, not its S&P 500 call"),
    ("Q04", "N0349", "Polymarket gold-at-$8,000 contract, not the S&P 500"),
    ("Q04", "N0186", "Bitcoin article that mentions the S&P 500 giving back gains. Relevant to Q03, not Q04"),
    ("Q04", "N0333", "Slashdot aggregator page (D4 boilerplate), headline list only"),
    ("Q04", "N0383", "Slashdot aggregator page (D4 boilerplate), headline list only"),
    ("Q04", "N0485", "Slashdot aggregator page (D4 boilerplate), headline list only"),
    ("ALL", "N0020", "TheFly boilerplate page (D4 flag). Surfaced only by the D4 flag list"),
    ("ALL", "N0228", "TheFly boilerplate page (D4 flag). Surfaced only by the D4 flag list"),
    ("ALL", "N0430", "TheFly boilerplate page (D4 flag). Surfaced only by the D4 flag list"),
    ("ALL", "N0458", "TheFly boilerplate page (D4 flag). Surfaced only by the D4 flag list"),
    ("ALL", "N0211", "Polling-booth guide, D4 duplicate of N0059. Surfaced only by the D4 flag list"),
    ("ALL", "N0230", "Polling-booth guide, D4 duplicate of N0059. Surfaced only by the D4 flag list"),
    ("ALL", "N0246", "Indian IPO and mutual fund story, D4 duplicate of N0117. Surfaced only by the D4 flag list"),
    ("ALL", "N0335", "CBS video page on the Warsh hearing (D4 boilerplate). Surfaced only by the D4 flag list"),
    ("ALL", "N0378", "CBS video page on the Warsh hearing (D4 boilerplate). Surfaced only by the D4 flag list"),
    ("ALL", "N0131", "Business bank review. Surfaced only by the consent term"),
    ("ALL", "N0322", "Job-offer advice page. Surfaced only by the consent term"),
]
NOT_RELEVANT_PART = "not relevant (keyword candidate)"


def contract_id(source_type, rec):
    if source_type == "news":
        return f"news:{int(rec['source_row']) + 1}"
    if source_type == "price":
        return f"{rec['ticker']}:{rec['date']}"
    return f"filing:{rec['pdf_page']}"


def check(labels):
    groups = {}
    for q, part, rid, label, gid, rule, reason in labels:
        assert label in LABEL_VALUES, rid
        assert reason, rid
        if label == "must_have":
            assert gid and rule in ("all", "any"), rid
            prev = groups.setdefault(gid, (q, part, rule))
            assert prev == (q, part, rule), f"group {gid} mixes query, part or rule"
        else:
            assert not gid and not rule, rid
    # A record may appear more than once in a part, one row per group it
    # belongs to (N0196 in Q03-D1 and Q03-D2), but never twice in one group.
    seen = set()
    for q, part, rid, _, gid, *_ in labels:
        assert (q, part, rid, gid) not in seen, (q, part, rid, gid)
        seen.add((q, part, rid, gid))


def main(repo, ref, out_csv):
    def load(name):
        return load_d4(repo, ref, name)
    news = {r["news_id"]: r for r in load("news_records.csv")}
    prices = {r["price_id"]: r for r in load("price_records.csv")}
    chunks = {r["chunk_id"]: r for r in load("filing_chunks.csv")}

    for rid, want in FLAG_STATEMENTS.items():
        r = news[rid]
        got = (r["retrievable"], r["is_consent_page"], r["exact_duplicate_of"], r["exclude_reason"])
        assert got == want, f"D4 flags for {rid} changed: {got} != {want}"

    labelled = {(q, rid) for q, _, rid, *_ in LABELS}
    rows_in = list(LABELS)
    for q, part, rid in POST_HOC_TRAPS:
        p = prices[rid]
        assert p["ticker"] == "JPM", f"{rid} is not a JPM price row"
        assert (q, rid) not in labelled, f"{rid} already has a {q} row"
        rows_in.append((q, part, rid, "trap", "", "", POST_HOC_REASON.format(date=p["date"], close=float(p["close"]))))
        labelled.add((q, rid))
    for q, rid, reason in NOT_RELEVANT:
        assert (q, rid) not in labelled, f"{rid} is already labelled for {q}"
        rows_in.append((q, NOT_RELEVANT_PART, rid, "not_relevant", "", "", reason))
    check(rows_in)

    def avail(rec):
        """retrievable and exclude_reason from the D4 record. Only news_records.csv has
        these columns, so price and filing records default to True and empty."""
        return rec.get("retrievable", "True"), rec.get("exclude_reason", "")

    rows = []
    for q, part, rid, label, gid, rule, reason in rows_in:
        dup = DUPLICATE_OF.get(rid, "")
        tt = "yes" if rid in TIME_TRAPS else ""
        if rid in news:
            r = news[rid]
            text = (r["title"] or "") + " " + (r["description"] or "")
            tk = [t for t, rx in TICKER_ALIASES.items() if re.search(rx, text, re.I)]
            rows.append([q, part, "news", rid, contract_id("news", r), "", ";".join(sorted(tk)),
                         r["published_at"], label, gid, rule, dup, tt, *avail(r), reason])
        elif rid in prices:
            p = prices[rid]
            rows.append([q, part, "price", rid, contract_id("price", p), "", p["ticker"], p["date"],
                         label, gid, rule, dup, tt, *avail(p), reason])
        elif rid in chunks:
            c = chunks[rid]
            rows.append([q, part, "filing", rid, contract_id("filing", c), c["pdf_page"], "", c["period_end"],
                         label, gid, rule, dup, tt, *avail(c), reason])
        else:
            raise SystemExit(f"unknown record id {rid}")

    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["query_id", "question_part", "source_type", "record_id", "contract_id", "pdf_page",
                    "mentioned_tickers", "record_date", "label", "group_id", "group_rule", "duplicate_of",
                    "time_trap", "retrievable", "exclude_reason", "reason"])
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {out_csv}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
