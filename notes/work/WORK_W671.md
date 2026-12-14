# W671 — Verify the Park–Miller shuffle that deals all nine first symbols (Codex worker 2, GPT-6, 2026-12-14 06:10:39–07:19:04 UTC)

## Result

**SIGNAL.** Of 2,147,483,646 starting states, only **234899046** deals all nine first symbols in engine order under the posted rounding rule.
Across 4,800 combinations of shuffle, window and order, the posted deal was the only ordered match. None of 32 random tuples matched the posted procedure.
The uniform-relabelling probability is at most **0.00008643** after that menu. Holding the nine labels fixed and permuting their assignments gives **48/362880**.
The public copy of Noita's perk loop uses inclusive integer draws and misses E1. Rounding a floating draw works.
The seed's source, the original discoverer's full search and any connection to the enciphered bodies remain unknown. No plaintext was sought or recovered.

## Test as fixed before running

Fixed 2026-12-14 06:12 UTC. The [queue](IDEA_QUEUE.md#batch-33-owner-priority-2026-12-14-the-seeded-shuffle-first-symbols) already quotes [Chase Brower's post](https://x.com/ChaseBrowe32432/status/2132229942633202174), credits GPT Astra 6.3 Pro and reports a successful replay. The nine labels and candidate were disclosed. No discovery, blinding or held-out prediction is claimed. Targeted ledger/map checks for 234899046, Park–Miller, 16807, NollaPrng, c0/shuffle and rng_seeded_decks located no prior all-state deal count. [Earlier seeded decks](../RNG_SEEDED_DECKS_20261024.md) tried cipher openings with other shuffles. [Placement](../EYE_PLACEMENT_TRACE_20261025.md) gives native ID order, c0, coordinates and a distinct placement RNG path. W671 tests only the deal. No body decoding, key fitting or recovery gate.

* Extract index 0 from data/derived/messages.json by engine ID 0..8. Independently reconstruct from the upper/lower rows and verify data/derived/trigrams.csv. Check the posted initial state 234899046, p=2147483647, D=0..82, i=82 down to 1, advance s=16807s mod p first, swap i with floor((i*s+floor(p/2))/p). Compare every draw, index and final slot with the pinned Telescope NollaPrng.Next using JS Math.round. Contrast its Random(0,i) and scripts/noita_native_rng.py. Inspect accessible public Lua sources for an actual shuffle.
* Before computing matches draw 32 independent uniform ordered distinct 9-tuples (NumPy PCG64 seed 67120261214, choice without replacement). Compare eight ID orders, the following and their reversals — 012345678, 103254768, 024681357, 135702468. Count exact suffix matches in decreasing slot order for k=1..9 over all p−1 states by NumPy. Each successive final label requires a unique partial Fisher–Yates swap given preceding labels. Require an independent exhaustive count and physical replay for every full hit. Secondary control conditions on the exact nine labels and permutes all 9! ID assignments.
* Under uniform relabelling of all 83 labels, the tuple is uniform on (83)_9 distinct ordered draws. Bound the fixed hit probability by (p−1)/(83)_9, prove equality if possible by checking for colliding state differences. Charge 2 multipliers (16807,48271) × 2 index rules (nearest i*u, floor((i+1)*u)) × 2 directions (descending or reflected forward Fisher–Yates) × all 75 contiguous nonwrapping windows × 8 orders = 4,800 possibilities by union bound, regardless of which variants run. The independent random controls are diagnostics, not estimates of this tiny tail. SIGNAL requires both exact replays, the posted state alone for the natural tail, zero full random hits and a corrected bound below .05. A failed replay is NOTHING for the claim, disagreement or an incomplete count is UNCLEAR. Report retrospective selection separately. No inference of author intent or decipherment from significance.
* Provenance is exploratory. Scan previous 1..10,000,000 states via modular inverse for all ≤10,000, the minimum, powers of two ±1 or exact declared constants. Test distances 0..9 before the state against both coordinate ports, world seeds 0..9999 plus all example seeds, placement XOR, app ID 881100, build IDs in GATHER_2232 stage 3 and release dates 20190924, 20201015, 20250125 as decimal integers. Cross with origin, all EXAMPLE_LOCATIONS.csv and WIKI_COORDINATES.json pairs, (53296,16960), (70,48) and (±17920,0). Also test these worlds directly and after placement XOR and native initialization. Check CRC32, FNV-1a, djb2 and Java-style 31 hash (u32, low31, mod p) on noita, nolla, nolla games, eye, eyes, eye messages, silmä, silmät, sampo in lower/upper/title UTF-8. Require exact matches with forward replay. Report chance exposure, no SIGNAL on mined coincidences.

### Follow-up 1 — alternative shuffles and conditional null

Fixed before variant enumeration. The inclusive replay agrees on the first eight draws and differs on draw nine. Independently scan initial states in increasing order with physical deck operations, count the 40 primary suffix paths and test all permutations of the nine labels in the tail. For the declared 4,800 menu also enumerate every contiguous final window in each distinct deck stream for a match to the unordered set. Expand exact hits to the union of natural-ID tuples implied by the eight orders and compute the exact conditional random-order fraction out of 362,880. Reflection sends deck position and label x to 82−x and gives the forward loop with reversed variate, covered because p−s is legal. Test for other exact explanations and report conditional sensitivity at .05, keeping the primary rule unchanged. Verify positive windows in Python. Report incomplete coverage as UNKNOWN. For source specificity, additionally check the perk seed input (1,2), the public wand removal algorithm and exact scaling vs floating conventions separately, with rules specified below before those runs.

### Follow-up 2 — source conventions

Use the same coordinate worlds plus (1,2) as an extra coordinate pair for all worlds, as seen in the perk script. This tests that input as a possible direct source with ≤9 intervening draws, not the variable number of pre-shuffle perk calls. For the posted state, compare index arrays and final decks for nearest and inclusive rules using exact s/p, stored double scale 4.656612875e−10, binary32 rounded variate and binary32 product. Count full natural-order hits and k=1..9 suffixes over all states under each such adapter. Include the wand removal code at the posted state and an exhaustive search of the first nine removed labels in either order (both exact and stored scale) to distinguish the two Lua idioms. For the conditional alternatives test only exact same labels in the same tail or first draws, with no change to the original rule. Charge all additional settings if drawing a statistical conclusion. Cross-check backsteps by a distinct method and verify the coordinate ports on the ten published draw vectors, reporting disagreements.

### Follow-up 3 — how identifiable is the shuffle?

Frozen before testing. Eight consecutive matches under inclusive sampling raise the question of whether the supplied state and the *rest* of its deck are identified separately. Retain the natural descending 16807 tail. Cover all real parameters a,b ≥ 0, a+b ≤ 1, using j=floor((i+a)s/p+b). This triangle contains truncation, nearest (a=0,b=1/2), inclusive (a=1,b=0), ceil and all convex interpolations. The per-step index can only be floor(i*s/p) or that plus one. Intersect those two-bin conditions over all p−1 states, then check the surviving polygons by exact arithmetic with strict upper bounds. Count feasible states, feasible decks and invariant slots, and report the interval and deck count specifically on the nearest-to-inclusive segment. Report whether using this larger family weakens the corrected uniform-label result. A state can yield ≤2^9 ordered tails, and a sharper arrangement bound is possible. No body use or selection by a language score.

Also evaluate the literal scale plus f32 paths for floor(0.5+i*Random()) and floor(0.5+Randomf(0,i)) from the [public noita-rng port](https://docs.rs/noita-rng/0.3.2/src/noita_rng/rng.rs.html), distinct from converting the mathematical s/p to f32. Check the same posted-deck and all-state target predictions. As sensitivity to ID exchangeability, restrict the order permutation control to independent within-side permutations, to four intact E/W pairs permuted with E5 anchored, and to pairs permuted with independent interior reversals. Compute exact fractions under the full window menu and compare with unrestricted permutations. Report all, including non-significant cases, as conditional descriptions only.

### Follow-up 4 — coordinates coupled to each world

The fixed grid of examples does not generally use the positions the tested world would select. For each of the 10,028 declared worlds and both default maps, reconstruct all nine native initializer locations under open gates using the placement trace, allowing overlap and up to 1,000 candidate cells per slot. Require match to both mask hashes and all 108 example rows. Test both SetRandomSeed ports at those worlds' own coordinates for exact equality 0..9 draws before S. Separately, invert the documented placement initializer itself for **all** u32 worlds and offsets 0..10,000 (maximum coordinate draws on one side) leading to S. Keep a hit only if that state is actually reached before or at the end of the native search in a default map. Verify by forward replay, report the count and whether any fell in the predeclared world list. This locates mathematical aliases to a supplied state, with no evidential credit for adaptively constructed worlds. Do not infer the contents were generated at placement time.

### Follow-up controls

Check the window code with 600 positive plants, one per multiplier × rule × direction × window. Use synthetic states independent of the posted state, skipping sets intersecting their own reflection because the accelerated scan represents only disjoint sets. Generate the expected decks with direct Python swaps. Require every hit and agreement on the other windows at those same states. Replay the difference certificate by modular interval intersections and the rounding-region deck count by an independent line arrangement. Disagreement blocks the affected conclusion.

## What was run

From repo root, `bash scripts/work/W671/replay.sh` gives the commands in serial order. Python was available as `~/eyeloop/venv/bin/python` (3.12.15, NumPy 2.5.4), Node v24.22.2, Apple clang++ 21.0.0 with `-O3 -std=c++17` on arm64. The two window scans overlapped, with at most two heavy processes. See [scripts](../../scripts/work/W671/) and [results](../../results/work/W671/). No install, game, body fit, recovery gate, external post or historical answers. The [manifest](../../results/work/W671/manifest.json) records input and generated-file sizes and hashes. The post metadata and Rust source page are optional reading only. The [post mirror](https://api.fxtwitter.com/ChaseBrowe32432/status/2132229942633202174) confirmed the author, text and state. The posted loop is transcribed in batch 33. I used that transcription and did not download the image.

| Computation | Coverage | Seconds |
|---|---|---:|
| count.py + port.mjs | Two full replays, four difference tests, vectorized all-state census of 40 tuples | 49.89 |
| independent.cpp | Full separate seed loop with actual swaps and an ordered label trie, plus set membership | 27.95 |
| provenance.py | 10 million inverse steps, two coordinate ports, world transforms and hashes | 16.20 |
| adapters.py | Eight tail and four removal counts by monotone first-state bands | 6.85 |
| windows.cpp | All states, both directions, 75 windows and both index rules per multiplier | 3560.09 for 16807 and 3569.67 for 48271 |
| rounding.py | Four interval censuses and full parameter triangle | 0.99 |
| controls.py | 600 synthetic windows, four difference replays, independent region count | 6.55 |
| placement.py | World-specific positions and complete inverse placement search | 4.92 |
| check.py | Independent hit verification, order enumeration and bounds | 1.23 |

## Results

### Exact reproduction and significance

[deck.json](../../results/work/W671/deck.json) contains the 82 integer states **after** advancing, all indices, the final permutation, the pre-shuffle state and the last state **278659395**. Divide a raw draw by p for the mathematical unit draw. No constructor step is included. The [Telescope port](https://github.com/Lymm37/noita-telescope/blob/9e8b8a085649115630225b1b74563f91a53c02b4/js/nolla_prng.js) advances on construction so port.mjs explicitly overwrites Seed. Its BigInt quotient reduction, normalized Next and JS Math.round reproduce all 82 exact Python integer swaps. Reversing via Prev agrees for 91 steps. The first nine swap indices are 33,77,27,34,63,76,36,**27**,50. Draw 3 moved card 80 into slot 27, so draw 8 deals 80. The tail in increasing slot order is **50,80,36,76,63,34,27,77,33**, exactly the first upward triangles reconstructed from physical rows and checked against CSV and engine-ID JSON.

The [NumPy census](../../results/work/W671/census.json) enumerates in first-draw state order. Multiplication by 16807 permutes the nonzero residues, so this covers every seed once. The sorted first index permits slicing at bin boundaries. Given preceding deals, the current slot of the next wanted card is the only legal swap. The [independent count](../../results/work/W671/independent.txt) visits initial states 1..2,147,483,646 directly, retires cards and undoes swaps. All 360 counts agree. Columns add slots right to left, starting at 82. The rows use zero-based ID permutations.

| Order | 82 | +81 | +80 | +79 | +78 | +77 | +76 | +75 | +74 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 012345678 | 26188825 | 323376 | 4049 | 50 | 1 | 1 | 1 | 1 | 1 |
| 103254768 | 26188825 | 323375 | 4057 | 50 | 0 | 0 | 0 | 0 | 0 |
| 024681357 | 26188825 | 323374 | 4031 | 48 | 2 | 0 | 0 | 0 | 0 |
| 135702468 | 26188825 | 323375 | 4045 | 50 | 0 | 0 | 0 | 0 | 0 |
| 876543210 | 26188825 | 323376 | 4027 | 52 | 1 | 0 | 0 | 0 | 0 |
| 867452301 | 26188825 | 323376 | 4057 | 48 | 0 | 0 | 0 | 0 | 0 |
| 753186420 | 26188825 | 323379 | 4033 | 51 | 2 | 0 | 0 | 0 | 0 |
| 864207531 | 26188825 | 323377 | 4030 | 52 | 1 | 0 | 0 | 0 | 0 |
| [32 nulls](../../results/work/W671/nulls.json), range | 26188825 | 161688–323380 | 2004–4058 | 23–58 | 0–2 | 0 | 0 | 0 | 0 |

Sixteen nulls reached five, none reached six. The real five already identify the posted state, making the last four constrained checks within this replay. They were public when selected. The unordered-set tail counts at lengths 1..9 are 235699425, 23283131, 1924191, 146107, 9286, 445, 22, 2, **1**. Thus at the posted procedure and window the exact conditional fraction under arbitrary reordering alone is 1/362880.

**Why the fixed-rule probability is exact.** Equal tails force identical swap indices. Two states giving the same rounded index at i must be less than p/i apart. Orient a putative colliding pair by increasing first raw state. Its first positive difference d lies in 1..26188824. For t subsequent steps the circular distance of 16807^t d mod p from zero must be less than p/(82−t). Filtering these necessary conditions leaves 26188824, 645176, 16131, 406, 10, **0** differences. Even six deals identify a state whenever one exists. Thus there are exactly p−1 distinct nine-label tails. No independent-draw or uniform-shuffle assumption is needed.

Under uniform label permutation of the whole corpus, all **119,276,318,345,184,000** ordered distinct tuples are equiprobable. The exact fixed probability is **1.800427508 × 10⁻⁸** (about 1 in 55.54 million). The 4,800-way Bonferroni bound is **0.00008642052**. This upper bound allows dependence and double-counting between variants. The random null sample alone cannot measure such a tail.

### All windows and exact conditional controls

The [16807](../../results/work/W671/windows16807.txt) and [48271](../../results/work/W671/windows48271.txt) scans cover **1,288,490,187,600** state/rule/direction/window combinations before applying the eight orders. A retiring-card scan records membership in the target set or its reflection. Nine consecutive members must exhaust the set because cards never repeat. For the forward loop, at step k use slot k and add the sampled offset in 0..82−k to k. Reflecting both slots and labels of a descending shuffle gives this loop at seed p−s, since the reflected index is i−j for both rules. Multiples of 1/p cannot land on the relevant rational boundaries. The last surviving slot is explicitly checked. Direct Python swaps in both directions [verify all six sets](../../results/work/W671/validation.json).

| Multiplier | Index rule | Loop | State | Start slot | ID order of labels |
|---|---|---|---:|---:|---|
| 16807 | nearest | descending | **234899046** | **74** | **012345678** |
| 16807 | nearest | descending | 1374603324 | 70 | 315087462 |
| 16807 | nearest | forward | 325993756 | 66 | 567034182 |
| 48271 | inclusive | forward | 1503123169 | 7 | 408571263 |
| 48271 | inclusive | forward | 375018893 | 27 | 851236047 |
| 48271 | nearest | descending | 1792905507 | 50 | 764013852 |

Keeping the nine labels fixed preserves their unusual numerical composition. For each of these six sequences V and each declared reading order O, solve X[O[j]]=V[j] for the ID assignment X. Deduplicate and count assignments in each reference set. The fractions below already allow the whole 4,800 menu. Each conditions on different information, so they cannot be multiplied.

| Exchangeable assignments | Exact fraction with a match | Probability |
|---|---:|---:|
| All nine | 48/362880 | 0.00013228 |
| Shuffle within each side | 3/2880 | 0.00104167 |
| Permute four pairs, allow interior flips, keep E5 | 2/384 | 0.00520833 |
| Permute four intact oriented pairs, keep E5 | 1/24 | 0.04166667 |

Only one resolution step separates the last control from zero. It gives little discrimination. If the originator chose an arbitrary order **after** seeing the deck, the six unordered matches show why order selection matters.

### Which Noita convention?

The posted operation rounds i times a unit variate to nearest. Exact half ties cannot occur because p is odd. End bins are half-width. [Telescope Random](https://github.com/Lymm37/noita-telescope/blob/9e8b8a085649115630225b1b74563f91a53c02b4/js/nolla_prng.js) uses floor((i+1)u) for Random(0,i), equivalently Random(1,i+1)−1. The repository coordinate port uses the same range size and a stored scale instead of 1/p. The [public Lua perk script](https://github.com/vexx32/noita-data/blob/7b6eca945caa3f2fad7f759142cdd44033d80e5b/scripts/perks/perk.lua#L30-L39) has the descending swap loop and inclusive one-based Random. Its setup can consume other draws first. The [Lua wand script](https://github.com/vexx32/noita-data/blob/7b6eca945caa3f2fad7f759142cdd44033d80e5b/scripts/gun/gun.lua#L171-L187) removes the chosen card, appends it to a new deck and includes the singleton. These public snapshots establish examples, with no claim about every build or the offline authoring code.

The inclusive path differs on 15 of 82 swaps. On draw 9, s=1465118639, with 74s/p=50.486428 and 75s/p=51.168677. This changes E1 alone in the tail, to 51. The exact inclusive suffix counts are 25873297, 314760, 3899, 48, 1, 1, 1, 1, **0**. [Adapter table](../../results/work/W671/adapters.json) shows nearest succeeds only at the posted seed in all four arithmetic paths. Inclusive fails in all four. Binary32 input or product can round u to 1 and make inclusive indices illegal (64 first states), so those two are sensitivity checks, with no clamping. The exact and stored-scale wand first-nine tests fail in both orders.

### Provenance

[Full rewind and source receipt](../../results/work/W671/provenance.json). Inverse 1407677000 mod p, checked by replaying every forward edge. Of 10,000,000 predecessors, **36** are ≤10,000 (random-start expectation 46.57). The nearest is 1993 at distance 192,391. The minimum is 228 at distance 8,741,141. No power-of-two neighbor or declared special constant occurs. The generator has full period by the prime-factor order check in provenance.py. Given enough distance every nonzero state occurs.

For 10,028 world seeds × 59 pairs, the two ports agreed on all 591,652 states (591,588 distinct). Zero matched any of the ten target states. A random target has at most 0.00276 expected matches in this common grid. The [build list](../gather/GATHER_2232.md#stage-3--public-build-dating), [example locations](../../results/eye_placement_trace_20261025/EXAMPLE_LOCATIONS.csv) and [wiki coordinates](../../results/rng_seeded_decks_20261024/WIKI_COORDINATES.json) supply the extras. On the ten separate published draw vectors the repository port agrees on 10/10 and Telescope on 8/10. Telescope misses the two seed-1, y=−610 cases, as [previously reported](../EYES_AS_SEED_20261023.md). These coordinate differences do not affect a supplied state. There were zero hits among 60,168 world-transform checks and 324 hash checks (192 distinct hash-derived numbers).

[Coupled-world follow-up](../../results/work/W671/placement.json). I parsed the 70×48 grid from [Binoculars](https://gitlab.com/realgonzogames/lymms-binoculars/-/blob/96e233eccdb6738485cd17f0f7ad6a498501643d/lymmsbinoculars.py) as a literal. Applying the [trace differences](../../results/eye_placement_trace_20261025/MAP_AND_COMMUNITY.json) reproduces both SHA-256 masks and all 108 example positions. The 180,504 placements reduce to **95,801 distinct (world,x,y)** triples. Both ports agree throughout, with zero matches to S or its nine predecessors.

Placement itself seeds a different way. To reach S after k candidate draws, undo k+1 steps to get r, then undo the native halving by trying r and each of 2r and 2r+1 that is at least p and fits u32. XOR each candidate with 0x0e4bc7e0. Of 20,021 world/offset candidates over k=0..10,000, **50** reach S within the actual search on both masks, at offsets 0..30. None is a declared world. The immediate inverse world is 1055879349. Such an inverse exists for *every* nonzero target, so finding one carries no provenance weight. The traced placement state selects a location and does not determine stored contents.

### Follow-up on rounding and the remaining deck

[Exact region count](../../results/work/W671/rounding.json). The public port suggests rounding the floating result of Randomf(0,i) or multiplying the narrowed Random() by i and rounding in double. With the port's scale both give all 82 posted swaps and the same unique state. These are compatible implementations, with no evidence of either call in the actual puzzle authoring code.

For the whole parameter triangle, a required index j forces **(j−1)p < i·s < (j+1)p**. Track the first drawn state x in intervals. Each current state is m·x−c on a branch of the modular quotient, so intersect with the admissible band and split at the next quotient. Continuing singletons directly gives 52377650, 1293506, 32337, 818, 25, 2, **1**, 1, 1 possible starts. Even allowing a different offset at each step of this envelope leaves only 234899046.

For that state each draw has a single threshold line in (a,b). Clip the triangle by the nine required half-planes, then split by all remaining thresholds. Test the relative interior of each closed piece against the exact floor rules to settle boundaries. The feasible region covers 4.446% of the triangle's area, a geometric description only. It gives **31 different permutations**, all agreeing at **57/83** slots including 48/74 before the tail. Each agrees with the posted deck in at least 66 slots. On the narrower segment a=t, b=(1−t)/2, the exact feasible interval is **0 ≤ t < 19429925/260917877** (about 0.07447). Every point there gives the same complete deck as posted. All 82-step versions end at the same state.

[Independent controls](../../results/work/W671/controls.json) confirm the deck count and invariant slots by sorting thresholds at 1,939 vertical probes, including every crossing and an interior point between consecutive crossings. The interval check reproduces all four modular-difference tables. In 600 planted window tests, 180,000 individual window checks by direct Python swaps and the accelerated C++ routine agree on all 606 hit records including incidental matches. The controls skip 472 candidate sets intersecting their own reflected set, outside the two-flag implementation. The actual set is disjoint from its reflection.

## Limits

* The signal is specific to the announced tests. Uniform relabelling keeps equality structure but need not model numerical constraints imposed by a real encoder. The exact conditional controls assume exchangeability of the indicated groups. They are sensitivity checks on the same nine symbols.
* To include the supplementary rounding tests, charge six extra arithmetic paths, four removal readings, two scaled floating paths and at most 46 additional tails per seed for the parameter triangle. Each of the first nine choices introduces one line in the parameter plane. Nine lines have at most 1+9+36 open regions. Ties take the high side and can all be resolved by increasing b infinitesimally in the ambient plane, so no additional sign patterns arise. This gives a conservative bound of **0.00008747** for the announced menu plus these specific additions. Even charging 512 possible bit patterns instead of 46 gives **0.00009586**.
* These corrections cannot cover an undocumented discovery process. For example, charging all 9! orders across the 600 shuffle/window choices makes the uniform-label union bound vacuous. The public post gives a selected state. It supplies no audited record of all earlier generators, data readings, alphabets and targets tried. A statistical lead under a stated menu does not establish a designed RNG fingerprint, a world seed, author intent or a body key.
* The two coordinate implementations are community ports. Placement assumes open gates and the two static default masks. Other inputs, versions, seed construction, edits to the initial deck and alternative RNGs remain open. No fitted recovery or plaintext claim was tested.

The 13 compact result files total 79,112 bytes, largest 20,333. I checked the files directly because staging and committing belong to the job script.

## Next

1. Reconstruct the discovery search from any publicly released scripts or logs including negative trials, then recompute the selection correction. Allow 30–60 minutes if such a record becomes available.
2. Check for an independently documented authoring routine using rounded unit draws in public, dated source material. Allow 45–60 minutes. The Lua examples here alone cannot determine that routine.

WORK_SUMMARY id=W671 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=68
