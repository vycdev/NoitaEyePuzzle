# W744 — Can one history table explain both the forks and scarce repeats? (Claude Opus agent, claude-opus-5-5, 13:21–13:58 UTC)

## Result
- Tested the queue's question: can one secret table that looks back d = 4-7 plaintext letters, hidden by a fresh
  generator shuffle at every position (W735's family), explain both the eyes' short forks/returns and their scarcity
  of repeats? Kalevala packets were given the eyes' copy structure (E1->W1 to c49, E4->E5 to c31, shared openings) with
  letter edits at the fork sites; a table must then make certain different inputs collide (same output), each costing
  at most 1/(83 - A) (about 1/55) under a random table, with repeated requirements counted once.
- **Every depth 4-7 is poorly supported, by a wide margin, in all 16 cells per depth (64 in all).** The cost comes
  from the forks: for d >= 4 one changed letter alters at least d + 1 table outputs, but the eyes' forks last only 4
  glyphs (E1/W1 twice, E4/E5 c21-c24) and 1 glyph (E4/E5 c28) before exact return, so 5-14 (one-letter edits) or 13-17
  (four-letter edits) table coincidences are needed. Largest joint bound: 2e-11 (d=4) down to 2e-23 (d=7); the repeat
  screen alone is weak (up to .02 at d=4, .51 at d=7). Even the most favourable letter-difference pattern needs at
  least 4-5 coincidences at d=4 and 6-7 at d=5-7.
- The planted true-model controls are not flagged (0 of 10 plant sets at any depth), so the procedure is not biased
  against the family. Random decks and shuffled glyphs are flagged just like the eyes (199/199 each): the verdict
  comes from the eyes' glyph equality pattern, not from the deal D.
- Does not show: anything for tables with systematic (non-random) collisions, e.g. ones that read only a coarse summary
  of the history; masks that differ between panels at one clock; non-Kalevala sources or edits other than the two laws.
  Nothing to read; no table or text was fitted. Conditional model bounds, not discovery p-values.


## Test as fixed before running
Written at 13:30 UTC, before any W744 code ran on eye glyphs (the only eye look so far: a glance at which aligned
E1/W1 and E4/E5 clocks have equal glyphs and equal SD ranks, to size the copy spans; W735's published Emax per frame
is also already known: D9 c1 4, D9 c3 2, D c1 6, D c3 5). Queue spec: `### W744` in batch 43 of
`notes/work/IDEA_QUEUE.md` plus the batch 43 header. Orchestrator additions: fix the edited-pair model, the cost
accounting (repeated constraints counted once), the matched nulls (random decks, shuffled glyphs, planted Kalevala
texts) and the success rule first; report the menu size; respect W679's common start and the E1/W1 13-symbol rejoin.
Builds on W735 (`scripts/work/W735/`; repeat count E, masks, SD trace) and W720 (`w720lib.py`).

**Family G_d (as in W735).** Payload letters x_t, clock t from 0 at the payload start, reset per panel. Secret table:
one stationary, independent, uniformly random injection T_h : alphabet -> {0..81} for every d-letter history
h = (x_{t-d}..x_{t-1}) (positions before t = 0 padded with one common sentinel); z_t = T_h(x_t). Known mask M_t, the
same at clock t in every panel (W679's common start): y_t = M_t(z_t); glyph = entry y_t of B with the preceding glyph
removed (stable deletion SD; preceding glyph B[0] at t = 0 in frame c1, 5 in frame c3; c0 always outside).
Consequence used: at an aligned clock t of two panels, SD ranks equal <=> z equal, whatever the (common) mask.
Depths d = 4, 5, 6, 7 (W735 left 4-5 open; 0-3 already in tension). Decks B in {D9, D}; starts c1, c3.

**Edited-pair source law (fixed now).** For each language (EN27, FI30; W720 normalisation) and start (c1, c3):
1,999 packets from `random.Random(744)`, in the order EN27 c1, EN27 c3, FI30 c1, FI30 c3; per packet nine independent
uniform book offsets in [0, len(book) - L_p] for the exact eye payload lengths L_p (natural panel order), then the
edits below drawn from the same generator in this order: single-law replacements (W1 c25, c33, E5 c21, c28), then
run-law replacements (W1 c25..c28, c33..c36, E5 c21..c24, c28). Copies: W1 c1..c49 := E1 c1..c49; E5 c1..c31 :=
E4 c1..c31; E2 c1..c24 := E1; W4 c1..c20 := E4 (wire positions; clipped to the payload, so at c3 the copies start at
c3). Single law: W1 c25, c33 and E5 c21, c28 replaced by independent uniform letters different from the copied letter.
Run law (same offsets): W1 c25..c28 and c33..c36, E5 c21..c24 each position replaced likewise; c28 stays a single
change. Nothing else is copied (E4/E5 c38..c40 and the other atlas passages are not assumed to be copies; W726).

**Repeat screen (W735 unchanged).** R_d = number of unordered pairs of (d+3)-letter window starts at unequal clocks
(any panels, overlaps allowed) with equal windows, on the edited packet. Pass iff R_d <= E(frame), with E(frame) =
W735's maximum over its 13 maps (3 generator stops x W/I/C/CI + U) of the eyes' unmasked unequal-clock triple repeats,
recomputed here with W735's code and required to equal the published values.

**Fork constraints and cost.** Compared clock pairs: every pair of panels in {E1, W1, E2} at clocks of c <= 24, E1/W1
at c25..c49, every pair in {E4, W4, E5} at c <= 20, E4/E5 at c21..c31 (payload clocks only), all clocks including
those with different predecessors. Vertex = distinct input code (h, x_t) of the packet at these clocks (both panels).
Equal eye SD ranks -> union the two inputs; unequal ranks -> forbid. Reject (bound 0) if a forbidden pair has equal
inputs or ends in one component, or a component holds two inputs with the same history h and different letters
(injectivity). Otherwise with V vertices in C components the bound is B = (83 - A)^(C - V) (A = 27 or 30).
Proof sketch to be written out: expose components one at a time; the representative's value is free; each further
member, in a row with at most A - 1 other exposed cells, matches with conditional probability <= 1/(83 - A); rows are
independent; inequalities only lower the probability. A required equality between the same two inputs at two clocks
creates no extra merge, so repeated constraints cost once.

**Statistic and rule (fixed now).** Cell = language x B x start x law: 2 x 2 x 2 x 2 = 16 cells per depth, 64 in all
(the menu). Per cell: joint = mean over the 1,999 packets of 1[R_d <= E(frame)] x B (B = 0 on rejection); also
repeat-alone = mean 1[R_d <= E] and fork-alone = mean B. **Flag depth d as poorly supported by these sampled sources
iff joint <= .001 in all 16 cells.** These are conditional model upper bounds (the packets are a Monte Carlo average),
not discovery p-values, and no exclusion beyond G_d with these sources, edit laws, masks and decks.

**Matched nulls (descriptive, not part of the rule).** (a) 199 random-head decks (W720 `control_decks`, seed 744) in
place of D9/D: recompute E(frame) and the fork ranks, then the 64 joints. (b) 199 shuffled-glyph controls: in each
panel permute the payload glyphs outside the compared spans (E1/W1 c1..c49, E2 c1..c24, E4/E5 c1..c31, W4 c1..c20 kept
in place), redrawn until no adjacent doubles; this keeps every fork/rejoin and opening and changes only E(frame).
(c) Planted Kalevala texts: per language, B, start, law and d, 10 fresh packets (separate seed) with the same copy and
edit law, encrypted forward under G_d with a fresh random table and a mask drawn from W735's 12 generator maps; then
the identical pipeline (E from the plant, its own fork ranks, the 1,999 test packets). The true model should not be
flagged: report how many planted cells have joint <= .001.
**Supplementary (descriptive, fixed now).** W735's minimum-collision DP rebuilt on SD-rank classes at every compared
clock (different predecessors included), any letter-difference pattern inside the spans, d = 0..10, per frame.

**Checks before the eye run counts.** (1) E(frame) recomputed equals W735's eye.json; SD ranks of the compared spans
re-derived by physical deletion lists. (2) R_d by the indexed counter equals an independent sort-and-count on 100
packets per (language, start, law, d). (3) Components and V - C by union-find equal a BFS graph traversal on every
packet. (4) Tiny exact row probabilities: exhaustive enumeration of injective tables (small alphabets/ranges) on random
constraint sets; exact probability <= the bound (generalised (N + 1 - A)^(C - V)) and = 0 exactly on rejects.
(5) Forward plants, both languages, both laws: the true inputs never reject; the planted table satisfies every union
and forbid; plants with deliberate table collisions in a fork window and with the same colliding pair used twice
(counted once). If any check fails, the eye run does not count.

## What was run
Python 3.12 with numpy, no installs or downloads, at most two processes. Scripts in `scripts/work/W744/`:
`w744lib.py` (packets with copy/edit laws, input codes, union-find cost and an independent BFS replay, rank patterns,
a per-packet sorted repeat counter that avoids W735's int64 overflow for 9-10-letter windows, forward encryption;
imports W735's `w735lib.py` and W720's `w720lib.py`), `qual.py` (checks), `run.py` (packets, repeat screen, eye
cells, rule, BFS replay, DP, nulls, plants), `look.py` (the pre-note glance at aligned equalities). Run from a folder
whose `w735/in/` (or `in/`) holds copies of `messages.json`, `trigrams.csv`, both Kalevala files,
`results/work/W671/deck.json` and W735's `results/work/W735/eye.json` saved as `w735_eye.json`, with W735/W720
scripts beside it (repository layout) or in `w735/`, `W720/`:

```
python -I qual.py out      # 40 s
python -I run.py out       # 367 s (W744_NPK, W744_NNULL, W744_NPLANT override 1999/199/10 for smoke tests)
```
Order: note section above written 13:30 UTC; qualification 13:32; a 60-packet smoke run (eye cells visible) 13:38;
full run 13:47-13:53. One code fix between smoke and full run: W735's `pair_counts` overflows int64 for windows of
9-10 letters (d = 6, 7), so R_d now uses the per-packet sorted counter, asserted equal to W735's counter on every
packet for d <= 5 and to an independent sort-and-count on 3,200 packets. Rule, laws and nulls were not changed.
Compact results in `results/work/W744/` (`qual.json`, `run.json` with all 64 eye cells, null summaries, planted
summaries, DP table, unequal-rank clocks).

**Proof of the bound.** Fix a packet; the vertices are its distinct inputs (h, x) at the compared clocks. Rows T_h are
independent uniform injections of the A letters into 0..81. Suppose no rejection, so every component has at most one
vertex per row. Expose components one at a time: the representative's value v is unconstrained; for each other
member u (row h_u), conditional on everything exposed so far, T_{h_u}(x_u) is uniform over the 82 - e values not yet
used in row h_u, with e <= A - 1 exposed cells in that row (u's component has no other cell there), so
P(T(u) = v | past) <= 1/(83 - A) (0 if v is already used). The V - C factors multiply; the unequal-rank constraints
only remove further mass; a second equality between two inputs already joined adds no factor. Masks common to a clock
cancel (ranks equal iff z equal), so the deck enters only through which compared clocks have equal SD ranks.
Rejections have probability exactly 0 (equal inputs force equal outputs; injectivity forbids two letters of one row
sharing an output). Checked against exhaustive enumeration below.

## Results
**Checks (all passed before the eye cells were read).** E(frame) recomputed with W735's code equals W735's
`eye.json` (D9 c1 4, D9 c3 2, D c1 6, D c3 5); SD ranks of all compared clocks re-derived from physical deletion
lists. Tiny exact probabilities: 700 random constraint sets (3-5 values, 2-3 letters, 1-4 rows) enumerated over all
injective tables: every rejection has probability exactly 0 (436 cases), every other probability is at most the
bound (largest ratio 1.0, i.e. tight), union-find and BFS agree on all 700. Forward plants: 480 Kalevala plants (both
languages, both laws, d = 4..7, D9/D, c1/c3, random tables and one of W735's 12 generator masks), including 288 with
a deliberate table collision inside a fork window and 96 where the same colliding input pair occurs at two clocks:
SD trace plus unmasking returns z exactly, the true inputs never reject, the planted table satisfies every union and
forbid, BFS agrees, a forced collision always costs >= 1, and the repeated pair is one merge. Repeat counts: indexed =
W735 (d <= 5, all packets) = independent sort-and-count (3,200 packets). Components: union-find = BFS on all 127,936
eye-cell packets.

**Eye: unequal SD ranks at the compared clocks** (everything else equal): E1/W1 c25-c28, c33-c36; E4/E5 c21-c24, c28,
and c25 with D9 only (with D the different-predecessor return at c25 has equal rank; c29 and c37 of E1/W1 and c29 of
E4/E5 have equal rank in all four frames).

**Table coincidences needed (V - C, identical in all 1,999 packets of a cell except 4 single-packet rejections) and
bounds.** EN27 factor 1/56, FI30 1/53 per coincidence.

| d | one-letter edits D9 / D | four-letter edits D9 / D | repeat screen alone (max over 16) | fork alone (max) | joint (max over 16 cells) |
|---|---|---|---:|---:|---:|
| 4 | 5 / 6 | 13 / 14 | .0195 | 2.4e-9 | 2.0e-11 |
| 5 | 8 / 9 | 14 / 15 | .161 | 1.6e-14 | 1.6e-15 |
| 6 | 11 / 12 | 15 / 16 | .362 | 1.1e-19 | 3.0e-20 |
| 7 | 13 / 14 | 16 / 17 | .513 | 3.8e-23 | 1.6e-23 |

Where they come from at d = 4, one-letter edits: E1/W1 c29 and c37 (equal-rank returns inside the windows c25..c29,
c33..c37), E4/E5 c29, c30, c31 (window of the c28 change) and, with D, c25 (window c21..c25). Each extra depth adds the
next returned clock of every fork. Repeat screen alone (W735's statistic on these edited packets): EN27 .0000-.0010,
FI30 .0035-.0195 at d = 4, rising to .14-.51 at d = 7.
**Rule (fixed beforehand): flagged "poorly supported by these sampled sources" at d = 4, 5, 6 and 7** (joint <= .001
in all 16 cells at every depth; the margin is at least eight orders of magnitude).

**Any letter-difference pattern (supplementary DP, SD-rank classes at every compared clock, injectivity enforced;
checked against exhaustive search on 300 tiny instances).** Minimum coincidences, d = 0..10:
E1/W1 0,0,0,0,2,4,4,4,4,4,4 (all frames); E4/E5 0,1,2,2,2,2,2,2,3,4,5 (D9) or 0,1,2,3,3,3,3,3,4,5,6 (D). So even the
most favourable edits need >= 4 (D9) / 5 (D) coincidences at d = 4 and >= 6 / 7 at d = 5-7 (a count, not a
probability: no prior over edit patterns is attached).

**Matched nulls (descriptive).** (a) 199 random-head decks: all 199 flagged at every depth; the eye joint lies inside
the null (upper-tail p .365-1.0 per cell at d = 4, .505-.81 at d >= 5). (b) 199 shuffled-glyph controls (positions
outside the compared spans permuted; their E(frame) medians 3-4, max 6-11): all 199 flagged at every depth, fork part
identical to the eye by construction. (c) Planted Kalevala texts (10 per cell, 640 plants, true model): 0 of 10 plant
sets flagged at any depth; 25 of 640 single planted cells have joint <= .001 (a plant whose own random table collided
inside a fork window, or whose own E was small). The fork coincidences are therefore a property of the eyes' glyph
equality pattern (short forks, exact returns), shared by any deck, and absent when the model is true.

## Limits
- Conditional on the family as specified: a stationary table, independent uniformly random injective rows per
  d-letter history, a mask common to all panels at a clock (W679), stable deletion from D9 or D, the c1/c3 frames. A
  table built with systematic collisions (e.g. one that reads only part of the history, or a word-position summary)
  escapes the per-coincidence cost; such tables behave like a shorter depth, which W735's repeat count disfavours.
- Source law: Kalevala (EN27/FI30) with exactly the declared copies and one- or four-letter edits at the fork sites;
  only these two edit laws carry the rule. The DP covers every letter-difference pattern inside the spans but only
  counts coincidences. Insertions/deletions (which would misalign the aligned returns) were not modelled. Nothing is
  assumed about E4/E5 c38-c40 or the other atlas passages (W726).
- The joint values are Monte Carlo averages over 1,999 packets of an upper bound; the repeat-screen threshold uses
  W735's maximum over its 13 masks only (the fork part holds for any common mask). Necessary-condition test on
  previously exposed input; no fitting, no gate credit. A 60-packet smoke run showed the eye cells before the full run;
  nothing in the rule was changed afterwards. Usage stayed at 18% of the weekly cap.

## Next
1. Structured history tables: find the smallest history summaries (previous-letter class, word position, vowel
   pattern) for which the eyes' five returns cost zero coincidences, then apply W735's repeat count to those reduced
   tables; about 60 minutes, reusing `run.py`'s cost function with a summary map on the input codes.
2. Apply the same fork-coincidence accounting (union/forbid on aligned SD ranks) to the other open clock-driven
   families (W731 clock-digit rows, W740 pre-deal rows) as a fast screen; about 40 minutes.

WORK_SUMMARY id=W744 verdict=NOTHING readable=no gate=none eye_data=yes minutes=37
