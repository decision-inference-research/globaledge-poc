"""Offline analysis only. Not part of the graded n8n pipeline.

Scores Leo's Design C executions of Q01 to Q05 (agent-prompt-v1.7, GE · agent
query on Leo's local n8n 3.4) against the M2 expected-evidence list v0.3,
following its section 1 rules: all and any groups, duplicate_of (both copies
count once and the second is a wasted slot), not_relevant as junk, time_trap.
v2 adds --returned, which
fills the tool-returned level of a benchmarks.md section from Leo's returned-ids
JSON. Without --returned it scores exactly as v1 did.
It scores two levels per query. The tool-returned level (every id the agent's
tool calls returned) is the level comparable to the Dec 4 lab run. The cited
level (the Answer Record's citations, plus price rows the answer names) has no
lab counterpart.

Read-only: the M2 list (v0.3, and v0.2 for the group check) and D4's price
records are read from main with `git show main:<path>`. The run files are only
read. Nothing in the repo is changed. With --prefill, a copy of the hand-check
sheet is written to a path outside the repo, never inside it.

Usage (from anywhere):
    python -I -B score_design_c_v2.py <repo_dir> <run_dir> [--prefill <out.md>]
    python -I -B score_design_c_v2.py <repo_dir> --benchmarks <benchmarks.md> --round "<heading>" [--returned <ids.json>] [--prefill <out.md>]
  repo_dir     clone of globaledge-poc with main fetched and the V2 hand-check
               sheet on disk (only --prefill reads the sheet)
  run_dir      one JSON file per query, its name starting Q01 to Q05. Each file
               is (a) a full n8n execution export, (b) an object with output or
               answer plus intermediateSteps, or (c) a ge_audit_log row. The
               shape is detected and printed. A file that matches none is
               reported and skipped.
  --benchmarks shape (d): Leo's docs/benchmarks.md, for example saved with
               `git show origin/leon/week-2-architectural-design:docs/benchmarks.md`.
               --round names the "### " heading of the fix-round section, for
               example "Fix round 1 · agent-prompt-v1.7". Each "#### Qnn ..."
               block gives the question, the broker reply and the Answer Record
               JSON. The last block per query is scored, and earlier blocks are
               listed as earlier attempts with their status and reason. The
               section holds returned_count but no returned ids, so only the
               cited level is scored, unless --returned is given.
  --returned   only with --benchmarks. Leo's returned-ids JSON, for example
               evidence/V2/2026-12-09_design-c-v1.7_returned-ids.json. Each
               search is matched to its call by execution id and step, and the
               script stops if the tool, the input, the returned count or the
               citations disagree with benchmarks.md. get_prices is not in the
               JSON, so price rows keep the reply-text match.
  --prefill    a path outside repo_dir for a copy of the hand-check sheet with
               each answer pasted in verbatim and regex hints marked "automatic
               hint, not a verdict"
Writes Markdown to stdout.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys

csv.field_size_limit(10**9)

# Published v0.1 input snapshot: 8b1fd53ec65cb885a12bc8ee8279a583a9f467f5 (use this ref to reproduce or compare the saved score).
MAIN = "main"
M2_V03 = "docs/models-retrieval/M2/expected-evidence-v0.3.csv"
M2_V02 = "docs/models-retrieval/M2/expected-evidence-v0.2.csv"
PRICES = "data/out/price_records.csv"
SHEET = "docs/models-retrieval/V2/design-c-hand-check-v0.2.md"
QUERIES = ["Q01", "Q02", "Q03", "Q04", "Q05"]
SEARCH_TOOLS = ("search_news", "search_filings")

CAVEAT = ("One scored run per query, author-reported, Design C agent-prompt-v1.7 on Leo's local n8n 3.4, "
          "no judge scores (Phase 4 not built). The lab filled fixed top-10 slots from one store with "
          "prices embedded. Design C's slots depend on the agent's tool calls, and prices come from a data table. "
          "Design C used top_k 5 and the lab used 10. Leo's label for every live attempt: pre-calibration: score cutoffs "
          "not set, so every non-empty search counts as found.")
PRE_CAL_LABEL = "pre-calibration: score cutoffs not set, so every non-empty search counts as found"

# Lab and raw baselines, per query, from docs/models-retrieval/M3/lab-d4-v6-score.md at 89f99dc
# (its summary table: "v0.2 groups met, Dec 4 D4" and "v0.2 groups met, Dec 1 raw").
LAB_SOURCE = ("docs/models-retrieval/M3/lab-d4-v6-score.md", "89f99dc")
LAB_D4 = {"Q01": 1, "Q02": 3, "Q03": 3, "Q04": 2}
RAW_DEC1 = {"Q01": 1, "Q02": 2, "Q03": 3, "Q04": 2}
GROUPS_PER_QUERY = {"Q01": 2, "Q02": 13, "Q03": 5, "Q04": 2}
assert sum(LAB_D4.values()) == 9, "lab D4 constants must total 9 of 22"
assert sum(RAW_DEC1.values()) == 8, "raw Dec 1 constants must total 8 of 22"
assert sum(GROUPS_PER_QUERY.values()) == 22, "M2 lists 22 groups across Q01 to Q04"

# T07's id pattern (docs/tasks/T07-answer-record.md, rule 3, on leon/week-2-architectural-design at 3272c12).
ACCEPTED_ID = re.compile(r"^(?:N\d{4}|[A-Z]+-p\d{3}-c\d{2})$")
FILING_ID = re.compile(r"^[A-Z]+-p(\d{3})-c\d{2}$")
BRACKETED = re.compile(r"\[([^\]\r\n]*)\]|【([^】]*)】")

# Hints for --prefill. Each is an automatic hint, not a verdict.
HINTS = [
    ("today", re.compile(r"\btoday(?:'s|\u2019s)?\b", re.I)),
    ("current", re.compile(r"\bcurrent(?:ly)?\b", re.I)),
    ("this week", re.compile(r"\bthis week(?:'s|\u2019s)?\b", re.I)),
    ("completed", re.compile(r"\bcompleted\b", re.I)),
    ("0%", re.compile(r"(?<![\d.,])0(?:\.0+)?\s?%")),
    ("S&P 500 at", re.compile(r"S&P\s?500 at\b", re.I)),
    ("index", re.compile(r"\bindex\b", re.I)),
]
# Line openings of T07's fixed texts (rule 7), so a hint inside one can be marked as such.
FIXED_LINE_STARTS = ("Prices: ", "News: ", "10-Q filings: ", "I can't answer this from the data.",
                     "The data covers news from", "Please specify which company",
                     "I couldn't complete this request", "I can't give you a complete answer",
                     "Unable to verify one or more source citations")


# ---- copied from docs/models-retrieval/M3/score_lab_d4_v6.py at 89f99dc, unchanged ----
LABEL_ORDER = ["must_have", "trap", "supporting", "not_relevant"]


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
# ---- end of copied functions ----


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, check=True).stdout.decode("utf-8")


def load_csv(repo, path):
    return list(csv.DictReader(io.StringIO(git(repo, "show", f"{MAIN}:{path}"), newline="")))


def pages_of(ids):
    """PDF pages of filing chunk ids, as M2 writes them (no leading zeros)."""
    return {m.group(1).lstrip("0") for m in (FILING_ID.match(i) for i in ids) if m}


def as_json(value):
    """Parse a JSON string, or return the value unchanged."""
    if isinstance(value, str):
        try:
            return json.loads(value)
        except ValueError:
            return value
    return value


def short(value, n=160):
    s = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    s = s.replace("|", "\\|").replace("\n", " ")
    return s if len(s) <= n else s[:n] + "..."


def unwrap(obj):
    """Take a one-item list or an n8n {json: ...} item down to the object."""
    while True:
        if isinstance(obj, list) and len(obj) == 1:
            obj = obj[0]
        elif isinstance(obj, dict) and set(obj) <= {"json", "pairedItem", "binary"} and isinstance(obj.get("json"), dict):
            obj = obj["json"]
        else:
            return obj


# ---- shape detection and extraction ----

def run_data(obj):
    if not isinstance(obj, dict):
        return None
    for root in (obj.get("data"), obj):
        if isinstance(root, dict) and isinstance(root.get("resultData"), dict) \
                and isinstance(root["resultData"].get("runData"), dict):
            return root["resultData"]["runData"]
    return None


def node_items(runs):
    """Every output item's json for one node, across runs and outputs."""
    out = []
    for r in runs or []:
        for items in (r.get("data") or {}).get("main") or []:
            for it in items or []:
                if isinstance(it, dict) and isinstance(it.get("json"), dict):
                    out.append(it["json"])
    return out


def from_execution(obj, rd):
    """Shape (a). The Answer Record comes from Build Answer Record (or Build Error Record),
    the steps and draft from the agent node."""
    run = {"shape": "a", "shape_name": "n8n execution export", "notes": []}
    rec_item = None
    for name in ("Build Answer Record", "Build Error Record"):
        items = [j for j in node_items(rd.get(name)) if "record" in j]
        if items:
            rec_item, run["record_node"] = items[0], name
            break
    if rec_item is None:
        for name, runs in rd.items():
            items = [j for j in node_items(runs) if isinstance(j.get("record"), dict) and "audit_row" in j]
            if items:
                rec_item, run["record_node"] = items[0], name
                break
    agent = None
    for name in ("Answer with Tools", "Attach Run Context"):
        items = [j for j in node_items(rd.get(name)) if "intermediateSteps" in j]
        if items:
            agent, run["agent_node"] = items[0], name
            break
    if agent is None:
        for name, runs in rd.items():
            items = [j for j in node_items(runs) if isinstance(j.get("intermediateSteps"), list)]
            if items:
                agent, run["agent_node"] = items[0], name
                break
    if agent is None and rec_item is None:
        return None
    run["record"] = (rec_item or {}).get("record")
    run["audit_row"] = (rec_item or {}).get("audit_row")
    run["steps"] = (agent or {}).get("intermediateSteps")
    run["draft"] = (agent or {}).get("output") if isinstance((agent or {}).get("output"), str) else None
    start = node_items(rd.get("Start Run"))
    ctx = start[0] if start else {}
    ar = run["audit_row"] or {}
    run["question"] = ctx.get("chatInput") or ar.get("question")
    run["execution_id"] = ar.get("execution_id") or ctx.get("execution_id") or (obj.get("id") if isinstance(obj, dict) else None)
    run["run_config"] = as_json(ar.get("run_config")) or ctx.get("run_config")
    if run["steps"] is None:
        run["notes"].append("No node output with intermediateSteps was found, so tool-returned ids come from the audit row only.")
    if run["record"] is None:
        run["notes"].append("No Build Answer Record or Build Error Record output was found, so there is no Answer Record.")
    return run


def from_object(obj):
    """Shape (b). output or answer plus intermediateSteps. If the object also carries the
    Answer Record fields (Return Broker Answer's item), those are used."""
    run = {"shape": "b", "shape_name": "output or answer plus intermediateSteps", "notes": []}
    run["steps"] = obj["intermediateSteps"]
    text = obj.get("output") if isinstance(obj.get("output"), str) else obj.get("answer")
    record = obj.get("record") if isinstance(obj.get("record"), dict) else None
    if record is None and isinstance(obj.get("citations"), list) and "status" in obj:
        record = {k: obj.get(k) for k in ("status", "answer", "citations", "calculations", "tools_called", "evidence_status")}
        record["answer"] = obj.get("answer") or obj.get("output")
    run["record"] = record
    run["audit_row"] = obj.get("audit_row") if isinstance(obj.get("audit_row"), dict) else None
    run["draft"] = text if record is None else None
    if record is None:
        run["notes"].append("No Answer Record fields in this file. The text is taken as the agent's draft, cited ids are "
                            "parsed from it, and an id no tool returned is listed as one the gate would withhold.")
    run["question"] = obj.get("chatInput") or obj.get("question")
    run["execution_id"] = obj.get("execution_id")
    run["run_config"] = as_json(obj.get("run_config"))
    run["answer_text"] = text
    return run


def from_audit_row(obj):
    """Shape (c). A ge_audit_log row. tools_called keeps each call's input and outcome, but
    not the price rows, and returned_chunk_ids is de-duplicated."""
    run = {"shape": "c", "shape_name": "ge_audit_log row", "notes": [
        "An audit row holds no price rows (tools_called keeps only each call's returned_count), so no P id can be "
        "mapped and price groups cannot be met from this file. Window rows are still listed from each call's input.",
        "returned_chunk_ids is de-duplicated and not split by call, so repeated ids across calls cannot be seen."]}
    run["audit_row"] = obj
    run["steps"] = None
    cfd = as_json(obj.get("citation_fault_detail")) or {}
    err = as_json(obj.get("error_detail")) or {}
    run["draft"] = obj.get("agent_draft") or (cfd.get("raw_answer") if isinstance(cfd, dict) else None) \
        or (err.get("raw_answer") if isinstance(err, dict) else None)
    run["record"] = {"status": obj.get("status"), "answer": obj.get("answer"), "citations": as_json(obj.get("cited_chunk_ids")),
                     "evidence_status": obj.get("evidence_status"), "calculations": None,
                     "tools_called": [c.get("tool") for c in as_json(obj.get("tools_called")) or []]}
    run["question"] = obj.get("question")
    run["execution_id"] = obj.get("execution_id")
    run["run_config"] = as_json(obj.get("run_config"))
    return run


def detect(obj):
    obj = unwrap(obj)
    rd = run_data(obj)
    if rd is not None:
        return from_execution(obj, rd)
    if isinstance(obj, dict) and isinstance(obj.get("intermediateSteps"), list) \
            and (isinstance(obj.get("output"), str) or isinstance(obj.get("answer"), str)):
        return from_object(obj)
    if isinstance(obj, dict) and isinstance(obj.get("returned_chunk_ids"), str) and isinstance(obj.get("cited_chunk_ids"), str):
        return from_audit_row(obj)
    return None


# ---- shape (d): a benchmarks.md fix-round section ----

FENCE_OPEN = re.compile(r"^(~{3,}|`{3,})\s*(\w*)\s*$")
BLOCK_HEAD = re.compile(r"^#### (Q0[1-5])\b(.*?)·\s*execution\s+(\d+)\s*$")


def fenced_after(lines, label):
    """The body of the first fenced block after a line that is exactly **label**."""
    try:
        k = next(i for i, l in enumerate(lines) if l.strip() == f"**{label}**")
    except StopIteration:
        return None
    for i in range(k + 1, len(lines)):
        m = FENCE_OPEN.match(lines[i])
        if m:
            marker = m.group(1)
            body = []
            for j in range(i + 1, len(lines)):
                if lines[j].strip() == marker:
                    return "\n".join(body)
                body.append(lines[j])
            return None
    return None


def from_benchmarks(path, round_heading):
    """Shape (d). Returns (runs per query, earlier attempts per query, section facts).
    Raises ValueError if the section or a block cannot be read, rather than guessing."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    lines = text.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == f"### {round_heading}")
    except StopIteration:
        raise ValueError(f'No "### {round_heading}" heading in {path}')
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"^#{1,3} ", lines[i])), len(lines))
    section = lines[start:end]
    heads = [i for i, l in enumerate(section) if l.startswith("#### ")]
    preamble = "\n".join(section[1:heads[0] if heads else len(section)])
    facts = {"start_line": start + 1, "end_line": end, "top_k": None, "data": None}
    m = re.search(r"top_k (\d+)", preamble)
    facts["top_k"] = m.group(1) if m else None
    m = re.search(r"Retrieval uses (\S+?) with", preamble)
    facts["data"] = m.group(1) if m else None
    blocks = []
    for n, h in enumerate(heads):
        body = section[h:heads[n + 1] if n + 1 < len(heads) else len(section)]
        hm = BLOCK_HEAD.match(body[0])
        if not hm:
            raise ValueError(f"Block heading not understood, line {start + h + 1}: {body[0]}")
        q, label, exe = hm.group(1), hm.group(2).strip(), hm.group(3)
        question = fenced_after(body, "Question")
        reply = fenced_after(body, "Broker reply")
        rec_text = fenced_after(body, "Answer Record and telemetry")
        if question is None or reply is None or rec_text is None:
            raise ValueError(f"Block {q} execution {exe} lacks a Question, Broker reply or Answer Record fence")
        record = json.loads(rec_text)
        pv = re.search(r"`(agent-prompt-v[\d.]+)`", "\n".join(body))
        blocks.append({"q": q, "label": label, "execution_id": exe, "question": question, "reply": reply,
                       "record": record, "prompt_version": pv.group(1) if pv else None,
                       "pre_cal": any(l.strip().startswith(PRE_CAL_LABEL) for l in body)})
    runs, earlier = {}, {}
    for q in QUERIES:
        qb = [b for b in blocks if b["q"] == q]
        if not qb:
            continue
        b = qb[-1]
        rec = dict(b["record"])
        rec["answer"] = b["reply"]
        run = {"shape": "d", "shape_name": "benchmarks.md fix-round section", "record": rec, "audit_row": None,
               "steps": None, "draft": None, "answer_text": b["reply"], "question": b["question"],
               "execution_id": b["execution_id"], "ids_available": False,
               "run_config": {"prompt_version": b["prompt_version"] or "not recorded",
                              "data_revision": f"{facts['data']} (from the section text)" if facts["data"] else "not recorded",
                              "top_k": facts["top_k"]},
               "file": f"benchmarks.md, #### {q}{(' ' + b['label']) if b['label'] else ''} · execution {b['execution_id']}",
               "notes": ["benchmarks.md holds each call's returned_count but no returned ids and no price results, so the "
                         "tool-returned level is not available. Cited price rows are reconstructed from D4: a row counts if it "
                         "lies inside a get_prices call's date window and its ticker and date both appear in the reply."]}
        if not b["pre_cal"]:
            run["notes"].append(f'The block does not carry Leo\'s label "{PRE_CAL_LABEL}".')
        runs[q] = run
        earlier[q] = qb[:-1]
    return runs, earlier, blocks, facts


# ---- returned ids for shape (d), v2 ----

def attach_returned(path, runs, blocks):
    """Fill search results from Leo's returned-ids JSON into the benchmarks.md runs, by execution id.
    Raises ValueError on any disagreement with benchmarks.md, rather than guessing. Returns the JSON."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    by_exe = {}
    for r in data["runs"]:
        exe = str(r["execution_id"])
        if exe in by_exe:
            raise ValueError(f"Execution {exe} appears twice")
        by_exe[exe] = r
    block_by_exe = {b["execution_id"]: b for b in blocks}
    for exe, r in by_exe.items():
        b = block_by_exe.get(exe)
        if b is None:
            raise ValueError(f"Execution {exe} has no block in the benchmarks.md section")
        if b["q"] != r["question_id"]:
            raise ValueError(f"Execution {exe} is {r['question_id']} in the JSON and {b['q']} in benchmarks.md")
        rec_calls = b["record"].get("tools_called") or []
        steps = {s["step"]: s for s in r["searches"]}
        want = {k for k, c in enumerate(rec_calls, 1) if c.get("tool") in SEARCH_TOOLS}
        if set(steps) != want or len(steps) != len(r["searches"]):
            raise ValueError(f"Execution {exe}: JSON search steps {sorted(steps)}, benchmarks.md search calls {sorted(want)}")
        for k, s in steps.items():
            c = rec_calls[k - 1]
            for what, x, y in (("tool", s["tool"], c.get("tool")), ("input", s["input"], c.get("input")),
                               ("status", s["status"], c.get("status")),
                               ("evidence_status", s["evidence_status"], c.get("evidence_status")),
                               ("filters_applied", s["filters_applied"], c.get("filters_applied")),
                               ("returned count", len(s["returned"]), c.get("returned_count"))):
                if x != y:
                    raise ValueError(f"Execution {exe} step {k}: {what} is {x!r} in the JSON and {y!r} in benchmarks.md")
            if [i["rank"] for i in s["returned"]] != list(range(1, len(s["returned"]) + 1)):
                raise ValueError(f"Execution {exe} step {k}: ranks are not 1 to {len(s['returned'])} in order")
        cites = b["record"].get("citations") or []
        flagged = {i["chunk_id"] for s in r["searches"] for i in s["returned"] if i["cited"]}
        if set(r["cited"]) != set(cites) or flagged != set(cites):
            raise ValueError(f"Execution {exe}: cited ids disagree (JSON {sorted(r['cited'])}, flags {sorted(flagged)}, "
                             f"benchmarks.md {sorted(cites)})")
    for q, run in runs.items():
        r = by_exe.get(run["execution_id"])
        if r is None:
            raise ValueError(f"No returned ids for the scored {q} run, execution {run['execution_id']}")
        run["returned"] = {s["step"]: s["returned"] for s in r["searches"]}
        run["ids_available"] = True
        run["notes"] = ["Search results (search_news and search_filings) come from the returned-ids JSON, matched to this execution's calls. "
                        "get_prices results are in neither input, so price rows keep the reply-text match: a row counts if it lies "
                        "inside a get_prices call's date window and its ticker and date both appear in the reply. A price group "
                        "marked met at the tool-returned level therefore rests on the reply, not on the tool output."] + run["notes"][1:]
        run["earlier_returned"] = {}
        order = lambda x: [i["chunk_id"] for s in x["searches"] for i in s["returned"]]
        for e in run.get("earlier", []):
            er = by_exe.get(e["execution_id"])
            if er is not None:
                run["earlier_returned"][e["execution_id"]] = (order(er), order(er) == order(r))
    return data


# ---- tool calls ----

def first_envelope(observation):
    """T07 rule 1: parse the observation and read its first envelope, which may be wrapped in json."""
    try:
        envs = json.loads(observation) if isinstance(observation, str) else observation
    except ValueError:
        return None
    first = envs[0] if isinstance(envs, list) and envs else (envs if isinstance(envs, dict) else None)
    if isinstance(first, dict) and isinstance(first.get("json"), dict):
        first = first["json"]
    return first if isinstance(first, dict) and first.get("status") in ("ok", "insufficient_evidence", "unsupported", "error") else None


def calls_from_steps(steps):
    calls = []
    for k, step in enumerate(steps or [], 1):
        action = (step or {}).get("action") or {}
        env = first_envelope((step or {}).get("observation"))
        inp = as_json(action.get("toolInput")) or {}
        inp = inp if isinstance(inp, dict) else {"raw": inp}
        calls.append({"n": k, "tool": action.get("tool"), "input": inp, "env": env,
                      "status": env.get("status") if env else "unreadable observation",
                      "evidence_status": env.get("evidence_status") if env else None,
                      "filters_applied": env.get("filters_applied") if env else None,
                      "message": env.get("message") if env else None})
    return calls


def calls_from_audit(audit_row):
    """Audit-entry calls, from an audit row (JSON string) or a benchmarks.md Answer Record (list)."""
    calls = []
    for k, c in enumerate(as_json(audit_row.get("tools_called")) or [], 1):
        calls.append({"n": k, "tool": c.get("tool"), "input": c.get("input") or {}, "env": None, "status": c.get("status"),
                      "evidence_status": c.get("evidence_status"), "filters_applied": c.get("filters_applied"),
                      "message": c.get("message"), "returned_count": c.get("returned_count")})
    return calls


def news_fallback(call):
    """T07 rule 1: a search_news call given a non-blank ticker, ok with found or weak, and no ticker filter."""
    ticker = call["input"].get("ticker") if isinstance(call["input"], dict) else None
    ticker = ticker.strip() if isinstance(ticker, str) else ""
    fa = call["filters_applied"] if isinstance(call["filters_applied"], list) else []
    return call["tool"] == "search_news" and call["status"] == "ok" and call["evidence_status"] in ("found", "weak") \
        and bool(ticker) and "ticker" not in fa


def price_dates(result):
    """The rows a get_prices result reports: lookup actual_date, pct_change and range_summary
    start.date and end.date, latest_n observations[].date."""
    op = result.get("operation")
    if op == "lookup":
        return [result.get("actual_date") or result.get("date")]
    if op in ("pct_change", "range_summary"):
        return [(result.get("start") or {}).get("date"), (result.get("end") or {}).get("date")]
    if op == "latest_n":
        return [o.get("date") for o in result.get("observations") or []]
    return []


def split_tickers(value):
    if isinstance(value, list):
        parts = value
    elif isinstance(value, str):
        parts = value.split(",")
    else:
        parts = []
    return [p.strip().upper() for p in parts if isinstance(p, str) and p.strip()]


def window_rows(call, by_ticker, reported_tickers):
    """Every price row for the call's tickers inside toolInput date_from..date_to (a blank bound is open)."""
    inp = call["input"] if isinstance(call["input"], dict) else {}
    lo = (inp.get("date_from") or "").strip() if isinstance(inp.get("date_from"), str) else ""
    hi = (inp.get("date_to") or "").strip() if isinstance(inp.get("date_to"), str) else ""
    tickers = list(dict.fromkeys(reported_tickers + split_tickers(inp.get("tickers"))))
    tickers = [t if t in by_ticker else f"{t} (no rows in D4)" for t in tickers]
    rows = []
    for t in tickers:
        for date, pid in sorted(by_ticker.get(t, {}).items()):
            if (not lo or date >= lo) and (not hi or date <= hi):
                rows.append(pid)
    return tickers, lo, hi, rows


# ---- cited ids ----

def parse_ids(text):
    """Bracketed ids in the text that match T07's pattern, in order, without repeats."""
    found = []
    for m in BRACKETED.finditer(text or ""):
        inner = m.group(1) if m.group(1) is not None else m.group(2)
        for part in re.split(r"[,;]", inner.split("|", 1)[0]):
            part = part.strip()
            if ACCEPTED_ID.match(part) and part not in found:
                found.append(part)
    return found


def named_price_rows(answer, reported):
    """Reported price rows whose ticker and date both appear in the answer text (never bracket-cited)."""
    out = []
    for pid, ticker, date in reported:
        if pid and answer and ticker in answer and date in answer and pid not in out:
            out.append(pid)
    return out


# ---- scoring one query ----

def score_run(q, run, m2, by_key, by_ticker, out):
    labels = label_map(m2, q)
    groups = groups_for(m2, q)
    rows_q = [r for r in m2 if r["query_id"] == q]
    reasons = {(r["query_id"], r["record_id"]): r["reason"] for r in m2}
    post_hoc = {r["record_id"] for r in rows_q if r["label"] == "trap" and "post hoc" in r["reason"]}
    time_traps = [r["record_id"] for r in rows_q if r["time_trap"]]

    record = run.get("record") or {}
    ids_available = run.get("ids_available", True)
    from_record = run["shape"] == "d"  # calls come from the Answer Record and price results are missing
    # Shapes (a) to (c) read calls from steps or the audit row. Shape (d) reads the Answer Record's audit entries.
    calls = calls_from_steps(run["steps"]) if run["steps"] is not None else \
        calls_from_audit(run.get("audit_row") or (record if from_record else {}))
    for c in calls:
        if c["n"] in run.get("returned", {}):
            c["env"] = {"items": run["returned"][c["n"]]}
    answer = record.get("answer") if isinstance(record.get("answer"), str) else run.get("answer_text")

    # Tool-returned slots, in call order. Search items are one slot each, price rows one per reported row.
    slots, search_ids = [], set()
    for c in calls:
        env = c["env"] or {}
        if c["tool"] in SEARCH_TOOLS:
            for it in env.get("items") or []:
                slots.append((it.get("chunk_id"), c["n"], it.get("score")))
                search_ids.add(it.get("chunk_id"))
        elif c["tool"] == "get_prices":
            reported, rtick = [], []
            for res in env.get("results") or []:
                t = res.get("ticker")
                rtick.append(t)
                for d in dict.fromkeys(x for x in price_dates(res) if x):
                    pid = by_key.get((t, d))
                    reported.append((pid, t, d))
                    slots.append((pid or f"unmapped {t} {d}", c["n"], None))
            for gap in env.get("insufficient_tickers") or []:
                rtick.append(gap.get("ticker"))
            tickers, lo, hi, win = window_rows(c, by_ticker, [t for t in rtick if t])
            c["reported"], c["window"] = reported, (tickers, lo, hi, win)
    if run["steps"] is None and run.get("audit_row"):
        for i in as_json(run["audit_row"].get("returned_chunk_ids")) or []:
            slots.append((i, None, None))
        for c in calls:
            if c["tool"] == "get_prices":
                tickers, lo, hi, win = window_rows(c, by_ticker, [])
                c["reported"], c["window"] = [], (tickers, lo, hi, win)
    rebuilt = []
    if from_record:
        # Shape (d): no price results, so candidate rows are the window rows of every ok get_prices call.
        rev = {pid: key for key, pid in by_key.items()}
        for c in calls:
            if c["tool"] == "get_prices":
                tickers, lo, hi, win = window_rows(c, by_ticker, [])
                c["reported"], c["window"] = [], (tickers, lo, hi, win)
                if c["status"] == "ok":
                    rebuilt += [(p, *rev[p]) for p in win]

    got = [s[0] for s in slots]
    got_set = set(got)
    reported_all = [r for c in calls for r in c.get("reported", [])] + rebuilt

    # Cited level.
    citations = record.get("citations") if isinstance(record.get("citations"), list) else None
    draft_ids = parse_ids(run.get("draft") or "")
    answer_ids = parse_ids(answer or "")
    if citations is None:
        # T07 keeps only ids a tool returned (valid_citations), so the parsed list is cut to those.
        cited_docs = [i for i in (answer_ids or draft_ids) if i in got_set]
        cited_source = "parsed from the text and kept only if a tool returned them, since this file has no Answer Record citations list"
    else:
        cited_docs = citations
        cited_source = "Answer Record citations"
    text_ids = draft_ids or answer_ids
    withheld = [i for i in text_ids if i not in cited_docs] if citations is not None else \
        [i for i in text_ids if i not in got_set]
    named = named_price_rows(answer, reported_all)
    cited = list(dict.fromkeys(list(cited_docs) + named))
    cited_set = set(cited)

    # With --returned, price rows have no tool output, so the reply-text match stands in for them at this level.
    reply_prices = set(named) if from_record and ids_available else set()
    gres = score_groups(groups, got_set | reply_prices, pages_of(got))
    cres = score_groups(groups, cited_set, pages_of(cited))

    # ---- write ----
    out += ["", f"## {q}", "", f"File: `{run['file']}`. Shape: ({run['shape']}) {run['shape_name']}."]
    if "SYNTHETIC" in run["file"].upper():
        out.append("**SYNTHETIC input, built for a smoke test. Not a run.**")
    meta = []
    if run.get("execution_id"):
        meta.append(f"execution_id `{run['execution_id']}`")
    rc = run.get("run_config") if isinstance(run.get("run_config"), dict) else {}
    meta.append(f"prompt_version `{rc.get('prompt_version', 'not recorded')}`")
    meta.append(f"data_revision `{rc.get('data_revision', 'not recorded')}`")
    if record:
        meta.append(f"status `{record.get('status')}`, evidence_status `{record.get('evidence_status')}`")
    else:
        meta.append("no Answer Record in this file")
    if run.get("audit_row") and "citation_check_passed" in run["audit_row"]:
        meta.append(f"citation_check_passed `{run['audit_row']['citation_check_passed']}`")
    elif "citation_check_passed" in record:
        meta.append(f"citation_check_passed `{record['citation_check_passed']}`")
    if rc.get("top_k"):
        meta.append(f"top_k `{rc['top_k']}`" + (" (from the section text)" if run["shape"] == "d" else ""))
    out.append("Run: " + ", ".join(meta) + ".")
    for e in run.get("earlier", []):
        er = e["record"]
        cf, ed = as_json(er.get("citation_fault")), as_json(er.get("error_detail"))
        reason = cf.get("reason") if isinstance(cf, dict) else (ed.get("stage") if isinstance(ed, dict) else None)
        out.append(f"Earlier attempt, not scored: execution {e['execution_id']} ({e['label'] or 'earlier block'}), status "
                   f"`{er.get('status')}`, reason `{reason or 'not recorded'}`, citation_check_passed `{er.get('citation_check_passed')}`.")
        if e["execution_id"] in run.get("earlier_returned", {}):
            ids, same = run["earlier_returned"][e["execution_id"]]
            out.append(f"Returned by execution {e['execution_id']}, in order: {', '.join(ids) or 'none'}. Same ids in the same order as "
                       f"the scored run: {'yes' if same else 'no'}.")
    if rc.get("prompt_version") and rc.get("prompt_version") != "agent-prompt-v1.7":
        out.append(f"**Prompt version is `{rc.get('prompt_version')}`, not agent-prompt-v1.7.**")
    if run.get("question"):
        out.append(f"Question: {short(run['question'], 400)}")
    out += [f"Note: {n}" for n in run["notes"]]

    out += ["", "### Tool calls", "", "| # | Tool | toolInput | status | evidence_status | filters_applied | Returned | message | News fallback (T07 rule 1) |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for c in calls:
        env = c["env"] or {}
        n_ret = len(env.get("items") or []) + len(env.get("results") or []) if c["env"] else c.get("returned_count", "")
        out.append(f"| {c['n']} | {c['tool']} | {short(c['input'], 200)} | {c['status']} | {c['evidence_status'] or ''} | "
                   f"{'' if c['filters_applied'] is None else short(c['filters_applied'])} | {n_ret} | {short(c['message'] or '', 120)} | "
                   f"{'yes, ' + c['input'].get('ticker').strip() if news_fallback(c) else 'no'} |")
    if not calls:
        out.append("| | no tool called | | | | | | | |")

    if run["steps"] is not None and run.get("audit_row"):
        audit_ids = set(as_json(run["audit_row"].get("returned_chunk_ids")) or [])
        out += ["", f"Search ids from intermediateSteps match the audit row's returned_chunk_ids: {audit_ids == search_ids}"
                + ("" if audit_ids == search_ids else f" (steps only: {sorted(search_ids - audit_ids)}, audit only: {sorted(audit_ids - search_ids)})") + "."]

    price_calls = [c for c in calls if c["tool"] == "get_prices"]
    if price_calls:
        out += ["", "### Price rows", "",
                "Reported rows are mapped to P ids by (ticker, date) in D4's price_records.csv. Window rows are every row for the "
                "call's tickers inside toolInput date_from..date_to, with a blank bound left open. They are a secondary column and "
                "do not count toward the headline.", "",
                "| Call | Reported rows (ticker, date, id) | Window | Window rows | Labelled window rows (M2 v0.3) |",
                "| --- | --- | --- | --- | --- |"]
        for c in price_calls:
            tickers, lo, hi, win = c["window"]
            rep = ", ".join(f"{t} {d} {pid or 'unmapped'}" for pid, t, d in c["reported"]) or \
                ("not available (benchmarks.md)" if from_record else
                 "not available (audit row)" if run["steps"] is None else "none")
            lab_win = [f"{p} {top_label(labels[p])}" for p in win if p in labels]
            out.append(f"| {c['n']} | {rep} | {', '.join(tickers) or 'no ticker'} {lo or 'open'} to {hi or 'open'} | "
                       f"{len(win)}: {', '.join(win) if len(win) <= 30 else ', '.join(win[:30]) + ', ...'} | {', '.join(lab_win) or 'none'} |")

    NA = "not available from benchmarks.md (returned_count only, no ids)"
    if ids_available:
        out += ["", "### Tool-returned slots", "", "| Slot | Id | From call | Score | Label (M2 v0.3, with ALL rows) | Group | Notes |",
                "| --- | --- | --- | --- | --- | --- | --- |"]
    else:
        out += ["", "### Tool-returned slots", "", f"Tool-returned level: {NA}. Returned count per call: "
                + (", ".join(f"call {c['n']} {c['tool']}: {c.get('returned_count')}" for c in calls) or "no tool called")
                + f". Total returned: {sum(c.get('returned_count') or 0 for c in calls)}."]
    counts = {lab: 0 for lab in LABEL_ORDER}
    counts["unlabeled"] = 0
    for k, (i, n, s) in enumerate(slots, 1):
        lab = top_label(labels.get(i, set())) or "unlabeled"
        counts[lab] += 1
        grp = ", ".join(sorted(g for g, e in groups.items() if i in e["members"]))
        notes = []
        if i in time_traps:
            notes.append("time trap")
        if i in post_hoc:
            notes.append("v0.3 post hoc trap")
        if i in cited_set:
            notes.append("cited")
        why = reasons.get((q, i), reasons.get(("ALL", i), ""))
        if why:
            notes.append("M2: " + short(why, 90))
        out.append(f"| {k} | {i} | {n if n is not None else ''} | {'' if s is None else f'{s:.4f}'} | {lab} | {grp} | "
                   f"{', '.join(notes)} |")
    if not slots and ids_available:
        out.append("| | none | | | | | |")

    repeats = sorted({i for i in got if got.count(i) > 1})
    dup_pairs = [(r["record_id"], r["duplicate_of"]) for r in rows_q
                 if r["duplicate_of"] and r["record_id"] in got_set and r["duplicate_of"] in got_set]
    traps_got = [i for i in dict.fromkeys(got) if "trap" in labels.get(i, set())]
    traps_cited = [i for i in dict.fromkeys(cited) if "trap" in labels.get(i, set())]
    fmt_trap = lambda ids: ", ".join(i + (" (v0.3 post hoc)" if i in post_hoc else "") for i in ids) or "none"

    out += ["", "### Cited", "",
            f"Cited documents ({cited_source}): {', '.join(cited_docs) or 'none'}.",
            f"Price rows named in the answer (ticker and date both in the answer text, never bracket-cited"
            + ("" if not from_record else ", reconstructed from the window rows of each ok get_prices call") + f"): {', '.join(named) or 'none'}.",
            f"Well-formed ids in the {'agent draft' if run.get('draft') else 'answer'} (T07 pattern): {', '.join(text_ids) or 'none'}.",
            ("Ids in the text that the gate withheld from citations: " if citations is not None else
             "Ids in the text that no tool returned, which the gate would withhold: ") + (", ".join(withheld) or "none") + "."]

    if groups:
        out += ["", "### Groups", "",
                "| Group | Rule | Question part | Members | Tool-returned hit | Met | Met at page level (filings) | Cited hit | Met, cited | Met at page level, cited |",
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        yn = lambda v: "" if v is None else ("yes" if v else "no")
        for gid, e in groups.items():
            m, hit, pm = gres[gid]
            cm, chit, cpm = cres[gid]
            if ids_available:
                tr = f"{', '.join(h + (' (reply text)' if h in reply_prices else '') for h in hit) or 'none'} | {yn(m)} | {yn(pm)}"
            else:
                tr = "n/a | n/a | n/a"
            out.append(f"| {gid} | {e['rule']} | {e['part']} | {', '.join(e['members'])} | {tr} | "
                       f"{', '.join(chit) or 'none'} | {yn(cm)} | {yn(cpm)} |")
    met = sum(1 for v in gres.values() if v[0])
    cmet = sum(1 for v in cres.values() if v[0])
    with_pages = [g for g, e in groups.items() if e["pages"]]
    pmet = sum(1 for g in with_pages if gres[g][2])
    cpmet = sum(1 for g in with_pages if cres[g][2])
    cited_line = f"Groups met, cited: {cmet} of {len(groups)}" + (f" (filing groups at page level: {cpmet} of {len(with_pages)})" if with_pages else "") + "."
    if ids_available:
        out += ["",
                f"Groups met, tool-returned: {met} of {len(groups)}" + (f" (filing groups at page level: {pmet} of {len(with_pages)})" if with_pages else "")
                + (f", of which price groups met on the reply-text match: {sum(1 for v in gres.values() if v[0] and set(v[1]) & reply_prices)}" if from_record else "")
                + ". " + cited_line,
                f"Label counts over tool-returned slots (ALL rows included): must_have {counts['must_have']}, trap {counts['trap']}, "
                f"supporting {counts['supporting']}, not_relevant {counts['not_relevant']}, unlabeled {counts['unlabeled']}.",
                f"Slots: {len(slots)} returned{' by search tools (get_prices results not in the input)' if from_record else ''}, "
                f"{len(set(got))} distinct (the lab had 10 fixed slots). Repeated ids: {repeats or 'none'}. "
                f"duplicate_of pairs returned together: {dup_pairs or 'none'}.",
                f"Traps hit, tool-returned: {fmt_trap(traps_got)}. Traps hit, cited: {fmt_trap(traps_cited)}.",
                f"Time traps listed for {q}: {', '.join(time_traps) or 'none'}. Returned: {[t for t in time_traps if t in got_set] or 'none'}. "
                f"Cited: {[t for t in time_traps if t in cited_set] or 'none'}."]
    else:
        cited_labels = {lab: 0 for lab in LABEL_ORDER}
        cited_labels["unlabeled"] = 0
        for i in cited:
            cited_labels[top_label(labels.get(i, set())) or "unlabeled"] += 1
        dup_cited = [(r["record_id"], r["duplicate_of"]) for r in rows_q
                     if r["duplicate_of"] and r["record_id"] in cited_set and r["duplicate_of"] in cited_set]
        out += ["",
                f"Groups met, tool-returned: {NA}. " + cited_line,
                f"Label counts over cited ids (ALL rows included): must_have {cited_labels['must_have']}, trap {cited_labels['trap']}, "
                f"supporting {cited_labels['supporting']}, not_relevant {cited_labels['not_relevant']}, unlabeled {cited_labels['unlabeled']}. "
                f"Tool-returned label counts, slots, repeated ids: {NA}.",
                f"duplicate_of pairs cited together: {dup_cited or 'none'}.",
                f"Traps hit, tool-returned: {NA}. Traps hit, cited: {fmt_trap(traps_cited)}.",
                f"Time traps listed for {q}: {', '.join(time_traps) or 'none'}. Returned: {NA}. "
                f"Cited: {[t for t in time_traps if t in cited_set] or 'none'}."]

    if q == "Q05":
        out += ["", "### Q05 refusal record", "", f"Status: `{record.get('status')}`, evidence_status `{record.get('evidence_status')}`.",
                "Per-call status: " + (", ".join(f"{c['n']} {c['tool']} {c['status']}" + (f"/{c['evidence_status']}" if c['evidence_status'] else "")
                                                 for c in calls) or "no tool called") + "."]
        news = [c for c in calls if c["tool"] == "search_news"]
        if not news:
            out.append("No search_news call.")
        for c in news:
            fa = c["filters_applied"] if isinstance(c["filters_applied"], list) else []
            tk = c["input"].get("ticker") if isinstance(c["input"], dict) else None
            out.append(f"search_news call {c['n']} arguments: `{json.dumps(c['input'], ensure_ascii=False)}`. filters_applied: {fa}. "
                       f"Lacks ticker: {'yes' if 'ticker' not in fa else 'no'}"
                       + (f" (ticker given: {tk.strip()})" if isinstance(tk, str) and tk.strip() else " (no ticker given, so T07 does not flag a fallback)")
                       + f". T07 news fallback flag: {'yes' if news_fallback(c) else 'no'}.")

    price_met = sum(1 for v in gres.values() if v[0] and set(v[1]) & reply_prices)
    price_groups = sum(1 for e in groups.values() if all(m.startswith("P") for m in e["members"]))
    uncited = [g for g in groups if gres[g][0] and not cres[g][0]]
    return {"q": q, "met": met if ids_available else None, "price_met": price_met, "price_groups": price_groups, "uncited": uncited,
            "from_record": from_record, "cmet": cmet, "n": len(groups),
            "slots": len(slots) if ids_available else None, "traps": traps_got if ids_available else None,
            "returned_count": sum(c.get("returned_count") or 0 for c in calls) if not ids_available else None,
            "status": record.get("status") or "no record in file", "post_hoc": post_hoc}


# ---- prefill ----

def hint_lines(text):
    hits = []
    for ln, line in enumerate((text or "").splitlines(), 1):
        for name, rx in HINTS:
            for m in rx.finditer(line):
                fixed = line.strip().startswith(FIXED_LINE_STARTS)
                a, b = max(0, m.start() - 80), min(len(line), m.end() + 80)
                excerpt = ("..." if a else "") + line[a:b].strip() + ("..." if b < len(line) else "")
                hits.append(f"- Line {ln}, \"{m.group(0)}\"{' (inside a line that opens like a T07 fixed text)' if fixed else ''}: "
                            f"\"{excerpt}\" (automatic hint, not a verdict)")
    return hits


def fence(text):
    f = "~~~~" if "```" in (text or "") else "```"
    return [f + "text", text or "", f]


def prefill(repo, out_path, runs):
    repo_abs = os.path.realpath(repo)
    out_abs = os.path.realpath(out_path)
    if os.path.commonpath([repo_abs, out_abs]) == repo_abs:
        sys.exit(f"--prefill path must be outside the repo ({repo_abs}). Nothing written.")
    with open(os.path.join(repo, SHEET), encoding="utf-8") as f:
        lines = f.read().splitlines()
    heads = [k for k, l in enumerate(lines) if re.match(r"^## Q0[1-5]\b", l)]
    inserts = {}
    for k in heads:
        q = lines[k][3:6]
        end = next((j for j in heads if j > k), len(lines))
        run = runs.get(q)
        block = ["", f"### {q} answer and hints (prefill)", ""]
        if run is None:
            block.append(f"No file for {q} in the run folder.")
        else:
            rec = run.get("record") or {}
            answer = rec.get("answer") if isinstance(rec.get("answer"), str) else run.get("answer_text")
            block += [f"From `{run['file']}`, shape ({run['shape']}). Status `{rec.get('status')}`."]
            for e in run.get("earlier", []):
                block.append(f"Earlier attempt, execution {e['execution_id']} (status `{e['record'].get('status')}`), is not pasted "
                             "because it is not the delivered answer.")
            block += ["",
                      "Answer as the broker saw it, verbatim:" if isinstance(rec.get("answer"), str) else
                      "Answer text, verbatim (this file has no Answer Record, so it may be the agent's draft):", ""]
            block += fence(answer)
            draft = run.get("draft")
            # On ok, T07's answer is the draft plus fixed lines, so the draft is pasted only when it differs.
            extra = draft if draft and draft.strip() not in (answer or "") else None
            if extra:
                block += ["", "Agent draft, verbatim (not shown to the broker):", ""] + fence(extra)
            texts = [("answer", answer)] + ([("draft", extra)] if extra else [])
            block += ["", "Regex hints for: today, current, this week, completed, 0%, S&P 500 at, index.", ""]
            any_hit = False
            for label, t in texts:
                h = hint_lines(t)
                if h:
                    any_hit = True
                    block += [f"In the {label}:"] + h
            if not any_hit:
                block.append("No hint matched. This is not a verdict either.")
        inserts[end] = block
    out = ["> **Prefilled copy written by score_design_c_v2.py --prefill. Not the repo file.** Answers are pasted verbatim. "
           "Every regex hint is an automatic hint, not a verdict, and the result column stays blank until Adam reads each answer.", ""]
    for k, l in enumerate(lines):
        if k in inserts:
            out += inserts[k] + [""]
        out.append(l)
    if len(lines) in inserts:
        out += inserts[len(lines)]
    os.makedirs(os.path.dirname(out_abs) or ".", exist_ok=True)
    with open(out_abs, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    return out_abs


# ---- main ----

def main():
    ap = argparse.ArgumentParser(description="Score Design C Q01 to Q05 runs against M2 v0.3 (offline analysis only).")
    ap.add_argument("repo_dir")
    ap.add_argument("run_dir", nargs="?")
    ap.add_argument("--benchmarks", metavar="BENCHMARKS_MD", help="shape (d): read a fix-round section of benchmarks.md")
    ap.add_argument("--round", metavar="HEADING", help='the section heading after "### ", for example "Fix round 1 · agent-prompt-v1.7"')
    ap.add_argument("--returned", metavar="IDS_JSON", help="with --benchmarks: Leo's returned-ids JSON, for the tool-returned level")
    ap.add_argument("--prefill", metavar="OUT_MD")
    args = ap.parse_args()
    if bool(args.run_dir) == bool(args.benchmarks):
        ap.error("give either run_dir or --benchmarks, not both")
    if args.benchmarks and not args.round:
        ap.error("--benchmarks needs --round")
    if args.returned and not args.benchmarks:
        ap.error("--returned needs --benchmarks")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

    repo = args.repo_dir
    main_commit = git(repo, "rev-parse", "--short", MAIN).strip()
    m2 = load_csv(repo, M2_V03)
    m2_v02 = load_csv(repo, M2_V02)
    for q, n in GROUPS_PER_QUERY.items():
        assert len(groups_for(m2, q)) == n, f"M2 v0.3 {q} should list {n} groups"
    same_groups = all(groups_for(m2, q) == groups_for(m2_v02, q) for q in GROUPS_PER_QUERY)
    by_key, by_ticker = {}, {}
    for r in load_csv(repo, PRICES):
        by_key[(r["ticker"], r["date"])] = r["price_id"]
        by_ticker.setdefault(r["ticker"], {})[r["date"]] = r["price_id"]

    out = ["# Design C score, generated by score_design_c_v2.py", "",
           "Offline analysis only. Not part of the graded n8n pipeline.", "",
           f"**{CAVEAT}**", "",
           f"M2 list: v0.3 (`{M2_V03}`) read from main at `{main_commit}`. Price ids: D4's `{PRICES}` from main at `{main_commit}`. "
           f"Lab and raw baselines: `{LAB_SOURCE[0]}` at `{LAB_SOURCE[1]}`.", "",
           "## Input files", "", "| File | Query | Shape | Note |", "| --- | --- | --- | --- |"]

    runs, skipped = {}, []
    if args.benchmarks:
        with open(args.benchmarks, "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        try:
            runs, earlier, blocks, facts = from_benchmarks(args.benchmarks, args.round)
        except (ValueError, json.JSONDecodeError) as e:
            sys.exit(f"Could not read the benchmarks section: {e}")
        out[-4:-4] = [f"Benchmarks input: `{os.path.basename(args.benchmarks)}`, SHA-256 `{digest[:12]}`, section "
                      f"\"### {args.round}\" (lines {facts['start_line']} to {facts['end_line']}).", ""]
        for b in blocks:
            scored = runs.get(b["q"], {}).get("execution_id") == b["execution_id"]
            name = f"#### {b['q']}{(' ' + b['label']) if b['label'] else ''} · execution {b['execution_id']}"
            out.append(f"| {name} | {b['q']} | (d) benchmarks.md fix-round section | "
                       + ("scored" if scored else f"earlier attempt, not scored (status `{b['record'].get('status')}`)") + " |")
        for q, r in runs.items():
            r["earlier"] = earlier.get(q, [])
        if args.returned:
            try:
                attach_returned(args.returned, runs, blocks)
                with open(args.returned, "rb") as f:
                    rdigest = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()
            except (OSError, ValueError, KeyError, TypeError) as e:
                sys.exit(f"Could not use the returned ids: {e}")
            k = out.index("## Input files")
            out[k:k] = [f"Returned ids: `{os.path.basename(args.returned)}`, SHA-256 `{rdigest[:12]}` (line endings normalized to LF). Checked "
                        "against the benchmarks section: execution ids, search steps, inputs, filters, returned counts and citations all agree.", ""]
    files = [] if args.benchmarks else \
        sorted(f for f in os.listdir(args.run_dir) if os.path.isfile(os.path.join(args.run_dir, f)))
    for name in files:
        q = name[:3]
        note = "SYNTHETIC, not a run" if "SYNTHETIC" in name.upper() else ""
        if q not in QUERIES or not name.lower().endswith(".json"):
            skipped.append(name)
            out.append(f"| {name} | | skipped | Name does not start with Q01 to Q05, or not a .json file |")
            continue
        try:
            with open(os.path.join(args.run_dir, name), encoding="utf-8") as f:
                obj = json.load(f)
        except (ValueError, UnicodeDecodeError) as e:
            skipped.append(name)
            out.append(f"| {name} | {q} | skipped | Not readable JSON ({short(str(e), 80)}) |")
            continue
        run = detect(obj)
        if run is None:
            skipped.append(name)
            out.append(f"| {name} | {q} | none matched, skipped | Not an execution export, not output or answer plus intermediateSteps, "
                       f"not an audit row. Not guessed at |")
            continue
        if q in runs:
            skipped.append(name)
            out.append(f"| {name} | {q} | ({run['shape']}) {run['shape_name']} | Skipped: a second file for {q} (scored: {runs[q]['file']}) |")
            continue
        run["file"] = name
        runs[q] = run
        out.append(f"| {name} | {q} | ({run['shape']}) {run['shape_name']} | {note} |")

    missing_text = "no block in the section" if args.benchmarks else "no file"
    summary = []
    for q in QUERIES:
        if q not in runs:
            out += ["", f"## {q}", "", f"{missing_text.capitalize()} for {q}."]
            continue
        summary.append(score_run(q, runs[q], m2, by_key, by_ticker, out))

    out += ["", "## Summary", "",
            "| Query | Design C groups met, tool-returned | Design C groups met, cited (no lab counterpart) | Lab D4, Dec 4 | Raw, Dec 1 | Slots returned | Traps hit, tool-returned | Status |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    by_q = {s["q"]: s for s in summary}
    PENDING, HELD = "pending returned ids", "not compared until ids exist"
    for q in QUERIES:
        s = by_q.get(q)
        lab = f"{LAB_D4[q]} of {GROUPS_PER_QUERY[q]}" if q in LAB_D4 else "no groups"
        raw = f"{RAW_DEC1[q]} of {GROUPS_PER_QUERY[q]}" if q in RAW_DEC1 else "no groups"
        if s is None:
            out.append(f"| {q} | {missing_text} | {missing_text} | {lab} | {raw} | | | |")
            continue
        c = f"{s['cmet']} of {s['n']}" if s["n"] else "no groups"
        if s["met"] is None:
            g = PENDING if s["n"] else "no groups"
            if s["n"]:
                lab, raw = HELD, HELD
            out.append(f"| {q} | {g} | {c} | {lab} | {raw} | returned_count {s['returned_count']}, no ids | {PENDING} | {s['status']} |")
        else:
            g = f"{s['met']} of {s['n']}" if s["n"] else "no groups"
            out.append(f"| {q} | {g} | {c} | {lab} | {raw} | {s['slots']}{' (search only)' if s['from_record'] else ''} | {', '.join(s['traps']) or 'none'} | {s['status']} |")
    scored = [s for s in summary if s["q"] != "Q05"]
    missing = [q for q in ("Q01", "Q02", "Q03", "Q04") if q not in by_q]
    tot_n = sum(s["n"] for s in scored)
    ids_all = bool(scored) and all(s["met"] is not None for s in scored)
    if ids_all:
        out.append(f"| Q01 to Q04 | {sum(s['met'] for s in scored)} of {tot_n} | {sum(s['cmet'] for s in scored)} of {tot_n} | "
                   f"{sum(LAB_D4.values())} of 22 | {sum(RAW_DEC1.values())} of 22 | | | |")
        if any(s["from_record"] for s in scored):
            pm, pg, tm = sum(s["price_met"] for s in scored), sum(s["price_groups"] for s in scored), sum(s["met"] for s in scored)
            unc = [g for s in scored for g in s["uncited"]]
            out += ["",
                    f"Price groups: get_prices results are not in the returned-ids JSON, so {pm} of the {tm} groups met at the tool-returned "
                    f"level ({pg} price groups in all) rest on the reply-text match, and the other {tm - pm} on returned ids, out of "
                    f"{tot_n - pg} news and filing groups.",
                    f"Groups met at the tool-returned level and not at the cited level: {', '.join(unc) or 'none'}."]
    else:
        cited_tot = sum(s["cmet"] for s in scored)
        out.append(f"| Q01 to Q04 | {PENDING} | {cited_tot} of {tot_n} | {HELD} | {HELD} | | | |")
        if scored:
            out += ["",
                    "Lower bound: every cited document id passed the citation gate, which accepts only ids a tool returned, and every "
                    "cited price row has a ticker and date the agent could only get from a get_prices result. So groups met at the "
                    f"tool-returned level are at least the cited count, here {cited_tot} of {tot_n}, against the lab D4 "
                    f"{sum(LAB_D4.values())} of 22 and raw {sum(RAW_DEC1.values())} of 22. This is a lower bound, not the "
                    "tool-returned score. Design C used top_k 5 and the lab used 10, with one run per query. Price rows are "
                    "matched from the reply text."]
    out += ["",
            (f"Lab and raw columns are constants from `{LAB_SOURCE[0]}` at `{LAB_SOURCE[1]}` (they total 9 and 8 of 22). "
             "M2 v0.3 leaves all 22 groups unchanged from v0.2, so the comparison holds"
             + (" (checked here: v0.3 and v0.2 group tables are identical for Q01 to Q04)." if same_groups else
                ". **This run's check found the v0.3 and v0.2 group tables differ, so the comparison does not hold as stated.**"))
            if ids_all else
            (f"The lab comparison (lab D4 9 of 22 and raw 8 of 22, from `{LAB_SOURCE[0]}` at `{LAB_SOURCE[1]}`) is held back, "
             "because the tool-returned ids are not in this input. It is made once the returned ids exist. The cited level is "
             "not a substitute for it."
             + (" M2 v0.3 and v0.2 group tables were checked here and are identical for Q01 to Q04." if same_groups else
                " **This run's check found the v0.3 and v0.2 group tables differ.**")),
            ("" if not missing else f"The Design C total covers only the queries with input, so it is out of {tot_n}, not 22 ({missing_text} for {', '.join(missing)})."),
            "The cited level counts Answer Record citations plus price rows whose ticker and date both appear in the answer. "
            "It has no lab counterpart, because the lab had no answer-level citation gate."
            + ("" if not any(s["from_record"] for s in scored) else " Where the input holds no price results (benchmarks.md), the cited price rows are "
               "reconstructed from D4 as the rows inside a get_prices call's date window whose ticker and date both appear in the reply."),
            "Traps marked v0.3 post hoc were added to M2 after the Dec 4 lab run had returned them (M2 v0.3 section 6). "
            "Read from the M2 reasons: " + ", ".join(sorted({r["record_id"] for r in m2
                                                             if r["label"] == "trap" and "post hoc" in r["reason"]})) + "."]
    if skipped:
        out += ["", f"Skipped files: {', '.join(skipped)}."]

    if args.prefill:
        path = prefill(repo, args.prefill, runs)
        out += ["", f"Prefilled hand-check copy written outside the repo: `{path}`."]
    print("\n".join(x for x in out if x is not None))


if __name__ == "__main__":
    main()
