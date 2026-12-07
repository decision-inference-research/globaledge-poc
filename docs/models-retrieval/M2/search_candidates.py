"""Offline analysis only. Not part of the graded n8n pipeline.

Lists candidate evidence records for Q01 to Q05 from Chris's D4 output files,
using stated keyword searches, and writes every search term with its hit count
per file. v0.3 runs on main at a2916a5 (the PR 5 merge, D4 merged), whose
data/out tree is identical to 5d1c580. v0.1 and v0.2 ran on 1d86da7.

Read-only: it reads the three D4 CSVs (plus filing_pages.csv for the Netflix
check) straight from git with `git show <ref>:data/out/<file>`, so nothing is
extracted or checked out, and writes one Markdown report. It never edits the
data or the repo.

Usage (from a clone of globaledge-poc that has fetched main):
    python -I -B search_candidates.py <repo_dir> a2916a5 <report_path>

v0.2 (Dec 1): the report now also carries the full Q05 refusal check (news
including the `query` column, the two raw source CSVs read with
`git show <ref>:data/source/<file>`, and the paraphrase terms) and the Bitcoin
count by whole word, so section 3 and finding 6 of expected-evidence-v0.2.md
rebuild from this script alone. Everything the v0.1 report printed is printed
the same way. The v0.1 report (candidates-d4-1d86da7.md) rebuilds from this
script as it was at commit 17abcd4, and the v0.2 report
(candidates-d4-1d86da7-v0.2.md) from this script as it was at e0a8534.

v0.3 (Dec 6): one code change, the report's first line, which now names the
ref as the PR 5 merge (MERGED_REFS) instead of "PR 5 at <ref>, not accepted".
Everything else the v0.2 report printed is printed the same way.

Keyword search misses paraphrased mentions. The output is a candidate list for
hand review, not ground truth.
"""

import csv
import io
import re
import subprocess
import sys
from datetime import datetime, timezone

NOW = datetime(2026, 4, 22, 12, 28, 8, tzinfo=timezone.utc)      # A4 "now" (HQ#72, criteria v0.3 section 2)
WEEK_START = datetime(2026, 4, 20, tzinfo=timezone.utc)          # "this week" = Mon Apr 20 to now
YEAR_START = "2026-01-01"                                        # "this year"

# Leo's architecture v1.8 section 3.4 aliases, applied the way his news tagger
# applies them (title + description). S&P 500 maps to SPY in his table as a tag
# only. SPY is the ETF, never the index level.
TICKER_ALIASES = {
    "AAPL": r"\bAAPL\b|\bApple\b|\bTim Cook\b|\bJohn Ternus\b",
    "AMZN": r"\bAMZN\b|\bAmazon\b|\bAWS\b",
    "GOOGL": r"\bGOOGL?\b|\bAlphabet\b|\bGoogle\b",
    "TSLA": r"\bTSLA\b|\bTesla\b",
    "MSFT": r"\bMSFT\b|\bMicrosoft\b",
    "JPM": r"\bJPM\b|\bJPMorgan\b|\bJ\.\s?P\.\s?Morgan\b",
    "SAP": r"\bSAP\b",
    "0700.HK": r"\bTencent\b",
    "7203.T": r"\bToyota\b",
    "9984.T": r"\bSoftBank\b",
    "AZN.L": r"\bAstraZeneca\b",
    "BHP.AX": r"\bBHP\b",
    "SHEL.L": r"\bShell\b",
    "SPY": r"\bSPY\b|\bS&P\s?500\b",
    "QQQ": r"\bQQQ\b|\bNasdaq[- ]100\b",
    "BTC-USD": r"\bBTC\b|\bBitcoin\b",
    "ETH-USD": r"\bETH\b|\bEthereum\b",
    "CL=F": r"\bcrude oil\b|\bWTI\b",
    "GC=F": r"\bgold\b",
    "SI=F": r"\bsilver\b",
    "EURUSD=X": r"\bEUR/USD\b",
    "GBPUSD=X": r"\bGBP/USD\b",
    "USDJPY=X": r"\bUSD/JPY\b",
}

# Every search term used. Case-insensitive regex over the named fields.
NEWS_TERMS = {
    "Q01 amazon":        r"\bamazon\b|\bamzn\b|\baws\b",
    "Q02 apple":         r"\bapple\b|\baapl\b",
    "Q02 tim cook":      r"\btim cook\b",
    "Q02 ternus":        r"\bternus\b",
    "Q02 apple+ceo":     r"(?=.*\bapple\b)(?=.*\b(ceo|chief executive|steps? down|stepping down|succeed)\b)",
    "Q03 bitcoin":       r"\bbitcoin\b|\bbtc\b",
    "Q03 78k":           r"\$?78,000|\$?78k\b|\$78\b|78,\d{3}",
    "Q03 crypto":        r"\bcrypto",
    "Q04 jp morgan":     r"\bj\.?\s?p\.?\s?morgan\b|\bjpmorgan\b",
    "Q04 7600":          r"\b7,600\b|\b7600\b",
    "Q04 8000":          r"\b8,000\b|\b8000\b",
    "Q04 s&p 500":       r"\bs&p\s?500\b|\bs&p\b",
    "Q04 spy":           r"\bspy\b",
    "Q04 708.72":        r"708\.72",
    "Q05 netflix":       r"\bnetflix\b|\bnflx\b",
    "junk consent":      r"cookie|consent|iab|transparency (and|&) consent",
}
NEWS_FIELDS = ("title", "description", "content", "url")

FILING_TERMS = {
    "Q05 netflix":               r"\bnetflix\b|\bnflx\b",
    "Q02 risk factors":          r"\brisk factors?\b",
    "Q02 artificial intelligence": r"\bartificial intelligence\b|\bAI\b",
    "Q02 share repurchase":      r"\brepurchase",
    "Q02 net sales":             r"\bnet sales\b",
}

PRICE_TERMS = {
    "Q05 netflix (ticker, name, sentence)": r"\bnetflix\b|\bnflx\b",
}


D4_DIR = "data/out"
MERGED_REFS = {"a2916a5"}   # main at the PR 5 merge, where D4 is merged
SOURCE_DIR = "data/source"

# Q05 refusal check (v0.2): every field and file searched, so the refusal_check
# record rebuilds from this script.
NETFLIX = r"\bnetflix\b|\bnflx\b"
NEWS_FIELDS_WITH_QUERY = NEWS_FIELDS + ("query",)
PARAPHRASES = {"hastings": r"\bhastings\b", "sarandos": r"\bsarandos\b", "streaming": r"\bstreaming\b"}
RAW_FILES = ("global_news.csv", "stock_price_details.csv")
BITCOIN_WORD = NEWS_TERMS["Q03 bitcoin"]       # whole word, the method used for every count


def git_show(repo, ref, path):
    return subprocess.run(["git", "-C", repo, "show", f"{ref}:{path}"],
                          capture_output=True, check=True).stdout


def load_d4(repo, ref, name):
    """Read one D4 CSV from git at <ref>, read-only."""
    raw = git_show(repo, ref, f"{D4_DIR}/{name}")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")))


def q05_refusal_check(repo, ref, news, prices, chunks, pages, page_text_field):
    """Rows for the Q05 refusal_check table: file, fields, terms, hits."""
    rows = []
    h = hits(news, NETFLIX, NEWS_FIELDS_WITH_QUERY)
    rows.append(("data/out/news_records.csv", ", ".join(NEWS_FIELDS_WITH_QUERY), "netflix, nflx", str(len(h))))
    h = hits(prices, NETFLIX, ("ticker", "name", "raw_sentence"))
    exact = [p for p in prices if p["ticker"].upper() == "NFLX"]
    rows.append(("data/out/price_records.csv", "ticker (exact NFLX), name, raw_sentence", "netflix, nflx",
                 f"{len(h)} (exact ticker {len(exact)}, {len({p['ticker'] for p in prices})} distinct tickers)"))
    h = hits(chunks, NETFLIX, ("text", "section"))
    rows.append(("data/out/filing_chunks.csv", "text, section", "netflix, nflx", str(len(h))))
    h = hits(pages, NETFLIX, (page_text_field,))
    rows.append(("data/out/filing_pages.csv", f"{page_text_field} (all {len(pages)} pages)", "netflix, nflx", str(len(h))))
    for name in RAW_FILES:
        text = git_show(repo, ref, f"{SOURCE_DIR}/{name}").decode("utf-8", errors="replace")
        n = len([ln for ln in text.splitlines() if re.search(NETFLIX, ln, re.I)])
        rows.append((f"data/source/{name} (raw)", "whole file, lines matching", "netflix, nflx", str(n)))
    for term, rx in PARAPHRASES.items():
        hn = hits(news, rx, NEWS_FIELDS_WITH_QUERY)
        hf = hits(chunks, rx, ("text", "section"))
        ids = ", ".join(r["news_id"] for r in hn)
        rows.append(("data/out/news_records.csv and filing_chunks.csv", "as above", f"paraphrase: {term}",
                     f"{len(hn)} news{(' (' + ids + ')') if ids else ''}, {len(hf)} filings"))
    return rows


def hits(rows, pattern, fields):
    rx = re.compile(pattern, re.I | re.S)
    return [r for r in rows if rx.search(" ".join(r.get(k) or "" for k in fields))]


def tickers_in(text):
    return sorted(t for t, rx in TICKER_ALIASES.items() if re.search(rx, text or "", re.I))


def ts(r):
    return datetime.fromisoformat(r["published_at"].replace("Z", "+00:00"))


def news_line(r):
    flags = []
    if r["content_is_boilerplate"] == "True":
        flags.append("BOILERPLATE")
    if r["exact_duplicate_of"]:
        flags.append("dup_of=" + r["exact_duplicate_of"])
    if r["title_shared_with_n"] not in ("0", ""):
        flags.append("title_shared=" + r["title_shared_with_n"])
    when = ts(r)
    window = "in_week" if WEEK_START <= when <= NOW else ("after_now" if when > NOW else "before_week")
    tk = tickers_in((r["title"] or "") + " " + (r["description"] or ""))
    return (f"| {r['news_id']} | news:{int(r['source_row']) + 1} | {r['published_at']} | {window} | "
            f"{r['source']} | {(r['title'] or '')[:110]} | {','.join(tk)} | {' '.join(flags)} |")


def main(repo, ref, report):
    news = load_d4(repo, ref, "news_records.csv")
    prices = load_d4(repo, ref, "price_records.csv")
    chunks = load_d4(repo, ref, "filing_chunks.csv")
    pages = load_d4(repo, ref, "filing_pages.csv")
    page_text_field = "text_layout" if "text_layout" in pages[0] else list(pages[0].keys())[-1]

    source = (f"merged in PR 5, main at {ref}" if ref in MERGED_REFS else f"PR 5 at {ref}")
    out = [f"# Candidate records, D4 ({source}), sample",
           "",
           "Generated by `search_candidates.py` (offline analysis, read-only). Keyword search, so paraphrased mentions are missed.",
           f"A4 window (criteria v0.3 section 2, HQ#72): this week = {WEEK_START.isoformat()} to {NOW.isoformat()}.",
           "",
           "## Search terms and hit counts",
           "",
           "| File | Term label | Regex (case-insensitive) | Fields | Hits |",
           "| --- | --- | --- | --- | --- |"]
    news_hits = {}
    for label, rx in NEWS_TERMS.items():
        h = hits(news, rx, NEWS_FIELDS)
        news_hits[label] = h
        out.append(f"| news_records.csv | {label} | `{rx}` | {', '.join(NEWS_FIELDS)} | {len(h)} |")
    for label, rx in PRICE_TERMS.items():
        h = hits(prices, rx, ("ticker", "name", "raw_sentence"))
        out.append(f"| price_records.csv | {label} | `{rx}` | ticker, name, raw_sentence | {len(h)} |")
    for label, rx in FILING_TERMS.items():
        h = hits(chunks, rx, ("text", "section"))
        aapl = [c for c in h if c["ticker"] == "AAPL"]
        out.append(f"| filing_chunks.csv | {label} | `{rx}` | text, section | {len(h)} (AAPL {len(aapl)}) |")
    nf_pages = hits(pages, FILING_TERMS["Q05 netflix"], (page_text_field,))
    out.append(f"| filing_pages.csv | Q05 netflix (full page text) | `{FILING_TERMS['Q05 netflix']}` | {page_text_field} | {len(nf_pages)} |")
    nf_tick = [p for p in prices if p["ticker"].upper() == "NFLX"]
    out.append(f"| price_records.csv | Q05 ticker == NFLX | exact match | ticker | {len(nf_tick)} |")
    out.append(f"| price_records.csv | distinct tickers | | ticker | {len({p['ticker'] for p in prices})} |")

    out += ["", "## Q05 refusal check (v0.2, every field and file searched)", "",
            "| File | Fields | Terms | Hits |", "| --- | --- | --- | --- |"]
    out += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in
            q05_refusal_check(repo, ref, news, prices, chunks, pages, page_text_field)]

    out += ["", "## Bitcoin count (v0.2, whole word, one method)", "",
            f"Regex `{BITCOIN_WORD}`, case-insensitive, counted in records.", "",
            "| Fields | Records |", "| --- | --- |",
            f"| {', '.join(NEWS_FIELDS)} | {len(hits(news, BITCOIN_WORD, NEWS_FIELDS))} |",
            f"| {', '.join(NEWS_FIELDS_WITH_QUERY)} | {len(hits(news, BITCOIN_WORD, NEWS_FIELDS_WITH_QUERY))} |"]

    head = "| news_id | Leo id | published_at | A4 window | outlet | title | tickers (title+desc, Leo aliases) | D4 flags |"
    sep = "| --- | --- | --- | --- | --- | --- | --- | --- |"
    for label, h in news_hits.items():
        out += ["", f"## News: {label} ({len(h)})", "", head, sep]
        out += [news_line(r) for r in sorted(h, key=ts)]

    out += ["", "## News: D4 boilerplate or flagged duplicates (all rows)", "", head, sep]
    out += [news_line(r) for r in news if r["content_is_boilerplate"] == "True" or r["exact_duplicate_of"]]

    out += ["", "## Prices by ticker (AMZN, AAPL, BTC-USD, SPY, JPM)", ""]
    for t in ("AMZN", "AAPL", "BTC-USD", "SPY", "JPM"):
        rows = sorted((p for p in prices if p["ticker"] == t), key=lambda p: p["date"])
        wk = [p for p in rows if "2026-04-20" <= p["date"] <= "2026-04-22"]
        yr = [p for p in rows if p["date"] >= YEAR_START]
        out.append(f"### {t}: {len(rows)} rows, {rows[0]['date']} to {rows[-1]['date']}, "
                   f"{len(wk)} in Apr 20 to 22, {len(yr)} from {YEAR_START}")
        out += ["", "| price_id | date | close | name | flags |", "| --- | --- | --- | --- | --- |"]
        for p in rows:
            fl = " ".join(k for k in ("ohlc_inconsistent", "zero_volume", "flat_bar", "weekend") if p[k] == "True")
            out.append(f"| {p['price_id']} | {p['date']} | {p['close']} | {p['name']} | {fl} |")
        out.append("")

    out += ["## Apple filing chunks by section", "", "| chunk_id | pdf_page | printed_page | page_kind | section | chars | first words |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    for c in chunks:
        if c["ticker"] == "AAPL":
            first = re.sub(r"\s+", " ", c["embed_text"])[:90]
            out.append(f"| {c['chunk_id']} | {c['pdf_page']} | {c['printed_page']} | {c['page_kind']} | {c['section']} | {c['chars']} | {first} |")

    with open(report, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print(f"wrote {report}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
