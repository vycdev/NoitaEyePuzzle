# W757 — Can feedback choose between two draws for each spelling? (Claude Opus agent, claude-opus-5-5, 16:28–17:20 UTC)

## Result

Tested: the generator makes two Park–Miller draws at every event and a completely free selector (any rule, any memory, chosen separately per panel and clock) picks which one spells the letter. All 82 ranks sit in 27, 30 or 37 fixed ordered pools of any sizes, with the R or F sampler, on all 12 W721 traces. Every one of the 2,147,483,646 starting states was checked, plus the three matched stops.
Every starting state fails on every trace, for every alphabet and both samplers. Even the best state forces 25–28 ranks to be letters with a single spelling. The 33,824 trace-states that get below 37 all fail the exact bins or the matching bound. No state was capped or left open, and two independent full traversals agree exactly.
Planted texts encoded the same way are recovered cleanly: their true state forces only 2–8 single-spelling ranks, while every other state in a 131,072-state window forces at least 28. The Eyes look like those wrong states.
So a second call per clock does not rescue W732's spelling selection, whatever feedback chooses between the two draws. This does NOT cover three or more draws per event, draws per panel at different offsets, letters that skip draws, overlapping or changing pools, or other generators. It recovers no plaintext.

## Test as fixed before running

Written at 16:35 UTC, after building and checking the 12 traces (their per-trace distinct rank-clock counts
851/843/849/841/835/835/866/864/837/837/866/866 equal W732's table) and before any draw was evaluated on them.
[Batch 45, W757](IDEA_QUEUE.md). Tier 1 family test, deterministic, no statistics, no fitted key, no decoding.

**Inputs.** W721's 12 rank traces (D9 and D, SD c1/c3, M F2/F3 U0/U1) built with
`scripts/work/W721/w721lib.py`, checked as in W732: JSON values = CSV base-5 digits = physical rows
(`scripts/work/W713/frames.py`), deal from identity with S=234899046 reproduces `results/work/W671/deck.json`,
c0 = slots 74..82, 66,5, the 24/20 body openings, independent forward replay and exact re-encryption of every
panel. Each panel resets; payload clock t starts at 0 at c1 (or c3). A rank's visit set T(y) is the set of
distinct clocks at which any panel shows rank y (equal clocks across panels give no new draw).

**Model.** All 82 ranks are split into A ∈ {27, 30, 37} fixed, nonempty, ordered pools (any sizes summing to 82).
One sampler for every pool: R_m(x) = floor(((m−1)x + floor(p/2))/p) or F_m(x) = floor(mx/p). From a common
pre-advance state σ, draw j is x_j = σ·16807^(j+1) mod p; the event at clock t spends exactly two draws,
x_{2t} and x_{2t+1}, also for singleton letters. The selector is completely free (any function of plaintext,
glyph history, panel and clock, with unlimited memory): the event emits pool[K_m(x_{2t})] or pool[K_m(x_{2t+1})].
So a setting (σ, sampler, pools) explains the trace **if and only if** every rank y in a pool of size m has an
ordinal k with k ∈ {K_m(x_{2t}), K_m(x_{2t+1})} for every t ∈ T(y). Singletons always fit. Equivalently: there
must be disjoint valid nonsingleton pools whose sizes satisfy Σ(m_i − 1) = 82 − A, where a pool is valid when its
ranks can be matched one-to-one to its ordinals within their eligible sets E_m(y) = ∩_t {K_m(x_{2t}), K_m(x_{2t+1})}
(each set has at most two elements). Pool sizes run over 2..83−A.

**Stage 0, region test (sampler-free, all bin layouts).** Lemma to be checked exhaustively in integers for
m = 2..83, both samplers: every bin of size m ≥ 2 lies wholly in L = [0, 1/2), U = [1/2, 1) or M = [1/4, 3/4) of
u = x/p (p odd, so no draw is ever exactly at 1/4, 1/2 or 3/4). Hence a rank in a nonsingleton pool needs a region
X with, at every visit, x_{2t} ∈ X or x_{2t+1} ∈ X. A rank failing all three regions is a forced singleton;
q0 = their number. Reject the phase for A when q0 ≥ A (then at most 82 − q0 ≤ 82 − A ranks remain, but nonsingleton
pools need ≥ 83 − A).
**Stage 1 (exact bins, per sampler).** q1 = ranks with E_m(y) empty for every m = 2..83−A; reject when q1 ≥ A.
**Stage 2 (matching).** For each m, K_m = largest number of disjoint valid size-m pools (bipartite b-matching,
ordinal capacity K); members = ranks lying in at least one valid pool of some size (matching with the rank fixed).
Reject when members < 83 − A or Σ_m (m − 1)·K_m < 82 − A.
**Stage 3 (exact cover).** Depth-first search for disjoint valid pools with Σ(m_i − 1) = 82 − A, smallest sizes
first. Cap 2,000,000 branches per phase and setting; a capped phase is UNKNOWN; a found cover is a SURVIVOR.

**Menu.** 12 traces × 2 samplers × 3 alphabets = 72 cells. (a) Named stops: D9 traces at σ = 1465118639, D traces at
σ = 278659395 and 1914101305: 18 trace-stops × 6 = 108 settings, each with its first rejecting stage and the
shortest rejecting clock prefix. (b) All p − 1 = 2,147,483,646 phases per trace: 25,769,803,752 trace-phases,
154,618,822,512 settings with sampler and alphabet. Scanning every first draw x_0 covers both parity classes of
the event stride (every odd and even offset from any reference state).
**Two independent traversals.** Forward: multiply by 16807 with Mersenne reduction, packed bits for u ≥ 1/2 and for
u outside [1/4, 3/4) by integer comparisons, "miss" masks OR-ed over visits, ripple bit-sliced counter. Reverse:
inverse multiplier from state 1, region bits from scalar R(2) and R(3) ordinals, "hit" masks AND-ed over visits,
a different counter. Both must give identical q0 histograms and identical refinement counts, cover exactly p − 1
starts (state sum and sum of squares checked), and seams between pages are checked by scalar recomputation.
Stages 1–3 run in scalar code on every phase with q0 < 37.
**Caps.** 30 CPU minutes per traversal; at most two heavy processes; refinement caps above.

**Controls (before the eye scan).** Bin lemma in integers. Tiny prime cycles (several p ≤ 257 with primitive
roots) with small random packets: packed counts vs a scalar oracle on every phase, and the full stage chain vs
brute-force enumeration of every ordered partition (tiny n), both samplers. Positive plants: Kalevala English (27)
and Finnish (30) texts, plus a 37-letter variant with unused letters, random pool sizes and orders with unused
members, hidden random start states, nine panels of the Eye payload lengths with shared openings, a history-driven
selector, and at least one shared clock where two panels take opposite draws; the true phase must survive both
traversals and the scalar chain must find a cover. Negative: the same plants at shifted phases (±1 draw) and
packets whose ranks are free homophone choices without the generator; report rejection counts.

**Decision rule.** A cell is EXCLUDED only if all p − 1 phases are rejected with no capped phase and both
traversals agree. Any capped phase makes the cell UNKNOWN. A survivor is reported with what it forces (pool
memberships, ordinals, letter-equality of events) and is a lead only if it beats four matched null traces
(SD c1 traces of random decks from Python Random(757+i)) run through the same scan; only forced information is
decoded. Verdict NOTHING if all 72 cells are excluded; UNCLEAR if any are UNKNOWN; SIGNAL only for readable text.

## What was run

Windows 11, clang++ (LLVM, `-O3 -march=native`, 256-bit vector lanes), Python 3.12. Sources are in
[scripts/work/W757](../../scripts/work/W757/) and compact receipts in [results/work/W757](../../results/work/W757/). From the repository root:

```sh
python -I scripts/work/W757/traces.py          # 12 traces + checks -> generated/work_W757/traces.json, results inputs.json
clang++ -O3 -march=native -std=c++17 scripts/work/W757/two.cpp -o generated/work_W757/two.exe   # 'two' off Windows
python -I scripts/work/W757/w757.py controls
python -I scripts/work/W757/w757.py named
python -I scripts/work/W757/w757.py forward     # run with reverse in parallel (two processes)
python -I scripts/work/W757/w757.py reverse
python -I scripts/work/W757/w757.py compare
```

* `two.cpp forward` starts at the draw S·16807 and multiplies with Mersenne reduction. Each 65,536-state page packs
  the bits u ≥ 1/2 and u outside [1/4, 3/4). For 256 consecutive starting states it forms, for every clock, "no draw
  in L / U / M" masks from draws 2t and 2t+1, ORs them over each rank's visits and adds the forced bit into a ripple
  bit-sliced counter. `two.cpp reverse` starts at state 1 with the inverse multiplier 1407677000. It takes the region
  bits from scalar R(2) and R(3) ordinals and ANDs "some draw in L / U / M" masks. It counts with a carry-save tree.
* Both traversals check the state sum p(p−1)/2, the sum of squares mod 2^64, page jumps and the return to the
  origin. They recompute q0 by scalar arithmetic at the first and last state of every page (786,432 seam checks
  each) and at every refined state.
* Every state with q0 < 37 goes to the scalar exact decision `decide()` for both samplers and every alphabet with
  q0 < A. Stage 1 uses the exact eligible ordinals per size. Stage 2 uses a bipartite b-matching for the most
  disjoint pools per size and a matching with a fixed rank for members. Stage 3 searches compositions
  Σ(m−1)c_m = 82−A with one b-matching over all (size, ordinal) slots. This is exact: any assignment of ranks to
  slots, c_m per ordinal, splits into c_m valid pools.
* Python `decide_py` is an independent oracle. It uses W732's ordinal formula, R(2)/R(3) region tests, set
  intersections, its own Kuhn matching and a largest-sizes-first cover search. `brute` enumerates every set
  partition and every order inside each block.
* Times: forward 358.1 CPU s (395 s wall), reverse 364.3 CPU s (403 s wall), controls 71 s, named stops about 4
  minutes. At most two heavy processes ran at once. All my child processes were stopped before finishing.

## Results

Tested: the generator makes two Park–Miller draws at every event and a completely free selector (any rule, any memory, chosen separately per panel and clock) picks which one spells the letter. All 82 ranks sit in 27, 30 or 37 fixed ordered pools of any sizes, with the R or F sampler, on all 12 W721 traces. Every one of the 2,147,483,646 starting states was checked, plus the three matched stops.
Every starting state fails on every trace, for every alphabet and both samplers. Even the best state forces 25–28 ranks to be letters with a single spelling. The 33,824 trace-states that get below 37 all fail the exact bins or the matching bound. No state was capped or left open, and two independent full traversals agree exactly.
Planted texts encoded the same way are recovered cleanly: their true state forces only 2–8 single-spelling ranks, while every other state in a 131,072-state window forces at least 28. The Eyes look like those wrong states.
So a second call per clock does not rescue W732's spelling selection, whatever feedback chooses between the two draws. This does NOT cover three or more draws per event, draws per panel at different offsets, letters that skip draws, overlapping or changing pools, or other generators. It recovers no plaintext.S

## Limits

* **Premises.** All 82 ranks lie in fixed disjoint pools, which may include unseen members. The ordinal is the
  stated R or F of the pool size, the same sampler for every pool. Each event takes exactly two consecutive draws,
  singletons included. Every panel resets to one common state, with clock 0 at the first draw after the reset.
  Ranks come from the stated SD and M readers on D9 and D.
* **Arbitrary warm-up is excluded** inside these premises, because every starting state was scanned. Scanning
  every first draw covers both parities of the two-draw stride.
* **Still open.** Three or more draws per event, different draw offsets per panel, letters that consume no or
  extra draws, a selector that also skips draws, different samplers per pool, overlapping or changing books, and
  other generators.
* **Plant comparison.** The comparison between plants and the Eyes is descriptive, not a statistical test.
* **Disclosures.**
  1. After the test was fixed but before the controls, a 4,194,304-state timing slice ran on the Eyes. Its states
     are included in the full traversals and it is not separately credited.
  2. The first plant-control run failed because of my reverse-window off-by-one: the window was shifted by one
     state. I fixed it and reran every control before the full scan.
  3. The first named-stop run stalled in large cover searches on intermediate prefixes of the prefix-length
     diagnostic. I killed it before it wrote results. The rerun caps only the prefix probes at 2,000 cover branches;
     a capped prefix counts as not proven rejected, so the reported prefix lengths are proven-rejection lengths.
     The full-length named decisions are all region rejections with no cap involved.
* **Validation.** Both traversals ran on one machine with one compiler, but with independent arithmetic, region
  formulas, mask logic and counters, and with scalar seam checks.
* No language fit, no statistical claim, no plaintext and no recovery-gate credit.

## Next

* Let three or more draws per event compete (k-of-many free selector). The region test generalises directly: a
  visit misses a region with probability 2^-k. A reverse-checked run of `two.cpp` with a k parameter would show
  whether k = 3 lets the best state fall below 27. About 30–40 minutes.
* Two draws per event with per-panel start offsets up to 3 or 9 (the W732 Follow-up 4 analogue, with "one of two
  draws" bins). About 60–90 minutes.

WORK_SUMMARY id=W757 verdict=NOTHING readable=no gate=none eye_data=yes minutes=52
