# Readiness audit: does the record hold what each docketed test names?

Lane 2, step 2311. Clock read with `date -u` at **2026-12-08 11:54:47 UTC**; the two-hour limit ends
13:54:47 UTC. Record audit only, in the family of 2307 and 2310: the docket is the authority for the
id list, nothing was re-ranked, no test was run, no formula evaluated, no count taken on the eyes, no
network request, no image read. Receipts: `results/gather_2311_20261208/`.

## Answer

**Thirty of the 38 runnable tests are fully ready; seven are one input short at source; one is
blocked; the two image-blocked tests are separate.** Four sittings can start today: **S1** (6/6,
about 4.5 h), **S2** (3 held plus two complete quotations, about 2.8 h), **S4** (one complete
quotation, 15 min) and **S6** (1/1, 2–3 h). **S3** waits on one fresh cell read and **S5** on the
no-image rule. Of the seven inputs that exist only as quotations of outside pages, five print the
whole figure the test names (four of them are in sittings; `I2248-1` is not), which is why S2 and S4
are marked "yes (on the recorded quote)"; the other two quotes are partial.

The seven quote-only inputs are the published duplicated-code densities (row 2), the "missing 42"
trigrams (7), the two full-coverage cells (8), the binned East/West ladder (20), the Waite sentence's
text (23), the Korean ASCII string (26) and the Finnish/English doubles rates (34). The one blocked
test is `I2288-7`, whose input is an independent read of a single East 3 cell: an image or a second
transcript. The two image-blocked tests are `I2274-20` and `I2270-4`.

## Method

1. **Inventory.** `inputs.tsv` transcribes the docket's `inputs` field verbatim for all 40 rows, with
   each test's sitting from `passes.tsv` and its docket status. The two image-blocked ids are kept in
   the table and flagged by their status, not dropped.
2. **Resolve.** Each input was matched to a committed path and row id: the nine-body transcription
   (`data/raw/ngraham_trigrams.csv`, `data/derived/trigrams.csv`), the 18-window receipt
   (`results/fixsize_2041_20261128/STAGE0.json`, `results/windowimply_2013_20261128/STAGE0.json`),
   the per-body gap table (`results/retspec_1248_20261110/GAPS.csv`), `notes/EYE_FACTS.md`, the
   gather rows and the two committed corpora. Acceptance rule used throughout: **held** means the
   bytes are in this checkout and a sitting can read the input without a fetch, an image or a new
   measurement (indexing or counting the committed transcription is a pass step, not a missing
   input); **held as a quote only** means the input exists only as a figure or claim copied from an
   outside page, with the quoting row named; **needs the eyes or an image** means a cell read from a
   photograph, a second transcript or the native bitmap.
3. **Controls.** Both pre-declared controls pass. `I2294-2` resolves **held** at
   `notes/gather/GATHER_2294.md` row `F2294-8` (the six shared openings carry `5, 49` at positions
   2–3), and the transcription itself carries those cells at columns 3–4. `I2237-9` resolves **held**
   at `results/retspec_1248_20261110/GAPS.csv` (the per-body equal-label distance table) and
   `notes/EYE_FACTS.md` 28 (bands 14/70/119/191, first returns 14/82/182/320) and 38
   (G2/G3/G4=5/9/24), the accepted lag-count rows. Five resolved rows were then re-read against the
   files and agree (`audit.tsv`).
4. **Readiness.** `readiness.tsv` gives, per test, id, sitting, input, path, row id, status, the
   ranking row's own printed rate where it states one, and — for the non-held rows — the cheapest
   named way to obtain the input. `sittings_ready.tsv` gives the six sittings and keeps the
   image-blocked count in its own column. Reconciliation: **30 held + 7 one input short + 1 blocked
   = 38**, and the 40-row table carries 40 distinct ids once each, with `I2274-20` and `I2270-4`
   listed separately as image-blocked.
5. **Audit.** Every path in `readiness.tsv` exists at commit `590cb5d84` (the first session's HEAD)
   and in the resumed session's working tree; every quoted row id greps verbatim; 40/40 ids
   covered; the five spot checks in `audit.tsv` match.

## Continuation and corrections

The first session ran 11:54:47–12:11:58 UTC and wrote the four receipts; the resumed session re-ran
the full check set at 12:12 UTC and made printing corrections, none of which changes a status or a
count:

- `readiness.tsv` row 31 (`I2234-1`) printed sitting `-`; `passes.tsv` places it in sitting 1, as
  `inputs.tsv` and `sittings_ready.tsv` already did. Corrected to `1`.
- `F2229-17`'s retraction bands were attributed to the plant script; they are in
  `notes/gather/GATHER_2229.md` row `F2229-17` (12–26% English, 13–18% Finnish), and the script
  supplies `plant_clean` and the frozen 64 generic + 64 cycle83 cohorts. Path and row now name both.
- The lag-count citation read `EYE_FACTS.md 37–39`; facts 37–39 are about the retraction and width,
  not the bands. The bands and first returns are fact **28**, and G2/G3/G4=5/9/24 is fact **38**.
  Corrected in `readiness.tsv` rows 10 and 40, `audit.tsv` row 1 and this note.
- `I2240-12`'s cheapest way called S2240-19 an arXiv preprint; S2240-19 is Baker's STOC 1993 paper
  (pp. 71–80), the source the gather row actually cites.
- `I2258-1`'s cheapest way said to recompute the 42 shapes as "125 minus the used 83"; the record
  does not hold that 125-shape universe, only the ten predicted L-L/D-D absences. The named ways are
  now the quoted ten (enough to run the test) or Chris Mzz's document for the full list.
- `sittings_ready.tsv` S5's blocked cell now prints the bare count `1` (the image-blocked id stays in
  the note and its tests column).

Re-verified after the fixes: 40/40 `inputs.tsv` strings are byte-identical to the docket's `inputs`
column; the 40 ids are the docket's 40 ids once each in both tables; every readiness row's sitting
equals `passes.tsv`; every referenced path exists; every quoted F/S/I/M row id greps in `notes/`;
statuses are 30 held, 7 held as a quote only, 3 needs the eyes or an image.

A third session (12:21–12:31 UTC) re-ran the whole check set independently and again recovered the
same numbers, so **no status or count changed**:

- 40/40 docket ids, 40/40 verbatim `inputs` strings, 40/40 docket statuses, 21/21 sitting assignments
  equal to `passes.tsv`; status totals 30/7/3 (held / quote-only / image); every path segment in
  `held_at` exists, including both Kalevala files.
- All 17 distinct `F…/S…/I…` row ids named in `held_at` or `row_id` grep somewhere under `notes/`
  (F2240-29, F2242-14, F2245-11, F2247-26, F2248-3, F2251-19, F2251-20, F2288-25, F2288-33,
  F2288-34, F2294-8, F2298-34, F2229-17, I2258-1, I2298-6, S2247-14, S2288-37), each in its own
  gather note.
- Both controls re-read: `GATHER_2294.md` F2294-8 and I2294-2 carry "`5, 49` at positions 2–3 of the
  six shared openings" verbatim; `GAPS.csv` carries the `body,gap,count,exposure,…` rows at 401 lines
  with body 0 gap 2 present; EYE_FACTS fact 28 (lines 179–245) prints bands 14/70/119/191 and "First
  returns through / 3/8/20/40 are14/82/182/320", and fact 38 prints raw 5/9/26 with deduplicated
  5/9/24 (the `G2/G3/G4=5/9/24` string also occurs at line 167).
- The two record facts hold: `fixsize_2041` STAGE0.json has an 18-entry `windows` list and
  `unique_pairs=246`; `windowimply_2013` STAGE0.json has `unique_aligned_pairs=246` and 30
  `extra_removals`. `data/derived/trigrams.csv` has 1,036 rows over 9 messages (99, 103, 118, 102,
  137, 124, 119, 120, 114), which drop one leading symbol each to 1,027.
- Sitting sums re-add: 6+5+6+1+2+1 = 21 tests, 15 held + 4 short + 1 blocked (I2288-7 in S3)
  + 1 image-blocked (I2274-20 in S5); every row's three counts equal its `tests_total` once the
  image-blocked column is added.
- `notes/pending/step2307_IDEAS_ROWS.md` is absent from the tree, so the lane duty is already
  satisfied; nothing was deleted and no other pending file was touched.

## The short and blocked inputs, with their rows

| row | id | input | where the record stops | cheapest named way |
|---|---|---|---|---|
| 2 | I2240-12 | the published density figures | quoted only, `GATHER_2240.md` F2240-29 (0.28 and 0.0034 pairs per symbol) | keep the quote labelled, or read S2240-19 later; the row prices 20 min of arithmetic |
| 7 | I2258-1 | the 42 excluded shapes | quoted only, `GATHER_2258.md` background (b) ("the missing 42") | the ten predicted L-L/D-D absences are already quoted in background (b), so the test can run on the quote; the full 42-shape list needs Chris Mzz's document later |
| 8 | I2251-4 | the two full-coverage disjoint cells | quoted only, `GATHER_2251.md` F2251-19 | read the CptButtocks/NoitaEyes cell map (S2251-8) later, or rebuild the row-pair-8 map |
| 20 | I2251-2 | the published binned table | quoted only, `GATHER_2251.md` F2251-20 | recompute the ladder from the transcription with F2251-20's bins, or read S2251-8 later |
| 23 | I2288-9 | the Waite sentence | shape quoted only, `GATHER_2288.md` F2288-34 / S2288-37; the text is not printed | read S2288-37 (6,057 B) or the Hermetic volumes later |
| 26 | I2248-1 | the Korean ASCII string | quoted verbatim, `GATHER_2248.md` F2248-3 | the quote is complete, so the comparison can run with it labelled a quote; otherwise read the Korean post later |
| 34 | I2247-8 | the Finnish and English rates | quoted only, `GATHER_2247.md` F2247-26 (8.381% of 88,871,176 bigrams) | read S2247-14's bigram file later, or recompute doubles from the committed Kalevala |
| 11 | I2288-7 | an independent read of the East 3 cell | the candidate values are quoted (F2288-25: 20/45/80); the read itself does not exist | photograph, second transcript or native bitmap — the row already marks this blocked in gathering mode |

Nothing is `missing`: every input either sits in a committed file or is a named outside figure whose
quoting row is on the record. That is itself the result: the docket's inputs are almost all local
data, and the gaps are seven outside figures plus three cell reads.

## Two record facts the audit turned up

- **The 246-pair table is not a table file.** `I2242-7`, `I2237-4`, `I2281-5`, `I2281-11` and
  `I2281-13` all name it; the record holds its 18-window coordinate list, the count 246 and the 30
  removed occurrences in `STAGE0.json`, not a pair-level tsv. A sitting must reconstruct the pairs
  (windows minus removals) before counting — a two-file step, not a missing input. The same applies
  to the histogram (`I2237-11`), the label counts by body (`I2295-3`) and the successors
  (`I2301-9`): the cells are committed, the summary table is not, and a pass must count it.
- **The canonical 1,027 framing is a convention, not a file.** The committed transcription carries
  each body with one extra leading symbol (99, 103, 118, 102, 137, 124, 119, 120, 114), and the
  record's 1,027-character framing drops one per body (`GATHER_2258.md` F2258-9 records the
  one-per-panel difference). Any sitting reading "the nine bodies' label stream" must apply that drop
  first; it is stated on the record but not materialised as a stream file.

## Sittings

`S1` is fully ready (6/6) at its printed about 4.5 h; `S6` is fully ready (1/1) at 2–3 h. `S2` is
3 held / 2 short at about 2.8 h; `S3` is 4 held / 1 short / 1 blocked at about 2.6 h; `S4` is
0 held / 1 short at 15 min; `S5` is 1 held / 1 image-blocked at about 1.4 h. No sitting row prints a
rate, only a summed cost, so no rate is quoted or computed. One docket inconsistency is recorded, not
repaired: sitting 1's test list is six, not five, because it includes `I2234-1` (docket row 31), so
the six sittings cover 21 tests although the note says the top twenty.

## Limit

No docketed test was run and nothing was read off the eyes. The statuses are statements about what
the committed record holds at commit `590cb5d84`; a sitting may still be longer than its printed cost
if the reconstruction steps above are slower than they look. **0 sources, 0 information items, 0
ideas.** The continuation prompt's generic "keep reading new sources" clause was not executed: the
task body defines this step as a record audit with no reading floor and an explicit 0-source count,
and the audit was complete when the resumed session began, so that session re-verified the record
instead of opening anything new. No network request was made.

## Five-line summary

1. **What was done:** checked, for all 40 docketed tests, whether the record in this clone actually
   holds each input they name, and wrote a readiness table and a six-sitting sheet.
2. **The result:** 30 of the 38 runnable tests are ready, seven are one input short and one is
   blocked; the two image-blocked tests are listed separately.
3. **What is short:** seven inputs exist only as figures quoted from outside pages (published
   duplicated-code densities, the "missing 42" trigrams, the two full-coverage cells, the binned
   East/West ladder, the Waite sentence, the Korean ASCII string, the Finnish doubles rate) and one
   test needs a fresh cell read from an image or a second transcript.
4. **What can start:** sitting 1 is fully ready today (six tests, about 4.5 h) and sitting 6 is fully
   ready (one corpus recount, 2–3 h); of the rest, sitting 4 (15 min) and sitting 2 (about 2.8 h)
   can also run today, because their only shortfall is a figure the quoting row prints in full, while
   sitting 3 waits on one cell read and sitting 5 on the image rule.
5. **What comes next:** the owner's choice of sitting; sitting 1 is the only multi-test sitting that
   needs no fetch, image or owner decision, and the cheapest single entry remains `I2294-2` at 10 min.

## Continuation 3 (record closeout)

This session read the clock at 12:25 UTC and closed before 13:00 UTC. It did not re-open a source:
the continuation brief's `notes/gather/GATHER_2311.md` does not exist (the committed note is this
file, `READINESS_2311.md`), and the task body defines a record audit with no reading floor and an
explicit 0-source count. It re-ran the mechanical check set instead:

- 40/40 docket ids once each in `readiness.tsv`; 40/40 `inputs.tsv` strings byte-identical to the
  docket; all 40 statuses and all 21 sitting assignments unchanged.
- 20/20 distinct paths named in `held_at` exist at `12acf3263`; 29/29 row-id tokens (`F…`, `S…`,
  `I…`, `M…`, `EYE_FACTS n`) grep verbatim; the five audit spot checks still match (counts 3, 2, 1,
  18, and the GAPS header plus "3/8/20/40 are").
- Both controls re-read: `I2294-2` held at `GATHER_2294.md` F2294-8 and the raw cells; `I2237-9`
  held at `GAPS.csv` and `EYE_FACTS.md` 28/38.

Two receipt additions, neither changing a status or count:

1. `readiness.tsv` now carries `printed_rate`, copied from each test's own ranking row where that row
   prints one (26 tests, e.g. I2294-2 24.0/h, F2288-26 16.0/h, I2274-20 3.3/h). The 14 rows sourced
   from the 2304 ranking print only a qualitative band and are marked "not printed". No rate was
   computed. *(Corrected in continuation 9: the counts are 27 with a rate and 13 without, because
   `I2295-3` does print one at `ranking.tsv`; see below.)*
2. `sittings_ready.tsv` now carries `image_blocked` as its own column. S5 therefore reads 1 held,
   0 short, 0 blocked, 1 image-blocked; S3 keeps the one blocked row (`I2288-7`). The in-sitting sum
   is 15 held + 4 short + 1 blocked + 1 image-blocked = 21, and the whole-table sum remains
   30 held + 7 short + 1 blocked = 38 runnable, plus 2 image-blocked = 40.

No readable text appeared: no docketed test was run, nothing was read off the eyes, and nothing was
fetched. **0 sources, 0 information items, 0 ideas.** No scratch over 1 GiB existed; the 16 KB
HEAD copy used to restore this note was deleted after the audit, so nothing was kept.

## Continuation 4 (final re-verification)

A fourth session read the clock at 12:34 UTC with the hard limit at 13:54:47 UTC, found the step
already closed by continuation 3, and re-ran the mechanical check set once more rather than opening
anything. It again did not read a source: the continuation brief again names a nonexistent
`notes/gather/GATHER_2311.md`, and the task body defines a record audit with an explicit 0-source
count, so the generic "keep reading new sources" clause has nothing to apply to.

- 40/40 docket ids once each in `readiness.tsv`, 40/40 `inputs.tsv` strings byte-identical to the
  docket, 40/40 docket statuses carried, and every in-sitting id's sitting equals `passes.tsv`.
- Status totals unchanged: 30 `held`, 7 `held as a quote only`, 3 `needs the eyes or an image`
  (`I2288-7` blocked in sitting 3; `I2274-20` and `I2270-4` image-blocked), so 30 + 7 + 1 = 38
  runnable plus the 2 image-blocked.
- All 58 repo-path tokens in `held_at` exist; both controls re-verify (`GATHER_2294.md` carries
  "5, 49" at three places; `EYE_FACTS.md` line 202 prints the first returns and lines 167/274 print
  G2/G3/G4=5/9/24); `sittings_ready.tsv` reconciles row by row to 15 + 4 + 1 + 1 = 21 in-sitting
  tests.
- `notes/pending/step2307_IDEAS_ROWS.md` is still absent, so the lane duty remains satisfied;
  nothing was deleted and no other pending file was touched.

No status or count changed. **0 sources, 0 information items, 0 ideas**, no network request, no
image read, no docketed test run.

## Continuation 5 (record check from a clean tree)

A fifth session read the clock at 12:36 UTC with the hard limit at 13:54:47 UTC, found the step
already closed and pushed (`HEAD` = `origin/main` = `1edd6b0cd`) with nothing uncommitted, and ran the
mechanical checks once more against the committed files rather than opening anything new. It did not
look for `notes/gather/GATHER_2311.md` again (that path does not exist) and read no source: the task
body fixes this step as a record audit with an explicit 0-source count, so the continuation clause
about new sources has nothing to apply to here.

- Docket, `inputs.tsv` and `readiness.tsv` each hold the same 40 ids, once each; all 40 `inputs`
  strings are byte-identical to the docket's `inputs` column; every `readiness.tsv` sitting equals
  the one `passes.tsv` assigns, and the six sitting rows carry all 21 in-sitting tests with none
  left over.
- Statuses re-counted from the file: 30 `held`, 7 `held as a quote only`, 3 `needs the eyes or an
  image` (`I2288-7` blocked; `I2274-20` and `I2270-4` image-blocked), so 30 + 7 + 1 = 38 runnable.
- Every path token in `held_at` resolves on disk and all 17 distinct `F…/S…/I…` row ids grep under
  `notes/`.
- Both controls re-read against the bytes. `I2237-9`: `GAPS.csv` has the 401-line per-body gap table
  with the `body,gap,count,exposure,…` header, and `EYE_FACTS.md` prints the first returns
  (14/82/182/320) and G2/G3/G4=5/9/24. `I2294-2`: `GATHER_2294.md` F2294-8 states the `5, 49` pair
  at positions 2–3 of the six shared openings, and the raw transcription carries it — with the
  header symbol in raw column 1, the six openings print `66, 5, 49` at raw columns 2–4, while
  E1/W1/E2 print `66, 5, 48` there. That is the cell data the test names, so the row stays `held`.

Nothing readable appeared, because nothing was run; **0 sources, 0 information items, 0 ideas**, no
network request, no image read and no docketed test run in this session either. No scratch was kept.

## Continuation 6 (independent re-check, 12:39 UTC)

A sixth session read the clock at 12:39 UTC (hard limit 13:54:47 UTC), found the note and all four
receipts committed and pushed with a clean tree at `e1d830f18`, and re-ran the mechanical check set
against the bytes rather than opening a source. The task body again dominates the continuation
template: this step is a record audit with an explicit 0-source count and no reading floor, which is
why the generic "keep reading new sources" clause is not executed; no page was opened, no docketed
test was run.

- Docket, `inputs.tsv` and `readiness.tsv` each hold the same 40 ids once; 40/40 `inputs` strings are
  byte-identical to the docket `inputs` column and 40/40 docket statuses are carried.
- Status totals re-counted from `readiness.tsv`: 30 `held`, 7 `held as a quote only`, 3 `needs the
  eyes or an image` (`I2288-7` blocked in sitting 3; `I2274-20` and `I2270-4` image-blocked), so
  30 + 7 + 1 = 38 runnable plus the 2 image-blocked.
- All 58 path tokens in `held_at` resolve on disk; all 17 distinct `F…/S…/I…` row ids grep under
  `notes/`; the 14 rows without a printed rate are marked "not printed" (26 carry one).
  *(Continuation 9 recounts 59 tokens over 21 distinct paths, and 27 rows with a rate / 13 without.)*
- The printed rates were traced to their source this time: they are copied verbatim from
  `results/gather_2305_20261208/ranking.tsv` (`rate_per_hour` column), e.g. `I2294-2` 24.0 and
  `I2274-20` 3.3 in `ranking_pass3.tsv`; no rate was computed.
  *(Continuation 9 finds two printing tables: 13 of the 27 rates are the 2303 ranking's
  `metric_plaus_per_hour`, 14 are a 2305 pass's `rate_per_hour`; `rates.tsv` gives each one.)*
- Both controls re-read: `GAPS.csv` is the 401-line `body,gap,count,…` table and `EYE_FACTS.md`
  lines 202–203 print the first returns 14/82/182/320; `GATHER_2294.md` F2294-8 and I2294-2 print
  "`5, 49` at positions 2–3 of the six shared openings".
- The six sitting rows still reconcile: 6+5+6+1+2+1 = 21 in-sitting tests, 15 held + 4 short +
  1 blocked + 1 image-blocked.
- `notes/pending/step2307_IDEAS_ROWS.md` remains absent (lane duty satisfied), and
  `notes/pending/step2311_IDEAS_ROWS.md` carries the required zero-row Tier 1 note. No other pending
  file was touched.

No status or count changed. **0 sources, 0 information items, 0 ideas**, no network request, no image
read, no docketed test run. The 2.8 GB under `generated/` belongs to earlier steps and was left
alone; this step kept no scratch.

## Continuation 7 (12:45–12:52 UTC, closeout)

A seventh session read the clock at 12:45 UTC (hard limit 13:54:47 UTC) and found the note and all
four receipts committed and pushed with a clean tree at `d04e48f79` (= `origin/main`). It did not
open a source, for the same reason as continuations 3–6: the task body fixes this step as a record
audit with no reading floor and an explicit 0-source, 0-information count, so the continuation
template's "keep reading new sources" clause has nothing to apply to here. It re-ran the whole
mechanical check set from a script kept only under ignored `generated/gather_2311_20261208/`:

- 40/40 docket ids once each in `inputs.tsv` and `readiness.tsv`; 40/40 `inputs` strings
  byte-identical to the docket; 40/40 docket statuses carried in `inputs.tsv`; every row numbered
  1–40 in docket order.
- Statuses re-counted from `readiness.tsv`: **30 held, 7 held as a quote only, 3 needs the eyes or
  an image** (`I2288-7` blocked; `I2274-20`, `I2270-4` image-blocked), so 30 + 7 + 1 = 38 runnable.
- All 21 in-sitting ids carry the sitting `passes.tsv` assigns; the 19 non-sitting rows print `-`.
  All 59 path tokens in `held_at`/`cheapest_way` resolve; all 17 distinct `F…/S…/I…` row ids grep
  under `notes/`.
- Both controls still `held`: `GATHER_2294.md` prints "`5, 49` at positions 2–3 of the six shared
  openings" (twice), and `GAPS.csv` is the 401-line `body,gap,…` table with body 0 gap 2;
  `EYE_FACTS.md` prints the first returns 14/82/182/320 and G2/G3/G4=5/9/24.
- Sitting sums reconcile row by row: 6+5+6+1+2+1 = 21 in-sitting tests, 15 held + 4 short +
  1 blocked + 1 image-blocked.

One receipt correction, no status or count change: `audit.tsv` row 5 quoted M1 with a lowercase
"the"; the file prints "The head is one glyph, label 66, shared by all nine; the 1,027-character
framing begins after it". That row now quotes M1 and M6 verbatim, so all five spot-check quotes
grep exactly. `notes/pending/step2307_IDEAS_ROWS.md` is still absent, so the lane duty stays
satisfied; `notes/pending/step2311_IDEAS_ROWS.md` still declares zero rows and was left in place.

**0 sources, 0 information items, 0 ideas**, no network request, no image read, no docketed test
run. Nothing readable appeared, because nothing was run.

## Continuation 8 (12:50–13:05 UTC, tenth re-check with new checks added)

Eighth session, clock read at 12:50 UTC (hard limit 13:54:47 UTC), tree clean at `a6862d6e9`
(= `origin/main`). As in continuations 3–7 the continuation template's "keep reading new sources"
clause was not executed, because the task body fixes this step as a record audit: no reading floor,
an explicit 0-source count, and "nothing is fitted, fetched or run". Opening a page here would break
the step's own count. Instead this session (a) re-ran the full reconciliation from a script kept only
under ignored `generated/gather_2311_20261208/`, (b) re-read **five held rows that none of the
earlier sessions had re-read** — in `audit.tsv` the required five are rows 1–5 and these are rows
6–10, so ten rows have now been checked against the bytes — and (c) found and fixed one numbering
ambiguity in two receipts.

**(a) Reconciliation, unchanged.** Docket, `inputs.tsv` and `readiness.tsv` hold the same 40 ids once
each, in docket order; 40/40 `inputs` strings are byte-identical to the docket's `inputs` column;
40/40 docket statuses are carried in `inputs.tsv`; statuses re-count to **30 `held`, 7 `held as a
quote only`, 3 `needs the eyes or an image`** (`I2288-7` blocked in sitting 3; `I2274-20` and
`I2270-4` image-blocked), so 30 + 7 + 1 = 38 runnable plus the 2 image-blocked; all 17 distinct path
tokens in `held_at` exist on disk and all 17 distinct `F…/S…/I…` row ids grep under `notes/`.

**(b) Five more held rows re-read (audit rows 6–10).**

- `I2256-6` (head labels and their repetition): the transcription has 137 numbered columns; the head
  region prints `50, 66, 5, 48` on East 1 and `80, 66, 5, 48` on West 1, so the head field is held
  and the per-body c0 is the only differing cell there.
- `I2244-17` (the rule's own key space): `GATHER_2245.md` F2245-11 prints "83 unique trigrams" — the
  83-value bookkeeping the test names.
- `I2288-8` (the raw pair list): F2288-33 prints "Two three-panel families share 23 and 19
  consecutive identical directed moves", and the transcription supplies every adjacent pair.
- `F2229-17` (real corpora plus planted cohorts): both Kalevala files are present (870,311 B English,
  658,382 B Finnish), the 2027 script holds `plant_clean` and the 64 generic + 64 cycle83 cohorts,
  and F2229-17 prints the 12–26% English / 13–18% Finnish retraction band.
- `I2301-9` (first cells and their successors): every row carries a body-distinct c0 in numbered
  column 1 (50, 80, 36, 76, 63, 34, 27, 77, 33) and 66 in column 2.

**(c) One numbering fact, now printed in the two rows that needed it.** The record uses two
numberings for the same cells and they differ by one. The committed table's header numbers its 137
columns `1…137` after the `#` and `Pos` fields, so its **column 1** is the per-body c0 and **column 2**
is the head label 66. The published table, and every gather row that says "raw N" (F2288-26 prints
"At raw 1 all nine murals print 66 and at raw 2 all print 5"), counts **raw 0** as that c0, so
**raw N = header column N+1**. Two receipts printed the pair in the wrong numbering for the file they
name: `readiness.tsv` row 3 (`I2294-2`) said "columns 1–3 (5,49 at 2–3)", which sends a sitting to
header columns 1–3 and finds `50, 66, 5` there — the cells are header columns 3–4; and row 27
(`F2288-26`) said "raw 1 = 66, raw 2 = 5" without saying which numbering it was in. Both now name the
raw positions and the header columns together. This is a printing fix only: **no status, count or
sitting changed**, and it makes `audit.tsv` row 2 (header columns 3–4) and `readiness.tsv` row 3 (raw
2–3) visibly the same cells instead of looking contradictory.

Nothing else moved. Sitting sums still reconcile as 6+5+6+1+2+1 = 21 in-sitting tests with
15 held + 4 short + 1 blocked + 1 image-blocked; sitting 1 (6/6, about 4.5 h) and sitting 6 (1/1,
2–3 h) remain fully ready; no sitting row prints a rate. `notes/pending/step2307_IDEAS_ROWS.md` is
still absent, so the lane duty stays satisfied, and `notes/pending/step2311_IDEAS_ROWS.md` still
declares zero rows and was left in place.

**0 sources, 0 information items, 0 ideas**, no network request, no image read, no docketed test run,
no formula evaluated, no count taken on the eyes. Nothing readable appeared, because nothing was run.

## Continuation 10 (13:09–13:40 UTC, are the seven quotes enough to run on?)

Tenth session, clock read at 13:09 UTC (hard limit 13:54:47 UTC), tree clean at `cec0b5d69`
(= `origin/main`). No source was opened, for the same reason as continuations 3–9. Instead this
session asked the one question the earlier nine had not: **for each of the seven `held as a quote
only` rows, does the quoting row print the whole figure the test names, or only part of it?** That is
a record judgement, not a test, and it decides which sittings really could start today. Receipt:
`quote_sufficiency.tsv`.

**Five of the seven quotes are complete on the record.** `I2240-12` needs 0.28 and 0.0034 pairs per
symbol, and F2240-29 prints both beside the 246-over-1,027 comparison; its own row calls it
"arithmetic on recorded numbers only". `I2251-2` needs the binned ladder, and F2251-20 prints all
eight of its numbers (0.069; 0.533/0.456/0.511; 0.478; 0.478; 0.544/0.567; 0.555; 4/15).
`I2251-4` needs the two disjoint cells, and F2251-19 prints both with their East and West value sets.
`I2248-1` needs the Korean ASCII string, and F2248-3 prints it in full. `I2258-1` needs the exclusion
rule rather than the 42-shape enumeration, and background (b) prints the rule.

**The other two are genuinely partial.** `I2247-8` names Finnish *and* English doubles rates; only
the Finnish 8.381 % (7,448,536 of 88,871,176 bigrams, about 86 doubles per 1,027 letters) is printed
anywhere in `GATHER_2247.md`, and the row calls itself "bookkeeping only". `I2288-9` needs the Waite
sentence's text; the record holds only its two formatting anchors (81 characters from raw 37,
67 from raw 32) and the repeated 14-character run 28 apart, never the sentence.

**One execution dependency checked, and it holds.** Most of the complete quotes still hand the
sitting a *computation* rather than a finished answer, so the data for that computation had to be in
the checkout: `data/derived/messages.json` carries a five-entry `orientation_labels` list
(center/up/right/down/left) and a per-glyph `orientation` integer and `row`/`col`/`x2` for all nine
bodies. So `I2258-1`'s L-L/D-D scan runs off the held orientation stream plus the quoted rule, and
`I2251-4`'s E5 cell read is a `(row,col)` grouping away. (`data/derived/trigrams.csv` tabulates only
`up`/`down`, 520/516 rows, which would *not* have been enough — the orientation stream is the file
that carries left and right.)

**Correction to the earlier prose, not to a status.** The continuation-1 note said `I2258-1` could
"run on the quote" because "the ten predicted L-L/D-D absences are already quoted in background (b)".
Background (b) quotes a *rule* and four absent projected vectors, not ten absences. The conclusion
survives for a different reason — the rule plus the held orientation stream — and no status or count
changes.

**Refined answer to "could a sitting start today".** Nothing moves in the status counts, which stay
**30 held / 7 quote-only / 3 image**, i.e. 30 + 7 + 1 = 38 runnable. But on the readiness the task asks
about, four sittings can run today, not two:

- **S1 (6/6) and S6 (1/1)** stay fully ready, unchanged.
- **S2 becomes runnable.** Its two shortfalls were `I2240-12` and `I2251-2`, and both quotes are
  complete; the other three tests were already `held`. About 2.8 h.
- **S4 becomes runnable.** Its single test `I2258-1` has its rule quoted and its orientation stream
  held. 15 min — the cheapest sitting on the docket.
- **S3 stays blocked**, but on one test only: `I2288-7` still needs a fresh read of a single East 3
  cell (image or second transcript). Its quoted input `I2251-4` is complete. About 2.6 h if that one
  read is waived or supplied.
- **S5 stays image-blocked** (`I2274-20`; `I2290-10`'s strong form).

So the honest headline is: *the record holds enough to run four of the six sittings today, and the
only true blockers are one cell read and the image rule.* No docketed test was run to establish this;
it is a statement about the bytes at `cec0b5d69`.

`notes/pending/step2307_IDEAS_ROWS.md` is still absent (lane duty satisfied);
`notes/pending/step2311_IDEAS_ROWS.md` still declares zero rows and was left in place.

**0 sources, 0 information items, 0 ideas**, no network request, no image read, no docketed test run,
no formula evaluated, no count taken on the eyes. Nothing readable appeared, because nothing was run.

## Continuation 9 (12:58–13:30 UTC, the rate column audited properly)

Ninth session, clock read at 12:58 UTC (hard limit 13:54:47 UTC), tree clean at `279bc6f7e`. Like
continuations 3–8 it opened no source: the task body fixes this step as a record audit with an
explicit 0-source count, and that is why the continuation template's "keep reading new sources"
clause is not executed here. This session did three checks earlier ones had not done, and one of them
found a wrong cell.

**(a) Every named row id is in the file the row names.** Earlier sessions checked that the 17
distinct `F…/S…/I…` row ids grep *somewhere under `notes/`*. The note actually claims the id sits in
the file cited for that row, so this session checked that stronger claim: for each readiness row, the
cited paths were extracted and each id and `EYE_FACTS` number looked up **in those files only**.
Result: **20/20 citations resolve in the file named** (e.g. `F2240-29` in `GATHER_2240.md`,
`S2288-37` in `GATHER_2288.md`, fact 28 as an opening `38. **…` line of `notes/EYE_FACTS.md`), over
20 distinct files, with no id resolving only elsewhere. The four rows that cite `M1`/`M6` were checked
the same way: both are table rows at `notes/gather/SYNTHESIS_opening.md` lines 163 and 168.

**(b) Full recount from the receipts.** 40/40 docket ids once each in `inputs.tsv` and
`readiness.tsv`, in docket order; 40/40 `inputs` strings byte-identical to the docket's; 40/40 docket
statuses carried; statuses 30 `held` / 7 `held as a quote only` / 3 `needs the eyes or an image`, so
30 + 7 + 1 = 38 runnable plus the 2 image-blocked; 21/21 sitting assignments equal `passes.tsv` once
its `tests` field is parsed as `"tests N id, N id"` (the earlier script bug); 59 path tokens over 21
distinct paths, none missing; all 17 row ids present; the six sitting rows re-add to
6+5+6+1+2+1 = 21 in-sitting tests with 15 held + 4 short + 1 blocked + 1 image-blocked.

**(c) The rate column, audited row by row — one error found and fixed.** `readiness.tsv`'s
`printed_rate` was checked against **both** tables on the record that print a per-hour number:
`results/gather_2303_20261208/ranking.tsv` column `metric_plaus_per_hour` and the 2305 passes'
`rate_per_hour` (pass 5 spells it `rate_per_h`). Every number now ties to a row, and one did not:

- `I2295-3` (row 22) was marked "not printed", but `results/gather_2305_20261208/ranking.tsv` prints
  **2.5/h** for it. The cell now reads `2.5/h`, so the column is **27 with a rate, 13 without**, not
  26/14. No status, sitting or readiness count changes; only the rate cell.
- Provenance, now recorded per row in a fifth receipt `results/gather_2311_20261208/rates.tsv`: **13**
  of the 27 numbers are the 2303 ranking's `metric_plaus_per_hour` (the tests that pass 3 never
  re-priced) and **14** are a 2305 pass's `rate_per_hour` (`ranking.tsv` 4, pass2 3, pass3 6, pass6
  1). No number was computed; a rate of 12.0/h, for instance, is printed at 2303 rank 1, not derived
  from a cost.
- Two tests have **two different printed rates** because both tables price them: `I2281-1` is 4.8 in
  the 2303 ranking and 4.0 in `ranking.tsv`; `I2281-5` is 4.0 in the 2303 ranking and 1.3 in
  `ranking_pass2.tsv`. The receipt quotes the 2303 value and `rates.tsv` records the other beside it.
  This is a disagreement between accepted rows, not an arithmetic error, and no rate was re-computed
  to break the tie.
- No docketed test appears among the ranks the 2306 delta dropped: every docketed id with a
  non-"none" action in `results/gather_2306_20261208/ranking_delta.tsv` was checked, and none is in
  this docket, so no printed rate is quoted from a struck row.

**(d) Two more held rows re-read against the files they rest on** (`audit.tsv` rows 11–12, so twelve
rows have now been checked against the bytes and the required five are among them). `I2295-3`'s
per-body label counts: `data/derived/trigrams.csv` carries 1,036 data rows over nine messages
(99/103/118/102/137/124/119/120/114) with no empty `value` cell, so the grouping the test needs is one
count away. `I2274-18`'s heads and tails: `data/raw/ngraham_trigrams.csv` has nine `Pos` rows named
exactly East 1–East 5 and West 1–West 4 and 137 numbered columns, so the head-1–24 range and every tail
range exist. The four "cheapest way" cells that quote a source size or identifier were also checked and
hold: `S2288-37` is read "in full (6,057 B)" at `GATHER_2288.md` line 635, `F2288-34` prints the 81- and
67-character anchors and the 14-character run 28 apart, `S2247-14` prints the 88,871,176 bigram counts
(7,448,536/88,871,176 = 8.381%), and `S2251-8`/`S2240-19` are the CptButtocks repository row and Baker's
STOC 1993 paper (pp. 71–80).

**Unchanged: the answer.** 30 of the 38 runnable tests are ready, seven are one input short at
source, one is blocked, and the two image-blocked tests (`I2274-20`, `I2270-4`) are separate. This
paragraph was drafted before continuation 10's quote-sufficiency check, so its sitting sentence is
superseded there: four sittings can in fact start today (S1 6/6 about 4.5 h, S2 3 held + 2 complete
quotes about 2.8 h, S4 1 complete quote 15 min, S6 1/1 2–3 h), while S3 waits on one cell read and S5
on the image rule. No status, count or receipt cell moved; see continuation 10 for the reasoning and
`quote_sufficiency.tsv` for the per-quote evidence.

`notes/pending/step2307_IDEAS_ROWS.md` is still absent (lane duty satisfied);
`notes/pending/step2311_IDEAS_ROWS.md` still declares zero rows and was left in place.

**0 sources, 0 information items, 0 ideas**, no network request, no image read, no docketed test run,
no formula evaluated, no count taken on the eyes. Nothing readable appeared, because nothing was run.
Scratch: the six check scripts of this step lived in a *not* ignored `generated/gather_2311_20261208/`
(the earlier session's "ignored" label was wrong); that directory holds well under 1 MB, is deleted
before this commit, and nothing is kept.

## Continuation 11 (13:17–13:35 UTC, final closeout and one prose reconciliation)

Eleventh session, clock read at 13:17 UTC (hard limit 13:54:47 UTC), tree clean at `a3ab1ecad`
(= `origin/main`). It opened no source, for the reason given in continuations 3–10: the task body
fixes this as a record audit with an explicit 0-source count, no reading floor, and "nothing is
fitted, fetched or run". It re-ran the check set against the bytes and made one prose correction.

**Checks, all unchanged.** 40/40 docket ids once each and in docket order in `inputs.tsv` and
`readiness.tsv`; 40/40 `inputs` strings byte-identical to the docket's `inputs` column; 40/40 docket
statuses carried. Statuses re-count to **30 `held`, 7 `held as a quote only`, 3 `needs the eyes or an
image`**, so 30 + 7 + 1 = 38 runnable plus the two image-blocked (`I2274-20`, `I2270-4` — the docket
itself prints "blocked by the image rule" for both) and `I2288-7` as the one live-but-cell-short row
in S3. Every path token in `held_at` resolves on disk (0 missing); all 17 distinct `F…/S…/I…` row ids
grep under `notes/`; `data/derived/trigrams.csv` carries 1,036 rows over nine messages and
`data/derived/messages.json` carries the five-entry `orientation_labels` list including `left` and
`right`, which is what continuation 10's L-L/D-D and cell-grouping claims rest on. Both controls
re-read: `GATHER_2294.md` prints "`5, 49` at positions 2–3 of the six shared openings" (three
occurrences), and `GAPS.csv` is the 401-line `body,gap,count,…` table with `EYE_FACTS.md` line 202
printing the first returns.

**One prose contradiction fixed, no status or count touched.** The Answer's lead paragraph and the
closing paragraph of continuation 9 still said only S1 and S6 could start, which is the pre-quote-
sufficiency reading. Both now point forward to continuation 10: four sittings can run today (S1, S2,
S4, S6), and the seven "one input short" statuses remain a statement about source holdings, not about
whether a complete quotation lets a sitting proceed. The receipts, the 30/7/3 counts and every
sitting cell are unchanged, so the readiness table still reconciles.

`notes/pending/step2307_IDEAS_ROWS.md` is absent (lane duty satisfied);
`notes/pending/step2311_IDEAS_ROWS.md` still declares zero rows and was left in place.

**0 sources, 0 information items, 0 ideas**, no network request, no image read, no docketed test run,
no formula evaluated, no count taken on the eyes. Nothing readable appeared, because nothing was run.
Scratch kept: none. The top-level `generated/` directory is *not* globally ignored (only named
subdirectories are), so this session wrote no scratch there; the check was run inline and leaves no
file behind.

## Continuation 12 (final check and prose consolidation, 13:20–13:27 UTC)

Twelfth session, clock read at 13:20 UTC (limit 13:54:47 UTC), clean tree at `3520b6a5a`
(= `origin/main`). It opened no source and ran no docketed test: the task body fixes this step as a
record audit with an explicit 0-source count and no reading floor, so the continuation template's
"keep reading new sources" clause still has nothing to apply to. It did one final independent
reconciliation and corrected the Answer's lead prose so that the first paragraph already prints the
four-sitting result instead of leaving it to a later refinement.

- Docket, `inputs.tsv` and `readiness.tsv` still hold the same 40 ids once each, in docket order;
  40/40 input strings are byte-identical to the docket; statuses are 30 `held`, 7
  `held as a quote only`, 3 `needs the eyes or an image` (`I2288-7` blocked in S3; `I2274-20` and
  `I2270-4` image-blocked), so 30 + 7 + 1 = 38 runnable plus two image-blocked.
- The six sitting rows still carry all 21 in-sitting tests, with 15 held + 4 short + 1 blocked +
  1 image-blocked; `can_start_today` reads yes for S1, S2 (on the recorded quote), S4 (on the
  recorded quote, 15 min) and S6, no for S3 (one cell read) and S5 (image rule).
- All 19 distinct path tokens in `held_at` exist on disk; all 17 distinct `F…/S…/I…` row ids resolve
  in the gather note they name. Both controls remain `held`: `GATHER_2294.md` prints the `5, 49`
  pair at positions 2–3 of the six shared openings, and `GAPS.csv` plus `EYE_FACTS.md` facts 28/38
  carry the equal-label distance table and the accepted lag counts.
- The lane's own `notes/pending/step2311_IDEAS_ROWS.md` now also prints the four-sitting result;
  `notes/pending/step2307_IDEAS_ROWS.md` is still absent, so its lane duty is satisfied. No other
  pending file, ledger or shared note was touched.

**0 sources, 0 information items, 0 ideas**, no network request, no image read, no docketed test run,
no formula evaluated, no count taken on the eyes. Nothing readable appeared, because nothing was run.
No scratch was written or kept.

## Continuation 13 (independent mechanical re-check, 13:28–13:33 UTC)

Thirteenth session, clock read at 13:28 UTC (limit 13:54:47 UTC), clean tree at `f83cd294b`
(= `origin/main`). It opened no source and ran no docketed test: the task body fixes this step as a
record audit with an explicit 0-source count and no reading floor, so the continuation template's
"keep reading new sources" clause still has nothing to apply to. What it added is a committed
checker, `results/gather_2311_20261208/verify_2311.py`, which replays every stage-5 invariant
directly from the docket and the four receipts instead of restating the earlier sessions' prose.

Result of that run, all checks pass:

- 40 docket rows, 40 `inputs.tsv` rows, 40 `readiness.tsv` rows, 6 sitting rows; the input string of
  every one of the 40 tests is byte-identical to the docket's `inputs` field, and ids are in docket
  order (no rewrite, no reorder).
- 40 distinct ids, each once; statuses 30 `held`, 7 `held as a quote only`, 3 `needs the eyes or an
  image`, of which `I2274-20` and `I2270-4` are the image-blocked pair, leaving **30 + 7 + 1 = 38**
  runnable.
- Every slash-led path token in `held_at` exists on disk (16 there; 21 across `held_at`,
  `row_id` and `cheapest_way`, none missing). All 17 distinct `F…/S…/I…` row ids grep verbatim in
  the gather note their prefix names.
- Sitting assignments in `readiness.tsv` agree with `passes.tsv` for all 21 in-sitting tests (alias
  ids included); the other 17 carry `-`, and the two image-blocked tests sit in S5. Per sitting,
  `held + one_input_short + blocked + image_blocked = tests_total`, summed over all six = 21, and
  21 + 17 + 2 = 40.
- The two controls were grepped again by hand: `GATHER_2294.md` prints "`5, 49` at positions 2–3 of
  the six shared openings" on F2294-8 and on I2294-2, and `results/retspec_1248_20261110/GAPS.csv`
  opens `body,gap,count,exposure,first_return_count,first_return_risk,raw_count` beside
  `EYE_FACTS.md` line 202 ("First returns through…"). Both `held`.

**0 sources, 0 information items, 0 ideas**, no network request, no image read, no docketed test run,
no formula evaluated, no count taken on the eyes. No status, no count and no sitting cell changed.
Nothing readable appeared, because nothing was run. No scratch was written or kept.
`notes/pending/step2307_IDEAS_ROWS.md` is still absent; `notes/pending/step2311_IDEAS_ROWS.md` still
declares zero rows and was left in place.

## Continuation 14 (13:31–13:40 UTC, the lane's reading queue checked and empty)

Fourteenth session, clock read at 13:31 UTC with the 13:54:47 UTC limit still in force, clean tree at
`3d331d376` (= `origin/main`). The continuation brief again names `notes/gather/GATHER_2311.md`;
that path does not exist, and the committed note for this step is this file. The brief then asks for
new sources in a fixed order. Each place was checked, and the queue is empty:

- **The places named in the task not yet in the note.** All are already in the note's Method and
  receipts (`docket.tsv`, `passes.tsv`, `notes/EYE_FACTS.md`, the gather rows, the two Kalevala
  corpora, the transcription and the 18-window receipts). Nothing is left unmentioned.
- **This lane's not-yet-visited list.** `~/eyeloop/RESEARCH_STATE.md` (read at 13:32 UTC) states that
  "all three territories are read out and no outside corner remains on a named eye property", and
  that after lane 1's owed fold "no lane has anything to do until 11 December"; lane 2's next delta
  sweep is "not before 2026-12-11 05:30 UTC". So there is no unvisited source for this lane today.
- **The most promising references met so far** are the seven outside figures already classified in
  continuation 10. Reading any of them would add a source to a step whose task body fixes the count
  at **0 sources, 0 information items** and whose own premise is that "a source read without a due
  sweep earns nothing". So none was opened, and no network request was made.

One useful cross-lane pointer, recorded and **not acted on** (the file belongs to lane 1, which the
task says not to touch): the state file's "Owed at the next lane-1 step" section says that once 2311
closes, `I2298-4`'s "unstated" cost should be replaced with its row's 2 h. The docket row for 2311
does not depend on that repair — `I2298-4` is not one of the 40 docketed ids — so nothing here waits
on it.

**Re-check.** The committed checker `results/gather_2311_20261208/verify_2311.py` was run again under
`~/eyeloop/venv/bin/python` and prints `ALL CHECKS PASS`: 40 docket / 40 inputs / 40 readiness /
6 sitting rows; statuses `held` 30, `held as a quote only` 7, `needs the eyes or an image` 3, so
30 + 7 + 1 = 38 runnable; 16 distinct `held_at` path tokens, none missing; 17 distinct `F…/S…/I…`
row ids, none bad; 21 in-sitting tests (21 + 17 unsettled + 2 image = 40); `can_start_today` yes for
S1, S2, S4, S6 and no for S3 and S5; all sitting assignments equal `passes.tsv`. No status, count,
rate or sitting cell changed in this session.

`notes/pending/step2307_IDEAS_ROWS.md` is still absent (lane duty satisfied);
`notes/pending/step2311_IDEAS_ROWS.md` still declares zero Tier 1 rows and was left in place. No
other pending file, ledger, shortlist, synthesis or another lane's note was touched.

**0 sources, 0 information items, 0 ideas**, no network request, no image read, no docketed test run,
no formula evaluated, no count taken on the eyes. Nothing readable appeared, because nothing was run.
No scratch existed to delete: no `generated/gather_2311*` directory is present, and this session wrote
none.

## Continuation 15 (13:34–13:38 UTC, three checks not run before)

Fifteenth session, clock read at 13:34 UTC with the 13:54:47 UTC limit, clean tree at `f1956c4f4`
(= `origin/main`). The note and all receipts were already complete and pushed by continuations 1–14;
this session re-ran the committed verifier (`ALL CHECKS PASS`) and then added three checks that no
earlier session had run, kept only under ignored `generated/gather_2311_20261208/`:

1. **The readiness input strings, not just `inputs.tsv`.** `readiness.tsv` has its own `input`
   column; all 40 are byte-identical to the docket's `inputs` column (`inputs.tsv` was checked
   before, `readiness.tsv` was not).
2. **Tracked, not merely present.** Earlier sessions tested that every `held_at` path exists on
   disk. At `f1956c4f4` all 16 distinct path tokens are also on `git ls-files`, so they exist *at
   the commit*, which is the wording stage 5 requires.
3. **Rate provenance end to end.** All 40 `readiness.tsv` rate cells agree with `rates.tsv` after
   normalising the `/h` suffix: 27 rows carry a rate and 13 are "not printed", matching the counts
   printed in continuation 9. Values (e.g. `I2294-2` 24.0, `I2274-20` 3.3, `F2288-26` 16.0) are the
   ranking tables' own numbers; none was computed here.

The lane's reading queue is still empty: `~/eyeloop/RESEARCH_STATE.md`, read at 13:34 UTC, again
states all three territories are read out, no lane has work before 11 December, and lane 2's next
delta sweep is not before 2026-12-11 05:30 UTC. The task body fixes this step at **0 sources**, so
the continuation template's reading clause still has nothing to open; no page was fetched.

Statuses and counts are unchanged: **30 held, 7 held as a quote only, 3 needs the eyes or an image**
(`I2288-7` blocked in S3; `I2274-20`, `I2270-4` image-blocked), so 30 + 7 + 1 = 38 runnable; S1, S2,
S4 and S6 can start today, S3 waits on one cell read and S5 on the no-image rule. No docketed test
was run, no formula evaluated, no count taken on the eyes. Nothing readable appeared, because
nothing was run. `notes/pending/step2307_IDEAS_ROWS.md` is still absent (lane duty satisfied);
`notes/pending/step2311_IDEAS_ROWS.md` still declares zero rows and was left in place. The checker
script under `generated/` was deleted after the run; nothing over 1 GiB existed to delete.

## Continuation 16 (13:37–13:42 UTC, final closeout and one last row-id check)

Sixteenth session, clock read with `date -u` at 13:37:20 UTC, hard limit 13:54:47 UTC, clean tree at
`741e101ba` (= `origin/main`, continuation 15). The continuation template again names a
`notes/gather/GATHER_2311.md`, which does not exist; the committed note for this step is this file.
The task body fixes the step at **0 sources, 0 information items** and says explicitly that this is a
record audit with no reading floor, so no page was opened and no network request was made. The
lane's not-yet-visited list in `~/eyeloop/RESEARCH_STATE.md` (read at 13:38 UTC) is still empty:
"all three territories are read out", the owed fold is lane 1's, and lane 2's delta sweep is not
before 2026-12-11 05:30 UTC.

The committed verifier was re-run and prints `ALL CHECKS PASS` again (40/40 docket, inputs, readiness
and 6 sitting rows; statuses 30 / 7 / 3; 30 + 7 + 1 = 38; 16 path tokens present; 21 in-sitting
tests; S1/S2/S4/S6 yes). One check not run before: the verifier covers the 17 distinct row ids in
`held_at`/`row_id`, so this session grepped **all 19** distinct `F…/S…/I…` row tokens in
`readiness.tsv`, including the two named only in `cheapest_way` (`S2240-19`, `S2251-8`; likewise
`S2247-14`, `S2288-37` also appear there). Result: 19/19 grep verbatim under `notes/`, and 19/19 also
appear in their own step-numbered `notes/gather/GATHER_22xx.md` note, not just anywhere in the tree.
Receipt: `results/gather_2311_20261208/rowids_2311.tsv`.

No status, count, rate or sitting cell changed: **30 held, 7 held as a quote only, 3 needs the eyes
or an image** (`I2288-7` blocked in S3; `I2274-20`, `I2270-4` image-blocked), so 30 + 7 + 1 = 38
runnable; S1, S2, S4 and S6 can start today, S3 waits on one cell read, S5 on the no-image rule.
Nothing readable appeared, because nothing was run. `notes/pending/step2307_IDEAS_ROWS.md` is still
absent (lane duty satisfied); `notes/pending/step2311_IDEAS_ROWS.md` still declares zero rows and was
left in place. No scratch existed to delete.

## Continuation 17 (13:41–13:50 UTC, the controls read at cell level)

Seventeenth session, clock read with `date -u` at 13:41:24 UTC (hard limit 13:54:47 UTC), clean tree at
`3288d0c4e` (= `origin/main`, continuation 16). The step was already closed, so this session added one
check that no earlier session had run: it read the two control inputs **at the column level** rather
than re-grepping the claim rows, to confirm the exact cells a sitting would load
(`results/gather_2311_20261208/control_cells_2311.tsv`).

- `I2294-2` ("the published first cells of the nine bodies"). `data/raw/ngraham_trigrams.csv` holds
  nine data rows of 99–137 symbols. Raw column 1 is a **different** symbol on every body
  (50, 80, 36, 76, 63, 34, 27, 77, 33); the canonical drop of one leading symbol per body removes it,
  after which **canonical position 1 is 66 on all nine and position 2 is 5 on all nine**, while
  position 3 is **48 on E1, W1, E2** and **49 on the other six**. So the three cells the test names are
  all present and aligned in one file, and the 48/49 split is itself data the record carries. This
  session did **not** evaluate the test: it only confirms the cells exist and are readable without a
  fetch, an image or a new measurement, which is what the control asks. Status stays **held**.
  The correction to note: the per-body first symbol (raw column 1) differs by body, so any pass that
  reads "position 1" must say whether it means raw or canonical; the control row's "positions 2–3"
  means canonical positions 2–3, i.e. raw columns 3–4.
- `I2237-9` ("the nine bodies' label stream, positions only"). The stream is the same file's 1,036
  symbols reduced to the canonical 1,027 by the one-per-body drop, and the lag-2 table is
  `results/retspec_1248_20261110/GAPS.csv` (401 lines, `body,gap,count,exposure,…`). Status stays
  **held**; the `EYE_FACTS.md` 28/38 bands and first returns are the accepted lag-count rows.

No status, count, rate or sitting cell changed: **30 held, 7 held as a quote only, 3 needs the eyes or
an image** (`I2288-7` blocked in S3; `I2274-20`, `I2270-4` image-blocked), so 30 + 7 + 1 = 38
runnable; S1, S2, S4 and S6 can start today. The committed verifier prints `ALL CHECKS PASS` again.
Nothing readable appeared: no docketed test was run, no formula evaluated, no count taken on the eyes,
no network request, no image read. **0 sources, 0 information items, 0 ideas.** Scratch: none existed;
the one generated file written this session is the 1 KB receipt above, which is kept because the note
cites it.

## Continuation 18 (13:44–13:50 UTC, path safety and the bare-filename shorthand)

Eighteenth session; clock read with `date -u` at 13:44:39 UTC (hard limit 13:54:47 UTC), clean tree at
`6342cd2f1` (= `origin/main`). The reading window set by the continuation prompt (110 min from 11:54)
closed at 13:44, so nothing new was opened; the session ran two record checks instead and closed.

- **Path safety of the held-at column (new check).** All 59 path-like tokens in `readiness.tsv` were
  resolved mechanically: **0 absolute paths, 0 tokens containing `..`, 0 tokens under `scratch/` or
  naming the private fixture**, and 21 distinct committed files. One token — `kalevala_finnish_pg7000.txt`
  in `F2229-17`'s cell — fails a bare existence test only because that cell prints the English corpus
  with its directory and the Finnish one as shorthand (`…/kalevala_english_pg5186.txt and
  kalevala_finnish_pg7000.txt`). The file is present at `data/reference_texts/` (658,382 B) and the same
  cell's row id `F2229-17` names both corpora in full. **Not a missing input**; recorded so a sitting
  reading the shorthand literally is not misled.
- **Lane duty.** `notes/pending/step2307_IDEAS_ROWS.md` does not exist in this clone (`ls` and
  `git ls-files notes/pending/` both confirm; only 2309, 2311 and 2313 are present), so there was
  nothing to delete. `notes/pending/step2311_IDEAS_ROWS.md` declares zero rows and stands as written.

No status, count, rate or sitting cell changed: **30 held, 7 held as a quote only, 3 needs the eyes or
an image** (`I2288-7` blocked in S3; `I2274-20`, `I2270-4` image-blocked), so 30 + 7 + 1 = 38 runnable
and 2 image-blocked listed separately; S1, S2, S4 and S6 can start today. The committed verifier prints
`ALL CHECKS PASS` at this commit. Nothing readable appeared: **0 sources, 0 information items,
0 ideas**; no docketed test run, no formula evaluated, no count on the eyes, no network request, no
image read. Scratch: none existed; nothing was kept beyond the receipts already cited.
