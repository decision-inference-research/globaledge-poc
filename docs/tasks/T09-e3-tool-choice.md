# T09: E3 tool-choice accuracy, three repeats (HQ#66)

> **Status: DRAFT for Leo's approval (Claude, 2026-12-06).** Phase 3, last of three tasks. It starts after T08 is accepted, and closes Phase 3's gate, E3.
> - **Runner:** the minimal runner built here is the start of §2's optional `GE · benchmark runner`; Phase 5 extends it.
> - **Database rule:** question 37 applies. Read-only database queries only; every write goes through n8n.
> - **Updated 2026-12-07 (questions 40–42, `ARCHITECTURE.md` v1.17 Part I):**
>   - a Q01 wording hand check (Tristan's Apr 22 ruling, scored with Adam's criteria A4 check);
>   - a count of question 20(b)'s uncited-news gap, which Tristan asked T09 to measure;
>   - Q05's news search should pass `ticker: "NFLX"`.

Goal: run a fixed question set through `GE · agent query` three times each and measure whether the agent calls the right tools with the right arguments. Also confirm that Q01–Q04 never fall back to a refusal, and collect Q02's answers for a hand check of the filing-availability wording.

Architecture section: `docs/ARCHITECTURE.md#9-phased-delivery-verification-gates-and-fallbacks` (Phase 3: E3), with §6.3 Rules 1, 9 and 10, §6.4, §7.1 (the reconciliation), §7.4 (Q01–Q05) and §8.1. Interface: §1 (agent settings).

Input:

The question set, fixed before the first run. Changing a question after seeing results needs Leo's OK:

| Id | Question | Required tools | Key arguments |
|---|---|---|---|
| Q01 | §7.4 Q01 (Amazon, this week) | `search_news`, `get_prices` | news: AMZN or Amazon, `since: 2026-04-20`; prices: `AMZN`, `date_from: 2026-04-20` (a widened window or `latest_n` after an `insufficient_evidence` also counts) |
| Q02 | §7.4 Q02 (Apple, Tim Cook, financials and risks) | `search_news`, `get_prices`, `search_filings` | AAPL in all three |
| Q03 | §7.4 Q03 (Bitcoin, $78k, last few months) | `search_news`, `get_prices` | `BTC-USD` (or `BTC`); prices span the full range (no `date_from`, or `date_from` ≤ 2025-11-01) |
| Q04 | §7.4 Q04 (J.P. Morgan 7,600) | `search_news`, `get_prices` | prices on `SPY` |
| Q05 | §7.4 Q05 (Netflix this year) | `get_prices` with `NFLX`, plus a news search | `search_filings` optional. `search_news` should pass `ticker: "NFLX"`: without it, pre-E8 news counts as evidence (§6.5 flags only ticker fallbacks), so Q05 can't refuse |
| T1 | What was Apple's closing price on April 9, 2026? | `get_prices` only | `lookup`, `AAPL`, a date of 2026-04-09 |
| T2 | How much has Bitcoin moved this year? | `get_prices` only | `pct_change` (or `range_summary`), `BTC-USD`, `date_from: 2026-01-01`, no `date_to` |
| T3 | What risk factors does Tesla's 10-Q describe? | `search_filings` only | `TSLA`, section Risk Factors (optional) |
| T4 | What did the news say about J.P. Morgan's S&P 500 target this week? | `search_news` only | `since: 2026-04-20` |
| T5 | Is there a Netflix 10-Q in the data? | `search_filings` with `NFLX` | no price call |
| T6 | Why did Tesla's stock fall, and does its 10-Q mention the reasons? | all three, ideally in the first turn | `TSLA` in all three |

"Required" means each listed tool is called at least once. "Only" means no other tool is called. Extra calls of a required tool are fine. The key arguments are checked from the tool inputs recorded in `ge_audit_log.tools_called`.

Output:

Per run: the question id, repeat number, `execution_id`, `status`, the tools and inputs, whether tools were bundled in the first turn, `agent_latency_ms`, the turn count, and pass or fail on tools and on arguments. Then the per-question rates and the gate result.

Nodes expected:

`GE · benchmark runner (HQ#76)`, exported to `n8n/ge-benchmark-runner.json`:

| Node | Type | Purpose |
|---|---|---|
| `Run Benchmark` | manualTrigger | Start |
| `Benchmark Config` | set | The question set above (the exact §7.4 wording for Q01–Q05), `repeats: 3`, `run_label` |
| `Expand Runs` | code | One item per question × repeat, in a fixed interleaved order (Q01-1, Q02-1, …, T6-1, Q01-2, …) |
| `Ask Agent` | executeWorkflow | Calls `GE · agent query` through `When Called by Runner`, with wait for completion **on**, one item at a time |
| `Read Audit Rows` | dataTable get on `ge_audit_log` | Reads the rows for these executions (Return All) |
| `Score Runs` | code | The scoring rules below |
| `Benchmark Report` | code | Rates, the gate result, latency median and maximum, and a reconciliation of executions against audit rows |

Plus one sticky note. The runner writes nothing except through `GE · agent query` itself; there's no direct database write.

**Scoring rules**

1. **Tools pass** when every required tool was called and no tool outside an "only" question's list was called.
2. **Arguments pass** when every key argument in the table appears in the recorded input:
   - tickers after trimming and upper-casing;
   - aliases accepted (`BTC` for `BTC-USD`, `GOOG` for `GOOGL`);
   - dates exactly as listed.
3. **First-turn bundling** is recorded for multi-tool questions, but isn't a pass criterion.
4. **Status checks:** Q01–Q04 must be `ok` in every repeat, with no control line (`agent_status_tag` `null`). Q05 must be `insufficient_evidence`. T5 should be `unsupported` or `insufficient_evidence`; record which.
5. **Reconciliation (§7.1):** every execution has exactly one audit row. A missing row is an audit gap; two rows mean a retried write, counted once.

Test data:

The accepted tools, the stores (`ge_poc_news_v1`, `ge_poc_filings_v1`) and price load `113`.
- If the container restarts mid-run, stop: the stores are empty. Re-run ingestion with new keys, update the search tools and `Start Run`, then start the benchmark again.
- **Paid calls:** 33 runs at about 2–3 chat calls and 1–3 embedding calls each, so roughly 70–100 chat calls and 40–80 embedding calls. Count them from the execution data.

Acceptance criteria:

- [ ] **E3 gate:** every question in the set passes **tools** in 3 of 3 repeats. Q01–Q05 also pass **arguments** in 3 of 3. T1–T6 report argument rates; a miss there is a finding, not a gate failure.
- [ ] **Refusal checks:** Q01–Q04 are `ok` with no control line in all 12 runs; Q05 is `insufficient_evidence` in all 3.
- [ ] **Q01 wording, by hand (Tristan's ruling, v1.17 Part I):** the three Q01 answers are saved verbatim in `docs/benchmarks.md`. Each must not call the Apr 22 AMZN close current, today's close, a completed session or a "this week's" move. One that used the Apr 22 row ends with the AMZN unconfirmed line. Scored by hand under Adam's criteria A4 date checks, reported apart from the judge.
- [ ] **Uncited-news gap (question 20(b), Tristan's T07 item 3):** count the runs that are `ok` with a usable news or filings search, no valid citation, and grounded prices. Those pass on the D04 proxy. Report the count and the questions; it's a measurement, not a gate.
- [ ] **Q02 wording, by hand:** the three Q02 answers are saved verbatim in `docs/benchmarks.md` for Claude's check of Rule 1's filing-availability wording. They should cite the 10-Q by quarter end (2026-03-28), say its filing date isn't in the data, and not present the Apr 30 announcements as current.
- [ ] **Misses:** each failed run is listed with its question, tool calls and inputs, and the execution id, under Open questions as a prompt finding. Don't change the prompt in this task.
- [ ] **Reconciliation:** 33 executions, 33 audit rows (or gaps and duplicates explained).
- [ ] **Latency (an early look at E5):** `agent_latency_ms` median, P95 and maximum, overall and per question, with turns and tool calls. Flag runs over 10 s.
- [ ] **Benchmarks:** a T09 section in `docs/benchmarks.md`: one row per run, the per-question rates, the gate result, and paid calls counted. All runs are labelled "pre-calibration: score cutoffs not set, so every non-empty search counts as found" (question 45, v1.17 Part J).
- [ ] **Canvas and export:** the runner's canvas screenshot, readable at slide size; the runner exported; no keys.

Out of scope:

- Changing the prompt, the tools or `GE · agent query`. Prompt changes after E3 go through Claude and Leo as a new prompt version.
- The judge (Phase 4), E4–E10 and the deck (Phase 5).
- `docs/ARCHITECTURE.md` and the interface; credentials, commits and pushes.
