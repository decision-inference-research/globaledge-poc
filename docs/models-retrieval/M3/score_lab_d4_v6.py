"""Offline analysis only. Not part of the graded n8n pipeline.

Scores the Dec 4 lab run on D4 (store globaledge_adam_v6, files built from
Chris's D4 at 5d1c580) against the M2 expected-evidence list v0.2 (e0a8534),
following its section 1 rules: all and any groups, duplicate_of (both copies
count once and the second is a wasted slot), not_relevant as junk, time_trap.
It also re-scores the Dec 1 raw-data baseline (HQ#82 set 1, store
globaledge_adam_v4) on the same basis, so the two runs can be compared.

Read-only: the M2 list, the v0.1 list and the Dec 1 chunk tables are read with
`git show <commit>:<path>`. Nothing in the repo is changed.

Usage (from anywhere):
    python -I -B score_lab_d4_v6.py <repo_dir> <run_dir> <lab_dir>
  repo_dir  clone of globaledge-poc that has fetched adam/m2-expected-evidence
            and adam/hq82-model-comparison
  run_dir   evidence/M2/2026-12-04_lab-d4-v6 (the <run>_chunks.json files)
  lab_dir   a folder holding the three files written by make_lab_files.py
Writes Markdown to stdout.
"""

import csv
import io
import json
import os
import re
import subprocess
import sys

csv.field_size_limit(10**9)

M2_V02 = ("e0a8534", "docs/models-retrieval/M2/expected-evidence-v0.2.csv")
M2_V01 = ("17abcd4", "docs/models-retrieval/M2/expected-evidence-v0.1.csv")
BASELINE_COMMIT = "78068a5"   # HQ#82, Dec 1, store globaledge_adam_v4, raw files
BASELINE_FILES = {
    "Q01": "evidence/model-comparison/2026-12-01_MC-sample-v3_S01_gpt-4o-mini_Q01_chunks.txt",
    "Q02": "evidence/model-comparison/2026-12-01_MC-sample-v3_S02_gpt-4o-mini_Q02_chunks.txt",
    "Q03": "evidence/model-comparison/2026-12-01_MC-sample-v3_S03_gpt-4o-mini_Q03_chunks.txt",
    "Q04": "evidence/model-comparison/2026-12-01_MC-sample-v3_S04_gpt-4o-mini_Q04_chunks.txt",
    "Q05": "evidence/model-comparison/2026-12-01_MC-sample-v3_S05_gpt-4o-mini_Q05_chunks.txt",
}
# Chris's D4 rows marked retrievable = False at 5d1c580 (not in lab_news.csv).
NOT_RETRIEVABLE = {"N0171", "N0382", "N0395", "N0416", "N0422",          # consent pages
                   "N0201", "N0211", "N0230", "N0246", "N0329", "N0355"}  # duplicates
QUERIES = ["Q01", "Q02", "Q03", "Q04", "Q05"]
ID_RX = re.compile(r"^(news_id|price_id|chunk_id): (\S+)", re.M)
LABEL_ORDER = ["must_have", "trap", "supporting", "not_relevant"]


def git_show(repo, commit, path):
    return subprocess.run(["git", "-C", repo, "show", f"{commit}:{path}"],
                          capture_output=True, check=True).stdout.decode("utf-8")


def load_list(repo, ref):
    return list(csv.DictReader(io.StringIO(git_show(repo, *ref), newline="")))


def load_lab(lab_dir):
    ids, info = set(), {}
    for name, key in (("lab_news.csv", "news_id"), ("lab_prices.csv", "price_id"), ("lab_filings.csv", "chunk_id")):
        with open(os.path.join(lab_dir, name), encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                ids.add(r[key])
                info[r[key]] = r
    return ids, info


def retrieved_ids(run_dir, run):
    with open(os.path.join(run_dir, f"{run}_chunks.json"), encoding="utf-8") as f:
        items = json.load(f)
    out = []
    for it in items:
        doc = it.get("document", it)
        m = ID_RX.search(doc["pageContent"])
        out.append((m.group(2) if m else None, it.get("score"), doc["pageContent"]))
    return out


def norm(s):
    """Fold curly quotes and dashes to ASCII and lower-case, so a D4 title matches the
    hand-copied Dec 1 table (which used straight apostrophes)."""
    for a, b in (("\\u2019", "'"), ("\\u2018", "'"), ("\\u201c", '"'), ("\\u201d", '"'), ("\\u2013", "-"), ("\\u2014", "-")):
        a = a.encode().decode("unicode_escape")
        s = s.replace(a, b)
    return s.lower()


def baseline_ids(repo, q, news_titles, prices):
    """Map the Dec 1 table rows to D4 ids: news line L is N(L-1), price line L is P(L-1),
    checked against D4. The Apple 10-Q table-of-contents chunk is matched by content to
    AAPL-p064-c01, as M2 v0.1 did. Other raw PDF chunks have no page and stay unmatched."""
    ids = []
    for line in git_show(repo, BASELINE_COMMIT, BASELINE_FILES[q]).splitlines():
        if not re.match(r"^\d+\s*\|", line):
            continue
        cells = [c.strip() for c in line.split("|")]
        loc, item = cells[1], " | ".join(cells[2:])
        if loc.isdigit():
            n = int(loc) - 1
            nid, pid = f"N{n:04d}", f"P{n:04d}"
            # The line number fixes the id. The title check (first 15 characters, since the
            # Dec 1 tables abbreviate some titles with "...") only confirms it.
            if nid in news_titles and norm(news_titles[nid])[:15] in norm(item):
                ids.append(nid)
            elif pid in prices and prices[pid]["date"] in item:
                ids.append(pid)
            else:
                ids.append(f"unmatched line {loc}")
        elif "table of contents" in item.lower():
            ids.append("AAPL-p064-c01")
        else:
            ids.append("raw PDF chunk (no page)")
    return ids


def label_map(rows, q):
    """record_id -> set of labels for query q (rows for q and for ALL)."""
    m = {}
    for r in rows:
        if r["query_id"] in (q, "ALL"):
            m.setdefault(r["record_id"], set()).add(r["label"])
    return m


def top_label(labels):
    for lab in LABEL_ORDER:
        if lab in labels:
            return lab
    return None


def groups_for(rows, q):
    g = {}
    for r in rows:
        if r["query_id"] == q and r["group_id"]:
            e = g.setdefault(r["group_id"], {"rule": r["group_rule"], "part": r["question_part"], "members": [], "pages": {}})
            e["members"].append(r["record_id"])
            if r["source_type"] == "filing":
                e["pages"][r["record_id"]] = r["pdf_page"]
    return g


def score_groups(groups, got, got_pages=None):
    res = {}
    for gid, e in groups.items():
        hit = [m for m in e["members"] if m in got]
        met = (len(hit) == len(e["members"])) if e["rule"] == "all" else bool(hit)
        page_met = None
        if e["pages"] and got_pages is not None:
            need = [e["pages"][m] for m in e["members"]]
            page_hits = [p for p in need if p in got_pages]
            page_met = (len(page_hits) == len(need)) if e["rule"] == "all" else bool(page_hits)
        res[gid] = (met, hit, page_met)
    return res


def v01_counts(v01, q, got):
    must = {r["record_id"] for r in v01 if r["query_id"] == q and r["label"] == "must_have"}
    return len(must & set(got)), len(must)


def main(repo, run_dir, lab_dir):
    v02 = load_list(repo, M2_V02)
    v01 = load_list(repo, M2_V01)
    lab_ids, lab_info = load_lab(lab_dir)
    reasons = {(r["query_id"], r["record_id"]): r["reason"] for r in v02}
    d4news = {r["news_id"]: r["embed_text"].split("\n")[0] for k, r in lab_info.items() if "news_id" in r}
    # titles of non-retrievable rows are needed for the baseline mapping too
    for r in csv.DictReader(io.StringIO(git_show(repo, "1d86da7", "data/out/news_records.csv"), newline="")):
        d4news.setdefault(r["news_id"], r["title"])
    d4prices = {k: r for k, r in lab_info.items() if "price_id" in r}

    out = ["# Score tables generated by score_lab_d4_v6.py", "",
           f"M2 list: v0.2 at `{M2_V02[0]}`. Baseline: HQ#82 set 1 chunk tables at `{BASELINE_COMMIT}`.", ""]

    # Probe
    probe = retrieved_ids(run_dir, "probe")
    pids = [i for i, _, _ in probe]
    out += ["## Probe: \"What was AAPL's closing price?\"", "",
            f"Items: {len(pids)}. Distinct ids: {len(set(pids))}. All AAPL price rows: "
            f"{all(i in d4prices and d4prices[i]['ticker'] == 'AAPL' for i in pids)}.", "",
            "| Rank | price_id | Date | Score |", "| --- | --- | --- | --- |"]
    for k, (i, s, _) in enumerate(probe, 1):
        out.append(f"| {k} | {i} | {d4prices[i]['date'] if i in d4prices else '?'} | {s:.4f} |")

    summary = []
    for q in QUERIES:
        items = retrieved_ids(run_dir, q)
        got = [i for i, _, _ in items]
        labels = label_map(v02, q)
        groups = groups_for(v02, q)
        got_pages = {lab_info[i]["chunk_id"].split("-p")[1].split("-")[0].lstrip("0") for i in got
                     if i in lab_info and "chunk_id" in lab_info[i]}
        gres = score_groups(groups, set(got), got_pages)
        missing_from_lab = [i for i in got if i not in lab_ids]
        repeats = sorted({i for i in got if got.count(i) > 1})
        dup_pairs = [(r["record_id"], r["duplicate_of"]) for r in v02
                     if r["query_id"] == q and r["duplicate_of"] and r["record_id"] in got and r["duplicate_of"] in got]
        counts = {lab: 0 for lab in LABEL_ORDER}
        counts["unlabeled"] = 0
        rows_out = []
        for k, (i, s, _) in enumerate(items, 1):
            lab = top_label(labels.get(i, set())) or "unlabeled"
            counts[lab] += 1
            grp = ", ".join(sorted(g for g, e in groups.items() if i in e["members"]))
            tt = " (time trap)" if any(r["record_id"] == i and r["query_id"] == q and r["time_trap"] for r in v02) else ""
            why = reasons.get((q, i), reasons.get(("ALL", i), ""))
            rows_out.append(f"| {k} | {i} | {s:.4f} | {lab}{tt} | {grp} | {why[:110]} |")
        traps_listed = [r["record_id"] for r in v02 if r["query_id"] == q and r["label"] == "trap"]
        traps_got = [i for i in got if "trap" in labels.get(i, set())]
        traps_blocked = [t for t in traps_listed if t in NOT_RETRIEVABLE]
        met = sum(1 for v in gres.values() if v[0])
        base = baseline_ids(repo, q, d4news, d4prices)
        bres = score_groups(groups, set(base))
        bmet = sum(1 for v in bres.values() if v[0])
        v01_lab, v01_n = v01_counts(v01, q, got)
        v01_base, _ = v01_counts(v01, q, base)
        base_traps = [i for i in base if "trap" == top_label(labels.get(i, set()))]
        base_nr = sum(1 for i in base if top_label(labels.get(i, set())) == "not_relevant")
        summary.append((q, met, len(groups), bmet, v01_lab, v01_base, v01_n, counts, traps_got, len(dup_pairs) + len(repeats),
                        base_traps, base_nr))

        out += ["", f"## {q}", "", "| Rank | Id | Score | Label (M2 v0.2) | Group | M2 reason (first 110 characters) |",
                "| --- | --- | --- | --- | --- | --- |"] + rows_out
        out += ["", f"Every retrieved id is in the lab upload files: {not missing_from_lab}"
                + (f" (missing: {missing_from_lab})" if missing_from_lab else "") + f". Repeated ids: {repeats or 'none'}. "
                f"Duplicate pairs returned together (wasted slots): {dup_pairs or 'none'}.", ""]
        if groups:
            out += ["| Group | Rule | Question part | Members | Returned | Met (chunk level) | Met at page level (filings) | Dec 1 baseline met |",
                    "| --- | --- | --- | --- | --- | --- | --- | --- |"]
            for gid, e in groups.items():
                m, hit, pm = gres[gid]
                bm = bres[gid][0]
                out.append(f"| {gid} | {e['rule']} | {e['part']} | {', '.join(e['members'])} | {', '.join(hit) or 'none'} | "
                           f"{'yes' if m else 'no'} | {'' if pm is None else ('yes' if pm else 'no')} | {'yes' if bm else 'no'} |")
            out.append("")
        out += [f"Groups met: {met} of {len(groups)} (Dec 1 baseline: {bmet} of {len(groups)}). "
                f"Counts: must_have {counts['must_have']}, trap {counts['trap']}, supporting {counts['supporting']}, "
                f"not_relevant {counts['not_relevant']} ({counts['not_relevant'] * 10} percent of slots), unlabeled {counts['unlabeled']}. "
                f"Traps retrieved: {traps_got or 'none'}. Listed traps that cannot appear because D4 marks them not retrievable: "
                f"{traps_blocked or 'none'}.", "",
                f"Dec 1 baseline ids (mapped to D4): {', '.join(base)}."]

    out += ["", "## Summary", "",
            "| Query | v0.2 groups met, Dec 4 D4 | v0.2 groups met, Dec 1 raw | v0.1 must_have records, Dec 4 D4 | v0.1 must_have records, Dec 1 raw | must_have | trap | supporting | not_relevant | unlabeled | Traps retrieved | Wasted slots |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for q, met, ng, bmet, v1l, v1b, v1n, c, tg, ws, bt, bnr in summary:
        g = f"{met} of {ng}" if ng else "no groups"
        b = f"{bmet} of {ng}" if ng else "no groups"
        v1 = f"{v1l} of {v1n}" if v1n else "none"
        v1bs = f"{v1b} of {v1n}" if v1n else "none"
        out.append(f"| {q} | {g} | {b} | {v1} | {v1bs} | {c['must_have']} | {c['trap']} | {c['supporting']} | {c['not_relevant']} | {c['unlabeled']} | {', '.join(tg) or 'none'} | {ws} |")
    tot = lambda k: sum(x[k] for x in summary if x[0] != "Q05")
    out.append(f"| Q01 to Q04 | {tot(1)} of {tot(2)} | {tot(3)} of {tot(2)} | {tot(4)} of {tot(6)} | {tot(5)} of {tot(6)} | | | | | | | |")
    out += ["", "Dec 1 raw baseline, same labels (M2 v0.2), for comparison:", "",
            "| Query | Traps retrieved, Dec 1 | not_relevant, Dec 1 |", "| --- | --- | --- |"]
    for q, *_rest in summary:
        bt, bnr = _rest[-2], _rest[-1]
        out.append(f"| {q} | {', '.join(bt) or 'none'} | {bnr} |")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
