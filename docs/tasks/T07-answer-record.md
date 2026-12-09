# T07: Build Answer Record and Build Error Record (HQ#69)

> **Status: ACCEPTED after fix round 3** (Claude's review, 2026-12-08: execution 291, 72/72, `Build Answer Record` `6de20f2c…`). Fix round 3 history: (question 52; Leo: "Yes, fix round today"; `ARCHITECTURE.md` v1.17 Part K). One change to `Build Answer Record`; `Build Error Record` is unchanged. After the round, T08 copies the new `Build Answer Record` checksum.
>
> **Fix round 3 (from Claude's review of T08's live Q02, execution 227).** The heading `**On the CEO news:**` was read as the old-style unbracketed marker `news:**`, so a sound answer was withheld. §6.5 already says a prose label is not a marker. Rule 3's unbracketed form now strips trailing Markdown emphasis (`*`, `_`, `~`, backtick) along with the punctuation, and a match with nothing left after the colon is not a marker. Old-style IDs stay malformed, bold or not (cases L01–L05). Claude checked it offline on a copy of the accepted node: the 67 existing cases keep their expected values, all five new cases pass, and the accepted node fails exactly those five. Total: 72 cases.
>
> **Earlier status: ACCEPTED, 2026-12-07, after fix round 2** (Claude's review of execution 196: 67/67, 0 paid calls; Leo approved question 40; `ARCHITECTURE.md` v1.17 Part I). Fix round 1 (execution 187, 57/57) is superseded. The final checksums for T08 are in `docs/benchmarks.md` (fix round 2): `Build Answer Record` `a823e1a3…`, `Build Error Record` `6cf78e44…`.
>
> **Fix round 2 (from Tristan's review on PR #10, question 38).** Changes to `Build Answer Record` only; `Build Error Record` is unchanged:
> - **News fallback, rules 1, 4 and 7:** a news search that fell back past its ticker filter isn't usable evidence, and gets a fixed line (cases J01–J04).
> - **More price lines, rule 7:** a one-row `range_summary`, `instrument_note`, `data_quality_warning`, and an unconfirmed line for any result dated 2026-04-22 or later (cases K01–K06).
>
> Claude checked the rules offline on a copy of the fix round 1 node, with real `get_prices` envelopes from the accepted price tool's code over D4. All 57 existing cases keep their expected values (none trips the new rules), and nine of the ten new cases fail on the current node. Total: 67 cases.
>
> Drafted by Claude on 2026-12-06. Tristan, who owns HQ#69, is asked to review its rules alongside T08 (question 38); any change he asks for comes back through Claude and Leo. Phase 3, first of three tasks:
> - **T07 (this task):** the deterministic logic, at 0 paid calls;
> - **T08:** `GE · agent query`, which copies this task's two Code nodes unchanged;
> - **T09:** E3, tool-choice accuracy.
>
> This task builds and tests the two Code nodes in a harness, with no agent and no model calls. Every case feeds a fixed agent `output` and a fixed `intermediateSteps`.
>
> **Fix round 1 (2026-12-07, from Claude's review of execution 186; Leo approved).** Two changes to `Build Answer Record` only; `Build Error Record` is unchanged:
> - **Build fix, rule 3:** a URL ends before `[`, `]`, `【` and `】`, so a citation written right after a URL is still checked (cases A05, C02, C03).
> - **Question 39, rule 7:** refusal text keeps identical per-tool lines once, in call order (cases G06, G07). Leo's decision; now in §6.5 step 4 as v1.17 Part H (§11).
>
> The 52 existing cases keep their expected values. Total: 57 cases.

Goal: implement §6.5's `Build Answer Record` and §6.5 step 4's `Build Error Record` as two n8n Code nodes, and prove every citation, status, control-line, broker-text and audit-row rule on built inputs.

Architecture section: `docs/ARCHITECTURE.md#65-post-agent-code-node-build-answer-record-hq69` (v1.17), with §6.2 (the `intermediateSteps` shape), §3.3 Table 2 (`ge_audit_log`), §5.2–5.4 (tool envelopes) and §9's Phase 3 row. Interface: `docs/component-interfaces-draft.md` §4 (Answer Record) and §5 (audit fields).

Input:

One item per case. In T08 it comes from the AI Agent node; here it comes from a fixture:

```json
{
  "chatInput": "What did Apple and Netflix close at on April 9, 2026?",
  "output": "Apple (AAPL) closed at 260.49 on 2026-04-09 ...",
  "intermediateSteps": [
    {
      "action": { "tool": "get_prices", "toolInput": { "operation": "lookup", "tickers": "AAPL, NFLX", "date_from": "", "date_to": "2026-04-09" }, "log": "…", "messageLog": [], "toolCallId": "call_1", "type": "tool_call" },
      "observation": "[{\"status\":\"ok\",\"tool\":\"get_prices\",\"results\":[…],\"unsupported_tickers\":[\"NFLX\"],\"supported_tickers\":[…]}]"
    }
  ],
  "execution_id": "fixture-F02",
  "started_at": "2026-12-07T12:00:00.000Z",
  "run_config": { "prompt_version": "agent-prompt-v1.5", "agent_node": "3.1", "top_k": 5, "data_revision": "live", "tool_mode": "subworkflow_primary" },
  "memory_keys": { "news": "ge_poc_news_v1", "filings": "ge_poc_filings_v1" },
  "chat_model": "gpt-6-luna (temperature omitted)",
  "embedding_model": "text-embedding-3-small / 512"
}
```

`observation` is a JSON string holding an array of envelopes (T01's verified shape). Accept items that are either the envelope itself or `{ "json": envelope }`. A plain-text observation, such as n8n's `There was an error: "…"`, is an unreadable observation.

Output:

One item with two parts, `record` (interface §4) and `audit_row` (§3.3 Table 2):

```json
{
  "record": {
    "status": "ok",
    "answer": "Apple (AAPL) closed at 260.49 on 2026-04-09 ...\n\nPrices: not among the 23 tracked tickers: NFLX.",
    "citations": [],
    "calculations": [{ "ticker": "AAPL", "operation": "lookup", "value": 260.489990234375, "unit": "price" }],
    "tools_called": ["get_prices"],
    "evidence_status": "found"
  },
  "audit_row": {
    "timestamp": "…", "execution_id": "fixture-F02", "question": "…", "status": "ok", "evidence_status": "found", "answer": "…",
    "tools_called": "[{\"tool\":\"get_prices\",\"input\":{…},\"status\":\"ok\",\"evidence_status\":null,\"filters_applied\":null,\"returned_count\":1,\"message\":null}]",
    "returned_chunk_ids": "[]", "cited_chunk_ids": "[]", "citation_check_passed": true, "citation_fault_detail": null,
    "agent_status_tag": null, "agent_draft": null, "error_detail": null, "iteration_count": 2, "agent_latency_ms": 0,
    "chat_model": "gpt-6-luna (temperature omitted)", "embedding_model": "text-embedding-3-small / 512",
    "memory_keys": "{\"news\":\"ge_poc_news_v1\",\"filings\":\"ge_poc_filings_v1\"}", "run_config": "{…}"
  }
}
```

**`calculations` entries.** Each successful `get_prices` result gives one entry: `{ ticker, operation, value, unit }`. The value depends on the operation:
- `lookup`: the close, unit `price`;
- `pct_change`: the `value`, unit `percent`;
- `range_summary`: its `pct_change`, unit `percent` (or `null`);
- `latest_n`: the last close, unit `price`.

Keep the full result available for grounding. `price` means the instrument's own currency, which `ge_prices` doesn't store (§3.4).

**Other fields.**
- `iteration_count` is the number of model turns. If the steps don't show which calls shared a turn, use the number of `intermediateSteps` plus 1 (an upper bound when tools were bundled), and say which method you used.
- `agent_latency_ms` is `Date.now() − started_at` (it reads near 0 in the harness).

Nodes expected:

A temporary harness, `GE · answer record tests (HQ#69, temporary)`, exported to `n8n/ge-answer-record-tests.json`:

| Node | Type | Purpose |
|---|---|---|
| `Run Answer Record Tests` | manualTrigger | Start |
| `Fixture Cases` | code | Emits one item per case below, each with its expected `record` fields and `audit_row` fields |
| `Build Answer Record` | code, run once **for each item** | The production node. T08 copies it byte for byte |
| `Build Error Record` | code, run once for each item | The production node for the agent-failed and `Build Answer Record`-threw paths. The harness feeds it the error-output shape: `{ error: { message }, intermediateSteps? }` plus the context fields |
| `Compare to Expected` | code | Compares each item with its expected values; outputs pass or fail per case, with the differing fields |
| `Test Report` | code | Totals |

Both production nodes read only their input item, and no other node by name. In T08 they sit right after the agent, and there are no fixtures.

**Rules (§6.5, in this order: step 1 → 2a → 2b → step 3, Priorities 2–3 → 2c → Priority 1 → step 4)**

1. **Normalize.** For each step:
   - Parse `observation`, then read its first envelope.
   - An envelope without a known `status` (`ok | insufficient_evidence | unsupported | error`), or an unparseable observation, counts as that tool's `status: "error"` with `message` "Unreadable tool observation".
   - Build `tools_called`: the ordered tool names for the record, plus the audit entries `{ tool, input, status, evidence_status, filters_applied, returned_count, message }`. `message` is the envelope's, or `null`. `returned_count` is `items.length` for searches and `results.length` for `get_prices`.
   - Collect `returned_chunk_ids` from every search item, and `calculations` from each `get_prices` call with `status: "ok"`.
   - **Flag a news fallback (fix round 2, §6.5 step 1):** a `search_news` call with `status: "ok"`, `evidence_status` `found` or `weak`, a non-blank trimmed `toolInput.ticker`, and no `"ticker"` in `filters_applied`. Keep the ticker as given (trimmed, not upper-cased or aliased) for the fixed lines. Its ids stay in `returned_chunk_ids`. Only `search_news` is checked, since `search_filings` can't fall back. The audit entry is unchanged, because `input` and `filters_applied` already show the fallback.
2. **2a, control line.** If the last non-blank line is exactly one of these, store its value as `agent_status_tag` and remove the line:
   - `STATUS_OVERRIDE: insufficient_evidence`
   - `STATUS_OVERRIDE: unsupported`
   - `STATUS_OVERRIDE: ambiguous`

   If the remaining text still matches `/status[\s_-]*override/i`, it's a control-line fault (`error_detail.stage: "control_line"`).
3. **2b, citation markers.** Find markers exactly as §6.5 step 2b lists them:
   - bracketed IDs, with the prefix, digit-only and D4-shape rules, and the Markdown-link exception;
   - anything inside `【…】`;
   - unbracketed `news:` / `filing:` / `filings:` with no space after the colon. Strip trailing punctuation and Markdown emphasis (`*`, `_`, `~`, backtick) from the match. If nothing is left after the colon, it isn't a marker (fix round 3). So `**News:**` and `**On the CEO news:**` aren't markers, while `news:1`, `**news:1**` and `` `filing:112:1` `` give the malformed ids `news:1` and `filing:112:1`.

   §6.5 exempts only the unbracketed `news:` / `filing:` form inside URLs. For that exemption, a URL ends at whitespace or at any of `<`, `>`, `"`, `[`, `]`, `【` and `】`. So a bracketed marker written right after a URL, as in `https://example.com/a[N0499]`, is still a marker (fix round 1).

   Take the ID part before the first `|` and split it on `,` and `;`. Sort each ID with the constant `^(?:N\d{4}|[A-Z]+-p\d{3}-c\d{2})$` into `malformed_citations`, `invalid_citations` (well-formed, but not returned) or `valid_citations`. Any malformed or invalid ID is a citation fault with `reason: "invalid_or_malformed_id"`.
4. **Step 3, Priorities 2 and 3 (provisional status).**
   - Usable evidence is any search with `evidence_status` `found` or `weak` **that isn't a flagged news fallback** (fix round 2), or any `get_prices` call with `status: "ok"` and at least one result. With usable evidence, the provisional status is `ok`. `evidence_status` is `found` if any search found or prices are ok, else `weak`.
   - Otherwise `evidence_status` is `none`, and the status comes from these cases, checked in order:
     - **no tool ran:** the tag, or `insufficient_evidence` by default;
     - **every call `unsupported`:** `unsupported`;
     - **anything else:** `insufficient_evidence`.

     The tag is ignored once any tool ran.
5. **2c, grounding (only when 2b found no fault and the provisional status is `ok`).**
   - When a usable search (rule 4's definition, so not a flagged fallback) returned chunks, require at least one valid citation. **Exception:** none is needed if `calculations` is non-empty and passes the price check below. This proxy for §6.5's "relied solely on `get_prices`" keeps the hole Leo left open in question 20(b).
   - When `calculations` is non-empty, every calculation's ticker and its exact `actual_date`, or `start.date` and `end.date`, must appear in the agent's text, before any step-4 lines are added.
   - Failures give `reason` `missing_document_citation` or `missing_price_grounding`.
6. **Priority 1 (any fault means `status: "error"`):** a tool error, a control-line fault, or a citation fault. If several apply, the first in this order sets the text: tool, control line, citation. All of them are recorded.
7. **Step 4, broker text.** The exact texts are below.
   - **`ok`:** the agent's text (tag line removed), then a blank line and the fixed lines below, built call by call in call order. Identical lines appear once, at their first position; with none, nothing is added.
     - **each `get_prices` call, whatever its status:** first, for each entry in `results` in order, these lines in this order: the one-observation line (`operation` `range_summary` and `pct_change` `null`), the instrument line (`instrument_note` present), the data-quality line (`data_quality_warning` present), and the unconfirmed line (`actual_date`, else `end.date`, is `2026-04-22` or later). Then one insufficient-observations line per `insufficient_tickers` entry, then the not-tracked line if `unsupported_tickers` is non-empty. The first four lines are fix round 2;
     - **each flagged news fallback** (fix round 2): the news-fallback line for `ok`.
   - **`insufficient_evidence` / `unsupported`:** the refusal heading, then the per-tool lines, then the coverage line. Identical per-tool lines appear once, in the order of their first call, as on `ok` (question 39, Leo 2026-12-07; §6.5 v1.17 Part H). A flagged news fallback's per-tool line is the news-fallback line for refusals (fix round 2). A refusal never has `ok` price results, so the four new price lines can't appear there.
   - **`ambiguous`:** the clarification text only.
   - **`error`:** the fixed text for the fault.

   On `insufficient_evidence`, `unsupported` and `ambiguous`, `agent_draft` keeps the agent's text with the tag line removed. On `ok` it's `null`. On `error`, the draft goes in `error_detail.raw_answer` or `citation_fault_detail.raw_answer`.
8. **Record fields.**
   - `citations` is `valid_citations`.
   - On `error`, `calculations` is empty, and `citations` is also empty unless the fault is a citation fault, which keeps `valid_citations`.
   - `evidence_status` is the computed value when tool results exist, else `none`.
   - Invariant: `insufficient_evidence`, `unsupported` and `ambiguous` always go with `evidence_status: "none"`.

**Exact fixed texts (§6.5 step 4)**

- Refusal heading: `I can't answer this from the data.`
- Price, insufficient observations: `Prices: not enough observations for <ticker> in that period; its data runs from <available_from> to <available_to>.`
- Price, not tracked: `Prices: not among the <supported_tickers.length> tracked tickers: <unsupported_tickers joined by ", ">.`
- Filings not covered: `10-Q filings: only Alphabet, Amazon, Apple and Tesla are covered.`
- News none: `News: no matching articles were retrieved in today's search.`
- Filings none: `10-Q filings: no matching excerpts were retrieved in today's search.`
- Coverage: `The data covers news from 2026-04-17 to 2026-04-22 12:28:08 UTC, prices for 23 tickers from 2025-10-23 to 2026-04-23, and excerpts of the 10-Qs of Alphabet, Amazon and Tesla (quarter ended 2026-03-31) and Apple (quarter ended 2026-03-28). Filing dates are not in the data.`
- Clarification: `Please specify which company, ticker, or time period you are asking about so I can check the relevant data.`
- **Fix round 2 (§6.5 v1.17 Part I):**
  - News fallback, on `ok`: `News: no articles matched <ticker>; any news mentioned is general context, not specific to <ticker>.`
  - News fallback, on a refusal: `News: no articles matched <ticker> in today's search.`
  - Price, one observation: `Prices: <ticker> has one observation in that period, so no change can be computed.`
  - Price, instrument note: `Prices: <ticker>: <instrument_note>.`
  - Price, data quality: `Prices: <ticker>: <data_quality_warning>` (no full stop added; the tool's text already ends with one).
  - Price, unconfirmed: `Prices: the latest <ticker> record is dated <date>, the latest record in the data; its status is unconfirmed.`
- Agent failed, control line, `Build Answer Record` threw: `I couldn't complete this request, so there is no answer to show. Please try again. Reference: <execution_id>.`
- Tool failed: `I can't give you a complete answer: <failed tools> isn't available right now. Nothing has been filled in from other sources. Please try again. Reference: <execution_id>.` The tools are named `news search`, `filings search` and `the price lookup`, joined by `, ` with `and` before the last.
- Citation fault: `Unable to verify one or more source citations in the generated response. Please retry or review the audit log. Reference: <execution_id>.`

Lines are joined with a newline, and the refusal heading is followed by a blank line. Report any wording difference from §6.5 rather than choosing yourself. Question 39's dedupe of refusal lines (rule 7) is now in §6.5 itself (v1.17 Part H).

Test data:

Every case is a fixture: an agent `output` plus `intermediateSteps` whose envelopes follow the tools' accepted contracts (T03–T05).
- Use real ids and values: `N0000`, `N0305`, `N0489`, `TSLA-p125-c02`, and AAPL's 2026-04-09 close of 260.489990234375 from load 113.
- Build at least four envelopes from saved outputs of real runs, to confirm the shape: T03 child 38 (P08), T04 execution 151 (Q01), T05 execution 134, and one `none` reply. Read them through n8n or MCP; database reads stay read-only (question 37).
- **Fix round 2:** take the eight `get_prices` envelopes for J01, J02 and K01–K06 from real calls to the accepted `GE · price tool` with the arguments listed in the cases (it calls no model, so 0 paid calls), and record their execution ids. Build the news-fallback envelope to T04's contract, with `status: "ok"`, `evidence_status: "found"`, `filters_applied: []` and real item `N0000`. Copy the shape from a saved T04 fallback run if one exists; don't run `GE · search news`, which makes an embedding call. In D4, MSFT, NFLX, 0700.HK and the FX pairs have no tagged articles, so a fallback is realistic for them. AAPL has 16, so it isn't.

Acceptance criteria:

All 0 paid calls. Each case must match every listed field.

- [ ] **Citations that pass** (`ok`, `citation_check_passed: true`):
  - A01 `[N0000]` (returned);
  - A02 `[TSLA-p125-c02]`;
  - A03 full copied headers for both sources: `[N0000 | DW (English) | "…" | 2026-04-21T11:17:00Z | https://…]` and `[TSLA-p125-c02 | Tesla, Inc. | 10-Q period ended 2026-03-31 | PDF page 125]`, both returned;
  - A04 `[N0000]` together with `[price-to-earnings]`, `[news-driven]`, `[News: Apple CEO Transition](https://example.com/a)`, `[Source: Reuters](https://example.com/b)`, `[N/A]`, `[TSLA]` and `[sic]`. `citations` is `["N0000"]` only;
  - A05 (fix round 1) search `found` returning `N0000`, and the only citation glued to a URL: `Apple named a new CEO, see https://example.com/a[N0000]`. Gives `ok`, `citations: ["N0000"]`. The first build gave `error`, `missing_document_citation`.
- [ ] **Malformed citations** (each beside a valid `[N0000]`; `status: "error"`, citation-fault text, `reason: "invalid_or_malformed_id"`, the bad id in `malformed_citations`, `citations: ["N0000"]`):
  - B01 `[news:1]`, B02 `[filing:112:1]`, B03 `[N00]`, B04 `[n0000]`, B05 `[TSLA-p125]`, B06 `[AAPL-p88-c4]`, B07 `[news:abc]`, B08 `[1]`, B09 `[price:TSLA]`, B10 `[source:1]`;
  - B11 an unbracketed `news:1`, B12 an unbracketed `filing:112:1`;
  - B13 `[N0000abc]`.
- [ ] **Markdown labels (fix round 3)** (search `found` returning `N0000`):
  - L01 `**On the CEO news:** Tim Cook will step down as Apple CEO. [N0000]`, L02 `**News:** Tim Cook will step down as Apple CEO. [N0000]` and L03 `Apple leadership news:. Tim Cook will step down as Apple CEO. [N0000]` each give `ok`, `citation_check_passed: true`, `citations: ["N0000"]`, and the draft unchanged as `answer`. The accepted node gives `error` for all three;
  - L04 `Tim Cook will step down as Apple CEO. [N0000] See **news:1** for more.` and L05 the same with `` `filing:112:1` `` in backticks give `error`, `invalid_or_malformed_id`, with `malformed_citations` `["news:1"]` and `["filing:112:1"]` (the accepted node kept the trailing `**` or backtick in the id).
- [ ] **Fabricated citation:**
  - C01 `[N0499]` (well-formed, not returned) gives `error`, `invalid_citations: ["N0499"]`, and `raw_answer` holding the draft;
  - C02 (fix round 1) `Apple named a new CEO [N0000], see https://example.com/a[N0499]`, search returning `N0000`: the same result as C01, with `citations: ["N0000"]`;
  - C03 (fix round 1) as C02, with `【N0499】` glued to the URL instead. The first build gave `ok` for both.
- [ ] **Grounding:**
  - D01 a price-only answer naming `AAPL` and `2026-04-09` gives `ok`, `citation_check_passed: true`, `citations: []`;
  - D02 the same answer without `2026-04-09` gives `error`, `missing_price_grounding`;
  - D03 search `found`, no citation, no prices gives `error`, `missing_document_citation`;
  - D04 search `found`, no citation, with a grounded price gives `ok` (the question 20(b) proxy, recorded as such).
- [ ] **Mixed sources:**
  - E01 (Q01's narrow window): news `found` and cited, plus `pct_change` AMZN `insufficient_evidence` (1 observation, 2025-10-31 to 2026-04-22). Gives `ok`, with the answer ending in a blank line and then `Prices: not enough observations for AMZN in that period; its data runs from 2025-10-31 to 2026-04-22.`;
  - E02 prices `ok` and grounded, plus news `none`: `ok`, nothing appended.
- [ ] **Mixed tickers:**
  - F01 `lookup ["AAPL","NFLX"]` with `date_to` 2025-10-23 (`insufficient_evidence`) gives `insufficient_evidence`, `evidence_status: "none"`. The text is exactly the heading, a blank line, the AAPL insufficient-observations line (2025-10-24 to 2026-04-20), the NFLX not-tracked line, and the coverage line;
  - F02 one mixed call for April 9 gives `ok`, the AAPL close, and the answer ends `Prices: not among the 23 tracked tickers: NFLX.`;
  - F03 separate AAPL (`ok`) and NFLX (`unsupported`) calls give the same text as F02;
  - F04 AAPL and MSFT on April 17 give `ok` with no line appended;
  - F05 two calls that both report NFLX give the line once.
- [ ] **Status partition:**
  - G01 `search_filings` `ok`/`none` only gives `insufficient_evidence` and the filings-none line;
  - G02 `get_prices` `unsupported` plus `search_filings` `ok`/`none` gives `insufficient_evidence`;
  - G03 `get_prices` `unsupported` plus `search_filings` `unsupported` gives `unsupported`, with both lines;
  - G04 (Q05): `get_prices ["NFLX"]` `unsupported`, `search_news` `ok`/`none` and `search_filings` `unsupported` give `insufficient_evidence`. The audit `tools_called` holds per-call `unsupported` and each `message`, and the `none` call's `message`;
  - G05 `search_news` `ok`/`none` only gives `insufficient_evidence`;
  - G06 (question 39) two `search_news` calls, both `ok`/`none`: `insufficient_evidence`. The text is exactly the heading, a blank line, the news-none line **once**, and the coverage line. The audit `tools_called` still has both calls;
  - G07 (question 39) `get_prices ["NFLX"]` `unsupported`, then `search_filings` `unsupported`, then `get_prices ["NFLX"]` `unsupported` again: `unsupported`. The text is exactly the heading, a blank line, the NFLX not-tracked line once, the filings-not-covered line, and the coverage line. The audit `tools_called` has all three calls.
- [ ] **Control line:**
  - H01 no tool, with the tag `insufficient_evidence` (a "filed this week" question): `insufficient_evidence`, the heading and coverage line only, `agent_status_tag` set, the draft in `agent_draft` without the tag line;
  - H02 no tool, no tag (an answer from memory): `insufficient_evidence`, the draft kept;
  - H03 no tool, tag `ambiguous`, and a draft containing a factual premise: the clarification text only, the premise only in `agent_draft`;
  - H04 `search_filings` `found`, cited, plus a tag: the tag is ignored, the tag line removed and logged, `ok`;
  - H05 `search_filings` `found`, uncited, plus a tag: `error`, `missing_document_citation`;
  - H06–H11 control-line faults: each gives `error`, `stage: "control_line"`, the agent-failed text, and the line never in `answer`. The cases are wrong case, bold, an unknown value, the tag repeated twice, the tag followed by more text, and `status-override` inside quoted article text;
  - H12 a `none` search, then an answer from memory: `insufficient_evidence`, fixed text, draft kept.
- [ ] **Errors:**
  - I01 `search_news` returns the empty-store `error`: `error`, `stage: "tool"`, text naming `news search`, `failed_tools` with the message, the draft as `raw_answer`;
  - I02 `get_prices` observation `There was an error: "boom"`: a tool error naming `the price lookup`;
  - I03 two failed tools are both named;
  - I04 a tool error plus a citation fault: the tool text wins, and both are recorded;
  - I05 `Build Error Record` for the agent's Max Iterations error: the agent-failed text, `stage: "agent"`, `tools_called` from any steps the error output carries, else `[]`;
  - I06 `Build Error Record` after `Build Answer Record` threw: the same text, `stage: "answer_record"`.
- [ ] **Audit row:** for A01, F01, H03 and I01, `audit_row` has all 20 Table 2 columns:
  - JSON columns are strings, and `citation_check_passed` is a boolean;
  - `agent_draft` follows rule 7;
  - `citation_fault_detail` and `error_detail` are `null` when not used.
- [ ] **News fallback (fix round 2).** The price envelope comes from the price tool; the news envelope is a fallback for the ticker shown:
  - J01 `get_prices` `lookup`, `tickers: "NFLX"` (`unsupported`), then a `search_news` fallback for `NFLX`, with the draft `Netflix is not in the price data.`: `insufficient_evidence`, `evidence_status: "none"`. The text is exactly the heading, a blank line, `Prices: not among the 23 tracked tickers: NFLX.`, `News: no articles matched NFLX in today's search.` and the coverage line. The first build gives `error`, `missing_document_citation`;
  - J02 `get_prices` `lookup`, `tickers: "MSFT"`, `date_to: "2026-04-17"`, then a `search_news` fallback for `MSFT`, with the draft `Microsoft (MSFT) closed at 422.79 on 2026-04-17.`: `ok`, `citations: []`, `citation_check_passed: true`, calculations MSFT 422.7900085449219. The answer is the draft, a blank line, and `News: no articles matched MSFT; any news mentioned is general context, not specific to MSFT.`;
  - J03 only a `search_news` fallback for `NFLX`, with the draft `Netflix news: a related article [N0000].`: `insufficient_evidence`, the heading, a blank line, the NFLX refusal fallback line and the coverage line. `citation_check_passed: true` and `citations: ["N0000"]` (the fallback's ids stay valid; rule 8), and the draft is in `agent_draft`. The first build gives `ok`;
  - J04 (control) a `search_news` call for `NFLX` with `since: "2026-04-23"` that returns `ok` / `none` with `filters_applied: ["since"]`: `insufficient_evidence` with the existing news-none line, not the fallback line.
- [ ] **More price lines (fix round 2).** Each answer is the draft, a blank line, then exactly these lines:
  - K01 `range_summary`, `AMZN`, `date_from: "2026-04-10"`, `date_to: "2026-04-13"` (one row, 2026-04-13, `pct_change: null`), draft `AMZN had one record from 2026-04-13 to 2026-04-13, a close of 239.89.`: `ok`, calculations AMZN `range_summary` value `null`. Line: `Prices: AMZN has one observation in that period, so no change can be computed.`;
  - K02 `lookup`, `SPY`, `date_to: "2026-04-01"`, draft `SPY closed at 655.24 on 2026-04-01.`: `Prices: SPY: S&P 500 ETF (not the S&P 500 index).`;
  - K03 `lookup`, `USDJPY=X`, `date_to: "2026-03-30"` (an OHLC-anomaly row), draft `USDJPY=X closed at 160.23 on 2026-03-30.`: `Prices: USDJPY=X: Source row has high below open or close, or low above them; values shown as recorded.`;
  - K04 `lookup`, `AMZN`, no dates (`actual_date` 2026-04-22, `days_stale: 0`, `exact_match: true`), draft `The latest AMZN record, dated 2026-04-22, shows a close of 255.36.`: `Prices: the latest AMZN record is dated 2026-04-22, the latest record in the data; its status is unconfirmed.`;
  - K05 `lookup`, `0700.HK`, no dates, draft `The latest 0700.HK record, dated 2026-04-23, shows a close of 495.20.`: the unconfirmed line for 0700.HK dated 2026-04-23 (every ticker by date, question 40(c));
  - K06 (order) `lookup`, `tickers: "SPY, AMZN, NFLX"`, no dates, then a `search_news` fallback for `NFLX`, draft `SPY closed at 655.24 on 2026-04-01; the latest AMZN record, dated 2026-04-22, shows 255.36.`: `ok`, with the SPY instrument line, the AMZN unconfirmed line, the NFLX not-tracked line and the NFLX `ok` fallback line, in that order.
- [ ] **Invariant:** across every case, `insufficient_evidence`, `unsupported` and `ambiguous` go with `evidence_status: "none"`.
- [ ] **Benchmarks:** a T07 section in `docs/benchmarks.md` with the case table, pass or fail, and 0 paid calls. After fix round 1: all 57 cases, the new execution id, and both production nodes' SHA-256 checksums (`Build Error Record`'s should not change). Keep execution 186's result as the first build's row.
- [ ] **Exports:** the harness exported; the two production nodes are named exactly as above; no keys.
- [ ] **Fix round 1 is limited to** the two `Build Answer Record` changes above and the five new fixtures. No other production-node change.
- [ ] **Fix round 3:** the 67 earlier cases pass unchanged and L01–L05 pass, 72 in all. `Build Error Record` stays byte-identical (`6cf78e44…`). In `docs/benchmarks.md`, add a "Fix round 3" part: the execution id, the five new rows, both checksums and 0 paid calls. Only the unbracketed-marker rule changes in `Build Answer Record`.
- [ ] **Fix round 2:** the 57 earlier cases pass unchanged, and J01–J04 and K01–K06 pass, for 67 in all. `Build Error Record` stays byte-identical (`6cf78e44…`). In `docs/benchmarks.md`, add a "Fix round 2" part: the execution id, the ten new rows, the price-tool execution ids used for the envelopes, both checksums and 0 paid calls. Keep the earlier rounds' records. Only the fix round 2 rules change in `Build Answer Record`.

Out of scope:

- The agent, its prompt, the tools' wiring, the audit write, the judge hook and live questions (T08). E3 (T09).
- The E10 built-in fallback's `Normalize Fallback Observations` (Phase 5).
- Any change to the tool workflows, `docs/ARCHITECTURE.md` or the interface. If a §6.5 rule can't be implemented as written, stop and report it under Open questions.
