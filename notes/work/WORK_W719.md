# W719 — Can any homophone book satisfy the rotating copy choices? (Claude Opus agent, claude-opus-5-5, 11:31–12:03 UTC)

## Result
- Tested whether ANY 82-entry homophone book (any number of letters, any pool sizes, any layout) can work in W709's
  book-index branch: keyword plus previous book index turns the book, the deck minus the previous glyph is the list,
  and the copy is chosen by the generator's next draw or by the keyword. In this branch every symbol fixes the arc
  [a, b) and the draw without knowing the book, so each symbol says "the pool of entry b has exactly f(m) members in
  this arc if it has m members". 80 cells (D9/D/D-singleton, c1/c3, 8 keywords, both selectors), all nine panels.
- **No book works, in any cell.** In every cell 57-82 of the 82 book entries can only be one-copy letters, and the
  proved lower bound on the number of letters is 80-82, so every book with 79 or fewer letters is excluded (far below
  that, 37/30/27). The bound is certified twice (forced single-copy entries plus a clique) and re-proved by a separate
  checker with its own arithmetic; no caps were hit, nothing is UNKNOWN.
- The test works: on 160 planted English/Finnish encodings through W709's own encoder with random unequal books, the
  true book always survives (bound 20-26, at most the true 27/30 letters) and 316 of 320 single changed copy choices
  are caught. The eyes look like random glyph streams to it (random streams: 63-82 forced one-copy entries).
- Nothing survives, so nothing is decoded. The E1/W1 rejoin as shared plaintext is also impossible in every cell.
- Does not show anything about other feedback rules (letter rank, glyph), other list rules, other keyword sources or a
  book that changes over time.

## Test as fixed before running
Written 11:40-11:50 UTC, before any code touched the eye data. Queue spec: `notes/work/IDEA_QUEUE.md`, batch 40, W719
(and the batch 40 header). Builds on W709 (book-index branch of the keyword-rotated homophone cipher), W683 G (a fixed
copy ordinal cannot follow draws that land in different bins) and W688 (the one-draw-per-event singleton convention).
Only already published eye facts are used in the design (the deal, 66, 5, the split/rejoin positions, W679's common
start).

**Inputs.** `data/derived/messages.json` (origin/main), natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, positions from 0
(c0 = dealt card, kept outside the cipher), cross-checked value by value against the base-5 digits of
`data/derived/trigrams.csv`. Decks and stops rebuilt from S = 234899046 exactly as in W709 (`w709lib.py` copied
verbatim) and checked against `results/work/W671/deck.json`: D9 (cursor 1465118639), D (278659395), D's singleton stop
1914101305. Kalevala texts (English pg5186, Finnish pg7000, NFC uppercase, runs outside the alphabet -> one space) for
plants only.

**Cipher family (W709's book-index branch, book unknown).** An 82-entry book assigns each index e in Z_82 to a letter;
the entries of one letter form its pool. The book is arbitrary: any number of letters, any pool sizes, any layout. For
panel event t (zero-based payload clock, every panel restarting from the same state: v = 0, t = 0, cursor at the stop):
L_t = B with the previous glyph removed (stable; initially B[0] at a c1 start, 5 at a c3 start), i = index of the
observed glyph in L_t, k = k[t mod len] = NFC-uppercase code point mod 82 of the keyword, a = (k + v) mod 82,
b = (a + i) mod 82, then v <- b. The letter is book[b]. Its copies in rotated order are the pool members e in forward
order from a, so the copy actually emitted has ordinal |P ∩ [a, b)| (forward half-open arc; a = b is empty), where P
is b's pool. Selector `draw`: the ordinal must equal R(m) = floor(((m-1)s + floor(p/2))/p) with m = |P| and s the
cursor after one Park-Miller step per event (one draw per event even for m = 1). Selector `key`: ordinal = k mod m.
Because v <- b, the arcs [a_t, b_t) and the cursor states are fixed by the glyphs and keyword alone, independent of the
book. So each event is the exact constraint |P(b_t) ∩ [a_t, b_t)| = f_t(|P(b_t)|) on the unknown partition.

**Cells (80, all run).** Draw: B/stop in {D9/1465118639, D/278659395, D/1914101305} x start {c1, c3} x 8 keywords = 48.
Key: B in {D9, D} x start x 8 keywords = 32 (D's two stops alias). Keywords: NOITA, SAMPO, LUMIKKI, SALAKIELI,
KIRJOKANSI, TAIVAANNUPPI, KORTITRIIMUJA, EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE. The language does not enter the constraints;
it only sets the letter count A tested: 27 (EN27), 30 (FI30), 37 (generous).

**Method (necessary conditions only, no partition fitted).**
1. Single entries. For each visited entry e and each m = 2..82: all arcs ending at e are nested; feasible iff, sorting
   by arc length l in 0..81 with the virtual points (0, 0) and (81, m-1), equal lengths have equal counts and each
   successive count difference lies in [0, length difference] (capacity). e is a forced singleton if no m >= 2 works.
2. Pairs. For two visited entries and each m where both are singly feasible: is there a set P, |P| = m, containing
   both, meeting both entries' complete constraints? Primary: integer prefix sums S[0..82], S[0] = 0, S[82] = m,
   steps 0/1, forced step 1 at both entries; arc [a, b) gives S[b] - S[a] = c (a < b) or S[b] - S[a] = c - m (a > b,
   wrapping arc split by the fixed total); feasibility by negative-cycle detection (Bellman-Ford, batched). A pair
   incompatible at every m is an edge. Forced singletons are adjacent to every other visited entry.
3. Lower bound on the number of pools: forced singletons plus a clique (greedy, several orders) on the rest; if a
   cell's bound does not already exceed 37, test colorability at 37, 30, 27 with DSATUR branch and bound, capped at
   2,000,000 branches per cell (cap = UNKNOWN). A proved bound > A excludes every book with at most A letters (pools)
   in that cell. A coloring alone is inconclusive (pairwise relaxation).
4. Independent verification. Every pair decision (every pair, every m checked) is recomputed by a second method:
   rotate the first entry to 0, fix h = number of pool members in the arc from the first entry up to the second, which
   splits all constraints into two independent chains with point values, and check successive gaps
   (0 <= value step <= position step, forced steps); feasible iff some h in 1..m-1 works. Single-entry decisions are
   recomputed by brute-force-free direct chain checks with a different code path. Clique edges are rechecked by this
   second method; any coloring contradiction would be rechecked by a second (plain backtracking) colorer.

**Controls before the eye data.**
- Exhaustive tiny books: Z_n for n = 6, 7, 8 with random events from random tiny partitions (draw-like f from random
  states and key-like f), all set partitions enumerated: every valid partition must respect every edge and forced
  singleton, its pool count must be >= the bound, and every pair decision must equal a brute-force search over all
  m-subsets containing the pair.
- Planted bilingual encodings through W709's own encoder (`w709lib.encode`, book feedback): random 82-entry books with
  unequal letter counts (Kalevala largest-remainder counts, positions randomly permuted, plus books with several
  one-copy letters), English EN27 and Finnish FI30 Kalevala excerpts at the nine eye lengths, all 80 cells' settings.
  Pass: no true same-pool pair is an edge, no true multi-copy entry is a forced singleton, and the bound is <= the true
  number of letters. Wrap (arcs crossing 81) and singleton events are counted. Changed-ordinal faults (one glyph
  replaced by another copy of the same letter) are injected and the fraction flagged against the true book reported
  (descriptive power only).
- Null for power, descriptive: random glyph sequences with no doubles at the eye lengths, same cells.

**Decision rule (fixed now).** In each cell: EXCLUDED at A if the certified bound > A; otherwise SURVIVES-PAIRWISE at A
(inconclusive), or UNKNOWN if a cap is hit. Overall verdict NOTHING if every cell is excluded at 37 (and so at 30, 27);
if any cell survives, report its surviving constraints (pairs, sizes) honestly and decode only what the constraints
force (a unique partition would be needed for letters), with exact re-encryption of anything decoded.

**Secondary, conditional (E1/W1 rejoin).** W709 showed that in this branch E1 and W1 never share a state during their
shared c37..c49. If, nevertheless, those 13 shared glyphs carry the same plaintext letters in both panels, the entries
b_E(t) and b_W(t) must be in one pool for t = c37..c49: must-link pairs. Per cell, report whether any must-link pair is
an edge or touches a forced singleton (then that premise is impossible for every book). c29..c32 as a sensitivity.

## What was run
Python 3.12 + numpy 2.5 on Windows, in `C:\Users\Vycto\eyeopus\W719`; scripts now in `scripts/work/W719/`
(`w719lib.py` events, nested-arc single test, batched Bellman-Ford pair test with witness extraction, gap-chain
verifier, clique and DSATUR colouring; `controls.py` tiny/plants/null; `eyerun.py`; `check.py` standalone checker that
imports nothing from the other files; `check_selftest.py`; `prefix.py`). `w719lib` imports W709's `w709lib.py` (decks,
keys, encoder, decoder) from `scripts/work/W709/`. Order and times (UTC): tiny exhaustive controls 11:37 (25 s),
planted controls 11:41-11:51 (two processes), checker self-test, then the eye run 11:51 (4 s) together with the null,
then the independent checker (3 s) and the descriptive prefix scan. Outputs in `results/work/W719/`; regenerate with
`python -I scripts/work/W719/<script>` (`W719_OUT=<dir>` sets the output folder; `check.py` takes
`results/work/W719/eye_cells.json data/derived/messages.json data/derived/trigrams.csv`).

**Controls (all passed before the eye run).**
- Tiny exhaustive (`controls_tiny.json`): 1,818 cases on Z_6, Z_7, Z_8 (draw-like and key-like selectors; planted,
  random and mixed events). 66,394 single and 176,456 pair decisions equal brute force over all subsets; all 50,312
  valid set partitions respect every edge and forced single-copy entry and use at least the bound (the bound equals the
  true minimum in 1,335 cases). The checker's own certificates agree with brute force on 26,479 single and 71,032 pair
  decisions (`check_selftest.py`).
- Planted (`controls_plants.json`): all 80 cells x EN27 and FI30, 160 random books (Kalevala-weighted counts with shuffled
  positions, or unequal random counts with 4-9 one-copy letters), Kalevala excerpts at the nine eye payload lengths,
  encoded by `w709lib.encode` (my fault-capable encoder reproduces it exactly). The event b's spell the plaintext
  through the true book in every panel. 81,054 wrapping arcs and 27,794 one-copy events exercised. Every primary
  decision was re-verified by the gap-chain method and every feasible one by a direct count of the Bellman-Ford witness
  pool. Result: zero violations; the true book is never cut (forced one-copy entries 0-5 for weighted books, 3-11 for
  books with one-copy letters, all of them true singletons), bound 20-26 <= true letters, colourable at 27/30/37.
  Changed copy choice (2 per book): 316/320 flagged against the true book.
- Random glyph streams (`controls_null.json`, 2 per cell, no doubles, eye lengths): forced one-copy entries 63-82,
  bound 82 in all 160; all excluded at 37. Descriptive only.

## Results
**Eyes, all 80 cells (`eye_cells.json`; 1,027 events at c1, 1,009 at c3; 894-917 distinct constraints; all 82 entries
visited in every cell).**

| | value |
|---|---|
| cells excluded at 37 / 30 / 27 letters | 80 / 80 / 80 (all by forced one-copy entries plus clique, no colouring needed) |
| forced one-copy entries per cell | 57-82 (median 79); draw selector 74-82, key selector 57-82 |
| certified lower bound on letters | 80-82 (82 in 75 cells; 81 in 4; 80 in D/single/c3/LUMIKKI/draw) |
| pairs that could share a pool, all cells | 6 pairs (each at one to three sizes); no pool larger than 2 survives the pairwise test |
| pair decisions run / agreeing between methods | 1,323 / 1,323 (plus witness pools re-counted directly) |
| independent checker (`check.py`) | all 80 bounds re-proved: every forced entry at every m = 2..82, every clique edge at every m |
| weakest cell | D9/key/c3/LUMIKKI: 57 forced + clique of 24 among the other 25 entries = bound 81 |

Already the forced one-copy entries alone exceed 37 in every cell (minimum 57), so no pair reasoning is needed for the
exclusion. Descriptive (`prefix.json`, post hoc): truncating every panel to its first T events, more than 37 entries are
already forced one-copy at T = 38-76 (median 46); more than 27 at T = 30-64. E1 alone forces only 0-14, so the
exclusion uses several panels together (it is the common book that fails).

**E1/W1 rejoin as shared plaintext (secondary, conditional).** For c37..c49 all 13 x 80 must-link pairs are impossible
(1,036 touch a forced one-copy entry, 4 are proved incompatible pairs); likewise all 4 x 80 at c29..c32 (317 forced,
3 edges). So in this branch the rejoin cannot be the same letters for any book, adding to W709's state argument.

No book survives, so there is nothing forced to decode and nothing to read; no re-encryption claim arises.

## Limits
- Scope: W709's book-index branch only (v <- unshifted book index), list = B minus the previous glyph (stable), c0
  outside, the 8 keywords as cyclic code points mod 82, one draw per event (W688 convention) or key mod m, cursor reset
  per panel at the three stops, c1 or c3 start. Inside that scope the exclusion is universal over books.
- Not covered: rank or glyph feedback (W709's other branch, where arcs depend on the book), other list or pairing
  rules, books that change over time, more or fewer draws per event, keywords not in the list or fitted to the eyes.
- The pairwise test is a relaxation; here it was not needed beyond single entries. The null and prefix numbers are
  descriptive, not p-values. No fitted recovery, no gate claim. Not stopped at the usage cap (11% at the last check).

## Next
1. Same exact test for W709's rank-feedback branch: there the arcs depend on the book, but for a fixed letter count
   the turn is a + rank(letter); a SAT/CP formulation over (book, rank map) with the same certificate checks could
   settle it for all books (about 90 minutes).
2. Drop the keyword: treat k[t] as a free per-clock key shared by all panels (W679's common start); in the book-index
   branch the arcs then shift by unknown amounts, but the nine panels at each clock share them, giving a joint
   per-clock test (about 60 minutes).

WORK_SUMMARY id=W719 verdict=NOTHING readable=no gate=none eye_data=yes minutes=32
