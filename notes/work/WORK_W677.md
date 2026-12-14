# W677 — Settle step nine and the honest search menu of the shuffle match (Claude Opus agent, claude-opus-5-5, 07:01–07:22 UTC)

## Result
- **Noita's own `Random(0, i)` truncates.** Four independent public NollaPrng ports (noita-tools, noita-telescope, noita-mod-emulator, the CUDA seed searcher) all compute `Random(a, b) = a + floor((b+1-a) * Next())`, and Noita's shipped Lua `shuffle_table` (`for i = #t, 2, -1 do j = Random(1, i)`) is exactly the brief's truncation formula on an 83-card table. No `Random` call in those ports deals `round(i*u)` with one draw per card.
- **Under the engine formula nothing deals all nine.** With exact, double, CUDA-constant and float32 arithmetic, state 234899046 deals 8 of 9, and none of the 2,147,483,646 states deals all nine. Of 22 variants fixed in advance, only the two rounding variants (the brief's, exact or float32) reach 9 of 9. The ninth-card variants (an extra draw, dealing from the other end, slot 0) and the off-by-one formulas do not.
- **Honest odds, menu counted.** A truncation 8-of-9 has a chance of 1.4e-6 per configuration. That grows to 4e-5 over a 32-configuration menu and 0.013 over a very generous 9,600-configuration menu (0.12 if a miss anywhere counts). The rounding 9-of-9, with the formula switch charged for nine alternative formulas, is at most 1.6e-3 even under the 9,600 menu. In 100 random targets per variant, none got past 6 cards in exact order.
- **What it means.** The match is very unlikely to be chance, but no integer `Random` call makes it. A script calling `Random(0, i)` or Noita's own `shuffle_table` gets 8 of 9. If the match is real, the author rounded a unit draw: the common `round(rand*i)` idiom, or, as W671 notes, Noita's float `Randomf(0, i)` rounded by hand. Decryption should build on the rounding deck D and that rounding style for any later draws, not on integer `Random` calls. W671 (landed 07:19) reaches the same engine verdict and a tighter 4,800-configuration bound (8.6e-5). This note adds the near-miss odds, the ninth-card variants, the switch penalty and per-variant nulls. A queue note that landed at the same time (7f04a3c) reports a third route, not checked here: Nolla's public poro engine rounded integer draws (`low + (int)((high-low)*Next() + 0.5)`) until 2014-09-15. So "not Noita's current `Random`" need not mean "not Nolla's code".
- **What it does NOT show:** where 234899046 comes from, that the bodies use this generator, or how big the community's wider search was (unknowable). No body symbol was read or decrypted.

## Test as fixed before running
Written about 07:11 UTC, before any count. The brief's claims and its table were already known; only the nine c0
values (50 80 36 76 63 34 27 77 33, E1..E5 natural order, `data/derived/messages.json`) are used.

- **Engine question (public sources).** Read the `Random`/shuffle code in TwoAbove/noita-tools (nolla_prng.zig, rng.zig,
  rngWasm.ts, Perk/index.ts), Lymm37/noita-telescope nolla_prng.js, zptr1/noita-mod-emulator (Lua API `Random`),
  pudy248/NoitaSeedSearcherCUDA misc.cpp and a public copy of Noita's `data/scripts/perks/perk.lua`. Rule: if all give
  `a + floor((b+1-a)*Next())` and the shipped shuffle is `j = Random(1, i)` descending, the engine deal is truncation
  `j = floor((i+1)s/p)` and the brief's rounding is not the engine convention.
- **Variant menu (22, every one run).** Backward deal (slot 82 first, j in 0..i, swap), natural order with E5 in slot 82 and
  E1 in slot 74, one advance before each draw, no warm-up (a warm-up only relabels states), u = s/p:
  V01 T exact `floor((i+1)s/p)`; V02 T NollaPrng double `(int)((i+1)*(s/2147483647.0))`; V03 T CUDA-port double
  `(int)((i+1)*s*4.656612875e-10)`; V04 T float32; V05 R exact `(i*s+p//2)//p`; V06 R float32 (the brief's check);
  V07 `floor(i*u)` (Random(0,i-1), Sattolo idiom); V08 `1+floor(i*u)` (Random(1,i) on a 0-based array);
  V09 T then one discarded draw before the ninth card; V10 T with the ninth card dealt from the other end
  `74-floor(75u)`; V11 E1 not dealt (8 cards scored); V12 E1 = card in slot 0 after the full T shuffle;
  V13/V14 T/R with the message order reversed; V15/V16 forward deal T/R (slots 0..8, E1 first);
  V17/V18 multiplier 48271 T/R; V19/V20 T/R with order E1..E5 then W1..W4; V21/V22 T/R any order.
- **Counts.** Exhaustive over all nonzero states: states matching the first k dealt cards, k = 1..9, by exact interval
  narrowing on two picks (every pick formula is non-decreasing in s) plus vectorised survivors. The any-order variants
  track the deck. Also the depth reached by 234899046. Checks: the brief's verifier run unchanged; V02-V04 and V06
  compared with V01/V05 at every interval boundary for i = 1..82.
- **Nulls.** 100 random 9-tuples of distinct cards (numpy default_rng(677), drawn before any variant ran), same code per
  variant: mean surviving states per depth against the uniform expectation, deepest null, and the any-order 8-of-9 and
  9-of-9 fractions.
- **Menu correction.** p8 and p9 = expected matching states per configuration for a random target. Menus: M_min = 1;
  M_mid = 32 (2 directions x 2 orders x 2 multipliers x 2 formulas x 2 window ends); M_max = 9,600 (2 directions x
  75 adjacent windows x 8 message orders x 2 multipliers x 4 formulas). (a) truncation 8-of-9: M x p8, and M x 9 x p8 for a
  miss anywhere. (b) rounding 9-of-9 after the switch: M x p8 x P(rescue), where P(rescue) is the Monte Carlo chance
  (4,000,000 random states) that an alternative formula deals all nine for a target whose truncation deal matches the first
  8 cards and misses the ninth; K = 1 (rounding) and K = 9 (V02-V10). The Bonferroni bound M x K x p9 goes alongside.
- **Verdict rules.** "The engine reproduces all nine" only if a truncation variant (V01-V04) or a ninth-card variant built
  on truncation (V09-V12) reaches 9 of 9. The lead keeps SIGNAL status if (b) is below 0.01 under M_max with K = 9.
  NOTHING if (b) is above 0.05 under M_mid, otherwise UNCLEAR.

## What was run
- `scripts/work/W677/w677_menu.py` (all 22 variants, eye + 100 nulls, 243 s), `w677_rescue.py` (rescue Monte Carlo,
  4,000,000 states, default_rng(6771), 32 s), `w677_summary.py` (tables and menu corrections).
- Arithmetic check: interval tables of every float variant compared with the exact one for i = 1..82
  (`results/work/W677/arith_and_seed_checks.json`).
- The brief's `verify_noita_openings.py` (commit 185c84a, sha256 231c7ffc...), run unchanged in a separate folder with
  `--all-orders --source`. Output is in `verifier_output.txt`. The input JSON is regenerated from messages.json
  (E1..E5 keys, `values` lists).
- Regenerate: `cd scripts/work/W677 && python -I w677_menu.py OUT && python -I w677_rescue.py OUT 4000000 && python -I w677_summary.py OUT` (numpy; reads no eye file, the nine c0 values are constants in w677_menu.py).
- The public source code was read from the GitHub API. Commits and file hashes are in `public_sources.json`.

## Results
**Engine convention.** In every port, `Random(a,b)` is `a + floor((b+1-a)*Next())`. In noita-tools, Lua integer
calls go to `RandomInt`. `RandomRounded` and `ProceduralRandomi` round only the bounds, then truncate.
`RandomDistribution` rounds but takes two or more draws per call. Noitool's port of `shuffle_table` (used for its
perk-order predictions) is `for i = n-1..1: j = Random(0, i)`. So Noita's deal is truncation (V01). In double
precision it is identical to exact integer truncation on every state (V02: 0 boundary differences). The CUDA constant
moves 185 states and float32 about 151,000; neither changes the deal from 234899046.

**Exhaustive counts (exact order unless noted; states surviving after k cards, k = 1..9).**

| variant | eye states by depth 1..9 | eye depth | 234899046 depth | deepest of 100 nulls |
|---|---|---|---|---|
| V01 T exact (engine) | 25873297 314760 3899 48 1 1 1 1 0 | 8 | 8 | 6 |
| V02 T NollaPrng double | 25873297 314760 3899 48 1 1 1 1 0 | 8 | 8 | 6 |
| V03 T CUDA constant | 25873297 314760 3899 48 1 1 1 1 0 | 8 | 8 | 6 |
| V04 T float32 | 25873345 314759 3899 48 1 1 1 1 0 | 8 | 8 | 6 |
| V05 R exact (brief) | 26188825 323376 4049 50 1 1 1 1 1 | 9 | 9 | 5 |
| V06 R float32 | 26188865 323377 4049 50 1 1 1 1 1 | 9 | 9 | 5 |
| V07 floor(i*u) | 26188825 323380 4048 47 0 0 0 0 0 | 4 | 1 | 6 |
| V08 1+floor(i*u) | 26188825 323377 4037 49 0 0 0 0 0 | 4 | 0 | 6 |
| V09 T, extra draw before ninth | ... 1 1 1 1 0 | 8 | 8 (ninth 41) | 6 |
| V10 T, ninth from other end | ... 1 1 1 1 0 | 8 | 8 (ninth 23) | 6 |
| V11 T, E1 not dealt (8 scored) | ... 1 1 1 1 | 8 of 8 | 8 | 6 |
| V12 T, E1 = slot 0 | ... 1 1 1 1 0 | 8 | 8 (50 is in slot 1) | 6 |
| V13 / V14 reversed order T / R | ... 1 0 0 0 0 | 5 | 0 | 6 |
| V15 / V16 forward deal T / R | ... 0 / 1, then 0 | 4 / 5 | 0 | 5 |
| V17 / V18 multiplier 48271 T / R | ... 0 / 1, then 0 | 4 / 5 | 0 | 6 |
| V19 / V20 E-then-W order T / R | ... 1 / 2, then 0 | 5 | 0 | 6 |
| V21 T any order | 232859673 22719286 1963476 147188 9295 484 17 1 0 | 8 | - | 9 (1 of 100) |
| V22 R any order | 235699425 23283131 1924191 146107 9286 445 22 2 1 | 9 | - | 9 (1 of 100) |

My counts equal the brief's table exactly (V01, V05, V22). The null means fit the uniform expectation
(V01 depths 1-5: 25,873,297 / 315,434 / 3,892.7 / 48.56 / 0.80, expected 25,873,297 / 315,528 / 3,895 / 48.7 / 0.62).
Every order, direction and multiplier control (V13-V20) stops at depth 4-5, like the nulls.

Under truncation, the only any-order 8-of-9 is 234899046, and it is in natural order. In random targets, 38% (T)
and 31% (R) have some state dealing 8 of their 9 cards in some order. So "8 of the 9 next to each other" is common;
the natural order is the rare part. No null any-order hit was in its natural order. The rounding any-order 8-hits
are 234899046 and 1799994232; the second has its cards in scrambled order.

**Rescue Monte Carlo (4,000,000 states).** Rounding agrees with truncation on the first 8 cards for 10.35% of states.
Chance that a formula turns a truncation near miss into 9 of 9: rounding 3.45e-4; float32 rounding 3.45e-4;
V07/V08 2.6e-5; an extra ninth draw (V09) or the other end (V10) 1.33e-2 each (a fresh 1-in-75 chance);
float/double truncation about 0; any of the nine 2.69e-2.

**Menu-corrected chances** (p8 = 1.35e-6, p9 = 1.80e-8 per configuration):

| menu | (a) T 8-of-9, first 8 dealt | (a) miss anywhere | (b) path, rounding only | (b) path, K = 9 | Bonferroni K = 1 | Bonferroni K = 9 |
|---|---|---|---|---|---|---|
| M_min = 1 | 1.4e-6 | 1.2e-5 | 4.7e-10 | 3.6e-8 | 1.8e-8 | 1.6e-7 |
| M_mid = 32 | 4.3e-5 | 3.9e-4 | 1.5e-8 | 1.2e-6 | 5.8e-7 | 5.2e-6 |
| M_max = 9,600 | 0.013 | 0.117 | 4.5e-6 | 3.5e-4 | 1.7e-4 | 1.6e-3 |

Under the fixed rule this is **SIGNAL** for the match: (b) is at most 1.6e-3 under M_max with K = 9. The engine
part of the claim fails: no truncation or ninth-card-on-truncation variant reaches 9 of 9.

**Interpretation, not part of the fixed test.** Suppose the author used engine truncation and set E1's 50 some other
way. Then rounding putting exactly 50 in slot 74 is about a 1-in-74 coincidence. If the author used rounding, it is
certain. Under either story, the two formulas agree on the first 8 cards about 10% of the time. So the data favour
"rounding" over "engine truncation plus an unexplained E1" by about 74 to 1, against a prior that leans
toward the engine convention. From state 234899046, the full truncation and rounding shuffles differ in 15 of 82 swaps,
the first at step 9.

## Limits
- M_mid and M_max reconstruct the search from the brief's words ("several shuffle directions and slot windows").
  Its exact search history is not public. The community's earlier Park-Miller searches, and other targets
  that could have been tried (last symbols, lengths), are not counted. About six times more effective
  configurations would bring the most generous bound near 0.01.
- Windows other than the first-dealt one are counted from permutation symmetry (every window holds a given 9-tuple
  with the same chance), not by exhaustive search.
- The engine convention comes from reverse-engineered ports. The community's matching perk and wand predictions
  support them, but this item ran no game code. Native C++ shuffle helpers (for example an ascending
  `std::random_shuffle`-style loop) were not covered.
- P(rescue) values are Monte Carlo estimates (relative standard error about 0.3% for rounding). p8 and p9 are
  expectations for random targets.
- W671 landed on origin/main at 07:19, after these runs. It overlaps on the engine convention (perk loop, adapters)
  and the 9-of-9 menu bound. Its 4,800 menu (2 multipliers x 2 rules x 2 directions x 75 windows x 8 orders) gives
  8.6e-5. My Bonferroni 1.6e-3 is looser because M_max also charges 4 formulas and K = 9 switches. The two agree.
  W671 also covers a parameter triangle j = floor((i+a)s/p + b) and the `Randomf` rounding paths, which I did not
  repeat. W674 (engine code, SetRandomSeed) had not landed. No seed provenance is attempted here.

## Next
- Rebuild the continuing-stream and per-letter decoders (W672/W675/W676 style) with later draws in the same
  rounding style, `round(n*u)` with one draw per symbol, instead of the integer `Random(0, n-1)` some of them used.
  If the author rounded unit draws for the shuffle, later draws probably follow the same style. About 60 minutes.
- Seed provenance for an author script outside the engine (W671 covered SetRandomSeed worlds, small states and a few
  hashes): dates and `time()`-like values, and the generator state after common script set-ups (`math.randomseed`-
  style warm-ups, re-seeding per message). Coordinate with W674. About 60 minutes.

WORK_SUMMARY id=W677 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=21
