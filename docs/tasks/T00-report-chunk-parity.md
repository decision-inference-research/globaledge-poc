# T00: Separate page overlap from chunk parity in the lab-check Report node (HQ#73 / HQ#74, PR #4)

Goal: make the `Report` node in `n8n/lab-check-retrieval-open-points.json` say which PDF pages overlap and, separately, whether the chunks are the same, so a shared page (or a missing one) is never read as a shared chunk.

Architecture section: `docs/ARCHITECTURE.md#11-decision-log`, v1.6 row ("Legacy `n8n/lab-check-retrieval-open-points.json` diagnostic bug"). Source: [`@richardp23`'s PR #4 review comment](https://github.com/decision-inference-research/globaledge-poc/pull/4#discussion_r4746607145).

Input:

**Level of the fault: build.** No design or interface change. `same_chunks_check` is a diagnostic output, not a field in `component-interfaces-draft.md`.

What is wrong today, verified by Claude on 2026-12-01 with **stubbed Node.js execution of the node's JavaScript, not an n8n run** (baseline commit `3880bbb`):

| Stubbed input | `pages_in_both` today | Why it misleads |
|---|---|---|
| Different texts, both on page 42 | `[42]` | Reads as "same chunk"; the texts differ |
| Different texts, page missing on both sides | `[null]` | `null` matched `null` |
| Identical text, page 42 | `[42]` | Indistinguishable from the first row |

**What the node reads (unchanged).** `Retrieve Chunks` items, and the agent's `intermediateSteps`. One chunk on each side:

```json
{ "document": { "pageContent": "…", "metadata": { "loc": { "pageNumber": 112 } } }, "score": 0.71 }
```

```json
{ "type": "text", "text": "{\"pageContent\":\"…\",\"metadata\":{\"loc\":{\"pageNumber\":112}}}" }
```

Output:

Remove `same_chunks_check`. Put these three keys in its place; every other key of the Report output stays as it is. (Mock values.)

```json
{
  "page_overlap_check": {
    "note": "Same PDF page does not mean same chunk.",
    "retrieve_chunks_pages": [42, null],
    "agent_pages": [42],
    "pages_in_both": [42]
  },
  "chunk_parity_check": {
    "compared_by": "page_content",
    "chunks_in_both": 0,
    "only_in_retrieve_chunks": 2,
    "only_in_agent": 1,
    "without_key": { "retrieve_chunks": 0, "agent": 0 },
    "same_chunks": false
  },
  "agent_run": { "agent_tool_queries": [{ "input": "…" }], "agent_error": null, "agent_answer_head": "…" }
}
```

**Comparison rules**

Put these in **one pure function, `function compareChunks(left, right)`**, inside the node. T01 reuses it unchanged. `left` and `right` are arrays of `{ chunk_id, text, page }`, or `null` when that side could not be read. It returns `{ pages_in_both, compared_by, chunks_in_both, only_in_left, only_in_right, left_without_key, right_without_key, same_chunks }`.

1. **Pages.** `pages_in_both` is the distinct pages on both sides. `null` and `undefined` pages are dropped first. It is always an array, and never contains `null`. The two page lists above it may still show `null`, so unknown pages stay visible.
2. **Key.** Compare by `chunk_id` only when **every** chunk on both sides has one. Otherwise compare **all** chunks by text. Never mix the two. `compared_by` says which: `"chunk_id"` or `"page_content"`.
3. **Text.** Collapse every run of whitespace to one space, then trim, then exact match. An empty or missing text is "no key", and no-key chunks never match each other.
4. **No claim without evidence.** If either side is empty or unreadable, or any chunk has no usable key, then `compared_by`, `chunks_in_both`, both `only_in_*` counts and `same_chunks` are all `null`. `without_key` still reports the count.
5. **Sets, not lists.** Compare distinct keys. Order and repeats don't count (an agent that calls the tool twice is not a mismatch). `same_chunks` is `true` only when both sets are equal.
6. Use plain string comparison, not a hash. Built-in modules are blocked in Code nodes (`docs/lab-feasibility.md`), so `require('crypto')` would fail at run time.

`chunk_id` is read from `metadata.chunk_id`, else from a top-level `chunk_id`. This workflow's chunks carry none, so a real run will report `page_content`.

Nodes expected:

No new nodes. Only `Report` (`n8n-nodes-base.code`, typeVersion 2, line 376) changes, and only its `jsCode`. All 22 other nodes, the connections and the settings stay identical.

Keep the file's formatting (2-space indent, LF, no newline at the end) so the diff is one line.

Test data:

Stubs only, no data files and no models. The harness below is the acceptance test. Extract it, then run it against the fixed file and the `3880bbb` baseline:

```bash
T=$(mktemp -d) && awk '/^```js$/{f=1;next} /^```$/{f=0} f' docs/tasks/T00-report-chunk-parity.md > "$T/t00-check.js" && git show 3880bbb:n8n/lab-check-retrieval-open-points.json > "$T/base.json" && node "$T/t00-check.js" n8n/lab-check-retrieval-open-points.json "$T/base.json"
```

The harness was checked before handoff: today's node fails 19 of 22 checks, a scratch reference passes 22 of 22, and eight seeded bugs (nulls kept in the overlap, mixed keys, empty treated as equal, page used as the key, no whitespace normalisation, subset treated as equal, keyless chunks ignored, another node edited) are each caught. Don't edit the harness to make a build pass; report it under Open questions instead.

<details><summary>Harness (t00-check.js)</summary>

```js
// node t00-check.js <fixed.json> <baseline.json>
const fs = require('fs'), assert = require('assert');
const [fixed, base] = process.argv.slice(2, 4).map(f => JSON.parse(fs.readFileSync(f, 'utf8')));
const report = wf => wf.nodes.find(n => n.name === 'Report');

function run(wf, rc, agent) { // agent: array of docs, or null = agent node did not run
  const nodes = {
    'Retrieve Chunks': rc.map(d => ({ json: { document: d, score: 0.5 } })),
    'Q&A chain (template style)': [{ json: { response: 'stub' } }],
    'PDF summary': [{ json: { pdf_chunks: 1 } }],
    'News summary': [{ json: { news_chunks: 1 } }],
  };
  if (agent) nodes['Agent with retrieval tool'] = [{ json: { output: 'stub', intermediateSteps: [{
    action: { toolInput: { query: 'q' } },
    observation: JSON.stringify(agent.map(d => ({ type: 'text', text: JSON.stringify(d) }))),
  }] } }];
  const $ = name => {
    if (!nodes[name]) throw new Error(name + ' did not run');
    return { all: () => nodes[name], first: () => nodes[name][0] };
  };
  return new Function('$', '$execution', report(wf).parameters.jsCode)($, { id: 'stub' })[0].json;
}
// doc(text, page, chunk_id): page undefined = loc missing; page null = loc.pageNumber null
const doc = (text, page, id) => ({ pageContent: text, metadata: {
  ...(page === undefined ? {} : { loc: { pageNumber: page } }), ...(id ? { chunk_id: id } : {}) } });

const cases = [
  // name, Retrieve Chunks docs, agent docs, pages_in_both, compared_by, chunks_in_both, same_chunks
  ['a  different text, same page',    [doc('alpha', 42)], [doc('beta', 42)],  [42], 'page_content', 0, false],
  ['b1 page missing on both sides',   [doc('alpha')],     [doc('beta')],      [],   'page_content', 0, false],
  ['b2 page null on both sides',      [doc('alpha', null)], [doc('beta', null)], [], 'page_content', 0, false],
  ['b3 known and unknown pages mixed', [doc('alpha', 42), doc('gamma')], [doc('delta'), doc('beta', 42)], [42], 'page_content', 0, false],
  ['c1 identical chunks',             [doc('alpha', 42), doc('beta', 43)], [doc('beta', 43), doc('alpha', 42)], [42, 43], 'page_content', 2, true],
  ['c2 identical text, no pages',     [doc('alpha')],     [doc('alpha')],     [],   'page_content', 1, true],
  ['c3 whitespace-only difference',   [doc('alpha\tbeta ', 42)], [doc(' alpha beta', 42)], [42], 'page_content', 1, true],
  ['d1 same chunk_id on both sides',  [doc('alpha', 42, 'filing:42:1')], [doc('alpha', 42, 'filing:42:1')], [42], 'chunk_id', 1, true],
  ['d2 different chunk_id, same page', [doc('alpha', 42, 'filing:42:1')], [doc('beta', 42, 'filing:42:9')], [42], 'chunk_id', 0, false],
  ['d3 chunk_id on one side only',    [doc('alpha', 42, 'filing:42:1')], [doc('alpha', 42)], [42], 'page_content', 1, true],
  ['e1 partial overlap',              [doc('alpha', 42), doc('beta', 43)], [doc('alpha', 42)], [42], 'page_content', 1, false],
  ['e2 repeated chunk is not a mismatch', [doc('alpha', 42)], [doc('alpha', 42), doc('alpha', 42)], [42], 'page_content', 1, true],
  ['f1 agent returned no chunks',     [doc('alpha', 42)], [],                 [],   null, null, null],
  ['f2 both sides empty',             [],                 [],                 [],   null, null, null],
  ['f3 no text and no id on either side', [doc(undefined, 42)], [doc(undefined, 42)], [42], null, null, null],
  ['f4 agent node did not run',       [doc('alpha', 42)], null,               [],   null, null, null],
];
let failed = 0;
const check = (name, fn) => { try { fn(); console.log('PASS', name); } catch (e) { failed++; console.log('FAIL', name, '->', e.message.split('\n').slice(0, 3).join(' ')); } };
const sorted = a => Array.isArray(a) ? [...a].sort((x, y) => x - y) : a;
for (const [name, rc, ag, pages, by, both, same] of cases) check(name, () => {
  const out = run(fixed, rc, ag);
  assert.ok(!('same_chunks_check' in out), 'same_chunks_check still present');
  assert.deepStrictEqual(sorted(out.page_overlap_check.pages_in_both), pages);
  assert.strictEqual(out.chunk_parity_check.compared_by, by);
  assert.strictEqual(out.chunk_parity_check.chunks_in_both, both);
  assert.strictEqual(out.chunk_parity_check.same_chunks, same);
});
check('g1 rest of the Report output unchanged', () => {
  const args = [[doc('alpha', 42)], [doc('alpha', 42)]], now = run(fixed, ...args), was = run(base, ...args);
  for (const k of ['question', 'point_1_retrieve_chunks', 'point_2_template_chain', 'ingestion', 'execution_id'])
    assert.deepStrictEqual(now[k], was[k], k);
});
check('g2 only Report.jsCode changed in the file', () => {
  const strip = wf => { const c = structuredClone(wf); report(c).parameters.jsCode = ''; return c; };
  assert.deepStrictEqual(strip(fixed), strip(base));
});
check('g3 counts on a partial overlap', () => {
  const p = run(fixed, [doc('alpha', 42), doc('beta', 43)], [doc('alpha', 42)]).chunk_parity_check;
  assert.deepStrictEqual([p.only_in_retrieve_chunks, p.only_in_agent], [1, 0]);
});
check('g4 chunks without id or text are counted', () => {
  const p = run(fixed, [doc(undefined, 42), doc('alpha', 42)], [doc('alpha', 42)]).chunk_parity_check;
  assert.deepStrictEqual(p.without_key, { retrieve_chunks: 1, agent: 0 });
  assert.strictEqual(p.same_chunks, null);
});
check('g5 shared helper is one named function', () =>
  assert.match(report(fixed).parameters.jsCode, /function compareChunks\s*\(\s*left\s*,\s*right\s*\)/));
check('g6 no require() in the node', () => assert.ok(!/\brequire\s*\(/.test(report(fixed).parameters.jsCode)));
console.log(failed ? `${failed} FAILED` : 'ALL PASS (stubbed Node.js test, not an n8n run)');
process.exit(failed ? 1 : 0);
```

</details>

Acceptance criteria:

- [ ] Harness prints `ALL PASS` (22 of 22). It covers: (a) different texts on page 42 give `pages_in_both: [42]` and `same_chunks: false`; (b) missing and `null` pages on both sides give `[]`, never `[null]`; (c) identical chunks give `same_chunks: true`.
- [ ] `same_chunks_check` no longer appears in the node.
- [ ] `git diff --numstat` shows `1 1` for `n8n/lab-check-retrieval-open-points.json` (one line replaced), and the file still parses as JSON.
- [ ] The file imports into n8n `3.4` (`http://127.0.0.1:5679`) without an error, and the imported `Report` node holds the new code. Rename the imported copy so it ends in `(temporary)`, don't activate it, and delete it afterwards. If `3.4` can't be reached, mark this criterion **not run**; don't mark it met.
- [ ] `docs/benchmarks.md` has a row (create the file with the columns listed in `AGENTS.md` if it doesn't exist) that says: **"stubbed Node.js test of the Report JS, no n8n execution"**, execution ID `n/a`, model `n/a`, retrieval settings `n/a`, plus the Node.js version and harness result. The import check, if run, is a separate row naming the instance (`3.4`).
- [ ] The Codex → Claude handoff separates what was stub-tested from what was run in n8n. **A full n8n run of this workflow is not part of this task, and no wording may suggest one happened.**
- [ ] Paid API calls: none.

Out of scope:

- Every other node, the sticky note, memory keys, node versions, and `n8n/README.md`.
- Running the workflow end to end, or re-running the Clear Store comparison (T01 does that on new workflows).
- `docs/ARCHITECTURE.md`, `docs/component-interfaces-draft.md`, commits and pushes.
