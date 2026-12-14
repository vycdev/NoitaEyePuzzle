# W765 — Do same-clock glyphs line up as equal letters through the deal? (Claude Opus agent, claude-opus-5-5, 18:47–18:59 UTC)

## Result
Tested the fastest-returning way the deal could drive the cipher: the key at each position depends only on the
position (any per-position table, running key or schedule), and the number is read as the card's place in the dealt
deck with the previous glyph removed. Then two messages with the same letter at the same position must show the same
place number. **They do not do so more than chance:** outside the copied stretches the eyes have 51 (D9) or 56 (D)
equal place numbers in 3,514 same-position pairs, exactly what 9,999 random decks give (mean 58, p = .60–.89), and the
deck-neighbour pairs the rule predicts (12 and 17) are ordinary too. Real Kalevala text through such a key gives 212–317
(English or Finnish), and even three spellings per letter, which uses up all 82 places, still gives 70–123.
So no plain per-position key on the deal fits; this matches W758F's shared-keystream control. Such keys do fall back
into step as fast as the eyes (after a k-letter change, exactly k or k+1 glyphs), so the speed of the eyes' returns
is not what rules it out. Nothing was decoded; this does not cover keys that also depend on the text or on earlier glyphs.

## Test as fixed before running
Written at about 18:50 UTC, before any code computed a rank, a glyph-equality count or a null on the eye glyphs.
The only eye facts looked at beforehand are panel lengths and the shared-opening lengths (both already published
in the batch 46/47 headers and needed to build the plants). Queue spec: `### W765` in batch 47 of
`notes/work/IDEA_QUEUE.md` plus the batch 47 and batch 46 headers.

**Family tested (C_t).** Plaintext letters x, payload clock t (reset per panel, common start, W679). The key at
clock t depends only on t: an arbitrary injection f_t from the A letters into SD ranks 0..81 (any per-clock table,
running key or schedule, any source), the same f_t in every panel. Homophone variant: each letter has h ranks at
clock t and one is chosen per occurrence. The rank is read through stable deletion (SD): y = index of the glyph in B
with the preceding glyph removed; the preceding glyph of the first payload event is B[0] (frame c1) or c2 = 5
(frame c3); c0 is external; c1 = 66, c2 = 5 are kept verbatim in frame c3. B = D9 (9 swaps, stop 1465118639) or
D (82 swaps, stop 278659395), replayed from identity with s = 234899046, s <- 16807 s mod p before each draw,
R(n) = floor(((n-1)s + floor(p/2))/p), checked against `results/work/W671/deck.json`.
**Forced consequence.** Same letter at the same clock in two panels => equal SD rank. Equal rank with different
preceding glyphs prints either the same glyph or the two deck neighbours B[y], B[y+1], with the preceding glyphs on
opposite sides of slot y (straddling). So equal ranks, not equal glyphs, are what the family forces.
**Frame alias (structural, noted before running).** All nine panels have c1 = 66, c2 = 5, so the cells at c1, c2
are always excluded and the SD rank of every glyph at c >= 3 is the same in frames c1 and c3 (both use the actual
c2 as predecessor of c3). The four deck/frame cells are therefore two distinct eye computations; all four are
still run and Holm-corrected as specified (conservative).

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5; every glyph
re-derived from the base-five digits in `data/derived/trigrams.csv`. Ranks computed twice: (i) fast position
arithmetic y = pos(g) - [pos(prev) < pos(g)] (used for nulls), (ii) explicit list deletion in my own code and
(iii) `y_sd` of `scripts/work/W721/w721lib.py`; (i) = (ii) = (iii) required on the eyes for all four cells and
on 200 random null decks.

**Cells.** A cell is a panel pair p < q and a raw position c (same payload clock) where both panels have a glyph,
excluding cells whose two panels are identical from c1 through c. Near-copy windows (raw c, inclusive):
E1/W1 c25–55; E4/E5, E4/W4, W4/E5 c21–42. **Primary decision statistics use the cells outside these windows
("other" cells), where the text is unrelated and the 1-in-15-versus-1-in-82 prediction applies.** The window cells
and all cells together are reported separately as secondary arms with the same nulls (not used for the decision).
Statistics per cell set: K_glyph (equal glyphs), K_rank (equal SD ranks), X (equal SD ranks with unequal glyphs;
each such pair asserted to be B[y], B[y+1] with straddling predecessors), and the size histogram of multi-panel
equal-rank classes at one clock (classes containing at least one eligible pair; descriptive).

**Null 1 (decks).** 9,999 head-permuted decks (D[0:74] uniformly permuted, D[74:83] fixed; the same distribution
for D9 because D9[74:83] = D[74:83]) and, separately, 9,999 uniform decks, read the same way (same code, same
cells). One-sided p = (1 + #{null >= eye})/10,000 for K_rank and X; Holm over deck (D, D9) x frame (c1, c3) x
statistic (K_rank, X) = 8 tests, done separately for each null variant. 95% range = [2.5%, 97.5%] quantiles.
**Null 2 (relabelled packets).** 99 packets (the header's 8 plus 91 more): one random bijection of the 83 glyph
values applied to every body glyph from c1 on, c0 kept, read through SD on the true deck (c3 frame uses the
relabelled c2 as first predecessor). 99th percentile = numpy.percentile(values, 99) (linear).
The header's 8 random-deck packets are the first 8 head-permuted decks of null 1.
**Plants (bands).** 200 packets per language (EN27, FI30) per deck x frame. Text: `kalevala_english_pg5186.txt`
and `kalevala_finnish_pg7000.txt`, NFC uppercase, runs outside the alphabet collapsed to one space, trimmed,
space last. Each panel is an independent random excerpt with the eyes' payload length; then letters are copied
from a reference panel so that the plants share text exactly where the eyes share openings (all nine c1–c2;
W2 E3 W3 E4 W4 E5 c3–c5; E3 E4 W4 E5 c6–c9; E4 W4 E5 c10–c20; E1 W1 E2 c1–c24; in frame c3 only c >= 3 is
plaintext, c1–c2 are the verbatim head) and the copy runs (W1 copies E1 at c29–32 and c37–49; E5 copies E4 at
c25–27, c29–31 and c38–40). At each eye first-difference position the copying panel's own letter is redrawn
(new excerpt) until it differs from the reference letter, so the opening lengths match. Encoding: a fresh random
per-clock injection of the A letters into SD ranks, shared by all panels, read through SD on the deck. h = 1;
h = 2; h = 3 for EN27 (81 ranks). FI30 h = 3 needs 90 > 82 ranks, so the FI "h = 3" arm uses all 82 ranks
(22 letters get 3 ranks, 8 get 2, assignment random per clock). Homophone index chosen uniformly per occurrence,
except in shared openings and copy runs, where the copying panel copies the (letter, homophone index) pair.
Plants are scored by the same code on the same cell definitions. Rate check: share of equal-rank pairs in plants
that print unequal glyphs (predicted about one third).
**Resync length (fork test).** Two panels: 20 shared Kalevala letters of burn-in, k = 1..4 letters replaced by
different random letters at offsets 20..19+k, the continuation (45 letters) shared; encoded by a fresh per-clock
injection (h = 1) on D and D9, frames c1 and c3; 2,000 trials per language x k x deck/frame. X_Q = 1 + last
differing offset before the first run of Q equal glyphs, counted from the first difference, censored at 40.
Report median X_4, share X_4 <= 4, and the eye-matched shares P(X_4 <= 4), P(X_13 <= 4), P(X_3 <= 4), P(X_3 <= 1).
Prediction: X_4 = k, or k+1 about one time in three.
**M readers (descriptive only).** K_rank on M U0/U1, frames F2/F3, D and D9 (w721lib `y_machine`), against 999
head-permuted decks; no decision.

**Decision (fixed now, as specified).**
- LEAD if, for some deck and frame, K_rank and X each have Holm p <= .001 against null 1 (required under both the
  head-permuted and the uniform variant), X exceeds the 99th percentile of null 2, and K_rank lies inside the
  5–95% band of the h = 1 plants of either language (same deck and frame).
- NOTHING if K_rank and X lie inside the null-1 95% ranges (both variants) in all four deck/frame cells and K_rank
  is below the 5th percentile of every h = 1 band. Report the smallest h whose 5–95% band reaches the eyes.
- Otherwise UNCLEAR.
Seeds: Python `random.Random(765)` for relabellings and plants; numpy `default_rng(765)` for null decks.
Caps: none needed (all computations are finite counts); at most two CPU processes.

## What was run
All runs local, one CPU process at a time, about 2.5 CPU minutes in total; no child processes left running.
- `run_main.py`: eye counts for D9/D x c1/c3 (ranks by explicit list deletion, by position arithmetic and by
  W721's `y_sd`, all identical); null 1 with 9,999 head-permuted and 9,999 uniform decks (vectorised; the vectorised
  ranks re-checked against explicit list deletion on 200 null decks); null 2 with 99 relabelled packets; plants:
  200 packets x 2 languages x 3 homophone levels x 4 deck/frame cells = 4,800 packets; decision code.
- `run_fork.py`: resync test, 2,000 trials x 2 languages x k = 1..4 x 4 deck/frame cells = 64,000 planted forks;
  the eyes' own fork lengths recomputed (4, 4, 4, 1 with Q = 4, 13, 3, 3, as stated); M U0/U1 descriptive counts
  against 199 head-permuted decks.
- `check_plants.py`: 240 plant packets reproduce the eyes' full first-difference matrix exactly (0 mismatches);
  the 6,240 copy-run cells all print equal SD ranks. `desc_glyph.py`: descriptive glyph-coincidence breakdown.
- Every equal-rank/unequal-glyph pair (eyes, 200 explicit null decks, 5 explicit plants) was asserted to be
  B[y], B[y+1] with straddling predecessors; no assertion failed.
Menu: 2 decks x 2 frames (two distinct computations, see the frame alias) x 2 statistics = 8 Holm-corrected tests
per null variant; 2 null-1 variants; 1 null-2 set; 24 plant bands; 32 fork cells; 8 descriptive M cells.

## Results
**Cells.** 3,611 eligible same-clock cells: 3,514 "other", 97 in the near-copy windows. All have c >= 3.

**Primary (other cells).**

| deck/frame | K_glyph | K_rank | X | null-1 head K_rank mean [2.5, 97.5] | p (head/uniform) K_rank | X mean [2.5, 97.5] | p X | null-2 X q99 |
|---|---|---|---|---|---|---|---|---|
| D9 c1 = c3 | 67 | 51 | 12 | 57.6 [45, 73] | .85 / .89 | 14.0 [6, 27] | .66 / .66 | 31.2 |
| D c1 = c3 | 67 | 56 | 17 | 57.6 [45, 73] | .60 / .67 | 14.0 [6, 27] | .26 / .27 | 27.2 |

Uniform-deck null: K_rank 58.8 [45, 75], X 14.2 [6, 27]. All Holm p = 1.0. Null 2 (99 relabelled packets):
K_rank mean 60.0 (D9) / 59.8 (D), X mean 15.6 / 14.3; the eyes are below both means.

**Plant bands, K_rank on the same 3,514-type cells (5% / median / 95%), D c1** (other cells were similar):
EN27 h=1 231/272/314, h=2 110/136/163, h=3 70/90/116; FI30 h=1 213/250/291, h=2 98/124/149, all-82-ranks 72/93/113.
Over all four deck/frame cells the h=1 5th percentiles are 212–235 and the h=3/all-ranks 5th percentiles 70–76; the
eyes (51, 56) are below every band. Smallest h whose band reaches the eyes: **none** (h = 3 / all 82 ranks is the
largest homophone count an injection of 27–30 letters into 82 ranks allows). Share of equal-rank plant pairs that print
unequal (straddling-neighbour) glyphs: 0.29–0.34, as predicted (about one third).

**Decision: NOTHING.** In all four cells K_rank and X lie inside both null-1 95% ranges and K_rank is below the 5th
percentile of every h = 1 band. No cell meets any LEAD condition (no Holm p <= .001; X below null-2 q99).

**Secondary arms (not used for the decision).** Window cells: K_glyph 31, K_rank 28 (D9) / 31 (D), X 0 / 1
(W4/E5 c28 under D); head-null K_rank mean 27.7, p = .57 (D9) / .031 (D), Holm .25; plants h=1 median 30–31, so
the copy windows look like copied text under either deck. All cells: K_rank 79 / 87 vs null 85.3, p = .83 / .41.
Equal-rank classes at one clock (other + window, eligible): D9 57 pairs, 2 triples, 2 of 4, 1 of 5; D 62, 5, 1, 1
(mostly shared openings meeting another panel; descriptive).

**Resync length on plants (h = 1, 2,000 trials per cell, all four deck/frame cells, both languages).**
X_4 = k in 62–68% and k+1 in 31–37% of trials, never censored; median X_4 = k. Share X_4 <= 4: 100% (k = 1, 2),
99.3–99.7% (k = 3), 64–68% (k = 4). Eye-matched: P(X_13 <= 4) equals P(X_4 <= 4); P(X_3 <= 1) = 65–68% at k = 1
and 0–0.6% for k >= 2. So this family returns as fast as the eyes' forks (4, 4, 4, 1): fork length does not
separate it, the coincidence count does.

**M readers (descriptive).** U0: K_rank 69 on every deck tested (eyes and all 199 null decks), so the swap-to-top
machine without rotation makes the count independent of the deck here; U1: 38 (D9) / 44 (D) vs null mean 42.2.

**Descriptive glyph count.** The 67 equal glyphs in other cells come from 46 distinct (clock, glyph) events, because
coincidences with a shared opening count several times (c20 and c24 alone give 13 cells); the independent-uniform
expectation is 42.4 cells. The excess is preserved by both nulls (they keep the glyph pattern), so it says nothing
about D; it agrees with W758F's post-hoc 75 vs 43 and COLBEAM's 50/1,471 and is far below language rates.

## Limits
- Closes only C_t: a key that depends on the clock alone (any table, running key, schedule or source), injective per
  clock or with up to 3 homophones per letter (all 82 ranks), read as SD rank on D or D9 with predecessor deletion,
  for plaintext whose same-position letter coincidence is like the Kalevala (English or Finnish, about 1 in 13).
  Plaintext with a far flatter letter distribution (about 60+ equally used symbols) is not excluded.
- Keys that also depend on the text, on earlier letters or glyphs, per-panel offsets, or other readers (slot, M, clock
  masks) are not tested here (W735, W758F, W761 cover some of them). M counts are descriptive only.
- Frames c1 and c3 give identical eye counts (all panels share c1 = 66, c2 = 5), so the four cells are two.
- Plants overwrite shared positions inside otherwise independent excerpts; homophone choices are copied in shared
  openings and copy runs. Plant bands use 200 packets each, so 5th percentiles carry about +-5 sampling error;
  the eyes sit 15+ below the lowest 5th percentile.
- No fitted recovery, no gate run, no plaintext read or inferred.

## Next
1. Same count with a key that depends on the clock and the previous glyph only through a small class (e.g. the
   predecessor's deck half or parity): equal letters then give equal ranks only when classes agree; test whether the
   eyes' 46 coincidence events cluster in equal-class pairs (about 40 minutes, reuses `w765lib.py`).
2. Explain the glyph-coincidence excess (67 vs 42.4 cells, 46 events) with a matched null that keeps the shared
   openings and the no-double rule but redraws the bodies, to see whether it is more than the opening structure
   (about 30 minutes; descriptive tools here already count it).

Regenerate: copy `data/derived/messages.json`, `data/derived/trigrams.csv`, `results/work/W671/deck.json`,
`data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt` (as `kal_en.txt`, `kal_fi.txt`) and
`scripts/work/W721/w721lib.py` next to the scripts in `scripts/work/W765/` (or set `W765_DATA`), then run
`python -I run_main.py`, `python -I run_fork.py`, `python -I check_plants.py`, `python -I desc_glyph.py`
(numpy only; seeds 765, 7650, 7651, 76599).

WORK_SUMMARY id=W765 verdict=NOTHING readable=no gate=none eye_data=yes minutes=12
