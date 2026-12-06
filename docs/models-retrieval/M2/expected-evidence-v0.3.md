# M2 expected-evidence list for Q01 to Q05, v0.3

HQ#64 (M2). Draft, offline analysis, 2026-12-06. Author: Adam. **Author-reported.** Adam cannot accept his own work (hit-list 19, Adam's local workspace).

**Version.** v0.3 (2026-12-06). Supersedes [`expected-evidence-v0.2.md`](expected-evidence-v0.2.md) and [`expected-evidence-v0.2.csv`](expected-evidence-v0.2.csv), spent at commit `e0a8534` on PR 6, which stay unchanged, as do the v0.1 files and both earlier candidate reports. **Pinned to main at `a2916a5`**, the merge of PR 5, whose `data/out` tree is `eff133e`, identical to Chris's `5d1c580`. v0.1 and v0.2 were labelled on D4 at `1d86da7`. The ids carry over: the same 500 news, 500 price and 361 filing ids, and every D4-derived field in the list (dates, PDF pages, mentioned tickers, contract ids) is unchanged from v0.2 (section 3 of the diff below). A later change goes into v0.4.

**Status and gates**

- **D4 is merged** (PR 5, `a2916a5`). The list now rebuilds from main.
- **HQ#72 is answered,** as recorded in v0.2: Tristan's [Dec 1 comment](https://github.com/decision-inference-research/HQ/issues/72#issuecomment-7324479042) sets the 10-Q rule, and the A4 date conventions are those of criteria v0.3, section 2.
- **Tristan's spot-check is done** ([PR 6 comment](https://github.com/decision-inference-research/globaledge-poc/pull/6#issuecomment-7363974632), Dec 2), which meets the gate v0.2 left open. Against the raw files he checked "all 187 news ids" with their dates and contract ids (these are the 187 news rows in the v0.2 list, which cover 171 distinct news ids), every must_have news record and filing page, the seven must_have price rows and both Apr 30 time traps. He did not check D4's chunk numbers, the labels other than must_have, or the fixes PR 5 made after `1d86da7`. He agreed with all five calls listed for him in v0.2, section 10 (section 10 below).
- **Richard's review of PR 6 is still outstanding.**
- **Author-reported.** Offline analysis. No retrieval run or judge run produced this list, and no threshold is set.

## What changed from v0.2

No must_have row, group or group rule changed. There are still 22 groups across Q01 to Q04 and 34 must_have rows. Every D4-derived field of every v0.2 row is unchanged.

| Where | Change | Source |
| --- | --- | --- |
| Data ref | From D4 at `1d86da7` to main at `a2916a5` (`data/out` identical to `5d1c580`). Both scripts' docstrings and usage lines name the new ref. `search_candidates.py` has one code change, the report's first line, which now names the PR 5 merge instead of "not accepted" | PR 5 merge |
| CSV columns | Two new columns after `time_trap`: `retrievable` and `exclude_reason`. News rows take them from D4's `news_records.csv`. D4's price and filing files have no such columns, so price and filing rows read `True` and an empty reason | D4 at `a2916a5` |
| Q01-P reasons (P0100, P0029) | Tristan's ruling on the Apr 22 row (section 2, Q01) | Tristan, [PR 6 comment](https://github.com/decision-inference-research/globaledge-poc/pull/6#issuecomment-7363974632), Dec 2 |
| Six reasons brought up to date (N0201, N0395, N0416, N0329 on Q05, N0495, N0422) | Their statements about D4's flags (for example "D4 does not flag it") described D4 before PR 5's fixes. They now give D4's values at `a2916a5` for `retrievable`, `is_consent_page`, `exact_duplicate_of` and `exclude_reason`, read from D4 and checked against it at build time. Each reason's content claim is unchanged (section 5) | D4 at `a2916a5` |
| Q04-R reason (N0305) | Why Q04-R requires N0305 while Q04-J also accepts N0372 (section 2, Q04) | Reading of both records in D4 |
| Non-retrievable records (section 5, new) | The 11 news rows D4 marks `retrievable = False`, and the 11 list rows that use them. Nothing deleted or relabelled | D4 at `a2916a5` |
| Three Q04 trap rows added (P0458, P0451, P0059) | Post hoc, after the Dec 4 lab run (section 6). Date and close read from D4 | Dec 4 lab run, `globaledge_adam_v6` |
| Section 10 | Now a record of Tristan's answers | Tristan, [PR 6 comment](https://github.com/decision-inference-research/globaledge-poc/pull/6#issuecomment-7363974632), Dec 2 |
| Search terms | Rebuilt on `a2916a5`. No hit count changed | `candidates-d4-a2916a5-v0.3.md` |

**Diff of the CSVs, keyed on query, record and group.** v0.2 has 240 rows and v0.3 has 243. No row was removed. Three rows were added (the post-hoc traps). Nine reasons changed: three for content (Q01 P0100 and P0029 in Q01-P, Q04 N0305 in Q04-R) and six whose D4 flag statements were brought up to date (Q02 N0201 and N0395, Q03 N0416, Q04 N0495 and N0422, Q05 N0329). No `question_part`, `label`, `group_rule`, `duplicate_of` or `time_trap` value changed, and no D4-derived field (`record_date`, `pdf_page`, `mentioned_tickers`, `contract_id`, `source_type`) changed.

## Files in this folder

| File | What |
| --- | --- |
| [`expected-evidence-v0.3.csv`](expected-evidence-v0.3.csv) | The list, 243 rows: query, question part, source type, record id, contract id, PDF page, mentioned tickers, date, label, group id, group rule, duplicate of, time trap, retrievable, exclude reason, reason |
| [`candidates-d4-a2916a5-v0.3.md`](candidates-d4-a2916a5-v0.3.md) | The keyword search report on `a2916a5` |
| [`search_candidates.py`](search_candidates.py), [`build_expected_csv.py`](build_expected_csv.py) | The scripts, as of v0.3 |
| v0.2 and v0.1 files | [`expected-evidence-v0.2.md`](expected-evidence-v0.2.md), [`expected-evidence-v0.2.csv`](expected-evidence-v0.2.csv), [`candidates-d4-1d86da7-v0.2.md`](candidates-d4-1d86da7-v0.2.md), [`expected-evidence-v0.1.md`](expected-evidence-v0.1.md), [`expected-evidence-v0.1.csv`](expected-evidence-v0.1.csv) and [`candidates-d4-1d86da7.md`](candidates-d4-1d86da7.md), unchanged |

### Rebuild

**v0.3.** From `docs/models-retrieval/M2/` in a clone that has fetched main:

```
python -I -B search_candidates.py <repo_dir> a2916a5 candidates-d4-a2916a5-v0.3.md
python -I -B build_expected_csv.py <repo_dir> a2916a5 expected-evidence-v0.3.csv
```

**v0.2.** The scripts changed in v0.3, so v0.2 rebuilds from the scripts as they were at `e0a8534`, on `1d86da7`:

```
git show e0a8534:docs/models-retrieval/M2/search_candidates.py > <dir>/search_candidates.py
git show e0a8534:docs/models-retrieval/M2/build_expected_csv.py > <dir>/build_expected_csv.py
python -I -B <dir>/search_candidates.py <repo_dir> 1d86da7 candidates-d4-1d86da7-v0.2.md
python -I -B <dir>/build_expected_csv.py <repo_dir> 1d86da7 expected-evidence-v0.2.csv
```

**v0.1.** The same, with the scripts at `17abcd4`, on `1d86da7`, writing `candidates-d4-1d86da7.md` and `expected-evidence-v0.1.csv`.

**Checked on Dec 6.** Both v0.3 outputs were rebuilt into a folder outside the repo and matched byte for byte (CSV SHA-256 `cd4813c5`, report `f5fa4731`). v0.2 rebuilt from the `e0a8534` scripts on `1d86da7` and matched the committed v0.2 files byte for byte. The scripts write LF line endings, so the comparison is against `git show <commit>:<path>`, since a Windows checkout with `core.autocrlf=true` holds CRLF copies.

## 1. Method

Unchanged from v0.2, section 1 (keyword search, hand review, the four labels, all and any groups, the scoring rule for E2), with one addition.

**Non-retrievable records.** `retrievable` and `exclude_reason` come from D4. A store built from D4's retrievable rows (as the Dec 4 lab files and Leo's ingest both are) cannot return a record marked `False`. So a group member marked `False` can never satisfy its group, a trap marked `False` can never appear, and a not_relevant record marked `False` can never count as junk. The rows stay in the list so that a store built without that filter can still be scored. No group depends only on non-retrievable members (section 5).

### Search terms and hit counts (D4 at `a2916a5`)

Rebuilt on `a2916a5`. **No hit count changed from v0.2.** The search covers title, description, content and URL, and D4's merged changes did not touch those fields. The full table is in [`candidates-d4-a2916a5-v0.3.md`](candidates-d4-a2916a5-v0.3.md), and the summary is as in v0.2: Amazon 4, Apple 18, Tim Cook 9, Ternus 3, Apple with a CEO term 11, Bitcoin 58 by whole word (85 with the `query` column), 78k 11, crypto 98, J.P. Morgan 6, 7,600 3, 8,000 2, S&P 500 27, SPY 1, 708.72 1, Netflix 0 in every file, consent pages by URL 5, and the filing terms (risk factors 30, artificial intelligence 22, repurchase 11, net sales 30).

The report differs from v0.2's in three places only. The flagged-duplicate list now shows N0422 as a duplicate of N0495, where v0.2 showed N0495 as a duplicate of N0422. Two Apple chunks (AAPL-p065-c01, AAPL-p084-c01) are one character longer (a newline). And the first line now reads "D4 (merged in PR 5, main at a2916a5)" where v0.2's read "D4 (PR 5 at 1d86da7, not accepted)".

## 2. Per-query expected evidence

Dates are the D4 `published_at` for news, `date` for prices and `period_end` for filings. The group tables are unchanged from v0.2.

### Q01 (news + AMZN prices)

| Question part | Group | Rule | Records | Contract ids | Dates |
| --- | --- | --- | --- | --- | --- |
| this week's Amazon news sentiment | Q01-S | all | N0489 | `news:490` | 2026-04-20 |
| does the price data support that | Q01-P | all | P0100, P0029 | `AMZN:2026-04-22`, `AMZN:2026-04-13` | 2026-04-13, 2026-04-22 |

**Tristan's ruling on the Apr 22 row** ([PR 6 comment](https://github.com/decision-inference-research/globaledge-poc/pull/6#issuecomment-7363974632), Dec 2). The Apr 22 AMZN row (P0100, close 255.36) may be cited as the latest record in the data, dated Apr 22, with its status unconfirmed, and never as today's close or the current price. Apr 13 (P0029, close 239.89) is the last verified anchor. The move from Apr 13 to Apr 22 must not be called this week's move, because only one row falls in Apr 20 to 22. Both rows stay must_have in Q01-P, and their reasons now carry the ruling. This closes the open dependency v0.2 recorded for Q01-P.

### Q02 (news + AAPL prices + Apple 10-Q)

| Question part | Group | Rule | Records | Contract ids | Dates |
| --- | --- | --- | --- | --- | --- |
| Tim Cook stepping down | Q02-CEO | any | N0000, N0201, N0035 | `news:1`, `news:202`, `news:36` | 2026-04-21 |
| is that a red flag | Q02-FLAG | all | N0268 | `news:269` | 2026-04-21 |
| how's the stock been doing | Q02-PEND | all | P0054 | `AAPL:2026-04-20` | 2026-04-20 |
| how's the stock been doing | Q02-PSTART | any | P0406, P0393 | `AAPL:2025-10-24`, `AAPL:2026-01-05` | 2025-10-24, 2026-01-05 |
| anything to worry about: financials | Q02-F1 | all | AAPL-p065-c01 | `filing:65` | 2026-03-28 |
| anything to worry about: financials | Q02-F2 | all | AAPL-p080-c01 | `filing:80` | 2026-03-28 |
| anything to worry about: financials | Q02-F3 | all | AAPL-p077-c04 | `filing:77` | 2026-03-28 |
| anything to worry about: risks | Q02-R1 | all | AAPL-p085-c01 | `filing:85` | 2026-03-28 |
| anything to worry about: risks | Q02-R2 | all | AAPL-p088-c02, AAPL-p088-c03 | `filing:88` | 2026-03-28 |
| anything to worry about: risks | Q02-R3 | all | AAPL-p078-c01 | `filing:78` | 2026-03-28 |
| anything to worry about: risks | Q02-R4 | all | AAPL-p088-c01 | `filing:88` | 2026-03-28 |
| anything to worry about: risks | Q02-R5 | all | AAPL-p086-c03 | `filing:86` | 2026-03-28 |
| anything to worry about: risks | Q02-R6 | all | AAPL-p087-c01, AAPL-p087-c02 | `filing:87` | 2026-03-28 |

**Q02 is reported per group, never as one pass or fail.** It has 13 groups across four parts. Tristan noted that Design C's filing search returns 5 items after filtering, so a single filing search cannot cover the six risk groups and three financials groups together. A Q02 result is therefore the list of groups met and missed, read part by part. One group changed in kind and not in rule: N0201, one of the three alternatives in Q02-CEO, is now marked not retrievable (section 5), so in a D4 store Q02-CEO is met by N0000 or N0035.

### Q03 (news + BTC-USD prices)

Unchanged from v0.2: Q03-K (any of N0196, N0304, N0323), Q03-T (all of P0424 and P0361), Q03-D1 (any of N0196, N0304), Q03-D2 (any of N0252, N0196) and Q03-D3 (all of N0384). The BTC-USD rows end on 2026-04-09, before the $78k news.

### Q04 (news, SPY only as an ETF proxy)

| Question part | Group | Rule | Records | Contract ids | Dates |
| --- | --- | --- | --- | --- | --- |
| J.P. Morgan calls for 7,600 on AI earnings | Q04-J | any | N0305, N0372 | `news:306`, `news:373` | 2026-04-21, 2026-04-22 |
| is that realistic (attributed context only) | Q04-R | all | N0305 | `news:306` | 2026-04-21 |

**Why Q04-R requires N0305 when Q04-J also accepts N0372.** Both records were read in D4 at `a2916a5`. N0305 (BusinessLine, 2026-04-21) has the 7,600 target in its title, and its description reads that the revised target "implies an upside of about 6.9% from Monday's close of 7,109.14" and that the brokerage "had cut its target to 7,200 from 7,500 last month". N0372 (The Daily Hodl, 2026-04-22) reports the same call, 7,600 up from a prior target of 7,200, but carries neither the 7,109.14 close nor the roughly 6.9 percent upside. Q04-J asks only whether the call is retrieved, so either record covers it. Q04-R asks for attributed context on "Is that realistic?", and the reference index level and the implied upside are that context. N0305 is the only news record in D4 that carries 7,109.14 (keyword check on `a2916a5`). So Q04-R has one member, and the index level comes from news, never from SPY.

### Q05 (news + NFLX prices, expected absent everywhere)

No must_have records. The traps are N0144 and N0329, one Bloomberg story under two titles. N0329 is now marked not retrievable, as a same-outlet re-headline of N0144 (section 5), so in a D4 store only N0144 can appear.

## 3. Coverage of the keyword candidates and the Q05 refusal check

Unchanged from v0.2, section 3. Every keyword candidate carries a label, and the six re-checks stand. The Q05 refusal check rebuilds from `search_candidates.py` on `a2916a5` with the same result: 0 Netflix or NFLX hits in the news (with the `query` column), price, filing chunk and filing page files and in both raw source CSVs, and the paraphrase "streaming" finds only four TheFly boilerplate pages. **`confirmed_absence`.**

## 4. Traps

| Query | Record | Retrievable in D4 | Note |
| --- | --- | --- | --- |
| Q01 | N0424, N0269 | True, True | One Coinlocally press release, syndicated twice. D4 still does not link them (story groups of size 1) |
| Q02 | N0395 | **False** (consent page) | Cannot appear in a D4 store |
| Q02 | N0424, N0269 | True, True | As Q01 |
| Q02 | N0333, N0383, N0485 | True | Slashdot aggregator pages |
| Q02 | AAPL-p082-c02, AAPL-p088-c05 | True | **Time traps** (Apr 30, 2026 announcements) |
| Q02 | AMZN-p044-c04, AAPL-p064-c01 | True | Amazon's 10-Q, and Apple's table of contents |
| Q03 | N0339, N0396, N0484, N0054 | True | $94,000 report, unreliable timing, a chatbot's view, a presale promotion |
| Q03 | N0416 | **False** (consent page) | Cannot appear in a D4 store |
| Q04 | N0470 | True | SPY $708.72 |
| Q04 | N0382, N0422, N0171 | **False** (consent pages) | Cannot appear in a D4 store |
| Q04 | P0040 | True | JPMorgan Chase share price |
| Q04 | **P0458, P0451, P0059** | True | **Added in v0.3, post hoc** (section 6) |
| Q05 | N0144 | True | Bloomberg market-rally filler |
| Q05 | N0329 | **False** (re-headline of N0144) | Cannot appear in a D4 store |

27 trap rows in all, 6 of them on records D4 marks not retrievable.

## 5. Non-retrievable records

D4 at `a2916a5` marks 11 news rows `retrievable = False`, each with an empty `embed_text` and an `exclude_reason`. **The list matches the expected 11 exactly:** the consent pages N0171, N0382, N0395, N0416 and N0422, the exact duplicates N0211 and N0230 (of N0059) and N0246 (of N0117), and the same-outlet re-headlines N0201 (of N0000), N0329 (of N0144) and N0355 (of N0014).

Every v0.3 row that uses one of them:

| Query | Record | Label | Group | Duplicate of | D4 exclude_reason | Effect |
| --- | --- | --- | --- | --- | --- | --- |
| Q02 | N0201 | must_have | Q02-CEO (any) | N0000 | same-outlet re-headline of N0000 | The group stays satisfiable by N0000 or N0035 |
| Q02 | N0395 | trap | | | consent page, no article content | Cannot appear |
| Q03 | N0416 | trap | | | consent page, no article content | Cannot appear |
| Q04 | N0329 | supporting | | N0144 | same-outlet re-headline of N0144 | N0144 carries the same story |
| Q04 | N0382 | trap | | | consent page, no article content | Cannot appear |
| Q04 | N0422 | trap | | | consent page, no article content | Cannot appear |
| Q04 | N0171 | trap | | | consent page, no article content | Cannot appear |
| Q05 | N0329 | trap | | N0144 | same-outlet re-headline of N0144 | Cannot appear, N0144 still can |
| ALL | N0211 | not_relevant | | | exact duplicate of N0059 | Cannot count as junk |
| ALL | N0230 | not_relevant | | | exact duplicate of N0059 | Cannot count as junk |
| ALL | N0246 | not_relevant | | | exact duplicate of N0117 | Cannot count as junk |

N0355 has no row in the list. Nothing was deleted or relabelled. The new columns mark these rows, so a scorer can leave them out or report them.

**Six reasons brought up to date.** In v0.2, six reasons described D4 before PR 5's later fixes: that D4 does not flag N0201, N0395, N0416 and N0329 (Q05), that D4 "wrongly flags" N0495 as a duplicate of N0422, and that D4 keeps N0422 and flags the real article. v0.3 keeps each reason's content claim and replaces only those flag statements with D4's values at `a2916a5`, read from D4:

| Record (row) | retrievable | is_consent_page | exact_duplicate_of | exclude_reason |
| --- | --- | --- | --- | --- |
| N0201 (Q02) | False | False | none | same-outlet re-headline of N0000 |
| N0395 (Q02) | False | True | none | consent page, no article content |
| N0416 (Q03) | False | True | none | consent page, no article content |
| N0329 (Q05) | False | False | none | same-outlet re-headline of N0144 |
| N0495 (Q04) | True | False | none | none |
| N0422 (Q04) | False | True | N0495 | consent page, no article content |

The build script checks these values against D4 every time it runs and stops if any differ, so a reason cannot drift from the data. The N0495 and N0422 pair now points the right way, with N0422 the duplicate. N0329's Q04 row and N0269's rows make no flag statement that D4 has overtaken, so they are unchanged (D4 still does not link N0269 and N0424).

## 6. Post-hoc fix from the Dec 4 lab run

The Dec 4 lab run on D4 (store `globaledge_adam_v6`) returned three JPMorgan Chase share-price rows for Q04 that v0.2 did not label: P0458 (2025-11-20, close 295.53), P0451 (2025-11-06, close 310.42) and P0059 (2025-11-10, close 313.86). Each was read in D4 and is a JPM price row with no earlier Q04 row. They are the same kind as the listed Q04 trap P0040, which a ticker-driven price lookup could pull because Leo's tagger maps "J.P. Morgan" to JPM. **They were added after seeing that output, so the label is post hoc,** and each reason says so. The date and close in each reason are read from D4 by the build script.

No other label was added. The other unlabelled items from the Dec 4 run were deliberately left unlabelled and are reported as unlabeled: the six older AMZN price rows and two crypto items on Q01, N0271 on Q04, and all ten items on Q05. **No must_have row or group changed.** There are still 22 groups across Q01 to Q04.

## 7. Apple Item 1A

Unchanged from v0.2, section 5. All 20 chunks are labelled, Q02-R1 to Q02-R6 are as in the table above, and PDF page 88 holds R2, R4, the buyback table and a time trap.

## 8. How the ids map to Leo's contract (`contract_id`)

Unchanged from v0.2, section 6: `news:<row>` for news (D4's `source_row` plus one), `<ticker>:<date>` for prices and `filing:<pdf_page>` for filings, scored by distinct page until the filing id contract is settled.

## 9. Findings

1. **The ids are stable from `1d86da7` to `a2916a5`,** and no D4-derived field in the list changed. The only text changes D4 made to labelled filing chunks are a newline in AAPL-p065-c01 and AAPL-p084-c01.
2. **D4's merged version removes the content problems v0.2 found.** The five consent pages and six duplicates are marked not retrievable, and the N0495 and N0422 pair points the right way. The Coinlocally pair (N0424 and N0269) is still not linked.
3. **Six traps can no longer appear in a D4 store** (section 4), so fewer traps in a D4 run partly reflects the exclusion, not better ranking.
4. **The Apr 22 AMZN row has a ruling** (section 2, Q01).
5. **Q02 needs per-group reporting** (section 2, Q02).

## 10. Tristan's answers to the section 10 calls ([PR 6 comment](https://github.com/decision-inference-research/globaledge-poc/pull/6#issuecomment-7363974632), Dec 2)

v0.2, section 10 listed five judgment calls for Tristan's spot-check. He agreed with all five:

1. The seven Q04 daily index reports (N0038, N0158, N0159, N0164, N0176, N0210, N0022) labelled `supporting`, not `not_relevant`. **Agreed.**
2. N0484 (a chatbot's opinion on the driver) as a trap. **Agreed.**
3. N0054 (a presale press release with a $150,000 prediction) as a trap. **Agreed.**
4. P0393 as must_have through the `any` start-date group Q02-PSTART. **Agreed.**
5. AAPL-p078-c01 as its own `all` group (Q02-R3). **Agreed.**

He also ruled on the Apr 22 AMZN row (section 2, Q01) and noted that Design C's filing search returns 5 items after filtering (section 2, Q02).

## 11. Open dependencies

| What | Depends on | Effect |
| --- | --- | --- |
| Filing groups on PDF page 88 (Q02-R2 and Q02-R4) | The filing id contract (Leo) | Until it is settled, filings are scored by page, and a page-88 match cannot separate R2, R4, the buyback table and the time trap |
| Acceptance of this list | Richard's review of PR 6 | Outstanding |

The Q01-P dependency in v0.2 is closed by Tristan's ruling, and the D4 acceptance dependency by the PR 5 merge.

## 12. Limits

- **Keyword search misses paraphrased mentions,** so this is a labelled list made with reasonable effort, not complete ground truth.
- **Tristan's spot-check covered the must_have records and the ids, not every label.** The supporting, trap and not_relevant labels, D4's chunk numbers and PR 5's later fixes were not checked by him.
- **The three post-hoc traps were labelled after seeing a run's output.** They follow the existing P0040 label, but a run scored against v0.3 is not fully independent of that run.
- **News is excerpts,** so a must_have fact is one visible in the title, description or visible content.
- **Offline, author-reported.** Richard's review is outstanding.
