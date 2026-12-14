# W735 — Look for repeated words under a fresh shuffle at every position (Claude Opus agent, claude-opus-5-5, 12:09–12:35 UTC)

## Result
- Tested the queue's cipher: a secret table turns the current letter plus the last d letters into a number 0..81,
  a fresh generator shuffle at every position hides that number, and the result indexes the deck with the previous
  glyph removed. A repeated (d+3)-letter stretch of plaintext at two different positions must then leave a repeated
  triple of unhidden numbers, whatever the table. Checked with 13 known masks per frame (3 generator stops x shuffle
  as written / inverted / cumulative / cumulative inverted, plus no mask), 4 frames (D9 or D, payload from c1 or c3).
- **The eyes show no hidden repetition:** at most 2-6 repeated triples per frame (0 with no mask), the same as random
  decks (median 3) and shuffled glyphs. Kalevala texts of the same lengths need about a thousand such repeats (d = 0, median) down to
  about 50-100 (d = 3). By the rule fixed beforehand, tables looking back 0-3 letters are in tension (all 24 cells p <= .001);
  4 letters (Finnish p up to .032) and 5 letters (p up to .17) are not.
- **Added after the main run, from the forks and rejoins (any deck, any mask shared by the panels):** the eyes'
  fork pattern needs no table coincidence for d = 0-1, but at least 1 for d = 2, 2 for d = 3-4 and 4 for d = 5 (two
  different inputs giving the same table output at a named position; about 1 in 82 each for a random-like table).
- Does not show: anything for masks other than these 13 per frame, for plaintext far less repetitive than the
  Kalevala, or for tables with systematic collisions. Nothing to read; no table or text was fitted.

## Test as fixed before running
Written at about 12:12 UTC, before any code ran on the eye glyphs. Queue spec: `### W735` in batch 42 of
`notes/work/IDEA_QUEUE.md` plus the batch 42 header; orchestrator additions: respect W679's common start and the
E1/W1 13-symbol rejoin. Read first: W720 (C2: clock-free tables excluded by shifted repeats; Part D: periods <= 23
excluded), W721 (rank traces, no linear feedback), W675 (successive generator permutations), W679 (one common start).

**Family G_d (what is tested).** Plaintext letters x_t, payload clock t = 0, 1, ... reset per panel. A secret table
gives z_t = T(x_{t-d}, ..., x_{t-1}, x_t) in 0..81, injective in the current letter for each context (positions before
t = 0 padded with one fixed sentinel); T is arbitrary otherwise and does not depend on t. A known mask M_t (a
permutation of 0..81, the same at clock t in every panel, i.e. W679's common start) gives y_t = M_t(z_t), and the
glyph is entry y_t of B with the preceding glyph removed (stable deletion, SD; preceding glyph B[0] at t = 0 in frame
c1, 5 in frame c3, where c1 = 66 and c2 = 5 are kept verbatim; c0 always outside). W720's clock-free family is the
special case M_t = identity.
**Forced consequence (independent of T).** If x[p][t..t+d+2] = x[q][u..u+d+2] with t != u, then
z[p][t+d..t+d+2] = z[q][u+d..u+d+2]: an equal triple of unmasked indices at unequal clocks. Distinct window pairs give
distinct triple pairs, so under G_d (true mask) E >= R_d below. Rank (z or y) equality is what is forced; glyphs can
still differ at the first position because the preceding glyph differs (adjacent-slot slide), so the count works on
ranks, never on glyphs.

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, every value
checked against `data/derived/trigrams.csv` digits. B = D9 (9 swaps, stop 1465118639) or D (82 swaps, stop 278659395,
checked against `results/work/W671/deck.json`); p = 2147483647, s <- 16807 s mod p before each draw,
R(n) = floor(((n-1)s + floor(p/2))/p). Books: `kalevala_english_pg5186.txt` (EN27) and `kalevala_finnish_pg7000.txt`
(FI30), NFC uppercase, runs outside the alphabet collapsed to one space, ends trimmed (W720's `normalize_text`).

**Masks.** For each continuation stop s in {1465118639 (D9 stop), 278659395 (D stop), 1914101305 (D after R(1))}:
Q_0, Q_1, ... = successive fresh identity shuffles of 0..81, 81 draws each (i = 81..1, swap i with R(i+1)), Q_0 starting
from s, one per payload event, the same sequence in every panel (reset per panel). Four map types: W y = Q_t[z];
I y = Q_t^-1[z]; C y = (Q_t o ... o Q_0)[z] (Q_0 applied first); CI y = (Q_t o ... o Q_0)^-1[z]. Control U: y = z (W720).
**Frames.** B in {D9, D} x start in {c1, c3} = 4 frames. Maps per frame: 3 stops x 4 types + U = 13. Menu: 52 eye
counts. All stops are crossed with both decks (more maps only make tension harder to reach).

**Statistic E.** Unmask z_t = M_t^-1(y_t) from the SD rank trace y. E(frame, map) = number of unordered pairs of
triple starts (p, t), (q, u) with t != u (different panels at different clocks, or one panel with itself, overlapping
allowed) and z[p][t..t+2] = z[q][u..u+2]. Same-clock pairs are not counted, so the shared openings and the aligned
rejoins (E1/W1 c29, c37; E4/E5 c25, c29, c38), which under G_d come from equal plaintext at equal clocks, are not
repeats here. Emax(frame) = max of E over the 13 maps.

**Required count R_d.** For a nine-panel plaintext packet with the eye payload lengths of the frame (len(wire) - 1 at
c1, - 3 at c3): number of unordered pairs of (d+3)-letter window starts at unequal clocks with equal windows (same
pair rules as E). d = 0..5.
**Packets.** Per language and per start frame (c1, c3): 1,999 packets from `random.Random(735)` (order: EN27 c1,
EN27 c3, FI30 c1, FI30 c3; per packet the nine panels in natural order), each panel an independent uniform offset in
[0, len(book) - L]. Source laws on the same samples: L1 independent; L2 the first 24 (c1) / 22 (c3) letters of E1 copied
to W1 and E2 and the first 20 / 18 of E4 copied to W4 and E5 (W679's common start: under G_d equal openings force equal
letters); L3 (my addition for the rejoin) = L2 plus, for each aligned rejoin run at wire positions a..a+L-1 (E1->W1:
c29..c32, c37..c49; E4->E5: c25..c27, c29..c31, c38..c40), the letters at a+1-d .. a+L-1 copied from the first panel
to its partner (the span whose equal contexts are forced once the preceding glyph agrees), clipped to the payload.
**Rule (fixed now).** For depth d and cell (language x frame x law, 2 x 4 x 3 = 24 cells):
p = (1 + #{packets with R_d <= Emax(frame)}) / 2000. Flag **tension** for depth d (G_d disfavoured for
Kalevala-like plaintext, any table, under the 13 masks per frame) iff p <= .01/6 in all 24 cells. Otherwise report the
p values only. No claim from a high E; no universal rejection of prose; plaintext without repeated (d+3)-letter
stretches is not covered.

**Matched nulls for E (descriptive, not part of the rule).** (a) 199 random-head decks (W720's `control_decks`
construction with seed 735: head cards other than 66 and 5 permuted over the unpinned head slots, tail fixed) in place
of D9 / D; (b) 199 position-shuffled packets: each panel's payload glyphs permuted by `random.Random(735)`, redrawn
until no adjacent equal glyphs and the first differs from the frame's initial preceding glyph. Same 13 maps; report
the Emax distributions and where the eyes fall. A high eye E is a lead for follow-up only.

**Qualification before any eye count.** (1) Mask generator: Q_t for t <= 30 equals W720's `rows()` for all three
stops; an independent implementation (jump-ahead states pow(16807, k, p) * s mod p, then the swap list) reproduces
every Q_t used (t up to 135). (2) Counts: indexed (sorted composite keys) equals a direct all-pairs comparison on
plants and random sequences. (3) Plants per language, frame, deck, map type, stop and d = 0..5: Kalevala packets
(L1 and L2) encrypted forward under G_d with a fresh random table injective in the current letter; required: SD trace
and unmasking return z exactly, E(true map) >= R_d and every forced pair is among the counted pairs; plus adversarial
texts (overlapping repeats "AAAAAAA..."/"ABABAB...", a repeated word with unequal predecessors, a repeat whose
preceding glyph differs so the first glyph slides to the neighbouring card of B). (4) A concrete boundary example of
equal ranks with unequal glyphs. If any check fails, the eye run does not count.

If tension is not flagged at some depth: list the eye's equal unmasked triples for that frame and map, state only the
forced plaintext equalities (positions, no letters), and confirm them by exact forward re-encryption of the ranks. No
fitted table, no inferred text, no gate credit. At most two CPU processes.

## What was run
Python 3.12 with numpy, no installs or downloads, one process at a time. Scripts in `scripts/work/W735/`:
`w735lib.py` (masks, SD trace and encoder, indexed and direct pair counters, packets and source laws; imports
`scripts/work/W720/w720lib.py` for the loader, deal, `rows`, text normalization and `control_decks`), `qual.py`
(qualification), `rpack.py` (R_d on Kalevala packets, no eye glyph used), `eye.py` (eye counts, rule, nulls,
independent recount), `replay.py` (forward replay, rule on plants), `diag.py` (post-hoc opening-collapse diagnostic),
`fork.py` (post-hoc fork/rejoin depth bound). Run from a folder whose `in/` holds copies of `messages.json`,
`trigrams.csv`, both Kalevala files and `results/work/W671/deck.json` (or set `W720_IN`), output folder `out/`:

```
python -I qual.py out; python -I rpack.py out; python -I eye.py out; python -I replay.py out
python -I diag.py; python -I fork.py
```

Order: qualification (66 s) and R_d (45 s) before any eye count; eye run with nulls (15 s); replay; then the two
post-hoc additions (`diag.py`, `fork.py`, written after the eye result, labelled as such below). Compact results in
`results/work/W735/` (`qual.json`, `qual_plants_rows.json`, `R_summary.json` with the cumulative counts
#{R_d <= v} for v = 0..100 per cell, `eye.json`, `replay.json`, `diag_collapsed.json`, `fork.json`). The full R arrays
(665 KB) are regenerated by `rpack.py` in 45 s.

Overlap: W720 C2 is this test with the mask fixed to the identity (the U control here) and d = 1; W720 Part D covers
periodic tables; W675 used successive generator permutations as per-letter actions, not as masks over a secret table.
The repeated-triple argument is the standard Kasiski-type repeat argument applied after removing a known mask.

## Results
**Qualification (all passed, before any eye count).** Masks: for all three stops, the 137 shuffles used equal an
independent jump-ahead implementation, and the first 31 equal W720's `rows()`; cumulative maps checked by explicit
composition. Counters: indexed count = direct all-pairs = pair-set size on 60 random instances plus a batch check.
Plants: 1,872 Kalevala packets (2 languages x 4 frames x 13 maps x d = 0..5 x laws L1-L3, fresh random table
injective in the current letter for each context): the SD trace and unmasking return the planted z exactly in all;
E >= R_d in all 1,872 and all 664,104 forced pairs are among the counted pairs (smallest margin E - R_d = 0); direct
recounts on 40 deep plants agree. Under the unmasked control, 10,372 forced pairs had unequal glyph triples (first
glyph slid), which the rank count still catches. 624 adversarial packets (runs of A, ABAB, ABA, a repeated word after
28 different letters) pass the same checks. Rule applied to the true-model plants: single-cell p median .54, 2 of
1,872 single cells <= .01/6, so the rule does not reject the model when it is true.
**Boundary example (rank repeat, unequal glyphs).** EN27 plant, B = D9, frame c1, d = 0: W1 clock 74 and W3 clock 16
carry the same ranks (56, 12, 59) but glyphs (56, 12, 60) and (57, 12, 60): the preceding glyphs are 77 (slot 81,
after slot 56) and 41 (slot 41, before it), so rank 56 lands on card 56 in one panel and on card 57 in the other.
**Eye counts E (repeated unmasked triples at unequal clocks).**

| frame | s9 W/I/C/CI | s82 W/I/C/CI | single W/I/C/CI | U | Emax |
|---|---|---|---|---:|---:|
| D9 c1 | 0/0/1/0 | 1/2/4/1 | 1/1/1/1 | 0 | 4 |
| D9 c3 | 1/0/1/0 | 0/1/0/0 | 1/2/1/2 | 0 | 2 |
| D c1 | 2/0/6/1 | 1/2/1/1 | 0/1/4/0 | 0 | 6 |
| D c3 | 1/3/1/1 | 5/2/2/0 | 0/0/0/0 | 0 | 5 |

Chance level is about 0.9 per map (null means 0.7-1.1). The largest counts are one coincidence multiplied by the
shared openings: e.g. D c1 s9/C has (E1, t23) matching (E4, W4, E5, t13), D9 c1 s82/C (W1, t86) matching clock 4 of
E3, E4, W4, E5, D c3 s82/W clock 8 of E1, W1, E2 matching (E3, t131). All 52 counts agree with the independent
recount (physical deletion lists, jump-ahead masks, direct comparison); all 468 unmasked traces re-encrypt exactly.
**Matched nulls for Emax (199 each).** Random-head decks: median 3, ranges 1-19 / 1-10 / 1-12 / 1-13; eye upper tail
p = .425 / .90 / .125 / .175 (D9 c1, D9 c3, D c1, D c3). Shuffled positions: median 3, max 5-6; eye upper tail
.185 / .95 / .005 / .035. The shuffled null destroys the shared openings, which multiply single coincidences; with
partner copies inside the openings dropped (post-hoc, `diag.py`) the eye Emax is 2 / 2 / 4 / 3, inside both nulls.
No excess repetition under any mask.
**Required counts R_d (1,999 packets per cell, min / median).** EN27: d0 748-881 / 1,528-1,644; d1 243-326 /
630-699; d2 92-120 / 278-313; d3 23-33 / 91-105; d4 4-9 / 46-54; d5 0-1 / 28-32. FI30: d0 532-584 / 927-982;
d1 118-148 / 263-288; d2 32-50 / 105-118; d3 5-12 / 48-56; d4 0-2 / 27-32; d5 0 / 16-19 (ranges over frames and laws).
**Rule (fixed beforehand), largest p over the 24 cells.**

| d | window | max p | worst cell | English max p | tension |
|---|---:|---:|---|---:|---|
| 0 | 3 | .0005 | none at or below Emax | .0005 | **yes** |
| 1 | 4 | .0005 | none | .0005 | **yes** |
| 2 | 5 | .0005 | none | .0005 | **yes** |
| 3 | 6 | .001 | FI30 D c1 L3 (1 packet) | .0005 | **yes** |
| 4 | 7 | .032 | FI30 D c1 L3 (63 packets) | .002 | no |
| 5 | 8 | .17 | FI30 D c1 L3 (339 packets) | .0205 | no |

So, with these 13 masks per frame, a table using the current letter and up to 3 preceding letters would need a
plaintext with at most 2-6 repeated 3- to 6-letter stretches at different positions in all 1,027 letters, fewer
than every one of the 1,999 Kalevala packets in each of the 24 cells (d <= 2), or all but one packet in one
Finnish cell (d = 3). Because the test always fails
G_d for d <= 3, no surviving case triggered the decode step; for d = 4, 5 nothing is forced by the eye data (a
z-triple repeat does not imply a plaintext repeat), only that the plaintext has at most Emax repeated (d+3)-letter
stretch pairs, so there is nothing to decode or read.
**Added after the main run: forks and rejoins bound d for any deck and any mask shared by the panels.** If two
aligned panels have equal preceding glyphs at clock c, equal glyphs force equal table outputs and unequal glyphs force
unequal ones. Unequal outputs need a letter difference within the window [c-d, c]; equal outputs with a difference
in that window need a table collision. Minimum collisions over all letter-difference patterns (DP, checked by a
second bitmask DP on all 96 pair/frame/d cases and by exhaustive search on 400 tiny instances):

| pair | d = 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E1/W1 (forks c25, c33; rejoins c29, c37) | 0 | 0 | 0 | 0 | 0 | 2 | 3 | 3 |
| E4/E5 (one-glyph fork at c28 between c25..c27 and c29..c31) | 0 | 0 | 1 | 2 | 2 | 2 | 2 | 3 |
| other four aligned pairs | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

The E4/E5 single differing glyph at c28 between two runs is what forces it: a letter change there touches the table
window of c30 once d >= 2. This holds even for tables that change with the clock and for unknown masks.

## Limits
- The tension result covers only the 13 masks per frame named above (generator stops at the D9 deal, the D deal and
  one draw later; per-position shuffles of 0..81 with 81 draws, as written, inverted, cumulative, cumulative
  inverted; plus no mask) with stable deletion from D9 or D. Other stops, other shuffle lengths or an unknown mask
  are untested by the repeat count.
- It is conditional on Kalevala-like repetition (verse, both languages); a plaintext with very few repeated 3- to
  6-letter stretches is not covered, and no other corpus was tried. Tables with depth 4 or more survive the repeat
  count in Finnish, and narrowly in English too (largest English p = .002 at depth 4, .0205 at depth 5).
- The fork bound counts collisions, not probabilities; a deliberately structured table can collide systematically.
  It assumes the aligned glyph equalities come from the same mask at the same clock (W679's common start) and stable
  deletion; it was added after the main eye run.
- The shuffled-position null is not matched for the shared openings; the random-deck null is. The opening-collapse
  diagnostic is post-hoc. Necessary-condition tests on previously exposed input; no fitting, no gate credit. Usage
  stayed at 15% of the weekly cap.

## Next
1. Run the same repeat count on W721's eight machine traces (M F2/F3 x U0/U1 x D9/D) and on W731's clock-digit rows
   (depth 1, which the forks cannot exclude): reuse `eye.py` with a different rank trace, about 20 minutes.
2. Combine both constraints for d = 2-4: plant Kalevala packets that also obey the eyes' fork pattern (single-letter
   differences at the forks, shared openings) and count, per depth, how often a random table supplies the needed
   collisions and the repeat count fits; this gives one joint probability per depth, about 40 minutes.

WORK_SUMMARY id=W735 verdict=NOTHING readable=no gate=none eye_data=yes minutes=26
