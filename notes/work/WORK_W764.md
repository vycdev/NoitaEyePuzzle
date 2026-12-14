# W764 — Turn the spelling book by the previous printed glyph (Claude Opus agent, claude-opus-5-5, 17:37–18:33 UTC)

## Result
- Tested the queue's rule: the spelling book (82 entries split into 27, 30 or 37 letters, any copy counts, any layout)
  is turned so that copies are counted from the deck slot of the previous printed glyph, and the generator's next draw
  picks which copy is printed (rounded R or truncated F). Because the turn uses only visible glyphs, the arcs are fixed
  in advance and all arcs ending at one book entry are nested, so a shorter arc can never need more copies than a
  longer one. Checked for D and D9, frames c1 and c3, both samplers, and every one of the 2,147,483,646 Park-Miller
  start states (any warm-up): 51,539,607,504 settings.
- **No setting works.** At every start either the quick test already forces at least A of the 82 entries to be
  one-copy letters, or the exact test proves that at least 70.3 letters are needed (median about 78-80), against
  27/30/37 allowed. The matched stops are excluded already within their first 30-42 clocks. Nothing survives, so nothing is decoded.
- The test works: 80 planted English/Finnish packets keep their true book at the true start (bound 15.7-21.1), and in
  two full-orbit plants the true start is the single best of all 2^31 starts while every wrong start sampled is
  excluded (bound >= 65.6). Random decks with the eye glyphs fail exactly like D and D9 (bound >= 71.2), so the
  failure comes from the glyphs, not from the deal.
- Resync (owner request): on planted text this rule falls back into step within 4 glyphs after a one-letter change in
  only 4.9% of 1,600 trials; median 33 glyphs among those that resync, and 48% do not resync within 50+ glyphs. The
  eyes' four forks all rejoin within about 4 glyphs. So the "one shared glyph resyncs" idea is true but rarely fast.
- Does not show anything about other turn rules (keyword or letter-rank turns, counting backwards), skipped or extra
  draws, per-panel offsets, other generators or books that change over time.

## Test as fixed before running
Written 17:45-17:55 UTC, before any W764 code ran on eye glyphs (the scanner and the prototype were exercised only on
random glyph streams and planted Kalevala encodings). Queue spec: `### W764` in batch 46 of `notes/work/IDEA_QUEUE.md`
and the batch 46 header. Builds on W719 (same nested-arc single-entry test and pair/clique machinery, there with
book-index feedback; `scripts/work/W719/w719lib.py`, copied here and extended), W732 (quarter test and packed orbit
windows over the whole Park-Miller cycle) and W709 (`w709lib.py`: decks, stops, Kalevala normalisation).

**Inputs.** `data/derived/messages.json`, natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, checked value by value against the
base-5 digits of `data/derived/trigrams.csv` (`w709lib.load_wires`); c0 (the dealt card) is outside the cipher.
Decks rebuilt from S = 234899046 by W709's code and checked against `results/work/W671/deck.json`: D9 (after nine swaps,
stop 1465118639) and D (after 82 swaps, stop 278659395; singleton stop 1914101305 = one more step).

**Cipher family (book turned by the previous printed glyph).** Frame c1: the payload is c1.. and the first predecessor
is g = B[0]; frame c3: payload c3.. and g = 5 (the shared c2). For each payload event (clock t from 0, reset per panel):
y = index of the glyph x in B with g removed (stable deletion SD, 0..81), a = (original zero-based slot of g in B) mod 82,
b = (a + y) mod 82, then g <- x. The book is an unknown partition of the 82 entries Z_82 into A nonempty pools
(letters), any sizes, any layout; A = 27 (EN27), 30 (FI30) or 37 (generous). The requested letter is the pool of b;
with m = |pool| the copy ordinal is R(m) = floor(((m-1)s + floor(p/2))/p) or F(m) = floor(ms/p), s = the state after
t+1 Park-Miller steps from the panel start state sigma (one call per event, singletons included; all panels start at
the same sigma, W679). The emitted entry is the ordinal-th pool member in cyclic order from a, counting from zero, so
each event is the exact constraint |P(b) ∩ [a, b)| = ordinal(|P(b)|). Since a, y, b come from the glyphs alone, the arcs
are fixed before the book is known, and every arc ending at entry b is [b - y, b): all arcs at one entry are nested.

**Menu.** Arc cells: deck B in {D9, D} x frame {c1, c3} = 4; samplers R, F; start states: the three matched stops
(D9 @ 1465118639, D @ 278659395, D @ 1914101305) first, then every nonzero Park-Miller state sigma = 16807^k, k = 0 ..
2^31 - 3 (2,147,483,646 phases), which contains the matched stops and every warm-up. Full menu: 4 x 2 x 2,147,483,646 x
3 = 51,539,607,504 (cell, sampler, phase, A) settings; named: 3 stops x 2 frames x 2 samplers x 3 A = 36.

**Method (necessary conditions only; nothing fitted).**
1. Stage 1 (every phase, both samplers, every m >= 2). An entry is forced one-copy if two distinct visits i, j have
   y_i <= y_j, draw u_i > 3/4 and u_j < 1/4 (u = s/p): then the shorter arc needs more copies than the longer one for
   every m >= 2 under R and F (the two ordinals differ by at least one; no draw equals p/4 or 3p/4 exactly). Fq forced
   entries need Fq pools of their own, and the other entries at least one more, so Fq >= A excludes that phase for
   that A (and every smaller A). Computed for all phases with 64 consecutive phases per machine word (packed orbit
   windows) by two implementations (forward: ascending phases, orbit by g, descending-y suffix OR of low draws, ripple
   counter; reverse: descending phases, orbit by g^-1, ascending-y prefix OR of high draws, per-lane counters). The two
   histograms of Fq over all phases and the kept lists (Fq < 37) must agree exactly per cell.
2. Stage 2 (kept phases and named stops, per sampler and A). Exact nested-arc test for each visited entry and each
   m = 2 .. 83 - A: sorted points (0, 0), (y_i, ordinal_i(m)), (81, m - 1) need equal ordinals at equal y and steps
   0 <= d(ordinal) <= d(y). F_A = entries with no feasible m >= 2; bound B_A = sum over the 82 entries of 1/(largest
   feasible size) (unvisited entries 1/(83 - A)); since the number of pools equals sum_e 1/|P(e)|, B_A > A excludes
   (this implies the F_A >= A rule). Every decision rechecked by an independent rotated prefix-sum formulation; every
   stage-1 forced entry must also be stage-2 forced (soundness assert).
3. Stage 3 (only if stage 2 does not exclude): W719's pair test (integer prefix sums, Bellman-Ford; second method:
   fixed in-between count h, gap chain) with sizes capped at 83 - A and both samplers, incompatibility graph, forced +
   greedy clique > A excludes; otherwise DSATUR colourability of the rest with A - F_A colours (cap 2,000,000 branches,
   contradiction rechecked by a plain colourer). Anything surviving pairwise goes to exact cover of pools (cap
   2,000,000 branches); a cap is UNKNOWN.

**Controls (before the eye run).**
- Scanner (done, `scantest.json`): forward = reverse = scalar on every phase of the full cycles p = 8191 and samples
  of 65537 / 1000003 (1,024-phase chunks, many seams), and on real-p windows including both orbit ends.
- Tiny exhaustive: cyclic books Z_n (n = 6, 7, 8) with planted and random events, both samplers: the nested single
  test equals brute force over all subsets, and quarter-forced entries are brute-force forced.
- Planted bilingual: 80 packets (EN27 and FI30 x 4 arc cells x 2 samplers x 5 books; Kalevala-weighted counts at random
  positions, two of the five with 4-9 extra one-copy letters), nine excerpts at the eye payload lengths with the eyes'
  shared openings (E1/W1/E2 first 24, E4/W4/E5 first 20 raw positions), true start drawn at random (arbitrary
  warm-up). Pass: exact decode and ordinal check with the true book; at the true phase every forced entry is a true
  one-copy letter, B_A <= true letter count, no true same-pool pair is an edge, the true partition colours. Power:
  stage-1 Fq at 100 random wrong phases each. Two full-orbit plants (EN27/R/D/c1, FI30/F/D9/c3): the true phase must be
  kept by stage 1 and survive stages 2-3; other survivors are counted.
- Null (descriptive): the eye glyphs with 4 random decks (uniform permutations of 0..82; c1 twice, c3 twice), full
  forward orbit scan and stages 2-3 on kept phases.
- Resync (descriptive, owner request): planted text under this rule, one letter substituted at a random position;
  length of the disturbed glyph block until the two encodings agree again (after which they agree for good), per
  cell and sampler, versus the eyes' forks of about 4 glyphs (W744, W758).

**Decision rule (fixed now).** A (cell, sampler, phase, A) setting is excluded only by a verified stage-1, -2 or -3
certificate. Verdict NOTHING if every setting of the full menu is excluded at 37, 30 and 27; any capped or unverified
part is UNKNOWN; any survivor of stage 3 is reported with exactly what it forces (forced one-copy entries, compatible
pairs), and only forced letters would be decoded, with exact re-encryption. No fitted recovery, no gate run.

## What was run
Python 3.12 + numpy 2.5 and clang++ 21 (C++17) on Windows, in `C:\Users\Vycto\eyeopus\W764`; scripts now in
`scripts/work/W764/`, compact results in `results/work/W764/`. `w764lib.py` (events, quarter test, exact single test
in two formulations, fractional bound, encoder/decoder, stage 3 wrapper around W719's `pair_bf`/`pair_chain`/clique/
DSATUR with both samplers and sizes capped at 83 - A) imports `scripts/work/W709/w709lib.py` and
`scripts/work/W719/w719lib.py` unchanged. `scan764.cpp` is the packed orbit scanner (both directions), driven by
`scanrun.py`/`scan_cell.py`; `stage2np.py` vectorises stage 2 in two formulations; `analyse.py` does named stops,
direction agreement, scalar rechecks and stages 2-3; `tiny.py`, `scantest.py`, `s2test.py`, `plants.py`,
`plant_orbit.py`, `null_analyse.py` are the controls. Build: `clang++ -O3 -march=native -std=c++17
-D_CRT_SECURE_NO_WARNINGS -o scripts/work/W764/scan764.exe scripts/work/W764/scan764.cpp` (set `W764_SCAN` to the
binary elsewhere); run `W764_OUT=<dir> python -I scripts/work/W764/<script>` in the order tiny, scantest, plants,
`scan_cell.py plant 0 0` / `plant 1 0`, `scan_cell.py eye <D9c1|D9c3|Dc1|Dc3> <0|1>`, `analyse.py eye D9c1,D9c3 2 eyeD9`
and `... Dc1,Dc3 2 eyeD`, `scan_cell.py null <0..3> 0`, null_analyse, s2test, plant_orbit.

Order and times (UTC): scanner self-test and tiny controls 17:45-17:50, planted controls 17:48-17:52 together with the
two full-orbit plant scans; note's test section written 17:45-17:55; eye scans 17:52-18:07 (forward and reverse as two
processes); eye stages 2-3 18:00-18:26; random-deck null scans 18:16-18:26; null and plant-orbit stage 2 18:26-18:28. At
most two heavy processes ran at once; no child processes were left running.

One implementation change after the test was fixed, before any eye stage 2 ran: the eyes kept 67,341-94,030 phases
per cell after stage 1, too many for the scalar Python stage 2, so stage 2 was vectorised (`stage2np.py`) in two
independent formulations (ascending points (y, ordinal); rotated prefix sums (82 - y, m - ordinal) with sentinels 0, 1,
82) that are asserted equal on every kept phase, validated against the scalar code on 122 plant phases (0 mismatches)
and rechecked by the scalar code on 150 random kept phases per eye cell. The scalar stage-1 recount covers 3,000 random
kept phases per cell instead of all. The decision rule did not change.

**Controls (all passed before the eye run).**
- Scanner (`scantest.json`): forward, reverse and scalar agree on every phase of the full cycle p = 8191 and on
  samples of p = 65537 and 1,000,003 (chunks of 1,024 phases, so many seams), and on three real-p windows (65,536 and
  2 x 9,000 phases, including both ends of the orbit, 4,096-phase chunks).
- Tiny (`controls_tiny.json`): 1,200 cases on Z_6, Z_7, Z_8, both samplers, planted and random events: 41,925 single
  decisions equal brute force over all subsets; 653 quarter-forced entries, all brute-force forced (0 unsound).
- Planted (`controls_plants.json`): 80 packets (EN27/FI30 x 4 arc cells x 2 samplers x 5 books, 2 of 5 with 4-9 extra
  one-copy letters; eye payload lengths; shared openings; random true start). Every packet decodes exactly; at the true
  start quarter-forced 0-8 and exact-forced 0-8 entries, all true one-copy letters (books have 4-11); bound 15.7-21.1
  <= true letters; every entry's true size is feasible. Stage 3 at the true start on 16 packets (one per language,
  cell and sampler): all survive pairwise, no true same-pool pair cut (clique bounds 20-25). 39,212 wrapping arcs and
  8,508 one-copy events were exercised. Power: 100 wrong starts per packet give Fq of at least 24 (medians 34-59 per packet).
- Full-orbit plants (`controls_plant_orbit.json`; EN27/R/D/c1 and FI30/F/D9/c3): the true start is the only start of
  all 2,147,483,646 with Fq <= its own (1 and 0); its bound is 21.8 and 16.6 and it survives stage 3 with no true pair
  cut. Of 438,580 and 833,797 wrong starts with Fq < 37, 3,000 sampled each: none survives stage 2 (bound >= 66.8 and
  >= 65.6).

## Results
**Stage 1, every start (`scan_summary.json`; 82 entries visited; 897/895 distinct constraints at c1/c3).** Forward and
reverse scans agree exactly in all four cells (identical Fq histograms and identical kept lists, SHA-256 prefixes
92dadfcd / 995b762b / dbcd23b2 / e286f09a). Scalar recounts: 3,000 kept phases and 10,920 window phases per cell, 0
mismatches.

| cell | min Fq | starts with Fq < 27 | < 30 | < 37 (kept) | forward s | reverse s |
|---|---|---|---|---|---|---|
| D9 c1 | 20 | 140 | 1,022 | 67,341 | 127 | 234 |
| D9 c3 | 20 | 161 | 1,137 | 74,070 | 126 | 237 |
| D c1 | 20 | 168 | 1,240 | 88,762 | 127 | 234 |
| D c3 | 20 | 180 | 1,356 | 94,030 | 129 | 225 |

**Stage 2 on all 324,203 kept starts, both samplers (`eye_cells.json`).** Every one is excluded at every A it reached
(27, 30, 37). No start reaches stage 3; nothing survives; no near-threshold case (|bound - A| < 1e-6: 0).

| smallest bound on the number of letters | A = 27 | A = 30 | A = 37 |
|---|---|---|---|
| R (rounded) | 70.56 | 70.56 | 70.26 |
| F (truncated) | 75.93 | 75.90 | 72.84 |

At A = 37 the bound's 0.1% / 1% / 10% / 50% quantiles over kept starts are about 72.8-73.4 / 74.1-74.8 / 76.0-76.6 /
78.0-78.5 (R) and 75.6-76.1 / 76.8-77.2 / 78.2-78.5 / 79.8-80.0 (F). Since every non-forced entry adds at most 1/2,
a bound of 70.3 also means at least 59 exactly forced one-copy entries.

**Matched stops (named; included in the scan).** D9 @ 1465118639: Fq 58 (c1) / 52 (c3), exact forced 77-80, bound
79.0-80.6. D @ 278659395: Fq 55/54, forced 75-80, bound 77.6-81.0. D @ 1914101305: Fq 57/50, forced 77-81, bound
78.5-81.5. All excluded by stage 1. Cutting every panel to its first T clocks, stage 2 already excludes them at
T = 30-34 (A = 27), 32-37 (30) and 37-42 (37).

**Random-deck null (descriptive, `controls_null.json`).** Eye glyphs with four random decks (c1 twice, c3 twice): min
Fq 20-21, 48,673-91,526 starts below 37 (eyes 67,341-94,030); stage 2 on 4,774-5,421 kept starts each (all with Fq < 30
plus 4,000): none survives, smallest bound per deck 71.2-73.5 (R) and 74.6-76.8 (F). The eyes are indistinguishable from random
decks here, while planted texts sit at 16-22 at their true start.

**Resync on planted text (descriptive, `controls_plants.json`).** 1,600 one-letter substitutions (20 per planted packet,
150-letter excerpts, change at position 20-99): the two encodings agree again (and then for good, since the state is
just the clock and the last glyph) within 1 glyph in 1.2%, within 4 glyphs in 4.9% (2.0-7.0% per cell and sampler),
after more than 15 glyphs or never within the remaining 50+ in 86%; 771 (48%) never resync in the excerpt; median 33
glyphs among those that do. The eyes' four forks (E1/W1 twice, E4/E5 c21-c24 and c28, W744) all rejoin within about 4
glyphs; under this rule that would happen in roughly 0.049^4, about 6e-6, of cases if the four changes were single
letters. So the claimed fast resync does not hold for this rule: a common glyph at the same clock is rare after a
change because the two turned books count copies from different slots.

Nothing survives, so there is nothing forced to decode and no re-encryption claim.

## Limits
- Scope: exactly this rule: a = (slot of the previous glyph in B) mod 82 (slots 0 and 82 alias), the list is B with the
  previous glyph removed (SD), b = a + y, copies counted forward from a, one draw per event including one-copy
  letters, all panels reset to one common start, R or F throughout, D or D9, c1 or c3. Inside that scope the
  exclusion is universal over books (any letter counts, copy numbers and layouts) and over all nonzero starts.
- Frames c1 and c3 are almost the same test: the c3 events are the c1 events from c3 on, two clocks earlier, so the
  c1 constraints add only the two shared header events (66, 5).
- Not covered: turns using a keyword or letter rank (W709/W719 branches), counting copies backwards or from b, other
  list rules (moving decks), skipped or extra draws, per-panel offsets, other generators, books that change over time.
- The quarter test and the fractional bound are necessary conditions only; stage 3 was never needed. The null and
  resync numbers are descriptive, not p-values. No fitted recovery, no gate run. Usage stayed under the cap
  (28% at the last check).

## Next
1. Any visible turn: let a = f(g) for an ARBITRARY table f over the 83 glyphs (not the deck slot). Arcs ending at b are
   no longer known in advance, but for each predecessor g the arcs from f(g) are nested from the start side; a joint
   SAT/CP model over (f, book) at the matched stops could settle every visible-turn table at once (about 90 minutes).
2. Free tape: replace the Park-Miller draws by an arbitrary common sequence u[t] (W732 follow-up 1 style). The nested
   arcs then demand that at every entry no high draw sits at a shorter arc than a low draw, giving order constraints
   between clocks that must be acyclic across all 82 entries (a few may be one-copy letters); a cycle check would test
   the rule for any generator (about 60 minutes).

WORK_SUMMARY id=W764 verdict=NOTHING readable=no gate=none eye_data=yes minutes=56
