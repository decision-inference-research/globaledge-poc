# Business Context
GlobalEdge Brokerage is a mid-sized retail and institutional brokerage firm operating across 12 countries, serving approximately 180,000 active clients through a network of 400 equity brokers. The firm generates revenue primarily through brokerage commissions and advisory fees on equity, forex, commodity, and crypto trades executed on behalf of clients across NYSE, NASDAQ, LSE, TSE, and ASX markets. Each broker manages an average book of 450 clients, ranging from individual retail investors to small institutional accounts, and handles between 30 and 50 inbound and outbound client interactions per day - covering recommendations, trade confirmations, and portfolio reviews.

The core of a broker's morning workflow is market preparation. Between 7:00 AM and 9:15 AM, brokers are expected to review overnight developments, assess sector movements, and form a view on the stocks most relevant to their client book before the first client call. During this window, 60–80 financial news articles and multiple SEC regulatory filings are typically published. A broker reading at normal pace can meaningfully absorb 15–20 articles in this window - covering roughly 20–30% of available content - before client calls begin. The rest goes unread.

The consequence is a structural intelligence gap at the moment of client contact. Brokers give recommendations grounded in general market knowledge and memory rather than the morning's actual signals. Risk disclosures buried in multi-hundred-page regulatory filings - particularly annual reports - are rarely reviewed before client conversations; compliance checks happen after the fact, not before. When clients challenge a recommendation or ask for sources, brokers frequently cannot respond with specificity, creating both trust erosion and documented compliance exposure. There is no firm-wide standard for how news or filings are reviewed before client calls; brokers rely on personal bookmarks and individually chosen news sites, with no consistency in coverage or depth.

A broker covering 450 clients has no systematic way to know which of their holdings are affected by overnight regulatory filings before their first call.
70–80% of the morning's published market content goes unread by any individual broker, meaning recommendations are regularly made without access to today's signals.
When clients challenge a recommendation, brokers cannot cite sources - exposing the firm to both trust and compliance risk.
Compliance review happens after client interactions, not before, meaning regulatory gaps are caught too late to prevent them.
Senior brokers, already resistant to new tooling, have no incentive to adopt systems that add friction rather than reduce it.

# Objective
This initiative proposes a proof-of-concept for a natural language market intelligence system that enables GlobalEdge brokers to query today's news and regulatory filings in plain English before and during or before client calls - without any technical training or workflow disruption.

The system ingests financial news articles and recent regulatory filings, and makes them queryable through plain-language questions - enabling a broker to ask "which S&P 500 stocks have risk disclosures filed this week?" and receive a sourced, grounded answer
Every response surfaces the underlying source - article title, filing reference, publication date - so brokers can cite evidence to clients with confidence, reducing both compliance exposure and trust erosion.
A successful proof-of-concept will demonstrate that brokers can meaningfully expand their pre-call market coverage within their first week of use - the adoption threshold that prior tooling attempts consistently failed to cross.

# Data Dictionary

File 1: global_news.csv
Data: News articles about global financial markets.
Description: News articles collected from 114 sources, covering topics like stock markets, the Federal Reserve, oil prices, and cryptocurrency.
 

Column	Type	Description
title	Text	Headline of the article
description	Text	Short summary of the article
content	Text	Body text of the article (truncated)
source	Text	Name of the news outlet
url	Text	Link to the original article
published_at	Datetime	Publication date and time (UTC)
query	Text	Search keyword used to find the article
 

File 2: stock_price_details.csv
Data: Daily stock, ETF, FX, commodity, and crypto prices.
Description: Price records for 23 stocks (e.g., AAPL, TSLA, BTC-USD, EURUSD=X, Gold). Each row is stored as a single text sentence containing all fields.
 

File 3: sec_filings_10q.pdf
Description: A 126-page regulatory filing for the quarter ended March 31, 2026. Contains financial statements, management discussion, risk factors, and legal disclosures for Alphabet (parent of Google), Apple, Tesla etcNo Code Track
 

# General Submission Guidelines

You will build a workflow using n8n within the provided lab environment.