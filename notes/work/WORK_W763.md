# W763 — Can real words preserve the vowel pattern at both forks? (Claude Opus agent, claude-opus-5-5, 15:36–17:05 UTC)

## Result
- Tested W755's only surviving rule (row = vowel/consonant/space pattern of the last 12 letters): can real text make the
  eyes' forks? W1 and E5 were built from Kalevala word-start excerpts for E1 and E4 by swapping in real words from the
  same book. Each swap keeps every letter's class and every space, and changes exactly the eye's unequal-rank
  positions. Then one shared table was required across all four excerpts under each of W735's 13 masks. Menu: 2 books
  x 4 frames x 13 masks = 104 join cells (plus 104 exploratory cells through E4/E5 c40).
- **Yes, real words can do it, and the eye's forks are ordinary for this.** 1.6-1.7% (English) and 4.0-4.3% (Finnish)
  of word starts admit valid swaps at E1/W1's two 4-letter forks, and 2.9-4.1% at E4/E5's. Random fork masks of the
  same shape do about as well (eye ranks 18-65 of 100). Most failures are a space inside a fork. Many swaps are word
  salad. A post-hoc check found English swaps whose new words occur in the book beside the same neighbours in 101-167
  cases per cell (e.g. "CANNOT BIND MY HEAD" -> "CANNOT DECK MY ROOM"), Finnish ones in none.
- **The shared-table check cannot discriminate.** 85-99% of excerpts pass alone, and 1.2-1.5% (frame c1) or 66-80%
  (frame c3) of all E1 x E4 pairs join in every cell. The rates are the same under 99 random decks and for the same
  texts under other decks with the eye's masks, so no lead. The cause: 12-class rows almost never repeat in 80
  letters. The only real constraint is the shared opening glyphs 66, 5, which force E1 and E4 to start with the same
  letters in frame c1. The forced decode adds only those opening letters copied into W2/E3/W3.
- Does not show that the eyes use this rule, any plaintext, or anything for other books, depths or masks. The literal
  cipher trial of the rule is W759's.

## Test as fixed before running
Written at 15:44 UTC (machine clock), before any W763 code touched the eye glyphs beyond the fork pattern below (the same fork
pattern W744/W755 published, extended to c40 for the extended tier). Queue spec: `### W763` in batch 46 of
`notes/work/IDEA_QUEUE.md` plus the batch 46 header. Orchestrator additions: fix inputs, exact mask, matched controls
(planted texts, shuffled masks) and success rule first; report the menu size; decode only what is forced; no fitted
recovery; do not duplicate W759 (the literal cipher trial of the same rule).

**Model (W755's surviving rule VC d=12, class-preserving).** Payload letters x_t, clock t from 0 at the payload start,
reset per panel. Row h_t = classes of (x_{t-12}..x_{t-1}), classes C/V/S(space)/# (sentinel before t=0); vowels EN27
AEIOU, FI30 AEIOUYÅÄÖ (W755 `w755lib.py`). Table: an arbitrary injection T_h: alphabet -> 0..81 per row (no
randomness assumed). Known mask y_t = M_t(z_t), common to all panels at clock t, one of W735's 13 maps
(`w735lib.all_maps`: 3 generator stops x W/I/C/CI + identity U), so z_t = M_t^{-1}(y_t) with y_t the SD rank of the
glyph in B with the preceding glyph removed (c0 outside; first predecessor B[0] in frame c1, 5 in frame c3).
Frames (D9,c1), (D9,c3), (D,c1), (D,c3).

**Exact fork masks (raw c; payload clock = c - start).** If every changed letter keeps its class and no space
changes, the two texts have identical rows at every clock, so at an aligned clock: equal SD rank <=> equal z <=>
equal letter. Hence the partner text equals the base exactly at equal-rank clocks and differs (same class) exactly at
unequal-rank clocks. From the SD ranks (all four frames unless stated):
- E1/W1 through c49: unequal at c25-c28, c33-c36.
- E4/E5 base tier through c31: D unequal at c21-c24, c28; D9 additionally c25.
- E4/E5 extended tier through c40 (exploratory): D unequal at c21-c24, c28, c32-c34, c36, c37; D9 additionally c25, c38.
- Openings: E2 = E1 through c24 and W4 = E4 through c20 have equal ranks everywhere (they add no constraint).

**Inputs.** `data/reference_texts/kalevala_english_pg5186.txt` (EN27) and `kalevala_finnish_pg7000.txt` (FI30),
W720 `book()` normalisation (NFC uppercase, runs outside the alphabet -> one space, trim, front/back matter kept), each
book separately. Vocabulary = distinct tokens (maximal space-free runs) of that normalised book. Eligible word starts:
o with book[o] a letter, o = 0 or book[o-1] = space, and o + L <= len(book), L = cutoff - start + 1.

**Stage 1 (real-word substitution, per book, frame, side E1 | E4 base | E4 extended).** Base x = book[o:o+L].
Reject if a mask clock holds a space. Touched tokens = book tokens containing a mask clock. For a touched token w with
relative mask set S: replacements R(w) = {v in vocabulary: |v| = |w|, v[i] != w[i] and class(v[i]) = class(w[i]) for
i in S, v[i] = w[i] for i not in S} (so any part of w beyond the cutoff is preserved). Survive iff every touched token
has R(w) nonempty. Variants = the product of the R(w). The extended tier is recomputed from scratch (a token crossing
c31 may change later).

**Stage 2 (shared table inside one pair, per book, frame, mask map, side).** Entries (h_t, x_t, z_t) for the base at
every clock 0..L-1, plus (h_t, x'_t, z'_t) for the partner at the mask clocks (identical elsewhere). Consistent iff the
relation is a partial injection per row: no two entries with equal (h,x) and different z, none with equal (h,z) and
different x (both directions, collisions at different clocks included). Primary check by dictionaries; independent
check by sorting entry tuples. Base entries are checked first; then candidates per touched token are filtered against
the base and the product is enumerated for cross-token conflicts (cap 2,000,000 maps per cell).

**Stage 3 (join, per book, frame, mask map).** E1 pair x E4 pair (base tier) within one book, one table: the union
must be consistent. Identical and overlapping offsets allowed. Primary: offset-level join of base entries by posting
indices; then for each compatible offset pair, existence of compatible variants by search, and the number of joint
variant pairs (capped). Empty joins verified by an independent route (conflict bitsets over E1 maps). Extended tier
(E1 x E4 through c40) is exploratory, reported with its control frequency. Caps: 2,000,000 explicit joins per cell,
25 CPU minutes per traversal; anything capped is UNKNOWN.

**Matched controls (all fixed now).**
- C1 shuffled masks (stage 1): per book, frame start and side, 99 masks of the eye's shape drawn with
  `random.Random(7631)`: E1 two 4-runs [a,a+3], [b,b+3], start <= a, b >= a+5, b+3 <= 49; E4 base D a 4-run and a later
  single s >= a+5 <= 31, D9 a 5-run and s >= a+6 <= 31; uniform over valid placements. Report the eye mask's stage-1
  survivor count and its inclusive rank among the 99 (descriptive).
- C2 random decks (queue): W720 `control_decks(99, seed=763)` (head shuffled, 66 and 5 and the dealt tail pinned),
  each with its own SD ranks, fork masks and z; 512 eligible word starts per book and side at indices
  floor(i(N-1)/511), i = 0..511, N = number of frame-c1-eligible starts (the same indices in every frame); full
  pipeline; counts by stage. The eye is run on the same 512 subsample for comparison, as well as on all starts.
- C3 same texts, other decks (stages 2-3): the eye-mask stage-1 survivors (all starts) under the first 20 C2 decks whose
  fork masks equal the eye's in that frame (both sides); pass fractions per stage against the eye's.
- Plants (sensitivity, must pass before the eye counts): bilingual full-size plants, D and D9, c1 and c3: real-word
  class-preserving substitutions taken from the vocabulary index (including several changes in one word and an E4
  token crossing c31), encrypted forward under VC d12 with a random table and a random one of the 13 maps; the planted
  offsets and variants must survive every stage of the identical pipeline run on the plant's own ranks. A cross-pair
  conflict plant (each pair consistent alone, joint conflict) must be rejected only at the join. Tiny complete cases:
  stage 1 by brute force over all same-length strings vs the index; stage 2 dictionaries vs sorting; join vs direct
  pairwise merging.

**Success rule (fixed now).**
1. Stage 1 per (book, frame): if the E1 side or the E4 base side has zero survivors (verified by an independent direct
   vocabulary scan), real same-book word substitutions cannot produce that frame's forks from word-start excerpts:
   W755's class-preserving escape is closed for that book and frame under this source tier. Nonzero survivors mean
   the escape is still possible with real words (report the fraction of starts and the C1 rank).
2. Stages 2-3 are a crib test of word-start excerpts as literal plaintext. Zero joins in a cell (verified) close only
   that cell's excerpts. Nonzero joins are compatibility only; they count as a lead only if the eye's join count on the
   512 subsample exceeds all 99 C2 decks in that cell (inclusive rank 1/100) AND the C3 pass fraction of the same texts
   is at most a tenth of the eye's; otherwise inconclusive. For any join, decode only what the forced table entries
   determine (positions whose row is known from forced classes and whose (h,z) is in the forced map), nothing else.
3. Verdict: NOTHING if every frame closes at stage 1 or every cell has zero joins; UNCLEAR if joins exist at control
   rates; SIGNAL only under rule 2's lead condition plus readable forced text.

## What was run
Python 3.12 with numpy, no installs or downloads, two processes (one per book). Scripts in `scripts/work/W763/`:
`w763lib.py` (books, vocabulary index, stage 1 with an independent direct vocabulary scan, excerpt rows, stage-2
filters, candidate counting with cross-token row checks, bitset joins, forced decoder, the pipeline `Engine`;
imports W744's `w744lib.py`, W735's `w735lib.py` and W720's `w720lib.py` from the sibling folders), `qual.py`
(checks and plants), `run.py` (one book: eye on all starts and on the 512 subsample, forced decode of any eye join,
C1, C2, C3). Inputs: a folder holding copies of `data/derived/messages.json`, `data/derived/trigrams.csv`, both
Kalevala files, `results/work/W671/deck.json` and `results/work/W735/eye.json` (as `w735_eye.json`), given as
`W720_IN`:

```
python -I qual.py out                                   # 12 s
python -I run.py out EN27 & python -I run.py out FI30   # in parallel
python -I supp.py out EN27 & python -I supp.py out FI30 # post-hoc supplement
```
Order: note section above written 15:44 UTC; `qual.py` passed at 15:47 before any eye stage ran; first launch 15:48.
**Restart (disclosed).** At 15:55 the first frame (FI30 D9/c1) printed its stage counts and join totals (832,682
compatible E1/E4 pairs over 13 maps); decoding every join and the full-scale C3 were then plainly infeasible, so both
processes were stopped at 15:56 and only computational scope was changed: the forced decoder now handles the first 100
joins per frame, map and tier (aggregate plus the 10 longest per frame); the per-map self-checks (sorted consistency,
complete variant enumeration, reverse-orientation join) run on maps s9/W and U only; C1 uses an evenly spaced
20,000-start subsample per side and frame start (eye mask on the same subsample); C3 uses a `random.Random(7633)` sample
of at most 300 eye stage-1 survivors per side and frame, with the eye evaluated on the same sample; order eye, C2, C3,
C1. A 3,000-start smoke run (FI30) checked the code paths (15:57). Full relaunch 15:58. **Second change, EN27
only (16:10-16:12):** the English eye join was far slower (158,679 base-compatible pairs on one map); the EN27 process
was restarted with the variant-level join check (existence of compatible substitution letters for a base-compatible
offset pair) run on an evenly spaced sample of 2,000 base-compatible pairs per map and tier (`W763_VCAP=2000`); the
base-level join counts stay exact (the first map had shown 19,961 of 20,000 sampled pairs with compatible variants).
For speed the FI30 process was restarted the same way at 16:14 (`W763_VCAP=2000`); before that it had evaluated every
pair of frame D9/c1 in both launches with identical counts: 832,682 of 840,269 base-compatible E1/E4 pairs (99.1%)
and 97,507 of 98,965 extended pairs have compatible substitution letters, summed over the 13 maps.
**Third change (16:46, controls only):** `run.py` finished the eye and C2 for both books, but its C3 stalled in frame
c3, where most offset pairs are compatible and every pair's variants were checked. Both processes were stopped after
C2 had been saved. `ctrl.py` reran C3 (same Random(7633) sample of at most 300 survivors per side, the same
same-mask decks, which it re-derives and asserts equal to C2's list) with the variant-level check on 200 evenly spaced
base-compatible pairs per map and tier, the eye row computed identically. It then ran C1 on an evenly spaced
10,000-start subsample (not 20,000). The base-level counts that C3 compares are exact. The rule, inputs, masks and
the other controls are unchanged. The bigram supplement (`supp.py`) was declared at 16:00, after the FI30 D9/c1
counts and the smoke examples had been seen: it is post hoc and descriptive only. Compact results in
`results/work/W763/` (`qual.json`, `run_EN27.json`, `run_FI30.json`, `supp_*.json`).

Menu: 2 books x 4 frames x 13 maps = 104 base-tier join cells (E1 x E4 through c31) plus 104 exploratory extended
cells (E1 x E4 through c40); stage 1 is mask-map independent (2 books x 4 frames x 3 sides).

## Results
**Checks (all passed before any eye stage ran, `qual.json`).** All checks below passed:
- The fork masks recompute to the values fixed above in all four frames, with all openings equal.
- Stage 1 by the index equals an independent direct vocabulary scan on 7,200 decisions (eye masks and random masks).
- Tiny complete cases (1,152) agree with brute force over every letter at the mask positions.
- Dictionary consistency equals sorted-tuple consistency (3,000 cases).
- Bitset joins equal direct pairwise merging (200 cases), and candidate counting equals brute force with cross-token
  rows (500 cases).
- 24 full-size forward plants (EN27/FI30 x D9/D x c1/c3 x {several changes in one word, an E4 token crossing c31,
  cross-pair conflict}): the plant's ranks give exactly its substitution positions as fork masks. The planted offsets
  and variants survive every stage in both tiers. Each conflict plant passes both pairs alone and is rejected only at
  the join.
- During the eye runs, the per-map self-checks also passed on maps s9/W and U in every frame: sorted base consistency,
  complete variant enumeration where at most 64 variants, the reverse-orientation join and replay of every reported
  joint variant.

**Stage 1 on the eye masks (all eligible word starts; English 145,985, Finnish 71,538 per side).**

| book | frame | E1/W1 ok (% of starts) | E4/E5 ok | E4/E5 to c40 ok | E1 failures: space / no word |
|---|---|---|---|---|---|
| EN27 | D9 c1 / c3 | 2,420 (1.66%) / 2,348 (1.61%) | 4,720 (3.23%) / 4,937 (3.38%) | 382 / 400 | 132,644 / 10,921 (c1) |
| EN27 | D c1 / c3 | same as D9 | 5,725 (3.92%) / 6,030 (4.13%) | 528 / 588 | |
| FI30 | D9 c1 / c3 | 3,108 (4.34%) / 2,855 (3.99%) | 2,073 (2.90%) / 2,322 (3.25%) | 213 / 220 | 53,030 / 15,400 (c1) |
| FI30 | D c1 / c3 | same as D9 | 2,246 (3.14%) / 2,623 (3.67%) | 273 / 342 | |

No frame closes (rule 1): the class-preserving escape survives the real-word requirement in both books. **C1:**
on 10,000 evenly spaced starts the eye mask's survivor count ranks 18-65 (inclusive, of 100) among 99 random masks of
the same shape in all 12 (book, side, frame start) cells. Control medians 158-363, none of 1,188 control masks with
zero survivors. The eye's forks are not unusually easy or hard to fill with words.

**Stages 2-3 (eye, all starts; ranges over the 13 masks).** Stage 2 keeps 94.5-95.6% (EN) and 84.7-86.9% (FI) of the
E1 survivors and 97-99% of the E4 survivors, almost the same under every mask. Base-compatible E1 x E4 offset pairs
per mask: frame c1 1.2% (FI, 64,003-69,990) and 1.5% (EN, 157,985-189,729) of all pairs; frame c3 68% (FI,
3.84-4.38 million) and 80% (EN, 8.79-10.77 million). Of the checked base-compatible pairs (every pair in FI D9/c1,
otherwise 2,000 evenly spaced per mask) 98.6-99.8% also have compatible substitution letters. **All 104 base-tier and
all 104 extended cells have joins.** Joint variant counts reached the 2,000,000 cap in some pairs (existence is not
affected).

**C2 (99 random decks, 512 starts per side, eye on the same starts).** Join pairs summed over the 13 masks: eye 51-52
(c1) and 1,052-3,230 (c3); inclusive rank 15-70 of 100 in the eight base-tier cells (extended 13-100). Stage-1 and
stage-2 counts are inside the deck ranges too. The lead condition (rank 1) fails everywhere.
**C3 (same texts, other decks with the eye's masks; 11 decks for D9, 20 for D; 300 survivors per side).** In every
count the eye lies within 0.7% of the control median. Examples: base join pairs 15,017 vs median 15,031 (EN D9/c1), 705,797 vs 704,912
(FI D/c3). Nothing depends on the deal.

**Forced decode (first 100 joins per frame, mask and tier; 10,400 per book).** Every decoded join forces 13-21 letters
outside the cribs: W2, E3 and W3 share their opening glyphs with E4, so they receive E4's first 3-9 crib letters.
At most 1-2 further letters come from sporadic coincidences in the forced map. Nothing is decoded beyond the supplied
excerpts' own letters. Readable: no.

**Why the join is weak (diagnostic `diag.py`, 2,000 D-frame survivors per side).** Rows repeat rarely. Inside one E1
excerpt there are 0.25-0.33 (EN) and 1.0-1.2 (FI) same-row clock pairs on average. Across an E1/E4 pair there are
2.4 (EN) and 3.2 (FI) same-row pairs at the sentinel-padded opening rows, nearly all at the same clock, and only
0.15-0.67 at full 12-class rows. The mean count of identical cross inputs is 0.30-0.50. A crib of this length
therefore puts almost no constraint on a depth-12 class table. In frame c1 the equal opening glyphs (66, 5 in every
panel) force equal first letters, hence 1.2-1.5%. In frame c3 the openings differ, hence 66-80%.

**Post-hoc bigram supplement (`supp.py`, descriptive).** Some stage-1 survivors have at least one variant whose
replaced words form word pairs with their neighbours that occur somewhere in the same book:
- EN27: 101-106 of 2,348-2,420 E1 survivors and 136-167 of 4,720-6,030 E4 survivors.
- FI30: 0 in every cell. Finnish word pairs repeat too rarely for a two-sided match.

Read examples (EN, D c1, E1): "CANNOT BIND MY HEAD WITH RIBBONS" -> "CANNOT DECK MY ROOM WITH RIBBONS"; "THE SACRED
CUCKOO SINGING SPAKE SHE THUS" -> "CUCKOO CALLING WHERE SHE THUS"; "FATHER OF THE HEAVENS HELD HIS COUNSEL" -> "FATHER
OF THE MAIDENS WITH HIS COUNSEL". Most other swaps are word salad (e.g. FI "EMOSTA TOINEN" -> "AKALTA TAARIN").

**Verdict by the fixed rule: UNCLEAR.** Stage 1 is nonzero in every frame, and joins exist in every cell at the
control rates (rule 3).

## Limits
- Conditional on the VC d=12 family with class-preserving edits. The fork masks follow exactly from it, so a
  partner text that changes any letter's class or a space is outside this test (W755's uniform edit laws cover that).
- Source tier: Kalevala EN/FI, word-start excerpts, same-book vocabulary tokens (including Project Gutenberg front and
  back matter, so FI swaps may use English words), touched words replaced whole with the rest preserved. "Real word"
  means "token that occurs in the book", not grammatical. Other books, mid-word starts, insertions and deletions were
  not tested.
- Stage 3 is a crib test of literal excerpts under W735's 13 masks. Its joins show compatibility only, at the rates
  any deck gives.
- Run changes (disclosed above) affect only control sample sizes and the variant-level sampling of joins:
  - C1 on 10,000 starts.
  - C3 on 300 survivors per side with 200 checked pairs per mask.
  - The eye's variant-level check on 2,000 pairs per mask, except FI30 D9/c1 (complete in two launches).
  
  The first FI30 frame's counts had been seen before these changes. Nothing in the rule was changed.
- The bigram supplement and the diagnostic were declared after results were seen; they are descriptive. Monte Carlo
  controls are descriptive ranks, not discovery p-values. No fitted recovery and no gate credit. Usage stayed at
  22-24% of the weekly cap.

## Next
1. Kalevala's verse parallelism as a natural source of near-copies: do adjacent parallel lines that differ by one or
   two words keep the classes of the changed letters more often than chance, and do any reproduce a 4+4 or 4+1 fork
   shape? This tests how natural W755's escape is for a human author (about 40 minutes).
2. Joint test with W759's literal rows (successive generator shuffles per class pattern): with the rows known, the
   bigram-natural English survivors become literal cribs that either decode or fail at once (about 30 minutes after
   W759).

WORK_SUMMARY id=W763 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=89
