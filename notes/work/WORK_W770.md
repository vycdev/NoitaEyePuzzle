# W770 — How many competing generator draws per clock let some start fit? (Claude Opus agent, claude-opus-5-5, 19:10–21:02 UTC)

## Result

Tested: W757's model with k = 3..8 Park–Miller draws per event and a completely free selector choosing among them (27, 30
or 37 letters in fixed pools, R or F sampler, all 12 traces). The measure is k_w, the smallest k at which some state of a
fixed 512-state window of the orbit fits, compared with 8 relabelled-glyph and 8 random-deck packets read the same way.
No state fits at k = 3; for the two traces that come closest this holds for all 2,147,483,646 states (whole orbit,
proved). Fits appear at k = 4 (37 letters, F sampler), then 5 and 6, and by 7 in every cell, rising steeply with k.
The 16 controls give exactly the same k_w on all 12 tested cells, almost the same fit counts and mostly the very same
fitting states. Plants fit at their true state, but from k = 4–6 shifted states and generator-free homophones fit too.
So once enough draws compete for the Eyes to fit, any packet with the Eyes' clock pattern fits: k* neither excludes the
Eyes from this family nor singles them out. NOT covered: per-panel offsets, letters that skip or add draws, constrained
selectors, other generators, whole-orbit thresholds above k = 3. No plaintext is recovered.

## Test as fixed before running

Written at 19:31 UTC, after building and checking the 12 traces and after a sizing probe on one eye trace (disclosure 1),
while the controls were running (tiny oracles finished, plants in progress), before any eye window scan, null packet or
named stop. [Batch 47, W770](IDEA_QUEUE.md); extends
[W757](WORK_W757.md). Tier 1 family test, deterministic; no fitted key, no decoding, no gate.

**Inputs.** W721's 12 rank traces (D9 and D; SD c1/c3; M F2/F3 U0/U1), rebuilt by W757's `traces.py` with every W757 check
(JSON = CSV digits = physical rows, deal from identity, c0, 66,5, openings, forward replay, exact re-encryption). Distinct
rank-clock counts 851/843/849/841/835/835/866/864/837/837/866/866, equal to W757's.

**Model (W757 with k draws).** All 82 ranks lie in A ∈ {27, 30, 37} fixed disjoint ordered pools of any sizes. One sampler
for every pool: R_m(x) = floor(((m−1)x + floor(p/2))/p) or F_m(x) = floor(mx/p). From the common pre-advance state σ, draw j
is x_j = σ·16807^(j+1) mod p; the event at clock t spends exactly k consecutive draws x_{kt}..x_{kt+k−1} (singletons too).
The selector is completely free (any rule, memory, panel, clock). A setting fits iff disjoint valid nonsingleton pools exist
with Σ(m_i − 1) = 82 − A, where rank y fits ordinal o of size m iff every visit of y has some draw with ordinal o.

**Exact decision per state (all stages are proofs of rejection, the last is exact):**
0. Regions (W757 lemma, rechecked in integers for m = 2..83): q0 ranks with no region L/U/M hit at every visit; reject if q0 ≥ A.
1. End-bin bound (new): bins 0 and m−1 are nested in m for both samplers. Every pool of size ≥ m has a distinct bottom rank
   in B_m (all visits hit bin 0 of size m) and top rank in T_m. With N_m = #pools of size ≥ m, Σ_{m≥2} N_m = 82 − A and
   N_m ≤ min(|B_m|, |T_m|, ⌊|B_m ∪ T_m|/2⌋, A − q0); reject if Σ_m of that minimum < 82 − A.
2. Exact bins: q1 ranks with no eligible ordinal of any size; reject if q1 ≥ A.
3. Count bound: Σ_m (m−1)·min(⌊82/m⌋, min_o #ranks eligible for (m,o)) < 82 − A rejects.
4. Capacity: K_m = most disjoint valid size-m pools (b-matching); reject if Σ(m−1)K_m < 82 − A.
5./6. Exact composition search with one b-matching over all (size, ordinal) slots (W757's exact argument):
   exhausted = reject, cover found = FIT. Cap 200,000 branches per state and cell; a capped state is UNKNOWN.
(W757's "members" stage is dropped for speed; it is only a necessary condition, so exactness is unchanged.)

**Why no full-orbit scan (sizing, disclosure 1).** At k ≥ 3 the region test keeps 30–100% of states, and states near the
threshold need 10–80 ms each in stages 4–6, so a 2^31 traversal at the level just below the threshold is out of reach in
this job. So k* is measured on a **fixed window**, the same for every packet: the first 512 states of the orbit in
generator order from the published seed, σ = 234899046·16807^i, i = 0..511 (phase 0 = W757's forward start; the three
named stops are i = 9, 82 and 83, inside the window).
**Menu.** k = 3, 4, 5, 6, 7, 8; samplers R, F; A = 27, 30, 37: 36 (k, sampler, A) settings per trace. A cell
(trace, sampler, A) is evaluated at every level up to one level past its first window fit, then skipped (its k_w is fixed).
Eyes: all 12 traces × 6 cells × 6 levels × 512 states (at most 221,184 state-cell decisions in all).
**k_w(cell)** = smallest k with at least one fitting state in the window ("none" if none by k = 8, coded 9).
Fit counts per level (out of 512) are reported as a descriptive curve. Capped states are reported; a capped state at a
level below k_w makes that cell's k_w an upper bound.
**Named stops.** σ = 1465118639 (D9 traces), 278659395 and 1914101305 (D traces), every k and cell, exact decision.
**Two traversals.** Every window runs forward (multiplier 16807, Mersenne reduction, packed "no draw in region" masks,
ripple counter) and reverse (inverse multiplier from the window's last state, R(2)/R(3) region bits, "some draw" masks,
carry-save counter). Both must give identical q0 histograms, identical stage counts and the same set of fitting states.
Every first window fit is re-decided by the independent Python oracle (direct per-size tests, its own matching,
largest-sizes-first cover search) and turned into an explicit pool list checked rank by rank.

**Controls (before any eye window).** Bin lemma in integers. Tiny prime cycles (p = 11..127, k = 3..5, random and planted
packets): packed forward/reverse q0 histograms and stage counts vs a scalar oracle on every phase, C++ vs Python stages
and bound values, and the stage chain vs brute-force enumeration of every ordered partition. Plants: for each k = 3..8,
four bilingual packets (EN27, FI30, EN37, FI37; Kalevala, random pool sizes/orders, history-driven selector, Eye lengths,
shared openings), hidden random states: the true state must FIT. Negatives (descriptive): the same packet at ±1 phase and
free homophones without the generator. Fork length (header): 20 shared letters, edit of e = 1..4 letters at offset 20,
shared continuation, 2,000 trials per cell, k = 4, EN27, SD c1 and M F3U0 readers on D, memoryless (letter, clock)
selector and history selector; median X_4 and share X_4 ≤ 4.

**Null packets (header rule).** 8 relabelled-glyph packets (one random bijection of the 83 glyph values on every body glyph
from c1, c0 kept; Python Random(770000+i)) and 8 random-deck packets (D[0:74] or D9[0:74] uniformly permuted, [74:83]
fixed; Random(770100+i)), redrawn if a chosen reader fails (reported). Read with the **two eye traces where the eyes come
closest**: smallest Σ k_w over the 6 cells (none = 9), ties by most window fits at k_w, then name. Same code, same window.

**Decision rule (queue's, applied to k_w).** LEAD if on some cell of the two chosen traces the eyes' k_w is below the
minimum k_w of all 16 controls. NOTHING if the eyes' k_w is within the controls' range on every tested cell (12 cells).
UNCLEAR if a cell is decided only through capped states. Menu size for the comparison: 2 traces × 6 cells = 12 tests.
If a state fits, report what it forces (forced singletons, cover sizes); decode nothing that is not forced.
**Caps.** 25 CPU minutes per traversal; at most two heavy processes.

## What was run

Windows 11, AMD Ryzen 9 5950X (AVX2), clang++ (LLVM, `-O3 -march=native`, 256-bit lanes), Python 3.12. Sources are in
[scripts/work/W770](../../scripts/work/W770/) and compact receipts in [results/work/W770](../../results/work/W770/).
From the repository root:

```sh
python -I scripts/work/W770/traces.py          # 12 traces + checks -> generated/work_W770/traces.json
clang++ -O3 -march=native -std=c++17 scripts/work/W770/kdraw.cpp -o generated/work_W770/kdraw.exe   # 'kdraw' off Windows
python -I scripts/work/W770/w770.py controls          # lemma, tiny oracles, 24 plants, fork lengths
python -I scripts/work/W770/w770.py ends_controls     # packed end-bin bound = plain chain (tiny cycles, eye window k=3,4)
python -I scripts/work/W770/w770.py window eyes forward    # and reverse, in parallel
python -I scripts/work/W770/w770.py packets
python -I scripts/work/W770/w770.py window relabel forward # and deck forward, then both reverse
python -I scripts/work/W770/w770.py orbit 3 forward        # and reverse: whole orbit at k = 3, two chosen traces
python -I scripts/work/W770/w770.py named
python -I scripts/work/W770/w770.py verify
python -I scripts/work/W770/w770.py summary
python -I scripts/work/W770/w770.py compact   # per-state note lists -> count + SHA-256 (full copies stay in generated/)
```

* `kdraw.cpp` is W757's `two.cpp` with a draw count k. The packed region test takes "no draw in L/U/M" (forward) or
  "some draw in L/U/M" (reverse) over k aligned bit streams. The exact decision keeps eligible ordinals as 64-bit masks,
  adds the end-bin bound (from max-of-min and min-of-max draws per rank) and the count bound, and drops W757's members
  stage. `ends=1` adds a packed form of the end-bin bound (18-step size ladder, weighted bit-sliced counts, forward by
  threshold comparisons, reverse by direct ordinals). It can only reject states the exact chain rejects at stage 0/1,
  so stage counts stay identical; this was checked on 13 tiny cycles in both directions and on the eye window at k = 3
  and 4, and the exact chain re-checks every packed rejection at page seams.
* `w770.py` holds the independent Python oracle (direct per-size tests, own Kuhn matching, largest-first cover search,
  explicit pool list checked rank by rank), the brute-force partition enumerator, plants, fork lengths and packets.
* CPU: controls 107 s; ends controls about 25 s; eye windows 925 s forward and 928 s reverse; null windows 932 s
  (relabelled) and 921 s (random decks) forward, 1,120 s and 1,102 s reverse; whole orbit k = 3: 1,500 + 1,500 s (both
  capped) plus 139 + 149 s for the gap; named stops 8 s and verification 90 s (wall). At most two heavy processes ran at once, except
  that the 25-second ends-control run overlapped the two eye windows. All my child processes were stopped before
  finishing.

## Results

**Controls.** The bin lemma holds for all 6,970 bins (m = 2..83, both samplers). On 18 tiny prime cycles (p = 11..127,
k = 3..5) the packed forward and reverse traversals give identical q0 histograms and stage counts, equal to a scalar
oracle on every phase; all 5,368 C++ decisions match the Python oracle's stage and bound values, and all 4,822 feasible
ones match brute-force enumeration of every ordered partition (each with an explicit pool list checked rank by rank).
The packed end-bin bound gives exactly the plain chain's stage counts on 13 tiny cycles (both directions) and on the
eye window at k = 3 and 4 (refinements 5,652 → 6 at k = 3, 6,144 → 4,019 at k = 4).

**Plants.** All 24 plants (4 per k, k = 3..8) fit at their hidden true state. The negatives show how fast the model stops
identifying anything (12 negatives per k: ±1 phase and generator-free homophones):

| k | negatives that FIT | capped | rejected |
|---|---|---|---|
| 3 | 0 | 0 | 12 |
| 4 | 3 | 1 | 8 |
| 5 | 9 | 2 | 1 |
| 6, 7, 8 | 12 each | 0 | 0 |

Plants have 1–18 unseen ranks (unseen ranks are universal), so they fit more easily than the Eyes, which use all 82.

**Eye windows (first 512 orbit states, all 12 traces, both traversals identical, no capped state anywhere).**
k_w and the number of fitting states (of 512) at k_w:

| trace | F27 | F30 | F37 | R27 | R30 | R37 |
|---|---|---|---|---|---|---|
| D-M-F2U0 | 6: 444 | 5: 62 | 4: 3 | 6: 2 | 6: 15 | 5: 93 |
| D-M-F2U1 | 6: 367 | 5: 33 | 4: 2 | 6: 1 | 6: 12 | 5: 51 |
| D-M-F3U0 | 6: 444 | 5: 60 | 4: 3 | 6: 2 | 6: 19 | 5: 100 |
| D-M-F3U1 | 6: 372 | 5: 27 | 4: 1 | 7: 20 | 6: 13 | 5: 48 |
| D-SD-c1 | 6: 422 | 5: 71 | 4: 1 | 6: 2 | 6: 22 | 5: 94 |
| D-SD-c3 | 6: 423 | 5: 68 | 4: 1 | 6: 2 | 6: 21 | 5: 89 |
| D9-M-F2U0 | 6: 444 | 5: 62 | 4: 3 | 6: 2 | 6: 15 | 5: 93 |
| D9-M-F2U1 | 6: 354 | 5: 25 | 4: 1 | 7: 10 | 6: 12 | 5: 25 |
| D9-M-F3U0 | 6: 441 | 5: 58 | 4: 3 | 6: 1 | 6: 18 | 5: 99 |
| D9-M-F3U1 | 6: 356 | 5: 25 | 4: 2 | 7: 10 | 6: 11 | 5: 31 |
| D9-SD-c1 | 6: 394 | 5: 51 | 4: 2 | 7: 30 | 6: 14 | 5: 60 |
| D9-SD-c3 | 6: 391 | 5: 53 | 4: 2 | 7: 30 | 6: 13 | 5: 56 |

No state fits at k = 3 in any cell. The rise is steep: F37 goes from 1–3 fits at k = 4 to 470–505 at k = 5; R27 from
0–2 at k = 6 to 10–58 at k = 7 and 368–408 at k = 8. W757's k = 2 result (no state of the whole orbit fits) is the
level below.

**Chosen traces and nulls.** The rule picks D-M-F3U0 and D9-M-F3U0 (Σ k_w = 32, most fits at k_w: 628 and 620; seven
traces tie at 32). All 16 null packets were read without a failed reader on the first draw. Result on the 12 tested cells:

| trace | cell | eyes k_w (fits) | 16 controls k_w | control fits at the eyes' k_w |
|---|---|---|---|---|
| D-M-F3U0 | F27 | 6 (444) | all 6 | 438–445 |
| D-M-F3U0 | F30 | 5 (60) | all 5 | 57–61 |
| D-M-F3U0 | F37 | 4 (3) | all 4 | 2–3 |
| D-M-F3U0 | R27 | 6 (2) | all 6 | 1–2 |
| D-M-F3U0 | R30 | 6 (19) | all 6 | 16–19 |
| D-M-F3U0 | R37 | 5 (100) | all 5 | 90–101 |
| D9-M-F3U0 | F27 | 6 (441) | all 6 | 441–445 |
| D9-M-F3U0 | F30 | 5 (58) | all 5 | 57–61 |
| D9-M-F3U0 | F37 | 4 (3) | all 4 | 2–3 |
| D9-M-F3U0 | R27 | 6 (1) | all 6 | 1–2 |
| D9-M-F3U0 | R30 | 6 (18) | all 6 | 17–19 |
| D9-M-F3U0 | R37 | 5 (99) | all 5 | 99–101 |

The eyes' k_w equals every control's on all 12 cells, so the fixed rule gives **NOTHING**. Descriptively the fitting
states themselves are nearly the same ones: for D-M-F3U0 F37 at k = 4, 10 of the 16 controls fit exactly the eyes' 3
states and the other 6 fit 2 of them and nothing else; for R30 at k = 6 every control's 16–19 fitting states are among
the eyes' 19. Which window states fit is set by the generator draws and the clock pattern (the shared openings and
message lengths), not by which glyphs the Eyes show.

**Whole orbit at k = 3 (supplementary, disclosure 3).** For the two chosen traces and all 6 cells, the packed end-bin
bound plus the exact chain were run over the orbit. Both 25-CPU-minute traversals capped: forward covered 1,469,775,872
states from the deal state upward, reverse 1,322,450,944 from state 1 downward. A Pohlig–Hellman discrete log
(log_16807 of the deal's first draw = 114,847,661) shows they overlap on 759,590,830 states and leave exactly the
114,847,660 states between; that gap was then scanned completely in both directions (139 and 149 CPU s, identical
counts). Result: **no state of the 2,147,483,646 fits any cell at k = 3**, and none was capped. 874,438,490 states were
decided by both traversals, the rest by one. The deepest any state got was F37's exact cover search (a few hundred
states per trace, every search exhausted); R27 never passed the end-bin bound. Exact refinements: 4,691,742 +
4,220,831 + gap; 130,691 packed rejections at page seams were re-decided by the exact chain (all stage ≤ 1).
So for these traces the orbit threshold is k* = 4 for F37 (window fits at k = 4) and 4 ≤ k* ≤ k_w for the other cells.
No null packet got a whole-orbit run, so this is not part of the comparison.

**Named stops (σ = 1465118639 on the 6 D9 traces; 278659395 and 1914101305 on the 6 D traces; k = 3..8, all cells:
648 exact decisions, none capped).** No named stop fits at k = 3 or 4. First fits: F37 at k = 5 (17 of 18 trace-stop
pairs, the other at 6), F30 at 6 (all 18), F27 at 6–7, R37 at 5–7, R30 at 7–8 (17 of 18 by k = 8), R27 only at k = 8 and
only for 7 of 18. Being window states (i = 9, 82, 83), they cannot fit below k_w; they reach k_w in only 6 of the 96
trace-stop-cells that fit by k = 8. So the published stops are ordinary or slightly worse than the best window states.
The 474 named decisions that the window scan also made agree with it exactly.

**What a fit forces.** Every first window fit was re-decided by the Python oracle and turned into an explicit pool list
checked rank by rank: 144 eye, 96 relabelled and 96 random-deck first fits, all confirmed; forward and reverse windows
agree for all three groups, and the final build of `kdraw.cpp` reproduces the eye window at k = 3 and 4 exactly.
A fit forces only that the ranks with no eligible nonsingleton ordinal are singletons: 0–3 region-forced ranks at the
eyes' first fits, and 0–14 such ranks over all 35,673 fitting eye state-cells. Every other rank's pool is free, covers
are far from unique (many states fit, and the controls fit the same states), so nothing is decoded.

**Fork length (header statistic, k = 4, EN27 R, 2,000 trials per cell).**

| reader | selector | e = 1 | e = 2 | e = 3 | e = 4 |
|---|---|---|---|---|---|
| SD c1 | memoryless (letter, clock) | 1; 100% | 2; 100% | 3; 99.7% | 4; 62.7% |
| M F3U0 | memoryless | 1; 95.4% | 2; 86.9% | 3; 74.3% | 4; 62.0% |
| SD c1 | history | 40; 24.2% | 40; 27.4% | 40; 25.6% | 40; 17.5% |
| M F3U0 | history | 40; 22.9% | 40; 21.7% | 40; 19.7% | 40; 17.1% |

(median X_4; share X_4 ≤ 4). With a memoryless selector the clock stays in lockstep and the stream returns as soon as the
letters return (X_4 = e, as the queue predicted); a selector with memory of earlier letters never returns (median
censored at 40), unlike the Eyes' 4, 4, 4, 1.

## Limits

* **Premises.** All 82 ranks lie in fixed disjoint pools (unseen members allowed), one sampler R or F for every pool,
  exactly k consecutive draws per event for every letter, one common reset state for all panels with clock 0 at the
  first draw after it, ranks from the stated SD and M readers on D9 and D. Same as W757 apart from k.
* **k* is a window threshold, not an orbit threshold.** k_w uses the first 512 orbit states from the deal's continuing
  state. Below k_w the whole-orbit answer is proved only for k = 3 on the two chosen traces (no fit anywhere); elsewhere a state outside the window
  might fit one level earlier. The comparison is fair (same window and code for eyes and nulls), but it is the window
  statistic the decision rule was applied to.
* **Menu.** 12 eye traces × 6 cells × levels 3–8 (cells stop one level past their first fit); nulls on the 2 chosen
  traces × 16 packets × 6 cells, stopping at their first fit. 12 decision comparisons (2 traces × 6 cells).
* **The test has almost no power by construction.** Fitting states are shared between the Eyes and random packets,
  because with a free selector the decision depends mostly on how many visits each rank has at which clocks, which
  relabelling and random decks barely change. A cipher of this family with small k would make the Eyes fit, but so do
  random packets at the same k; k* cannot tell them apart.
* **Disclosures.**
  1. Before the test was written, a sizing probe ran on the eye trace D-SD-c1: 262,144 states from the deal state at
     k = 3 with an earlier build (no fits), then 16,384 states at k = 3 and 1,024 states at k = 4, 5, 6 from the
     arbitrary first draw 123456789. It showed fits from k = 4 (F37) and the cost of near-threshold states, and it set
     the window design. It is not separately credited.
  2. The plant controls were already running when the test text was written (tiny oracles had passed).
  3. After the eye window had shown k = 3 and 4 (no fits; 12 F37 fits) and before k = 5 finished, I added the packed
     end-bin bound and the whole-orbit k = 3 run as a supplementary exact check; it is not part of the decision rule.
  4. After seeing the eye window's k = 5 cost (300 CPU s) and before any null result, null cells were stopped at their
     first fit instead of one level past it, to fit the time budget. k_w is unaffected.
  5. The eye windows ran on the build before the packed bound was added; the exact decision code is unchanged, and the
     null windows, orbit runs and ends controls used the later build, and named stops and verification the final
     published source (`ends=0` reproduces the eye window at k = 3 and 4 exactly).
  7. The published window and orbit receipts keep each per-state note list as count + SHA-256 of the sorted list (the
     eye windows' lists are 3.5 MB); `compact` writes the full lists to `generated/work_W770/*.full.json`, which is
     not published. Fit counts per trace, cell and level are in the receipts and `summary.json`.
  6. W757's members stage was dropped (a necessary condition only), so stage labels are not comparable with W757's.
* No language fit, no statistical claim beyond the descriptive comparison, no plaintext, no recovery-gate credit.

## Next

* Constrain the selector instead of k: let the draw index be a fixed function of the current letter (one draw slot per
  letter, k = 4..6). That is falsifiable at the levels where the free selector already fits everything, and nulls can
  be run through the same code. About 60–90 minutes.
* Make the k*-type comparison sensitive: compare the eyes and nulls on a statistic that uses rank identity, e.g. the
  per-rank eligible-ordinal sets at the shared fitting states (the same states fit for both, so the covers can be
  compared directly). About 45 minutes.

WORK_SUMMARY id=W770 verdict=NOTHING readable=no gate=none eye_data=yes minutes=112
