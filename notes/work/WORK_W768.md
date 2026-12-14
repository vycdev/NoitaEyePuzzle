# W768 — Do the nine panels fit one alphabet width at every clock? (Claude Opus agent, claude-opus-5-5, 18:51–19:12 UTC)

## Result
Tested the simplest "clock-only" cipher on the deal: every panel adds the same key digit at the same clock to a
letter number from a block of A = 27, 30 or 37 ranks (any key, from any source; optionally scaled by a unit), read as
stable-deletion ranks, slot numbers or moving-deck ranks of D and D9 (2,424 nominal / 1,046 distinct settings).
If that were the cipher, at every clock the nine panels' ranks would fit in one window of A ranks.
**NOTHING: no setting comes close.** The best setting still breaks at 98 of 136 clocks, and every setting breaks
within the first 9 clocks, inside the shared openings (c3–c10). 19,998 shuffled-head decks and 99 relabelled
packets fail the same way (none fits, even allowing two bad clocks; the eyes sit at the null median).
This closes additive clock-only keys on these readers for any key; it says nothing about per-clock tables that are not
additive (W765 counts those), homophones, scattered alphabets, or keys that also depend on the text or glyphs.

## Test as fixed before running
Written 18:58 UTC, before any arc statistic was computed on the eyes. Queue item W768 (batch 47, Claude Opus
ranking job, commit ee1df993b), Tier 1 structural test. Only Eye facts looked at so far: panel lengths
(99, 103, 118, 102, 137, 124, 119, 120, 114 including c0) and the published opening tree (all nine share c1..c2 =
66, 5; E1/W1/E2 share c1..c24; W2/E3/W3/E4/W4/E5 share c1..c5; E3/E4/W4/E5 c1..c9; E4/W4/E5 c1..c20). No key is
fitted, no text is inferred, no gate.

**Family.** Every panel at payload clock t prints the glyph whose reader rank is y = a·L(x) + k[t] (mod m), where x is
the plaintext letter, L the letter map, a a unit mod m and k[t] ANY key digit shared by all panels at clock t (any
source: generator, running key, schedule). Then at each clock the distinct values a⁻¹·y of all panels lie in one
translate of the palette L(alphabet). The key never enters, so no keystream is needed.

**Readers (rank sequences per panel, reset per panel, c0 external, aligned by raw c).** All decks replayed from
identity with S = 234899046 by the rounding shuffle and checked (D9 after 9 swaps at 1465118639, D after 82 at
278659395, D[74:] = D9[74:] = the nine first symbols). Rank code: `scripts/work/W721/w721lib.py` (y_sd, y_machine),
replayed independently by explicit list deletion / explicit physical deck operations in my own code.
- SD (stable deletion) on D and D9, frames c1 (first predecessor B[0]) and c3 (first predecessor 5); mod 82.
  Known alias: the two frames give the same ranks from c3 on, and c1, c2 are equal in all nine panels.
- Slot index of the glyph in D and D9 (static), mod 83. Frames c1/c3 alias the same way.
- M (W701 moving deck) U0 and U1, on D and D9, frames F3 (= c1, B untouched) and F2 (= c3, 5 swapped to the top); mod
  82. A top read (r = 0) is counted as an exceptional clock and ends that panel.
- Raw glyph values (mod 83) as a control reader (deck-free).

**Letter maps and palettes.** Alphabet widths A ∈ {27, 30, 37}. Map j: palette {0..A−1}. Map spread: floor(82j/A) for
the mod-82 readers (header), floor(83j/A) for the mod-83 readers. Under minimisation over units these reduce exactly
(W746 Follow-up 2): for gcd(A, m) = 1 the spread palette is a unit image of {0..A−1}, so it aliases map j; for A = 30
mod 82 the spread palette is the full preimage of a unit image of {0..14} mod 41, so it is tested exactly as an arc of
length 15 mod 41 after reducing ranks mod 41. As a side check only, the literal floor(82j/A) palettes inside Z/83 for
the slot/raw readers are tested on the eyes by direct translate enumeration over all 82 units.

**Statistic.** For a reader, a unit u (up to sign) and a palette of covering length A on Z/m: at each clock with at
least one panel present, take the distinct values u·y mod m; covering length = m + 1 − (largest cyclic gap)
(one point: 1). The clock is exceptional if covering length > A. E(reader, u, A) = number of exceptional clocks.
Payload clocks start at c1 (or c3 for c3/F2 frames); every raw c up to the longest panel counts.
Also reported (descriptive): the fitted prefix (clocks before the first exception), and W* = min over u of the
maximum covering length over all clocks.

**Menu.** Units up to sign: 20 mod 82, 41 mod 83, 20 mod 41. Reader cells: SD 4 (2 distinct), slot 4 (2 distinct),
M 8, raw 1 (control). Per mod-82 reader: map j 3 A × 20 units + spread (27, 37 alias; 30 → 20 mod-41 units) = 120
nominal / 80 distinct settings. Per mod-83 reader: 2 maps × 3 A × 41 = 246 nominal / 123 distinct.
Total: 12 × 120 + 4 × 246 = 2,424 nominal settings, 1,046 distinct (excluding the raw control, 123 more).

**Nulls (as the batch 47 header).** (1) 9,999 head-permuted decks per base deck: D[0:74] (resp. D9[0:74]) replaced by a
uniform permutation of the same cards, D[74:83] fixed, eyes unchanged, every deck-dependent reader recomputed.
Python Random(768001) for D, (768002) for D9. (2) 99 relabelled packets (Random(768003)): one uniform bijection of the
83 glyph values applied to every glyph from c1 on, c0 kept, read with the real D and D9. Menu correction: for each
packet the minimum of E over the whole menu (and per A); a setting "fits" at E = 0 (main) or E ≤ 2 (sensitivity).

**Positive controls.** 50 bilingual nine-panel plants per reader family (25 EN27 at A = 27, 25 FI30 at A = 30;
alternating map j / spread), Random(768004). Nine Kalevala passages (W758F cleaning) with the eyes' body lengths,
sharing text exactly along the opening tree above and the copy runs E1/W1 c29–32, c37–49 and E4/E5 c25–27, c29–31,
c38–40; random unit a and uniform per-clock key; encoded through the inverse reader with the eyes' c0 (and 66, 5 at c3
frames). Each plant must give E = 0 at its true unit and A (checked both by the arc code and by direct translate
enumeration of its true palette), and must give E > 2 for every unit when read with a wrong reader (other deck, or
other reader kind). Every eye E value is recomputed by independent translate enumeration; for nulls, the first 200
packets of each kind are recomputed the same way. Any disagreement invalidates the run.

**Decision (fixed by the item).** SIGNAL candidate if some setting fits every clock (E = 0) while at most 1% of null
decks (menu-corrected: any setting of the same reader cell fits) and no relabelled packet do. NOTHING if no setting
has E ≤ 2. Otherwise UNCLEAR, listing the exceptional clocks. If something survives, report exactly what it forces
(the per-clock arcs) and decode only that; no fitted recovery.

**Fork length on plants (header's edit model).** W758F's Kalevala edit model (20-letter burn-in, edit of k = 1..4
letters at offset 20, shared continuation, 40-offset window, X_Q as defined there), 2,000 trials per (reader, language,
k), Random(768005): readers slot-D, SD-D c1, M-U0-D F3, M-U1-D F3; EN27 at A = 27 and FI30 at A = 30, random unit and
uniform per-clock key shared by both passages. Report median X_4 and the share with X_4 ≤ 4. Predicted: slot X_4 = k;
SD k, or k+1 (occasionally more) when predecessors straddle; M readers no exact return (deck states stay apart).

Caps: at most two CPU processes; none expected to exceed minutes. Hard stop 2.5 h. No capped cells are expected; any
would be UNKNOWN.

**Amendments made after the first control run and before the eye run (18:59 UTC).** (1) Bug fix: a moving-deck
reader that dies on a top read counted as one exceptional clock, so a reader unable to read c1 at all (c1 = B[0])
"fitted" with E = 1. Now every clock at which a dead panel would still be present is exceptional. (2) The
wrong-reader control was too strict because two reader pairs are near-aliases, not independent tests: M frames F2 and
F3 on the same deck and U start from decks that differ in the slots of only two cards, and SD rank = slot rank − 1 when
the predecessor sits earlier in the deck, so the two differ by 0 or 1 (times the unit). With a small unit and A = 37
a slot plant can fit SD on the same deck. These pairs are reported separately; the strict wrong-reader requirement
applies to all other readers. The fit rule, menu, nulls and decision were not changed.

## What was run
All runs on Windows, Python 3 + numpy, at most two processes at once; no caps reached; no child processes remain.
- `checks.py` (before the eye run): all 17 reader cells replayed against `scripts/work/W721/w721lib.py` (SD, M) or
  explicit `list.index` (slot) on the eyes and on 20 head-permuted decks per base deck (357/357 agree); the moving-deck
  reader is re-implemented with an offset-rotated tail. The vectorised arc test agrees with direct translate
  enumeration in 91,200 random small packets (moduli 82, 83, 41; widths 13–37; both signs of every unit).
  450 planted nine-panel packets (50 per reader family incl. raw; EN27 at A = 27, FI30 at A = 30, alternating j/spread
  maps): 450/450 give E = 0 at the true unit and palette (arc code and literal-palette enumeration); every
  non-alias wrong reader gives E ≥ 29. Near-alias fits (E ≤ 2): M frame F2↔F3 on the same deck in 18/200 M plants,
  SD↔slot on the same deck in 1/100 slot plants. Our own SD encoder matches w721lib's on all SD plants.
- `eye.py`: all 17 cells × 4 tests × every unit (1,575 unit/test cells), each E also recomputed by translate
  enumeration (all agree). Side check: the literal floor(82j/A) palettes inside Z/83 for slot/raw, all 82 units.
- `null.py D`, `null.py D9` (9,999 head-permuted decks each, seeds 768001/768002) and `null.py relabel` (99 packets,
  seed 768003; all reader cells with the real decks). For the first 200 packets of each deck null and all 99
  relabelled packets, the min-E unit and two random units per test were recomputed by translate enumeration (52,300
  unit/test cells, all agree). `analyze.py` writes `summary.json`. The per-packet arrays (`null_*_raw.npz`) are
  binary and not committed; `python null.py D|D9|relabel` regenerates them exactly (about 4 minutes each).
- `fork.py`: header edit model, 2,000 trials per reader × language × k (64,000 pairs), seed 768005; every
  trial's shared 20-letter burn-in is checked to print identical glyphs; 1,280 round trips through the readers.

## Results
**Eyes (E = clocks whose ranks do not fit one window, minimised over units; 134–136 clocks per cell).**

| reader cell | A=27 | A=30 | A=37 | A=30 spread (mod 41, width 15) | longest fitted start | W* |
|---|---|---|---|---|---|---|
| SD on D (c1 / c3) | 110 | 108 | 98 | 108 | 9 / 7 clocks | 66 (34 mod 41) |
| SD on D9 | 109 | 107 | 101 | 111 | 9 / 7 | 66 (34) |
| slot in D | 111 | 108 | 99 | – | 8 / 6 | 67 |
| slot in D9 | 109 | 108 | 100 | – | 8 / 6 | 67 |
| M on D (F3U0, F3U1, F2U0, F2U1) | 110–112 | 108–110 | 99–103 | 108–109 | ≤ 8 | 65–67 (33–34) |
| M on D9 (same four) | 109–110 | 105–108 | 100–102 | 109–110 | ≤ 7 | 66 (33–34) |
| raw glyph values (control) | 110 | 107 | 100 | – | 7 | 66 |

The "longest fitted start" counts clocks from c1 (c1, c2 always fit) or c3. For every cell the best unit's first bad
clock is between c3 and c10, where only 2–5 opening groups are distinct. W* is the narrowest window that would fit
every clock under the best unit: 65–67 ranks (33–34 mod 41), so every window up to 64 ranks (and every even-A spread
palette up to A = 64) fails at least one clock on every reader. Literal floor(82j/A) palettes in Z/83 (side check): best E = 109–111 / 96–99 / 79–85 for
A = 27 / 30 / 37. No setting has E ≤ 2, so by the fixed rule the verdict is **NOTHING**; no exceptional-clock list is
needed and nothing is forced or decoded.

**Against the nulls (menu-corrected: minimum E over all settings of a packet).**

| null | packets | E = 0 | E ≤ 2 | null min E (median, range) | eyes | P(null ≤ eyes) | longest start eyes / null median / max |
|---|---|---|---|---|---|---|---|
| D head permuted | 9,999 | 0 | 0 | 99 (90–102) | 98 | 0.47 | 9 / 9 / 14 |
| D9 head permuted | 9,999 | 0 | 0 | 99 (91–102) | 100 | 0.96 | 9 / 9 / 15 |
| relabelled glyphs | 99 | 0 | 0 | 98 (95–100) | 98 | 0.64 | 9 / 9 / 11 |

Per cell and width (123 comparisons) the smallest P(null ≤ eyes) is 0.013 (M D9 F3U1, A = 30, eyes 105 against
null median 109), not significant after the 123-way menu. The test is not deal-specific: random heads and random
labels fail exactly like the eyes.

**Fork length on planted text (2,000 trials per cell; X_4 as in W758F; same numbers for EN27 and FI30 within 2%).**

| reader | k=1 | k=2 | k=3 | k=4 | notes |
|---|---|---|---|---|---|
| slot in D | X_4 = 1 always | 2 | 3 | 4 | returns exactly; but 51–54% of 60-glyph pairs print an adjacent double (eyes: none) |
| SD on D | median 1; = k 66% | 2; 65–68% | 3; 66–67% | 4; ≤ 4 in 66% | otherwise k+1 (straddling predecessors), as predicted |
| M U0 on D | median 1; ≤ 4 in 95% | 2; 88% | 3; 76–77% | 4; 64–66% | the swap-to-top deck usually re-merges |
| M U1 on D | censored 100% | ≤ 4 in 1–2.4% | 1.5–1.7% | 1.3–1.5% | the rotation keeps the decks apart |

So the family would return as fast as the eyes' forks (4, 4, 4, 1) for slot, SD and U0 readers; the fork lengths do
not distinguish it. It fails on the per-clock windows instead.

## Limits
- Closes only additive clock-only keys y = a·L(x) + k[t] with L a block of A consecutive ranks or the header's spread
  map, A ∈ {27, 30, 37} (in fact any width up to 64, from W*), on these 13 distinct readers
  (SD and slot of D/D9, the four W701 moving-deck variants on D/D9, raw values). Other readers, decks or frames are
  untested.
- Not covered: non-additive per-clock tables (any injection per clock; W765's equal-rank count), homophones (several
  ranks per letter), scattered alphabets other than unit images of blocks, keys that also depend on the panel, the
  text or earlier glyphs (W746/W761 cover some), and a cipher that starts after the openings: every cell already
  fails at c3–c10, but no run was made that exempts the openings (with E ≈ 98 of ~136 clocks, a late start would not
  rescue it).
- The pre-registered wrong-reader control was amended before the eye run (near-alias reader pairs reported
  separately; top-read bug fixed); see "Test as fixed". The enumeration cross-check on nulls covers 3 units per test
  for 499 packets, not every unit of every packet.
- Same-language plants share text along the eye opening tree but are otherwise random Kalevala passages; slot plants
  were not redrawn for adjacent doubles.

## Next
1. Wait for W765 before any further clock-only work: with additive keys closed here, only non-additive per-clock
   tables remain in that family, and W765's equal-rank count is the test for them (no new cost).
2. If W765 leaves a lead: the same window test with h = 2 ranks per letter (a palette of two blocks), on the cell
   W765 flags, with the same 9,999 + 99 nulls (about 30 minutes).

WORK_SUMMARY id=W768 verdict=NOTHING readable=no gate=none eye_data=yes minutes=21
