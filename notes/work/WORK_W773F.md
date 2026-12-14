# W773F — Near-class activity and reader sweep with a per-statistic rule; does the deal D matter? (Claude Opus agent, claude-opus-5-5, 21:20–22:08 UTC)

## Result
- Swept W767's near-class swap deck over letter activity .5 / .75 / 1.0 and two readers (print then update, as in
  W767/W773; update then print), with and without the atlas copy premise, 10,000 Kalevala plants per cell, against seven
  eye statistics at once under a fixed per-statistic rule (one decisive statistic can exclude). Menu: 6 members + the
  clock-only control, x 2 languages x 2 versions = 28 cells, run twice: from the deal D and from random decks.
- **Verdict UNCLEAR.** The clock-only control is excluded (P = .0001, by coincidences, strict isomorphs and M18), but no
  near-class member is: NC50 is poorly supported (P = .01-.025; too many same-clock coincidences, M18 low), NC75 and
  NC100 are compatible (P = .08-.22) with both readers, in both versions. The power check fixed beforehand failed: the
  near-class rules are too broad to exclude even most clock-only plants (0.1-92%), so "compatible" here is weak.
- **D does not matter, exactly.** Random starting decks give the same statistic for every replayed packet (11,200 of
  11,200), the same verdicts and no distribution difference (182 KS tests, none rejected). With a key that does not
  depend on D, a near-class glyph is just D applied to a slot index, so every equality statistic is blind to the deck.
  These statistics cannot support the seeded deal; they only constrain the family.
- Not shown: any key, any text, or that the eyes use a near-class deck. Nothing was decoded.

## Test as fixed before running
Written 21:38–21:45 UTC on 2026-12-14, after a timing smoke run on plants only (no statistic computed on the eye
glyphs) and before any eye statistic or any eye p-value was computed. Orchestrator follow-up of W773's Next 1 (not a
queue item), with two additions: a random-deck arm and one named D-specific necessary condition. Tier 1 structural
test on synthetic plants plus seven numbers from the eyes. No decryption, no fitted key, no gate.

**Eye facts already known (all published, so this is a calibration-style check, not a blind test).** W773: forks
X = 4, 4, 4, 1; S2 = 53; S3 = 0; S4 = 62.0; S5 = 18/18 and strict S5s = 18/18 (by construction); S6 = 13. W767: M18 = 13
(E4/E5 c25–42). W773's post-hoc near-class joint p's (NC25 .02, NC50 .14, NC75 .24, NC100 .28) are known too.

**Inputs (exported from origin/main by exact path into `src/`).** `data/derived/messages.json`,
`data/derived/trigrams.csv`, `results/work/W671/deck.json`, `results/eye_passage_context_atlas_20261029/ATLAS.json`,
`data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt` (as `kal_en.txt`, `kal_fi.txt`),
`scripts/work/W773/w773lib.py` (imported unchanged: plant builder, S1–S6, S5s), `scripts/work/W767/w767lib.py`,
`scripts/work/W758F/w758flib.py`, `scripts/work/W721/w721lib.py`, `scripts/work/W679/w679.py`, `scripts/work/W766/w766lib.py`.

**Plant model (W773's, one declared change).** All nine bodies from one common start state at c1 (W679), c0 external;
Kalevala plaintexts EN27 / FI30 (batch 46 normalisation); W773's union-find packets: the eyes' opening tree, E1/W1 copied
through c49 with edits at c25 (k1) and c33 (k2), E4/E5 copied with edits at c21 (k3) and c28 (k4 = 1), k1..k3 uniform
1..4; version P adds the 18 atlas passages as shifted copies, version N does not. **Change:** E4/E5 stay copied through
c42 (W773: c31) and their first required plaintext difference is c43 (W773: c32). Reason: W767's M18 counts cards over
E4/E5 c25–42 on the premise that the plaintext there is shared (W766's single relabelling over c25–42; the eyes return to
equal glyphs at c35, c38–40, c42); with W773's c32 parting, M18 would mostly count independent text. For card decks a
glyph difference at c32 does not imply a letter difference. Same edit-letter and required-difference rules as W773.

**Menu (fixed).** Near-class law of W767 / NEAR_CLASS_HYBRID: read slots R (A distinct, uniform), one common shuffle S
(R mapped injectively outside R, rest uniform), per letter T_a = identity or one uniform transposition, active with
probability a; U_a = S∘T_a; deck update S'[p] = S[U_a(p)].
- Activity a ∈ {.5, .75, 1.0}.
- Reader: **pre** = W767/W773 (print S[r_a], then update; key condition U_a(R) ∌ r_a); **post** = update, then print
  S'[r_a] (= S[U_a(r_a)]); its key needs the values v_a = U_a(r_a) distinct and outside R (no doubles, injective);
  an inactive letter that collides restarts the whole key. Both prevent adjacent doubles by construction.
- Not swept, stated now: (i) how the read slots are placed (uniform, a contiguous block, alphabet order) cannot change any
  statistic: conjugating R, S and every T_a by one slot permutation leaves the priors unchanged and only relabels the
  start deck, and every statistic depends only on glyph equalities. (ii) W679's position reader (letters are cards,
  print the card's slot) with near-class updates cannot prevent doubles: in the smoke run 3 of 2,000 keys gave a
  double-free nine-body packet; it is reported, not swept.
- Control **d0** (W773's clock-only key, a fresh injection of the letters into SD ranks per clock, SD read): must be
  excluded in both versions, else that version's verdicts are UNCLEAR.
- Menu size: 6 near-class members (3 activities × 2 readers) + 1 control, × 2 languages × 2 versions = 28 cells per deck
  arm; two deck arms (D, R) = 56 cells. The decision menu is 6 members per version.

**Deck arms.** Arm D: start deck D (replayed from S = 234899046, checked against `deck.json`). Arm R ("does D matter?"):
the same sweep with fresh seeds, packet j started from random deck j mod 8, the 8 decks = D[0:74] uniformly permuted with
D[74:83] fixed (header convention), Random(77373). Exact identity check: for packets j < 50 in each (version, language),
every variant is re-encoded from each of the 8 random decks with the key stream replayed; all statistics must equal the
D-arm values packet for packet (they depend only on glyph equalities, and the near-class glyph is deck[slot]).

**Plants (fixed).** n = 10,000 per cell in each arm (smoke run: ~0.023 s per plaintext for all 7 variants, so ~8 min per
arm on two processes). Common plaintexts across variants: packet j draws its plaintext and then the 7 keys in menu order
from `random.Random(f"773F/{arm}/{version}/{lang}/{j}")`.

**Statistics (one code path for eyes and plants).** S1–S4, S6 and strict S5s exactly as in W773 (`w773lib`), and
M18 = W767's count on E4/E5: distinct glyphs in unequal aligned pairs over the 18 cells from c21 + X3 (X3 = the third
fork's first return; c25 if censored). Version P uses {S1, S2, S3, S4, S5s, S6, M18} (7); version N uses
{S1, S2, S3, S4, S6, M18} (6); S5s is left out of N because without copies it is 0 in every W773 plant (reported).

**Per-statistic rule (fixed).** Per cell, each statistic gets W773's two-sided simulation p against the cell's n plants;
m = the smallest. Menu correction by exact calibration on the cell's own plants: P_cell = (1 + #{plants whose
leave-one-out min-p ≤ m_eye}) / (n + 1) (floor 1/10,001; an eye value outside all plants on one statistic gives
P_cell = 1/10,001). Bonferroni min(1, k·m) is reported alongside. **A member is excluded in a version iff P_cell < .001
in both languages; compatible iff P_cell ≥ .05 in at least one language; otherwise poorly supported.** The deciding
statistic is the one attaining m.

**Power check (computed and reported before any eye p).** Per version and language: the share of d0 plants each member's
rule excludes (P < .001 against the member's plants and calibration), and the share of each member's plants d0's rule
excludes. Informative only if every member's rule excludes ≥ 50% of d0 plants and d0's rule excludes ≥ 50% of at least
one member's plants. Own false exclusion is ≤ .001 by construction (calibration).

**Decision (fixed; version P is the main rule, N reported alongside).** NOTHING if all six members are excluded in P
(controls and power pass); UNCLEAR otherwise, naming the members that survive and their weakest statistic.
**D question (fixed):** D "matters" only if the exact identity check fails, or the two arms' member verdicts differ, or a
two-sample Kolmogorov–Smirnov test of some statistic between arms (per cell, 7 or 6 statistics × 28 cells, Holm at .01)
rejects. Otherwise the note says plainly that these statistics cannot support the seeded deal and only constrain the family.

**Caps.** At most two heavy processes; own processes stopped before finishing. No decoding, no fitted key, no gate.
**Assumptions.** One common reset at c1; Kalevala stands in for the plaintext; forks are aligned same-length edits; in
version P the atlas passages are copied plaintext; E4/E5 share plaintext through c42; uniform keys stand in for the real
one. A negative closes only these members, priors and plaintext model.

## What was run
Windows 11, Python 3.12 (standard library; W767's `init` imports `w721lib`, which loads numpy). At most two of my
processes at a time; none left running. Inputs exported from origin/main at 21:23 UTC into `src/` (SHA-256 in
`results/work/W773F/manifest.json`). Scripts in `scripts/work/W773F/`:

```
python -I smoke.py                                   # timing on plants only; post-reader key bug found and fixed (below)
python -I run.py D 10000 generated                   # arm D: 4 x 10,000 plaintexts x 7 variants, two processes, 570 s
python -I run.py R 10000 generated                   # arm R (8 random decks), 602 s
python -I analyze.py pre generated generated/pre.json            # plant bands + power check (no eye statistic)
python -I checks.py generated/checks.json            # D-vs-random-deck identity, decode round trips
python -I eyes.py generated/eyes.json                # eye statistics + 8 relabelled-glyph packets
python -I analyze.py eye generated generated/eyes.json generated/eye_decision.json
```

Two code fixes, both before or independent of any eye p: (1) the smoke run hung on the post reader: an inactive letter
whose read value collided with an earlier letter's could never be redrawn; it now restarts the whole key (key-level
rejection, as stated in the fixed test). (2) The KS helper returned p = 0 when two samples are identical (D = 0, a
divergent series at zero); it now returns p = 1. Before the fix Holm "rejected" exactly the two all-zero d0 S5s columns.
Compact outputs in `results/work/W773F/`: `pre.json` (bands, power), `eyes.json`, `checks.json`, `eye_decision.json`
(all 56 cells, member verdicts per arm, KS summary), `manifest.json` (hashes of the 8 bulk cell files kept outside).

## Results
**Code checks (all pass).** Eye statistics reproduce W773/W767 (X = 4, 4, 4, 1; S2 = 53; S3 = 0; S4 = 62.0; S5s = 1;
S6 = 13; M18 = 13); the 8 relabelled-glyph packets give identical statistics. Re-encoding packets 0-49 of every
(version, language) from each of the 8 random decks with the key stream replayed gives identical statistics in
11,200 / 11,200 variant-deck pairs. An independent card-list decoder recovers the plaintext in 900 / 900 nine-body
round trips per reader. Plant construction with E4/E5 copied to c42 raised no forced-equality failure.

**Power check (computed before the eye p's): FAILS.** Share of clock-only (d0) plants each member's rule excludes:
NC50 0.1-0.3%, NC75 5-39%, NC100 31-92%; d0's rule excludes 88-100% of every member's plants. The near-class plants are
so spread (e.g. S2 2.5-97.5% band 66-172 for NC50, 46-105 for NC100) that their own rule cannot exclude most clock-only
packets. By the fixed rule the verdict is UNCLEAR whatever the eyes show.

**Plant bands, version P, English (2.5% / median / 97.5%; Finnish and version N similar, in `pre.json`) vs eyes.**

| variant | S2 | S3 | S4 | S5s | S6 | M18 | share X <= L (forks 1-4) |
|---|---|---|---|---|---|---|---|
| eyes | 53 | 0 | 62.0 | 1.00 | 13 | 13 | — |
| NC50 pre | 66 / 104 / 172 | 0 / 1 / 11 | 55.7 / 60.9 / 63.9 | .11 / .67 / .94 | 5 / 9 / 16 | 2 / 4 / 10 | .85 .32 .89 .78 |
| NC75 pre | 53 / 79 / 135 | 0 / 1 / 8 | 56.2 / 61.1 / 63.9 | .11 / .67 / .94 | 4 / 8 / 16 | 2 / 4 / 12 | .77 .18 .84 .68 |
| NC100 pre | 46 / 66 / 105 | 0 / 1 / 7 | 56.8 / 61.2 / 64.0 | .11 / .67 / .94 | 4 / 7 / 16 | 2 / 6 / 13 | .71 .10 .79 .61 |
| d0 | 139 / 171 / 208 | 0 / 0 / 4 | 60.3 / 62.3 / 64.3 | 0 / 0 / 0 | 12 / 14 / 16 | 2 / 2 / 8 | .91 .92 .91 .66 |

The post reader's bands match the pre reader's to within noise in every cell.

**Decision values, arm D (calibrated P_cell EN / FI; the deciding statistic attains the smallest per-statistic p).**

| member | version P (copy premise) | version N (no premise) |
|---|---|---|
| NC50 pre | .023 / .0098 poorly supported [S2 p .003-.007, M18 .009-.011] | .011 / .011 poorly supported [S2] |
| NC50 post | .015 / .025 poorly supported [S2] | .010 / .0098 poorly supported [S2] |
| NC75 pre | .083 / .11 compatible [M18 .024-.027, S5s .03-.04, S2 .05] | .086 / .097 compatible [M18] |
| NC75 post | .096 / .092 compatible [M18] | .10 / .11 compatible [M18] |
| NC100 pre | .13 / .13 compatible [S5s .033-.035, M18 .05-.06] | .22 / .21 compatible [M18] |
| NC100 post | .16 / .15 compatible [S5s] | .20 / .22 compatible [M18] |
| d0 control | .0001 / .0001 **excluded** [S2, S5s, M18 all outside every plant] | .0001 / .0001 **excluded** [S2, M18] |

The control is excluded in both versions (W773's joint rule could not exclude it in version N). No member is excluded
in either version, so by the fixed rule the verdict is UNCLEAR (survivors: all six). The trend with activity matches
W773's post-hoc result: more active letters lower the coincidence count S2 toward the eyes' 53 and raise M18 toward 13.
The two readers are indistinguishable on every statistic.

**Arm R (random decks, fresh seeds, 10,000 plants per cell).** Same verdict for all 14 member-version pairs, P values
within Monte Carlo noise (e.g. NC100 post P: .17 / .14 vs .16 / .15; NC50 pre .014 / .024 vs .023 / .0098). KS between
arms: 182 tests, smallest p = .014, none rejected by Holm at .01. With the exact identity check, this answers the D
question: **for the near-class law with a key that does not depend on D, the starting deck cannot change any of these
statistics; they cannot support the seeded deal and only constrain the family.**

**Descriptive.** Without the copy premise strict isomorphs at the atlas coordinates are almost absent: 4 of
280,000 version-N plants have one (of 18), none more; the eyes have 18/18. W773 saw 0 of 16,000.
W679's position reader with near-class updates gave a double-free packet in
only 3 of 2,000 smoke keys, so it would need a rare key class to explain the eyes' lack of doubles (not swept).

**One D-specific necessary condition (named, not run).** D can only matter if part of the near-class key is tied to D.
The most natural tie: the common shuffle S is the deal's own permutation pi_D (re-seeding 234899046 and shuffling again
before each letter applies exactly pi_D). Then the read slot at clock t is forced:
q_t = U_(x_(t-1))^-1 ... U_(x_1)^-1 (pos_D(g_t)) with U_a = pi_D or pi_D composed with one letter swap. Necessary on the
eyes: over the shared openings (all nine c1-c2 = 66, 5; E1/W1/E2 c1-24; E4/W4/E5 c1-20) and the first forks, the slots
read must fit at most A = 27/30 letters (one slot per letter, a repeated slot is the same letter), and every inactive
letter's slot must lie outside pi_D(R) (no doubles). Cost: with no active letters (S = pi_D alone) it is a
deterministic replay, exact in seconds. With one free swap per active letter each new letter branches up to 3,404 ways
and only the letter count prunes, so the exact version needs a CP/SAT model like W706/W729 and may hit caps; not cheap.
Check W675's generator-made actions and W705's reshuffle menu for overlap before running it.

## Limits
- The power check fixed beforehand failed: near-class plants are so variable that a member's own rule excludes few
  clock-only packets. "Compatible" for NC75/NC100 therefore means "not contradicted by these seven statistics", not
  support. A sharper statistic is needed to separate near-class decks from other card or clock rules.
- The eye values were all known before this test (W773, W767); the activity trend was known post hoc from W773. This is
  a calibration-style check, not a blind test.
- Plant model: one common reset at c1; Kalevala plaintexts; aligned same-length fork edits; atlas passages as exact
  copies (version P); **E4/E5 share plaintext through c42** (changed from W773's c31 so that M18 is measured on its own
  premise); uniform keys. Other edit models, partings or key priors are untested.
- Readers: only fixed-slot print-then-update and update-then-print were swept. Slot placement (uniform, contiguous,
  alphabet order) cannot matter by symmetry; W679's position reader was only smoke-tested. Only single-swap perturbations
  (W767's law) at three activity rates; two or three swaps and short cycles (also near the top in NEAR_CLASS_HYBRID) untested.
- The D answer holds for any key prior that does not use D's card labels; a key built from D or its generator stream
  (the named condition) is not covered. No decoding, no fitted key, no gate.

## Next
1. Run the named D-specific condition in its cheap form: S = pi_D with no active letters (deterministic replay over the
   shared openings and first forks), then with active letters limited to the openings' new letters as a small CP model
   with a fixed time cap; first check W675/W705 for overlap. About 30-45 minutes.
2. Find a statistic with power against near-class decks: the near-class rule could not exclude most clock-only plants.
   Candidates: E4/E5 return pattern c32-c42 (eyes equal at c35, c38-40, c42) and W772's adjacent same-position
   coincidences (eyes 0), checked first for power on plants (near-class vs d0 vs W773's families). About 45 minutes.

WORK_SUMMARY id=W773F verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=48
