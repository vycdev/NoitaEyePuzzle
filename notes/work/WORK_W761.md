# W761 — Apply glyph feedback after each clock shuffle (Claude Opus agent, claude-opus-5-5, 17:25–18:12 UTC)

## Result
- **Tested:** a cipher where each letter's column is scrambled by a fresh generator shuffle at every position and
  only THEN moved by a shift chosen by the previous glyph (plus an optional keyword running key), read through the
  stable-deletion deck. This is W746 with the two operations swapped. The decision covers every shift table (any
  value per previous glyph) and every scattered alphabet of up to 37 letters (any columns, holes, any naming), at
  the three matched generator stops, both framings (c1, c3), both shuffle directions and 9 running keys (none or
  the 8 keywords): 108 cells. Plus 768 literal keyword settings.
- **Result: NOTHING.** All 108 cells are impossible at 37 letters (hence also at 30 and 27), proved by two
  independent exact searches that agree everywhere. Just the five busiest previous glyphs (89 visits) already need
  38 or more columns. No literal setting decodes a whole panel (longest legal start 7 letters).
- **Controls:** planted English/Finnish texts under the same rule are found feasible at their true size (24/24);
  wrong-order, wrong-direction and wrong-key plants are rejected; 216 random decks are rejected exactly like the
  eyes, so the verdict says nothing special about the deal D.
- **Resync:** with a random shift table this rule rarely falls back into step after a one-letter change (3.8%
  within 4 glyphs, median 57; 40% not within 50+ glyphs); a keyword shift table does better (35% within 4, median
  7). The eyes' forks last 4, 4, 4 and 1 glyphs.
- **Not shown:** a free running key per position (only none or the 8 keywords), other shuffle rules or stops,
  homophones (several columns per letter), the moving-deck readers, alphabets above 37 letters. No text.

## Test as fixed before running
Fixed 2026-12-14 17:40 UTC, before any computation on the Eye glyphs (controls and timing on synthetic data
only come first). Spec: `### W761` and the Batch 46 header in `notes/work/IDEA_QUEUE.md`. Builds on W746
(shift added BEFORE the clock shuffle, four alphabet shapes: NOTHING), W716 (exact minimum-union search) and
W735 (clock masks). Decision test plus a literal menu; no fitted key, no statistical claim, no gate.

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, glyphs
re-derived from the base-5 digits of `data/derived/trigrams.csv` and compared; c0 kept outside. Deck replayed
from identity with S = 234899046 (s ← 16807 s mod p before each call, rounded descending swaps) and checked
against `results/work/W671/deck.json`, all through W746's `traces.py` (which asserts all of this, the 66, 5
fields, the 24/20 shared openings and the five W735 runs).

**Traces (12, as W746).** Stop s9 (deck D9, continuation 1465118639), s82 (deck D, 278659395) or single (deck D,
1914101305) × frame c1 (payload from c1, first predecessor B[0]) or c3 (payload from c3, first predecessor 5,
c1..c2 kept verbatim) × P written (W) or inverted (I). Payload clock t starts at 0 in every panel. P[t] is a
fresh shuffle of identity 0..81 with 81 calls (W735 `shuffles`, rounded draw), row t from the continuation.
SD: y = zero-based index of the glyph in B with the predecessor glyph g deleted.

**Rule under test (shift AFTER the shuffle).** y_t = (P[t][X(x_t)] + H(g_t) + k[t]) mod 82, glyph =
(B minus g_t)[y_t]. Decoding: column_t = P[t]⁻¹[(y_t − H(g_t) − k[t]) mod 82] must be X of a letter.
k stream: k ≡ 0, or k[t] = code point of KW[t mod |KW|] mod 82 for each of the eight W709 keywords (NFC
uppercase): 9 streams.

**Literal arm (768 settings).** 12 traces × EN27/FI30 × X = keyed index j or floor(82j/A) × 8 keywords ×
k ∈ {0, same keyword}. H(g) = code point of KW[slot of g in B mod |KW|] mod 82. Keyed order = W720's (distinct
in-alphabet keyword letters first, then the rest in alphabet order, space last). Decode every panel, record the
first illegal wire position, read every complete panel. An independent forward replay (jump-ahead rows, physical
deletion) re-encrypts every legal prefix and checks that the observed glyph at the first illegal position is not
among the legal outputs.

**Decision arm (108 cells = 12 traces × 9 k streams).** H arbitrary (any value per predecessor, so any nonperiodic
feedback table), X any injective naming onto ANY set S of at most A columns (holes, any order). For predecessor g
and shift h let U_g(h) = {P[t]⁻¹[(y − k[t] − h) mod 82] over all events (t, y) with predecessor g}. The cell is
feasible for A ⇔ some choice of one h per predecessor gives |∪_g U_g(h_g)| ≤ A (necessary and sufficient: take S
= that union and name its columns arbitrarily). No translation pinning (k fixed and P[t] varies with t, so a
common shift of H is not a symmetry). A = 37 first; a verified REJECT at 37 is inherited by 30 and 27; otherwise
30 and 27 are tested too.
- Implementation 1: W716 `search_B` (complement masks, layered breadth-first intersection, merging, dominance),
  predecessor families passed in descending order of their smallest option size; option masks built from the
  inverse rows P⁻¹. Cap 2,000,000 extensions per cell.
- Implementation 2 (independent): depth-first search on the current union U; supersets removed within each
  family; branch on the unsatisfied family with the fewest options that still fit (ties: larger smallest
  growth), options in increasing growth; failed unions memoized (exact, since the state is U alone); option masks
  built independently by forward lookup (column c with (J[t][c] + h + k[t]) mod 82 = physical SD index, J =
  jump-ahead rows). Cap 2,000,000 nodes per cell. Every cell's two mask tables must be identical.
- A REJECT counts only when both implementations reject without a cap; any disagreement stops the run for
  debugging. A cap is UNKNOWN. A FEASIBLE needs a witness from implementation 2 replayed forward on all nine
  panels (exact re-encryption incl. frames); then report only what it forces (union size, columns, number of
  predecessors with a unique shift), no text. 25 CPU minutes per traversal over all cells.

**Controls (run before the eyes, Python Random(761)).**
1. Tiny exhaustive: ring sizes 5–8, random permutations, 2–5 families; minimum union by W716 `brute_min_union`
   versus both implementations at every A.
2. Planted positives: per trace × EN27/FI30 × k ∈ {0, one keyword, cycling}: Kalevala excerpts at the Eye payload
   lengths with the shared openings and the five W735 runs copied, a random scattered S of A columns (holes), a
   random naming, a random nonperiodic H; must be FEASIBLE at A (and 37) in both implementations, witness replayed.
3. Negatives: the same texts encoded with W746's order (y = P[t][(X(x)+H(g)+k[t]) mod 82]), W761 plants decoded
   with the opposite orientation, and with a wrong k stream: expected REJECT at 37 (not a theorem; reported).
4. Order matters: W761 plants with a consecutive palette under W746's local test (one free shift per (g, t)
   group must place each group in one translate of the palette): count failures; W746-order plants under W761.
5. Null (random decks): the Eye glyphs with the 74 head cards of B shuffled (c0 slots kept, W721
   `random_head_decks`, seeds 761xxx), matched P and k; the null size is fixed after synthetic timing and before
   the Eye run (recorded below).

**Amendment (about 17:40 UTC, after synthetic timing, before any Eye computation).** (i) W716 `search_B` as
implementation 1 hit the 2,000,000 cap on synthetic negatives at A = 37: it re-sorts families by option count, so
small families go first and its layers explode. It is kept only in the tiny exhaustive control. Implementation 1 is
now the same kind of search written with numpy two-word bitsets: families in a FIXED order (descending smallest
option size), layered breadth-first union, identical unions merged, a partial union that already contains an option
of the next family passed on unchanged (exact dominance); nodes = unions kept, cap 2,000,000. (ii) Implementation 2
is the depth-first search specified above, compiled (`dfs761.cpp`, clang++ -O2, local toolchain) because the Python
version needed ~90 s per synthetic negative; it builds its own masks by forward lookup from the jump-ahead rows and
the physical SD events. The Python version is kept as a fourth check in the tiny control. (iii) Null size fixed: 10
random head decks per (trace, k stream) cell = 1,080 decisions at A = 37, both implementations. (iv) The
note's first timestamp should read 17:33 UTC (written then; the 17:40 was a forward estimate).

**Amendment 2 (about 17:46 UTC, still before any Eye computation; the Eye run started 17:46:34 UTC).** The first full control run left implementation 2
capped on 5 of 72 synthetic negatives. Added an exact pairwise look-ahead to it (among the 6 unsatisfied families
with fewest fitting options, every pair must have two fitting options whose joint union is ≤ A; a necessary
condition, so no solution is lost); rerun: 1 of 72 capped, all positives still found. Because a negative now costs
implementation 2 up to ~25 s, the null is reduced to 10 random head decks per trace at k = 0 plus 1 per (trace,
keyword) = 216 decisions at A = 37, both implementations, seeds as above. Second pass, fixed now: if implementation 2
caps on an Eye cell where implementation 1 rejected, rerun implementation 2 on only the families implementation 1's
proof used (a rejection of a subset of predecessors closes the whole cell), same cap; still capped = UNKNOWN.

**Resync diagnostic (synthetic only; it actually ran at about 17:39 UTC, before the Eye run).** Kalevala excerpts encoded twice with one letter changed at a
random clock t0 (5..60), same S, X, H, trace and k = 0: fork length = number of glyphs from t0 until the two
outputs agree again (they then agree for good, as the state is only the previous glyph and the clock). Random H
and keyword H separately; report median, share ≤ 4, share not rejoined within the panel; the eyes' forks last
4, 4, 4 and 1 glyphs (W744, W758).

**Success / failure rule.** Literal: readable = sustained English or Finnish in one common setting with all nine
panels complete and independently re-encrypted. Decision: all 108 cells verified REJECT at 37 ⇒ NOTHING for this
family (every predecessor table, every scattered alphabet up to 37 letters, these 9 k streams, these 12 traces).
A verified FEASIBLE cell is compatibility only; it is compared with the random-deck null and reported with what
it forces. Capped cells stay UNKNOWN.

## What was run
Local Windows machine, Python 3.12 + NumPy 2.5, clang++ 21 (already installed; nothing installed). Scripts in
`scripts/work/W761/` (copies of the needed origin/main inputs and W709/W716/W720/W721/W735/W746 scripts in a private
work folder; input SHA-256s in `eyes.json` match origin/main). At most two heavy processes at once; all of my
processes had exited at the end (checked).
- `controls.py` (synthetic only, 4 min wall): 2,617 tiny exhaustive comparisons (rings 5–8; W716 `brute_min_union`
  vs W716 `search_B`, the numpy search, the C++ search and the Python depth-first search: all agree, 522 infeasible,
  2,095 feasible); 24 planted packets (12 traces × EN27/FI30, k cycling through none and the 8 keywords, Random(761)),
  each checked at its true size and at 37, plus three negatives each and the W746 cross-check.
- `resync.py` (synthetic only): 1,200 one-letter-change pairs (12 traces × 2 languages × random/keyword shift table ×
  25), excerpt length 110, change at clock 5..60, Random(7610).
- `eyes.py` (6.7 min wall): literal arm then decision arm, 108 cells, A = 37 first. `null.py 10` (18 min wall): 216
  random-deck decisions. `margin.py` (context only, after the decision; 10 min wall).
- Implementation 1 = numpy layered union search on inverse-row masks; implementation 2 = `dfs761.cpp` (built with
  `clang++ -O2 -std=c++17 -D_CRT_SECURE_NO_WARNINGS dfs761.cpp -o dfs761.exe`, path via `W761_DFS` or the work-folder
  default) on its own forward-lookup masks from the physical SD events. Every Eye cell's two mask tables were also
  compared directly (identical).

## Results
**Literal arm (768 settings).** 6,912 panel decodes, no complete panel. Legal payload-prefix lengths 0–7 occurred
4,788 / 1,416 / 468 / 161 / 48 / 17 / 6 / 8 times. Longest (7): s9/c1/W with SALAKIELI, k = 0, both languages, keyed
order: E1/W1/E2 read DI, W2/W3 DIZDR, the others DIZDRBP in both alphabets (gibberish). Every legal prefix re-encrypts exactly by the forward replay
and every first illegal glyph is outside the legal outputs. Nothing to read. `literal_first_illegal` in `eyes.json`.

**Decision arm (108 cells).** 108/108 REJECT at A = 37 by both implementations, no cap, no second pass needed, no
disagreement; so every cell is also impossible at 30 and 27. Implementation 1 rejects after the 5 (70 cells) or 6
(38 cells) predecessor families with the largest smallest-option, 34,790–161,111 kept unions, ≤ 0.41 s per cell;
implementation 2 uses 6,909–521,340 nodes, ≤ 16.3 s per cell. Each trace has 83 predecessor families over 1,027 (c1)
or 1,009 (c3) events; the busiest predecessor has 19 distinct (clock, rank) visits. Example (s82/c1/W, k = 0): the
previous glyphs 47, 5, 11, 13 and 26 (19, 17, 16, 18 and 19 visits) cannot be shifted into any common set of 37
columns; those five alone need 38. In s9/c3/I the five are 26, 13, 47, 54, 60, again needing 38. Since a rejected
subset closes the whole cell, the remaining 78 predecessors are not even needed for the proof.

**Controls.**
- Planted positives (true rule, scattered alphabet with holes, random nonperiodic shift table, copied openings and
  the five runs): 24/24 FEASIBLE at the true size in both implementations, every witness re-encrypting all nine
  panels exactly. At 37 the C++ search finds them all (≤ 256 nodes); the layered search caps on 9/24 (it keeps
  supersets in late layers; expected for positives, not used for Eye positives since none arose).
- Negatives at 37: wrong shuffle direction 23/24 REJECT in both (1 capped in implementation 2 = UNKNOWN), wrong key
  stream 24/24, W746-order plants (shift before the shuffle) 24/24. Implementation 1 rejects them at depth 4–7, the
  same depth range as the eyes (5–6).
- Order matters: the 24 W761-order plants re-made with a consecutive alphabet fail W746's local test in 6–22 of
  871–898 (predecessor, clock) groups each, while W746-order plants pass it (asserted); W746-order plants fail the
  W761 decision. So moving the shift outside the shuffle genuinely changes which texts fit.
- Random decks (74 head cards shuffled, c0 slots kept; 10 per trace at k = 0 and 1 per trace and keyword): 216/216
  REJECT in both implementations, at depth 5 (148) or 6 (68), the same as the eyes. The rejection is generic for
  this rule, not a property of D.

**Resync (synthetic).** Random shift table: 23/600 forks (3.8%) rejoin within 4 glyphs, 62/600 within 10, median 57
glyphs, 240/600 (40%) not rejoined before the excerpt ended (EN 17 and FI 6 within 4). Keyword shift table (code
points, so many previous glyphs share a shift): 212/600 (35%) within 4, median 7, all rejoin. The eyes' four forks
last 4, 4, 4 and 1 glyphs. The reason: after a change the two copies have different previous glyphs, so unless the
two shifts happen to be equal the ranks differ and the outputs re-agree only by a ~1/82 coincidence per glyph. The
running key cancels between two copies at the same clock, so this holds for ANY running key, including free ones.

**Margin (context only, not part of the rule).** Smallest number of columns that fits, k = 0: the eyes are proved
impossible at 44 columns in 4 of 12 traces and random decks in 8 of 12; every other bracket capped at 40 or 48. The
minimum union is undetermined beyond that and the eyes do not stand out.

## Limits
Finite: 12 traces (matched stops, SD reader only), running key none or one of 8 keywords, one column per letter,
alphabets up to 37 letters. A free per-position running key k[t] makes the decision a joint shift problem not
attempted here (the resync diagnostic covers it only probabilistically: a random shift table resyncs too slowly).
The decision is exact for its family; caps did not occur on the eyes. Implementation 1 differs from the specified
W716 search (amendment, made before the Eye run, with the reason). Literal readings depend on the keyword-to-shift
convention (code point of the keyword letter at the predecessor's deck slot). No fitted recovery, no gate run, no
text. Statements about the resync are synthetic rates under random tables, not probabilities about the eyes.

## Next
- Free running key with this order (y = P[t][X(x)] + H(g) + k[t], k arbitrary per clock): one shift per (glyph,
  clock) group, then the same union decision with a difference network for H − k; about 60–90 minutes.
- The same order with the batch header's moving-deck readers (M, U0/U1, c1/c3) instead of stable deletion: same
  union decision with the reader's rank, both implementations reused; about 45 minutes. (Restricting H to few
  distinct values, which would resync faster, needs no new run: it is a special case of the arbitrary H rejected
  here.)

WORK_SUMMARY id=W761 verdict=NOTHING readable=no gate=none eye_data=yes minutes=47
