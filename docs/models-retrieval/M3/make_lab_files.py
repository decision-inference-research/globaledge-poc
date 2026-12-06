"""Build the three lab upload files from Chris's D4 outputs (PR 5, commit 5d1c580).
Usage: python -I make_lab_files.py <dir with news_records.csv, price_records.csv, filing_chunks.csv> <out dir>
Keeps the id, citation and embed_text columns (plus ticker and date for prices), and only retrievable news rows."""
import csv, sys, os, hashlib
csv.field_size_limit(10**9)
src, out = sys.argv[1], sys.argv[2]
spec = [("news_records.csv", "lab_news.csv", ["news_id", "citation", "embed_text"]),
        ("price_records.csv", "lab_prices.csv", ["price_id", "ticker", "date", "citation", "embed_text"]),
        ("filing_chunks.csv", "lab_filings.csv", ["chunk_id", "citation", "embed_text"])]
for f, o, cols in spec:
    rows = list(csv.DictReader(open(os.path.join(src, f), newline="", encoding="utf-8")))
    if "retrievable" in rows[0]:
        rows = [r for r in rows if r["retrievable"] == "True"]
    p = os.path.join(out, o)
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
    print(o, len(rows), "rows", hashlib.sha256(open(p, "rb").read()).hexdigest())
