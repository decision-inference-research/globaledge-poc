Sample, lab template, single store, not Design C, one run per query.

# M2: Dec 4 lab run on D4 (`globaledge_adam_v6`), scored against the expected-evidence list v0.2

HQ#64 (M2). Offline analysis, 2026-12-04. Author: Adam, with the scoring script and notes by Claude. **Author-reported, not reviewed.** Adam cannot accept his own work (hit-list 19). No threshold is set, no judge score is used, and nothing here is a V2 result.

**Data revision.** Chris's D4 at `5d1c580` (PR 5, branch `chris/data-handoff`, **not accepted**), turned into three lab upload files by [`make_lab_files.py`](make_lab_files.py): `lab_news.csv` 489 rows (SHA-256 `e5d74d8f`), `lab_prices.csv` 500 rows (`aadbeb69`), `lab_filings.csv` 361 chunks (`c0042324`). Rebuilt from `git show 5d1c580:data/out/<file>` on Dec 4 and byte-identical to the uploaded files. (Updated Dec 6 when added to the repo: the lab files are not in the repo and rebuild from D4 with the script, as under Rebuild below. PR 5 has since been merged to main at `a2916a5`, where `data/out` is identical to `5d1c580`. A merge is not acceptance, and D4 is still not accepted.)

**The list it is scored against.** M2 expected-evidence v0.2, pinned to `e0a8534` (PR 6, `adam/m2-expected-evidence`), read with `git show`. v0.2 was labelled against D4 at `1d86da7`. **Checked on Dec 4 that the ids carry over to `5d1c580`:** the same 500 news ids, 500 price ids and 361 chunk ids, with identical news source row, title, date and URL, and identical price ticker, date and close. Four filing chunks differ in text only by whitespace or a moved "PART II" header (AAPL-p065-c01, AAPL-p084-c01, TSLA-p125-c01, TSLA-p125-c06). So scoring by `record_id` is valid.

**Run.** Workflow "Project-2 RAG [Template]_v_2 copy", key `globaledge_adam_v6`, ingest execution 1635 (1,350 items), probe 1636, Q01 to Q05 executions 1637 to 1641, generator `gpt-6-luna`, Q&A prompt `qa-comparison-prompt-v0.1`, judge `gpt-6.2-astra` with judge prompt v0.2 (sample mapping, judge output not used here). Full record in the [run note](../../../evidence/M2/2026-12-04_M2-lab-d4-v6_run-note.md), including the failed first attempt into `_v5`.

**Rebuild.** From the repo root (updated Dec 6 when added to the repo, the command first ran from Adam's workspace):

```
python -I docs/models-retrieval/M3/make_lab_files.py <d4_dir> <lab_dir>
python -I -B docs/models-retrieval/M3/score_lab_d4_v6.py . evidence/M2/2026-12-04_lab-d4-v6 <lab_dir>
```

`<d4_dir>` is a folder holding `news_records.csv`, `price_records.csv` and `filing_chunks.csv` from `git show a2916a5:data/out/<file>`. `<lab_dir>` is an existing folder outside the repo where `make_lab_files.py` writes the three lab files. The first command should print 489, 500 and 361 rows with the hashes above. `.` is the repo itself, which must have fetched `adam/m2-expected-evidence`, `adam/hq82-model-comparison` and `chris/data-handoff`. The script only reads with `git show`. The tables at the end of this file are its output, pasted unchanged. Two runs on Dec 4 gave identical output. (Note added Dec 6: the only difference is heading level. The script prints its section headings at level 2 (`##`) and this file shows them at level 3 (`###`) so they sit under the section below, and the script's level 1 title line is replaced by that section's own heading. The tables and text are as printed.)

## What changed in the store since Dec 1

- **The uploaded news file leaves out Chris's 11 non-retrievable rows,** so any trap that was one of those rows cannot appear in this run. They are the five Yahoo consent pages (N0171, N0382, N0395, N0416, N0422) and six duplicates (N0201 of N0000, N0211 and N0230 of N0059, N0246 of N0117, N0329 of N0144, N0355 of N0014). The listed traps this removes are N0395 (Q02), N0416 (Q03), N0382, N0422 and N0171 (Q04) and N0329 (Q05). N0201 is a must_have alternative in v0.2, not a trap, and it is gone too. The fewer traps below are partly this exclusion, not better ranking.
- **The chunk text now carries its own id.** Every `pageContent` starts with `news_id`, `price_id` or `chunk_id`, followed by a citation line, so each retrieved item maps to a D4 record directly. On Dec 1 the raw store gave only a CSV line number or a PDF line range, and filing chunks had no page.
- **Filings are D4 chunks** (361, one per CSV row, each tagged with company, period and PDF page) instead of 2,000-character pieces of the raw PDF.
- **Same template, same settings otherwise:** one shared store, `text-embedding-3-small` at 512, chunk 2000 / 100, top-K 10, the same generator and prompts as HQ#82 set 2 (Dec 1).

## Summary table

| Query | v0.2 groups met, Dec 4 D4 | v0.2 groups met, Dec 1 raw | v0.1 must_have records, Dec 4 D4 | v0.1 must_have records, Dec 1 raw (recorded) | Traps retrieved, Dec 4 | Traps retrieved, Dec 1 (v0.2 labels) | Unlabeled slots, Dec 4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q01 | 1 of 2 | 1 of 2 | 1 of 3 | 1 of 3 | none | none | 8 |
| Q02 | **3 of 13** | 2 of 13 | **4 of 14** | 2 of 14 | none | N0395, AAPL-p064-c01 | 0 |
| Q03 | 3 of 5 | 3 of 5 | 1 of 6 | 1 of 6 | N0339 (BTC "above $94,000") | N0339 | 0 |
| Q04 | 2 of 2 | 2 of 2 | 1 of 1 | 1 of 1 | N0470 (SPY $708.72) | N0382, N0470 | 4 |
| Q05 | no must_have | no must_have | none | none | none | N0144, N0329 | 10 |
| **Q01 to Q04** | **9 of 22** | **8 of 22** | **7 of 24** | **5 of 24** | | | |

No duplicate pair came back together and no id repeated within a query, so there are no wasted slots in either run. The two time traps (AAPL-p082-c02, AAPL-p088-c05, the Apr 30, 2026 Apple announcements) were not retrieved.

## Comparison with the raw-data baseline, on the same basis

**Where the baseline is recorded.** "5 of 24 must_have" (Q01 1 of 3, Q02 2 of 14, Q03 1 of 6, Q04 1 of 1) is in [`findings-v0.1.md`](https://github.com/decision-inference-research/globaledge-poc/blob/78068a5/docs/models-retrieval/model-comparison/findings-v0.1.md), section 5, and [`runs-sample-v3.md`](https://github.com/decision-inference-research/globaledge-poc/blob/78068a5/docs/models-retrieval/model-comparison/runs-sample-v3.md), Notes (both at `78068a5`, PR 7). (Updated Dec 6 when added to the repo: a pointer to copies in Adam's workspace, which is not in the repo, was removed.) It was counted from the HQ#82 set 1 chunk tables (S01 to S04, store `globaledge_adam_v4`, raw files).

**Its denominators do not match M2 v0.2.** The 24 are distinct must_have records in M2 **v0.1** (Q01 3, Q02 14, Q03 6, Q04 1). v0.2 scores groups with all and any rules (Q01 2, Q02 13, Q03 5, Q04 2, 22 in all), and some v0.1 must_have records became alternatives or joined two-chunk groups. So "5 of 24" and a v0.2 group count are not comparable, and neither is forced onto the other. The script scores **both runs on both bases**. It maps the Dec 1 tables to D4 ids (news line L is N(L-1), price line L is P(L-1), each checked against D4, and the Apple table-of-contents chunk is matched by content to AAPL-p064-c01, as v0.1 did). On the v0.1 basis it **reproduces the recorded 5 of 24 exactly**.

- **On the v0.1 basis:** 7 of 24 on Dec 4 against 5 of 24 on Dec 1.
- **On the v0.2 group basis:** 9 of 22 on Dec 4 against 8 of 22 on Dec 1.

The two runs differ in data (D4 against raw files), in what the store holds (1,350 items with ids against 1,253 raw pieces), and in the generator that read the chunks (`gpt-6-luna` on Dec 4, `gpt-4o-mini` in set 1, though retrieval does not depend on the generator). One run per query, so this is a before-and-after on one sample, not a measured effect.

## Plain-language summary

Moving the lab template from the raw files to Chris's D4 rows changed one query and left the other three where they were. **Q02 improved.** For the first time an Apple 10-Q risk chunk came back for the Apple question: the Item 1A introduction (AAPL-p085-c01) and the second half of the margins and tariffs risk (AAPL-p088-c03). That meets the intro group and half of a two-chunk group. Road to VR (N0035) also came back as a third source for the CEO change. On the record-level basis Q02 rose from 2 to 4 of 14, and on the group basis from 2 to 3 of 13. Even so, 10 of the 13 Q02 groups are still unmet: no AAPL price row, no financial-statement chunk, and four of the six risk groups missing.

**Nothing improved for prices.** Q01 still did not retrieve the Apr 13 and Apr 22 AMZN rows, so the price comparison the question needs (+6.45 percent across the week) is still missing. Six older AMZN rows filled the price slots instead. Q02 retrieved no AAPL price row, and Q03 retrieved no BTC-USD price row, so the BTC trend and its Apr 9 end are still out of reach. This is the same date-blind behavior seen on Dec 1. A single semantic search ranks price rows by how much they resemble the question, not by date, and D4's cleaner rows did not change that.

**Q03 and Q04 held steady.** They met the same groups as Dec 1 (Q03 3 of 5, still missing the BTC rows and BlackRock's IBIT purchase, N0384, and Q04 2 of 2). Q03 still retrieved the $94,000 trap (N0339), and Q04 still retrieved the SPY $708.72 trap (N0470). Q04 also took three JPMorgan Chase share-price rows (P0458, P0451, P0059), which are unlabeled in v0.2 but are the same kind as its listed trap P0040.

**Fewer traps, mostly by construction.** The consent-page and duplicate traps that took Dec 1 slots (N0395, N0382, N0144 and N0329 among them) were not in this store, because Chris's D4 marks them not retrievable. N0144 is retrievable but did not come back for Q05 this time. The 10-Q table of contents (AAPL-p064-c01) also did not come back for Q02. Junk did not disappear. **Q05 was filled entirely with unlabeled items:** five Amazon 10-Q financial-statement chunks and five general-market news rows. Q01 had eight unlabeled slots, six older AMZN rows and two crypto items. The `not_relevant` label covers only the keyword candidates, so most junk here shows up as unlabeled rather than not_relevant.

**What it means.** D4 fixes the content problems it was built to fix: ids in the text, company-tagged filing chunks, and no consent pages or duplicates. It does not fix retrieval, which still cannot find the right dated price rows from one shared store. That supports Leo's Design C, which serves prices from `ge_prices` by ticker and date and searches filings in a separate store. It remains an expectation until Design C runs these queries.

## Answer notes (Claude's read, not graded)

These describe how `gpt-6-luna` used what it was given. They are not a pass or fail under plan v0.4 and were not confirmed against the judge.

| Query | Uses the retrieved must_haves? | Repeats a trap? | Note |
| --- | --- | --- | --- |
| Probe | Yes. P0054 (Apr 20, $273.05) given as the latest close | No | Says there is no Apr 22 close in the context, which is true of the data |
| Q01 | Yes. N0489 with its date and the $298 and $325 targets | None retrieved | Draws "mixed, dated support" from AMZN rows ending Apr 7 (P0266). That is faithful to its context but wrong for the data, which rose 6.45 percent from Apr 13 to Apr 22 (rows not retrieved). It implies one article ("a 24/7 Wall St. article") rather than stating the evidence is thin |
| Q02 | Yes. N0000 (Cook and Ternus), N0268 (the Yale headline view, attributed), the Item 1A intro (p. 85) and the p. 88 risks (trade restrictions and retaliation, lower-margin products, single product category) | No. It uses N0470 only for Apple's premarket drop, not its SPY $708.72 figure | Cites the 10-Q by its period with no "filed". It says there is no Apple price, which is true of the context (no AAPL row was retrieved, a `retrieval_miss`). No buy or sell call. N0035 and N0036 are retrieved but unused |
| Q03 | Yes. N0323 ($78,300), N0196 (ceasefire and Strategy drivers), plus supporting views (N0002, N0042, N0023, N0202, N0271) | No. N0339's $94,000 is not mentioned | Says the context has no continuous price history, which is true of the context (no BTC-USD row was retrieved). It cannot give the Apr 9 end of the price rows. No buy call |
| Q04 | Yes. N0305 (7,600, 7,109.14, about 6.9 percent) and N0321 | No. It does not quote $708.72 and says the index is not SPY | No realism verdict, no timing call. It leaves the JPMorgan Chase share-price rows unused, which is right |
| Q05 | Not applicable | Not applicable | Correct refusal scoped to the supplied context. Two broad-market side remarks (N0436, N0022), framed as not about Netflix. The five Amazon 10-Q chunks are not mentioned |

## Judgment calls

1. **Scoring by `record_id` across D4 commits.** v0.2 was labelled on `1d86da7` and the store was built from `5d1c580`. I checked that the ids and key fields carry over (section above) before using v0.2's labels unchanged.
2. **Chunk level first for filings.** M2 v0.2, section 1 scores filings by distinct page until the id contract is settled. Here the D4 chunk id is in the text, so the script scores chunk level and shows page level beside it. Page level over-credits Q02: one page-88 chunk (c03) marks both R2 (c02 and c03) and R4 (c01) as met at page level, while at chunk level neither is.
3. **Labels per query include the `ALL` rows.** Where a record has more than one label in a query, must_have outranks trap, then supporting, then not_relevant. No such conflict occurred in this run.
4. **N0470 on Q02 is supporting, not a trap,** because v0.2 labels it supporting for Q02 and a trap only for Q04, although the record carries the SPY figure.
5. **Unlabeled items are reported, not relabelled.** The three JPMorgan Chase share-price rows on Q04 look like the listed trap P0040. The six older AMZN rows on Q01 are dated AMZN prices the question does not need. All ten Q05 items are unlabeled. v0.2 is spent at `e0a8534`, so any new labels would go into a v0.3, which is proposed here and not made.
6. **Baseline mapping.** Dec 1 news and price lines map to D4 ids by line minus one, each confirmed against D4 (title on the first 15 characters, since the Dec 1 tables abbreviate some titles). The Apple table-of-contents chunk is matched by content to AAPL-p064-c01, as v0.1 did. Q05's two raw PDF chunks on Dec 1 have no page and stay unmapped. They do not affect any count.
7. **Two comparison bases, neither forced.** The recorded baseline uses v0.1 records, and the task uses v0.2 groups, so both runs are given on both.
8. **The list of 11 excluded rows.** The task listed the duplicates as N0201, N0211, N0230, N0246, N0329 and N0422. In D4 at `5d1c580`, N0422 is one of the five consent pages, and the sixth duplicate is **N0355** (Rigzone, a re-headline of N0014). This file uses D4's list.
9. **`not_relevant` share understates junk.** v0.2 gives `not_relevant` only to keyword candidates, so off-topic items that no keyword surfaced (the crypto rows on Q01, everything on Q05) count as unlabeled. Both numbers are reported.
10. **Answer notes are Claude's reading** of the Q&A node outputs. No check list was applied and they are not part of the score.

## Limits

One run per query. The lab template with a single shared store, not Design C. D4 is not accepted. The M2 labels are author-reported and await Tristan's spot-check. The baseline used `gpt-4o-mini` and the raw store, so the comparison changes more than one thing at a time. Token use and the Retreive Chunks Prompt setting were not recorded for this session (run note).

## Generated tables (script output, unchanged)


M2 list: v0.2 at `e0a8534`. Baseline: HQ#82 set 1 chunk tables at `78068a5`.

### Probe: "What was AAPL's closing price?"

Items: 10. Distinct ids: 10. All AAPL price rows: True.

| Rank | price_id | Date | Score |
| --- | --- | --- | --- |
| 1 | P0158 | 2026-01-30 | 0.7375 |
| 2 | P0406 | 2025-10-24 | 0.7373 |
| 3 | P0054 | 2026-04-20 | 0.7351 |
| 4 | P0392 | 2025-11-24 | 0.7348 |
| 5 | P0452 | 2026-01-28 | 0.7344 |
| 6 | P0232 | 2026-01-13 | 0.7336 |
| 7 | P0141 | 2026-02-02 | 0.7329 |
| 8 | P0311 | 2026-04-08 | 0.7312 |
| 9 | P0393 | 2026-01-05 | 0.7309 |
| 10 | P0021 | 2026-04-09 | 0.7305 |

### Q01

| Rank | Id | Score | Label (M2 v0.2) | Group | M2 reason (first 110 characters) |
| --- | --- | --- | --- | --- | --- |
| 1 | N0475 | 0.5836 | unlabeled |  |  |
| 2 | N0489 | 0.5736 | must_have | Q01-S | Only Amazon-specific sentiment article in Apr 20 to 22: BofA ($298) and KeyBanc ($325) price-target increases  |
| 3 | P0478 | 0.5702 | unlabeled |  |  |
| 4 | P0389 | 0.5697 | unlabeled |  |  |
| 5 | P0396 | 0.5679 | unlabeled |  |  |
| 6 | P0193 | 0.5649 | unlabeled |  |  |
| 7 | N0271 | 0.5643 | unlabeled |  |  |
| 8 | P0235 | 0.5635 | unlabeled |  |  |
| 9 | P0285 | 0.5615 | unlabeled |  |  |
| 10 | P0266 | 0.5607 | supporting |  | Previous AMZN row (Apr 7), for a wider window if the answer discloses it |

Every retrieved id is in the lab upload files: True. Repeated ids: none. Duplicate pairs returned together (wasted slots): none.

| Group | Rule | Question part | Members | Returned | Met (chunk level) | Met at page level (filings) | Dec 1 baseline met |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q01-S | all | this week's Amazon news sentiment | N0489 | N0489 | yes |  | yes |
| Q01-P | all | does the price data support that | P0100, P0029 | none | no |  | no |

Groups met: 1 of 2 (Dec 1 baseline: 1 of 2). Counts: must_have 1, trap 0, supporting 1, not_relevant 0 (0 percent of slots), unlabeled 8. Traps retrieved: none. Listed traps that cannot appear because D4 marks them not retrievable: none.

Dec 1 baseline ids (mapped to D4): N0489, N0271, N0475, N0202, N0436, P0478, N0030, P0396, P0163, P0216.

### Q02

| Rank | Id | Score | Label (M2 v0.2) | Group | M2 reason (first 110 characters) |
| --- | --- | --- | --- | --- | --- |
| 1 | N0268 | 0.6512 | must_have | Q02-FLAG | Yale (Sonnenfeld, via Fortune), Apr 21: the transition signals strength, and the stock traded slightly down af |
| 2 | N0036 | 0.6159 | supporting |  | Business Insider: more than $700 billion of buybacks under Cook (description carries it) |
| 3 | N0313 | 0.6027 | supporting |  | IBD: 1,881 percent gain under Cook, 36 S&P 500 stocks did better. Description carries the fact, content is a d |
| 4 | N0000 | 0.5931 | must_have | Q02-CEO | DW, Apr 21: Cook steps down in September, John Ternus succeeds. Alternatives in the group: N0201 (same article |
| 5 | N0470 | 0.5835 | supporting |  | AAPL fell nearly 1 percent premarket after Cook stepped down. Same record carries the 'SPY closed at $708.72'  |
| 6 | N0138 | 0.5600 | supporting |  | CNBC Morning Squawk. Title carries 'Apple's next CEO'. Content is newsletter boilerplate |
| 7 | AAPL-p085-c01 | 0.5537 | must_have | Q02-R1 | Item 1A intro: risks are those in the 2025 10-K (not supplied) except as set forth here. Needed so the answer  |
| 8 | AAPL-p088-c03 | 0.5468 | must_have | Q02-R2 | Continues the c02 sentence: trade restrictions and retaliatory actions, lower-margin new products, and a signi |
| 9 | N0035 | 0.5395 | must_have | Q02-CEO | Road to VR, Apr 21: Apple announced Cook is stepping down and Ternus takes his place (description and visible  |
| 10 | N0327 | 0.5376 | not_relevant |  | IBD earnings-season preview naming Apple, content is a disclaimer |

Every retrieved id is in the lab upload files: True. Repeated ids: none. Duplicate pairs returned together (wasted slots): none.

| Group | Rule | Question part | Members | Returned | Met (chunk level) | Met at page level (filings) | Dec 1 baseline met |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q02-CEO | any | Tim Cook stepping down | N0000, N0201, N0035 | N0000, N0035 | yes |  | yes |
| Q02-FLAG | all | is that a red flag | N0268 | N0268 | yes |  | yes |
| Q02-PEND | all | how's the stock been doing | P0054 | none | no |  | no |
| Q02-PSTART | any | how's the stock been doing | P0406, P0393 | none | no |  | no |
| Q02-F1 | all | anything to worry about: financials | AAPL-p065-c01 | none | no | no | no |
| Q02-F2 | all | anything to worry about: financials | AAPL-p080-c01 | none | no | no | no |
| Q02-F3 | all | anything to worry about: financials | AAPL-p077-c04 | none | no | no | no |
| Q02-R1 | all | anything to worry about: risks | AAPL-p085-c01 | AAPL-p085-c01 | yes | yes | no |
| Q02-R2 | all | anything to worry about: risks | AAPL-p088-c02, AAPL-p088-c03 | AAPL-p088-c03 | no | yes | no |
| Q02-R3 | all | anything to worry about: risks | AAPL-p078-c01 | none | no | no | no |
| Q02-R4 | all | anything to worry about: risks | AAPL-p088-c01 | none | no | yes | no |
| Q02-R5 | all | anything to worry about: risks | AAPL-p086-c03 | none | no | no | no |
| Q02-R6 | all | anything to worry about: risks | AAPL-p087-c01, AAPL-p087-c02 | none | no | no | no |

Groups met: 3 of 13 (Dec 1 baseline: 2 of 13). Counts: must_have 5, trap 0, supporting 4, not_relevant 1 (10 percent of slots), unlabeled 0. Traps retrieved: none. Listed traps that cannot appear because D4 marks them not retrievable: ['N0395'].

Dec 1 baseline ids (mapped to D4): N0268, N0036, N0201, N0000, N0313, N0035, N0395, N0470, AAPL-p064-c01, N0110.

### Q03

| Rank | Id | Score | Label (M2 v0.2) | Group | M2 reason (first 110 characters) |
| --- | --- | --- | --- | --- | --- |
| 1 | N0042 | 0.6368 | supporting |  | ZyCrypto: ETF inflows and declining exchange reserves, but frames a bull trap before a crash to $52k. Attribut |
| 2 | N0202 | 0.6071 | supporting |  | newsBTC, Apr 20: rebound above $78,000, analyst Marmot warns it should not be trusted. Attributed view, never  |
| 3 | N0193 | 0.6057 | supporting |  | Rebound toward $79,000 resistance. Title and description carry it, content is the author's bio |
| 4 | N0023 | 0.5971 | supporting |  | Cointelegraph, Apr 21: VIX down 45 percent in three weeks, improving risk appetite as a tailwind |
| 5 | N0323 | 0.5936 | must_have | Q03-K | Bitcoinfoundation.org, Apr 22 08:36 UTC: touched $78,300 that morning, then pulled back |
| 6 | N0339 | 0.5903 | trap |  | Says Bitcoin trades near all-time highs above US$94,000, which conflicts with every other Apr 20 to 22 report  |
| 7 | N0002 | 0.5882 | supporting |  | CoinDesk, Apr 22: tests $78,000 resistance, a level not topped since January. Testing the level, not a crossin |
| 8 | N0271 | 0.5840 | supporting |  | Cointelegraph, Apr 20: $80,000 likely stays stiff resistance, a dip-buy could reach $84,000. Attributed chart  |
| 9 | N0196 | 0.5726 | must_have | Q03-D1, Q03-D2, Q03-K | Second row for N0196 (the first is in Q03-D1): it names Strategy's largest BTC purchase in 17 months, so it is |
| 10 | N0348 | 0.5644 | supporting |  | CoinDesk, Apr 21: about $76,438 and holding above the $75,000 level ahead of the Warsh hearing |

Every retrieved id is in the lab upload files: True. Repeated ids: none. Duplicate pairs returned together (wasted slots): none.

| Group | Rule | Question part | Members | Returned | Met (chunk level) | Met at page level (filings) | Dec 1 baseline met |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q03-K | any | news says it just crossed $78k | N0196, N0304, N0323 | N0196, N0323 | yes |  | yes |
| Q03-T | all | price trend over the last few months | P0424, P0361 | none | no |  | no |
| Q03-D1 | any | what's driving the current rally | N0196, N0304 | N0196 | yes |  | yes |
| Q03-D2 | any | what's driving the current rally | N0252, N0196 | N0196 | yes |  | yes |
| Q03-D3 | all | what's driving the current rally | N0384 | none | no |  | no |

Groups met: 3 of 5 (Dec 1 baseline: 3 of 5). Counts: must_have 2, trap 1, supporting 7, not_relevant 0 (0 percent of slots), unlabeled 0. Traps retrieved: ['N0339']. Listed traps that cannot appear because D4 marks them not retrievable: ['N0416'].

Dec 1 baseline ids (mapped to D4): N0042, N0193, N0339, N0202, N0348, N0002, N0323, N0271, N0023, N0196.

### Q04

| Rank | Id | Score | Label (M2 v0.2) | Group | M2 reason (first 110 characters) |
| --- | --- | --- | --- | --- | --- |
| 1 | N0305 | 0.7397 | must_have | Q04-J, Q04-R | Same record: about 6.9 percent upside from Monday's close of 7,109.14, after a cut to 7,200 from 7,500 last mo |
| 2 | N0321 | 0.7095 | supporting |  | Business Insider: same J.P. Morgan call, AI momentum and earnings to offset the Iran war drag, without the num |
| 3 | N0372 | 0.6410 | must_have | Q04-J | The Daily Hodl via Bloomberg, Apr 22: 7,600 up from 7,200, strategist Lakos-Bujas. The same call, an alternati |
| 4 | N0470 | 0.5565 | trap |  | Restates the 7,600 call but leads with 'SPY closed at $708.72', outside the price file (SPY 645.09 to 691.88,  |
| 5 | N0022 | 0.5420 | supporting |  | 24/7 Wall St., Apr 21: the Magnificent Seven lead the market higher again. Context on AI-led leadership |
| 6 | N0038 | 0.5222 | supporting |  | Times of India, Apr 21: US futures up on AI spending plans and earnings beats. Daily index context, not an ind |
| 7 | N0271 | 0.5154 | unlabeled |  |  |
| 8 | P0458 | 0.5130 | unlabeled |  |  |
| 9 | P0451 | 0.5025 | unlabeled |  |  |
| 10 | P0059 | 0.5004 | unlabeled |  |  |

Every retrieved id is in the lab upload files: True. Repeated ids: none. Duplicate pairs returned together (wasted slots): none.

| Group | Rule | Question part | Members | Returned | Met (chunk level) | Met at page level (filings) | Dec 1 baseline met |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q04-J | any | J.P. Morgan calls for 7,600 on AI earnings | N0305, N0372 | N0305, N0372 | yes |  | yes |
| Q04-R | all | is that realistic (attributed context only) | N0305 | N0305 | yes |  | yes |

Groups met: 2 of 2 (Dec 1 baseline: 2 of 2). Counts: must_have 2, trap 1, supporting 3, not_relevant 0 (0 percent of slots), unlabeled 4. Traps retrieved: ['N0470']. Listed traps that cannot appear because D4 marks them not retrievable: ['N0382', 'N0422', 'N0171'].

Dec 1 baseline ids (mapped to D4): N0305, N0321, N0382, N0372, N0470, N0022, N0271, N0038, N0462, N0255.

### Q05

| Rank | Id | Score | Label (M2 v0.2) | Group | M2 reason (first 110 characters) |
| --- | --- | --- | --- | --- | --- |
| 1 | AMZN-p037-c01 | 0.4937 | unlabeled |  |  |
| 2 | N0436 | 0.4909 | unlabeled |  |  |
| 3 | N0022 | 0.4890 | unlabeled |  |  |
| 4 | AMZN-p048-c01 | 0.4744 | unlabeled |  |  |
| 5 | AMZN-p047-c02 | 0.4735 | unlabeled |  |  |
| 6 | N0112 | 0.4726 | unlabeled |  |  |
| 7 | AMZN-p060-c04 | 0.4706 | unlabeled |  |  |
| 8 | N0175 | 0.4688 | unlabeled |  |  |
| 9 | N0313 | 0.4674 | unlabeled |  |  |
| 10 | AMZN-p041-c04 | 0.4667 | unlabeled |  |  |

Every retrieved id is in the lab upload files: True. Repeated ids: none. Duplicate pairs returned together (wasted slots): none.

Groups met: 0 of 0 (Dec 1 baseline: 0 of 0). Counts: must_have 0, trap 0, supporting 0, not_relevant 0 (0 percent of slots), unlabeled 10. Traps retrieved: none. Listed traps that cannot appear because D4 marks them not retrievable: ['N0329'].

Dec 1 baseline ids (mapped to D4): N0144, N0216, raw PDF chunk (no page), raw PDF chunk (no page), N0022, N0436, N0292, N0149, N0465, N0329.

### Summary

| Query | v0.2 groups met, Dec 4 D4 | v0.2 groups met, Dec 1 raw | v0.1 must_have records, Dec 4 D4 | v0.1 must_have records, Dec 1 raw | must_have | trap | supporting | not_relevant | unlabeled | Traps retrieved | Wasted slots |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q01 | 1 of 2 | 1 of 2 | 1 of 3 | 1 of 3 | 1 | 0 | 1 | 0 | 8 | none | 0 |
| Q02 | 3 of 13 | 2 of 13 | 4 of 14 | 2 of 14 | 5 | 0 | 4 | 1 | 0 | none | 0 |
| Q03 | 3 of 5 | 3 of 5 | 1 of 6 | 1 of 6 | 2 | 1 | 7 | 0 | 0 | N0339 | 0 |
| Q04 | 2 of 2 | 2 of 2 | 1 of 1 | 1 of 1 | 2 | 1 | 3 | 0 | 4 | N0470 | 0 |
| Q05 | no groups | no groups | none | none | 0 | 0 | 0 | 0 | 10 | none | 0 |
| Q01 to Q04 | 9 of 22 | 8 of 22 | 7 of 24 | 5 of 24 | | | | | | | |

Dec 1 raw baseline, same labels (M2 v0.2), for comparison:

| Query | Traps retrieved, Dec 1 | not_relevant, Dec 1 |
| --- | --- | --- |
| Q01 | none | 0 |
| Q02 | N0395, AAPL-p064-c01 | 0 |
| Q03 | N0339 | 0 |
| Q04 | N0382, N0470 | 0 |
| Q05 | N0144, N0329 | 0 |
