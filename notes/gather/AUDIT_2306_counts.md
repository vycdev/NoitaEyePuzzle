# Audit: which window-synthesis rows are still accepted, and what each count counts

Lane 3, step 2306, six sittings. Clock: `date -u` start **2026-12-08 09:05:12 UTC**, first close **09:44 UTC**;
continuation sitting **09:47–10:02 UTC**; third sitting **10:02–10:16 UTC**; fourth sitting **10:20–10:31 UTC**;
fifth sitting **10:32–10:47 UTC**; sixth (continuation 6) **10:48–10:56 UTC**: registers re-counted
(184 ids, 72 ranks), pushed state and receipts confirmed, one further citation repair (item 13) — final close **10:56 UTC** (111 minutes of the two-hour limit). Audit
and record repair only: no network fetch, no test, no formula evaluated, no arithmetic
at 83, 1,027, the window lengths or the panel counts, no research code written or run, no Eye input read
or hashed. Receipts: `results/gather_2306_20261208/`.

The continuation prompt asked for further reading until 110 minutes had passed. The task's own rule — no
reading floor, stop when the two registers are complete, do not pad — governs, and the lane's
not-yet-visited list is empty and its sweep frozen to 2026-12-11, so no source was re-opened. The
continuation was used instead to finish the id audit: nine further cited ids were found without a verdict
and the conversion flags were regularized so the summary's number matches the register. The third sitting
used the same time on the one thing a repair cannot skip, re-checking the verdicts and quotes against the
journal (below). The fourth sitting, after re-reading the task and `~/eyeloop/RESEARCH_STATE.md`, confirmed
that the lane has no unvisited source and spent its time on a register-versus-prose check, which found one
further record defect (corrections item 11). No scratch exists above 1 GiB; the two untracked `generated/`
folders are earlier steps' work and were left untouched.

The sixth sitting did no reading either: `notes/pending/step2306_IDEAS_ROWS.md` no longer exists because
lane 1 folded it and struck its one record row (`I2306-SYN`, `notes/IDEAS.md`), so stage 6 has nothing left
to write; the synthesis already carries its `## Corrections (step 2306, 2026-12-08)` section with items 1–13;
and the receipt row counts reproduce from the files themselves (184 unique ids in `acceptance.tsv` with a
verdict on every one, 72 unique ranks in `ranking_delta.tsv`, the four registry blocks and thirteen
contradiction verdicts in `registries.tsv`, nineteen count rows plus the pair checks in `counts_units.tsv`). One further record defect surfaced only
under that last check: three struck ids (`I2300-4`, `I2291-6`, `I2237-1`) sit unmarked in the synthesis's
seventy-five-row re-read list. It is provenance, not support, so no site moves; they are now marked struck
in place (corrections item 13). Beyond that it changed nothing but this clock line.

## Answer

Nothing readable appeared and nothing was run. The synthesis's acceptance figure was wrong: **157 of the
173 screened rows are accepted, not 173**. Sixteen rows are struck or merged by the journal's own review
entries, and they are not marginal — they carry **28 citation sites** across the merged claims, the
contradictions, the limits and the ranked tests (29 across the whole synthesis, once the stage-7 log's
I2280-6 is added). Three of the sixteen are merges into a kept row, so the
point survives; the other thirteen are strikes, and in three places the strike removes the only support:
M15 (the two-class bipartite test) loses both of its rows, and the "openings longer than any in-game pair"
and partial-word sub-points of M14 and M18 lose their only rows. The C1/C8/C9 contradiction asked for a
unit table and a convention table; both now exist. Nineteen count rows (the eighteen named plus 250) each
have a stated unit and source row, but only **three counts (281, 269, 378) have a stated conversion into
another unit** — 378 only as an aggregate crosswalk — and **none of the four registries states a
crosswalk** to another. The contradictions split as the
synthesis said — six naming/count/coordinate problems, seven that survive a crosswalk as disagreements
about the glyphs — with one important caveat found on the way: the row that closed the two-class test as
"already covered" points at a run on a different graph.

## Five-line summary

1. **What was done:** checked every id the synthesis cites (173 source rows plus eleven non-row ids, 184
   ids) against the journal's strike and merge lists from 2026-12-02 onward, then built a unit register for
   the counts and a convention register for the four window registries.
2. **What changed:** 17 of 184 cited ids are struck or merged (14 struck, 3 merged) and account for 29
   citation sites (28 inside claims, contradictions, limits and ranking; one in the stage-7 log);
   the accepted row count is 157; M15 has no accepted support; M14 and M18 each lose one sub-point; the
   rest are citation swaps to the kept row that carries the same point.
3. **What the unit register says:** nineteen count rows (the eighteen named plus 250) each
   have a unit and a source row; three counts (281, 269, 378) have a stated conversion into another unit,
   378 only as the F2239-10 aggregate crosswalk; the record never converts 336, 239, 28,
   13, 60/841, 641, 13/288, 78 or the 651/540 class counts into the 246-pair unit.
4. **What the registry register says:** the community 28, the seven-context chord system, the lab's 13 plus
   its four-wall passage, and our 18 each define window, equality and length differently; the lab is the
   only one with published coordinates, and no registry states a crosswalk to another.
5. **What comes next:** the ranked list keeps all 72 ids with a delta file; 13 ranks name struck or merged
   rows and should be dropped or redirected (I2301-10 -> I2301-3 at rank 57, I2240-3 -> I2240-21 at rank
   61, I2234-3 -> I2234-7 at rank 56); no new idea survived its check.

## The sixteen rows

| id | verdict | decided by | carries |
|---|---|---|---|
| I2228-3 | struck | 2228 result, 12-01 20:47 | two-class test = C07, already run |
| I2228-5 | struck | 2228 result | loop counts already on record |
| I2230-2 | struck | 2230 result, 12-01 21:23 | same C07 test as I2228-3 |
| I2234-3 | merged into I2234-7 | 2234 result, 12-01 23:16 | the max-over-offsets scan |
| I2234-8 | struck | 2234 result | 1/21 floor follows from F2234-35 |
| I2237-1 | struck | 2237 result, 12-02 01:39 | gap census width use killed by fact 83 |
| I2240-3 | merged into I2240-21 | 2240 result, 12-02 03:36 | Bell-number null via triangulation |
| I2255-6 | struck | 2255 result, 12-02 13:48 | Fine–Wilf on a constraint system |
| I2291-1 | struck | 2291 result, 12-08 00:08 | incoherent; numbers flip |
| I2291-3 | struck | 2291 result | rule for judging a reading |
| I2291-5 | struck | 2291 result | rule for judging a reading |
| I2291-6 | struck | 2291 result | rule for judging a reading |
| I2291-7 | struck | 2291 result | no referent (no third family) |
| I2300-4 | struck | 2300 result, 12-08 07:06 | rule for excluding a reading |
| I2301-10 | merged into I2301-3 | 2301 result, 12-08 07:56 | family count, not occurrences |
| I2302-1 | struck | 2302 result, 12-08 08:11 | answered; restates I2301-13 |

Eleven more ids are cited by the synthesis but are not rows of `source_rows.tsv`: `fact4` and `fact12`
(EYE_FACTS rows cited in limits L2 and L7), `F2229-11`, `F2300-7`, `F2302-1` and `F2302-2`, and
`I2303-1`…`-4` in the stage-6 idea list. All ten have a verdict and a journal pointer in
`acceptance.tsv`. `I2280-6` is the one extra strike: it is cited only in the fifth-sitting log as a
synonym hit, and the 2280 review voided it at a two-glyph head. `I2303-1`…`-4` stand untested at 2303.
With them, **184 ids are audited: 167 kept, 14 struck and 3 merged**; the accepted *screened-row* count
is still 157 of 173.

## What the registers show

The counts fall into three families that the record never joins. (a) The copy-tie chain: 378 contract
equalities (109 opening + 17 mask + 252 copy), 404 in the alternative 25-window generation, 365 published
untrimmed, 269 after the four-glyph trim, 246 after 23 endpoint drops, 281 occurrences before
deduplication. Three links are stated, all aggregate: 281 -> 246 (fact 176, same sentence), 269 -> 246
(F2242-14), and 378/365 -> 269/246 only through the F2239-10 crosswalk; no per-pair join is printed.
The 378 and 404 totals bundle opening and mask entries, so they are not the same quantity as 365/269/246,
which is why C3 is a count problem rather than a disagreement. (b) The class counts: 651 classes under S3
and 540 under U (fact 46), 641 tied pairs in the repair intersection (fact 57), 60 ties over 841 classes
(fact 60). These are classes or tied pairs, not aligned pairs; fact 57's own sentence sets 641 pairs
beside 651 classes. (c) The registry counts: 28 community windows, 13 lab windows, 18 ours, 239 lab
interior equalities. No crosswalk; the lab is the only registry with published coordinates (the thirteen
body[offset] pairs), and the community's only published anchor is the first-noticed isomorph (E1/W1 at
trigram 41, distances 28 and 30, E2 at 46, distance 35).

Two unit discrepancies are on record and unreconciled: **250** equalities credited to the repaired copies
in the 651-class derivation against the panel's 246, and **336** "aligned pairs" led by the published
traversal (fact 187) against 281 occurrences and 246 unique pairs (fact 176), which C9 treats as the same
quantity but which are three different units.

## What the third sitting verified

The third sitting did not re-open sources; it re-checked the audit's own load-bearing claims against the
journal, which is the one thing a record repair must survive.

- **Coverage.** Every id named in `source_rows.tsv` (173) or anywhere in the synthesis prose was extracted
  and compared with the register: nothing cited is unaudited, and the 184 rows are the union.
- **The sixteen.** Each verdict was re-read at its deciding entry: 2228 (I2228-3 struck "as already
  covered", I2228-5 struck twice over), 2230 (I2230-2 struck for the same C07 reason), 2234 (I2234-3 the
  same selection correction as I2234-7; I2234-8's floor "follows arithmetically"), 2237 (I2237-1:
  "fact 83 killed this statistic's width use"), 2240 (I2240-3 the same null as I2240-21), 2255 (I2255-6
  Fine–Wilf on a constraint system), 2291 (I2291-1 incoherent; -3, -5, -6 method notes; -7 no referent),
  2300 (I2300-4 a rule for excluding a reading), 2301 (I2301-10 merged into -3), 2302 (I2302-1 answered)
  and 2280 (I2280-6 void at a two-glyph head). All sixteen match.
- **Sibling strikes that are *not* cited**, and so change nothing here: I2291-2 (kept, the East 1 repeat),
  -4 and -8, I2301-17 (also merged into -3), I2234-2, I2237-3, I2240-6, I2255-2 and I2300-1. Checking this
  is what stops a synonym screen from importing a strike the note never used.
- **Near misses that are correctly kept**: I2267-3 (the 2267 review says all fourteen stand; 2270's
  "the replacement for I2267-3" is descriptive, not a strike), F2205-19 (named as the row that *restates* a
  struck one), F2297-15 ("one qualification rather than a strike"), I2230-5, I2242-7, I2281-1…-13, I2284-4.
- **Quotes.** Twelve count quotes were checked at their rows: 281 and 246 (fact 187 / fact 176), 378
  (fact 7), 404 (fact 8), 651 and 250 and 540 (fact 46), 641 and 724 (fact 57), 60 over 841 (fact 60 and
  the 1314 ledger row, which is where "7 whole-window groups" is printed), 336 (fact 187), 13/288
  (fact 43), 5/9/26 (fact 38) and the thirteen lab coordinates with 239 interior equalities (F2291-1).
  No printed count was misquoted.
- **One wording defect found and fixed** in the note itself: M15 said "both supporting rows are struck"
  while still listing the kept `fact16`; it now says "both of its *test* rows are struck" and names what
  `fact16` is (corrections item 9). The register's `where_cited` column also gained the two prose mentions
  it had omitted (`I2302-1`, `I2237-1`), marked `prose=` so the site tally is unchanged.
- **The I2303-SYN strike is already on the books.** The task asked for it to be marked in
  `notes/pending/step2303_IDEAS_ROWS.md`; lane 1 folded that file at step 2305 and marked it struck in
  `notes/IDEAS.md` with a pointer to the 2303 result entry *and* to this step's 09:46 record check
  (`results/gather_2305_20261208/ledger_diff.md`, eighth sitting). The file no longer exists because it
  was folded, not lost; the row is struck either way and I2303-1…-4 are left untouched.

## What the fourth sitting found

`~/eyeloop/RESEARCH_STATE.md` lists lane 3's not-yet-visited territory as empty and freezes its next delta
sweep to 2026-12-11 06:58 UTC, so the continuation's reading order has nothing new to offer; the sitting
did not pad with re-reads. It checked the registers against the synthesis's own prose instead:

- **Receipt shape.** `acceptance.tsv` has 184 data rows (173 source rows plus 11 non-row ids, each with a
  verdict), `counts_units.tsv` 19 count rows plus the C1/C3/C8/C9/C10/pair checks, `ranking_delta.tsv` 72
  unique rank ids, `registries.tsv` four registry blocks plus the thirteen contradiction verdicts. Nothing
  cited in the synthesis is missing from the register and no register row is orphaned.
- **One further defect, a denominator, not a stale count.** Stage 2 says "of the 173 screened rows, 114
  feed a merged claim; the other 58 are named tests or limits". Those two printed figures cover only 172
  rows. The register explains both numbers: `where_cited` names **121** rows cited by a merged claim, of
  which seven are struck or merged (I2228-3, I2230-2, I2234-3, I2240-3, I2255-6, I2300-4, I2301-10),
  leaving the printed 114 accepted claim rows; the non-claim source rows number 59, and the sentence's 58
  tests/limits omit the one screened row that is neither, I2302-1, which stage 1 lists only as the
  excluded row it was screened to be. The sentence therefore needs the excluded row named, not a new
  count. Marked in the corrections; no claim and no measured number changes.

## What the fifth sitting found

The continuation again had nothing new to read: `~/eyeloop/RESEARCH_STATE.md` says every territory is
read out, no outside corner remains on a named property, and lane 3's next delta sweep is not due before
2026-12-11 06:58 UTC. So the sitting went back to the one figure in this note that is purely mechanical
and had only been asserted, not recomputed — the citation-site tally — and it did not reproduce.

- **Off by one.** The note said the sixteen rows carry 29 sites inside the four sections and 30 across the
  note. Recounted from `acceptance.tsv`'s `where_cited` column alone, the sections carry **28**: claims 7
  (M7 twice, M14, M15 twice, M17, M18), contradictions 3, limits 5 (L7 and L12 both name I2301-10), ranking
  13. With the single stage-7 log mention of I2280-6 the whole note is **29**. The earlier figure had
  counted one of the rows twice. Corrected in this note, in the synthesis header (item 1) and in item 10;
  the five-line summary above now reads 29/28.
- **The stage-2 denominator explanation was itself inexact.** Item 11 said "the non-claim source rows
  number 59" and that the printed 58 omits I2302-1. But 59 is 173 − 114, and it is not a category: 121
  source rows cite a merged claim, of which seven are struck or merged (leaving 114), and 52 never cite a
  claim (35 named in the ranking or limits tables, 17 only in a contradiction, in prose or nowhere else,
  nine of the 52 struck, I2302-1 among them). The printed 58 was the bare
  remainder 173 − 114 − 1 and silently counted the seven struck claim rows as "tests or limits". Item 11
  and the stage-2 sentence now state the split as 121 + 52 instead of 114 + 58 + 1.
- **Receipt nit.** I2302-1's stage-2 mention in the denominator sentence is not recorded in the register's
  `prose=` flag (only the stage-1 exclusion is). It is a prose mention, not a site, so no tally moves; the
  note says so in synthesis item 12 rather than editing the receipt after the fact.

Neither finding touches a claim, a measured count, a unit or a verdict. Both are bookkeeping in the
repair's own arithmetic, which is the kind of error this audit exists to catch.

## Contradiction verdicts

Naming, count or coordinate problems: C1 (registry), C3 (generation), C8 (two finders), C9 (units), C11
(coordinate asserted where the parent leaves three), C12 (counting unit). Surviving a crosswalk as
disagreements about the glyphs: C2 (statistical), C4 (literal-copy incompatibility, settled), C5 (pairing
and key values), C6 (discrete corpora versus the cell ladder), C7 (adjacent geometry, corrected by the
later SAT run), C10 (13-window identity against 78 glyphs, untested compatibility), C13 (donor side,
untested compatibility).

## What this does not decide

Nothing here changes a letter value, a window coordinate, a trim rule or any measured count. It does not
reinstate a struck row, does not decide whether C07's graph is the panel, and does not convert any count
into another unit. It also cannot say whether the 250/246 and 336/281 gaps are errors or definitional,
because no receipt states the join.

## The number to carry

**157** accepted rows out of 173 screened — and with them, the fact that the panel's two-class test has
no accepted support row left in this registry.
