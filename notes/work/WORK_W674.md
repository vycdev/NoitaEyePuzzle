# W674 — Match the shuffle to Noita's own code and seed derivation (Codex worker 5, GPT-6, 2026-12-14 06:20:44–07:34:34 UTC)

## Result

**NOTHING for attribution.** The public Noita helpers choose an inclusive integer. Starting at 234899046, that changes 15 swaps and deals 51 instead of E1’s 50.
Rounding the double-precision unit draw reproduces all 82 swaps, but I found no matching shuffle in the examined scripts or ports.
No small-menu seed matched. Across all unsigned worlds at 18 fixed positions, 364 exact matches fell inside the random-target range of 318–388.
Using each world’s own placements also gave no excess after correction. The origin of the state and the message bodies remain unresolved.

## Test as fixed before running

The [queue](IDEA_QUEUE.md#w674--match-the-shuffle-to-noitas-own-code-and-seed-derivation) gives the exposed candidate 234899046, p=2147483647, multiplier 16807 and 83-card nearest-index shuffle. This is a provenance test. No fitting, body work, recovery gate or fresh discovery of the nine labels. Targeted ledger/map searches for NollaPrng, SetRandomSeed, shuffle_table, Park–Miller, 16807 and the decimal candidate found [item 92](../NATIVE_RNG_SOURCE_PREFLIGHT_20261016.md) supplying a Python position generator and published controls, and unrelated deck recipes. [Placement](../EYE_PLACEMENT_TRACE_20261025.md) gives initializer positions and a separate XOR path, with no altar table. Use [Noitool temple locations](https://github.com/TwoAbove/noita-tools/blob/d9d6137d22d6970a685e797bcb585bfd875fc017/src/services/SeedInfo/data/temple-locations.json) for rooms. [W671](WORK_W671.md) was in progress in worker 2's checkout. It already covers the deal, variant significance, backward walk, small worlds through 9999 at recorded positions and (1,2), and reported the ninth inclusive discrepancy. Do not redo that walk, count deal seeds or credit shared checks as new. Public source reconnaissance and these known results precede this freeze.

* Read TwoAbove Zig/C++, compare against vitaminmoo's port via scripts/noita_native_rng.py. Search public Lua snapshots defektu/noita-early-access-data and oshinop/noita-data under (data/)scripts for shuffles, descending loops, swaps, Random index calls, ProceduralRandom, rounding and the target literal. Take Lua files up to 64 KiB each, pinned by blob. Review candidates in context. A source hit needs the actual loop with one stream, one advance and the same index function for all i=82..1, states 1..p−1. Check with integer thresholds at every transition (binary search monotone bins) and independently replay all 82 posted swaps, compare to index-zero trigrams.csv in native order. Record exact sequence coincidences separately. Require positive and deliberately wrong index controls. Source silence is bounded by the texts examined.
* Position test uses the post-SetRandomSeed state before any extra call. Look up exact forward distances d=0..9 to 234899046, counting d=0 separately. Small primary menu A uses all integer pairs in [−16,16]² × worlds 0..4095, the seven temple pairs × worlds 0..65535, and all 70×48 cells as (i,j) and both physical ± parallel-world initializer transforms in Placement × worlds 0..255. This is a geometric superset, with no assumption that a cell passed the placement gates. Report W671 overlap. Positive controls require published state/draw vectors, planted distances 0 and 9 and rejection at 10. Replay matches independently by repository Python. Use 999 random nonzero target states (Python Random(67420261214), uniform with replacement), same menu and d, statistic any match. Report plus-one upper tail and union bound 10×menu/(p−1). Only an exact source routine AND an independently verified A match with both null checks ≤.05 could support joint attribution. Otherwise report each separately. No near misses.
* Broad diagnostic B uses all u32 worlds if fast (pilot 2^24, projected total under 35 minutes), otherwise 0..2^24−1, at origin, (1,2), seven temples and the nine wiki-seed initializer coordinates in Placement. Same d, all hits retained with world, pair, state and d. Use nine random-state controls (first nine of A) for background multiplicity. For overlap with W671 label the small-world subset separately. B is deliberately collision-rich and supplies no significance or authorship credit. Disagreement or incomplete ranges are UNKNOWN. No statistical claim from source counts.

### Follow-up 1 — independent replay and high world bytes

The single-row B pilot projected over 35 minutes. Preserve B at 24 bits. Its whole batch suggests a faster route. Recompute A and B including all nulls with an independent implementation. Precompute **exact** acceptable Jenkins hash outputs by inverting the short tail in Python, and vary the high world byte inside the loop because it never enters the coordinate salt. Require all row hash sums and hit lists to agree before extending. Then cover all remaining world bytes for the same B pairs, d=0..9, same ten targets if projected within 40 minutes from a 2^26-world synthetic benchmark. Otherwise restrict to origin, (1,2), first temple and E1. Stop after 45 minutes of extension, with any unfinished ranges UNKNOWN. Confirm every match by forward replay. These collisions are descriptive only. Check also whether any matched Eye position could actually be the corresponding slot in that world under the published placement procedure.

### Follow-up 2 — use the world's own positions

Fixed coordinates ignore the dependence of placement on world seed. Couple each candidate world to its actual selected slots under the two static default masks, using the public Binoculars normal mask and the Placement report's 103-cell historical delta. Test both sides at their actual initializer (x,y) with the same unsigned world passed to SetRandomSeed. Check d=0..9 on the same ten B targets. Validate both masks by recorded hashes, compare placements with all published example rows, and replay every hit with independent Python placement and seed arithmetic. Use open gates, paired search reset, literal 1,000-attempt limit per slot, identical candidate stream for the two masks, retain repeated positions. Count the same world/slot hit across versions only once for attribution. First sweep 2^20 worlds, then all u32 if projected within 40 minutes, otherwise worlds 0..2^30−1, limit 45 minutes for this pass. Report unfinished coverage as UNKNOWN. These exposure counts are descriptive, with no SIGNAL from all-world coincidences. No regrading A.

### Follow-up 3 — distinguish floating and integer adapters

For every post-step state and each width, compare exact nearest against Noitool/Telescope inclusive Random, Rust's stored-scale inclusive Random, double Next rounded to nearest, the stored scale rounded in double, Lua rand(0,i) rounded after binary32 Random(), Randomf(0,i) rounded after binary32 product, and nearest-even rounding of a binary32 product of i and double Next (Noitool utility). As a constructive positive control, compress a single inclusive 0..2i−1 integer draw by adding one and halving with truncation, using both the exact and stored scale. These compositions are tests of equivalence, not claims about observed calls. Count all differing (i,s) pairs and demand that transition boundaries agree exactly for interchangeability. Cross-check by deriving thresholds arithmetically and evaluating both sides of each. Verify the 82 posted swaps independently by reversing the permutation and using a quotient/remainder LCG step. Examine raw Lua and utility calls in context including aliases and procedural coordinate increments. Record one-argument semantics separately because engine-era behavior is uncertain.

### Follow-up 4 — public 1.0 scripts and the actual call sites

The two mirrors need a dated control. Apply the same scan to WUOTE/noita-builds-data, manifest 2326595580679356504 listed for the 1.0 release, same 64 KiB limit and Git object validation. Separately allow just the default perk definitions (up to 128 KiB per text) for release and later, to derive pre-shuffle calls. Do not execute public code. Trace the relevant loops, test exact equality as above. Treat literal source evidence as conditional on a faithful mirror.

For a fixed follow-up menu, take every matched literal integer SetRandomSeed pair in these three corpora and the seven default temple anchors corrected to the actual shop (x−299,y−15), perk centers (x+10/30/50,y), and six chest spawn anchors (x−46,y−39), per Telescope. Add first east/west parallel copies of the first six temples’ shop, perk and chest points by ±35840. Test worlds 0..2^20−1, d=0..9 against the same ten targets. Also trace the later gun.lua frame/frame seed at frames 0..35999 for worlds 0..1023. Deduplicate literal and room pairs. Inspect the default, no-ignore, no-pickups perk creation schedule in release, later Lua and Telescope, checking whether an 83-entry starting deck and the exact pre-shuffle state are possible. For fixed pre-call counts test all u32 worlds at (1,2) with that many intervening draws and the same nine nulls, comparing match counts and lengths by independent forward generation on hits. No wider post-hoc window. If the pool length provably precludes 83, label state coincidences as such. Follow-ups are diagnostic and cannot revive joint attribution.

### Follow-up 5 — port differences and direct seed paths

Check Telescope's floating seed map by monotone binary search for every hash preimage of each of the ten B targets at distances 0..9 including 1..4 warm-up calls. Compare against the integer map's exact preimages. For the special zero product in its SetRandomSeed, explicitly enumerate the exceptional worlds/coordinates in A and full B, including negative adjusted y. Validate all positive position witnesses against the independent floating route. If a target preimage set differs or a special case is unverified, restrict completeness to the integer map. No claim about untested engine builds.

Separately invert SetRandomFromWorldSeed and the placement XOR/initial step on all unsigned words for d=0..9, by solving the two truncation branches, with the same ten targets. Count exact effective integer states, flag fractional stored values, verify by stepping forward. This is a preimage calculation, with no long backward state scan or re-testing the W671 small-world list. Check whether any direct world also occurs among the same target's fixed-position or coupled witnesses. Report descriptively. A direct preimage is guaranteed by the model.

### Follow-up 6 — bridge check and complete paired-world coverage if fast

The [Noitool binding](https://github.com/TwoAbove/noita-tools/blob/d9d6137d22d6970a685e797bcb585bfd875fc017/src/services/SeedInfo/random/rngWasm.ts#L9-L20) sends integer bounds straight to RandomInt. Include the distinct zero-argument f32(s/p) times i, rounded half-up, in the boundary comparison before running it.

The coupled pilot chose the 30-bit range. To close the unsigned domain efficiently, group higher worlds by their *identical* placement stream after the XOR and halving. For n=ws XOR 0x0e4bc7e0, the remaining interval [2^30,2^32) partitions into triples (k,2k,2k+1), 2^30≤k<p, and three singletons p,2p,2p+1. Reuse accepted cells but compute each distinct world's position hash. Same distances and targets. Compare the new placement code with the original on the first 2^20 control worlds and with Python on boundary cases and every hit. Only extend if a synthetic timing over at least 2^20 triples projects to finish by 80 minutes total using available CPU slots. Otherwise retain just the original coupled run. No selection on hit count. Keep coverage and count crossover between masks explicit.

### Follow-up 7 — close the source-file gap and test procedural continuity

The remaining twenty Lua files are individual public texts of 84,089–421,762 bytes. They include action and event definitions capable of containing helpers. Scan exactly the omitted files in the three snapshots with the original patterns and inspect loop, index and rounding candidates in context. Deduplicate identical downloads. Keep the 64 KiB results separate, and evaluate any new literal integer seed pairs on the same 20-bit room grid without retuning. As an independent detector control, insert a synthetic descending nearest-index alias example and a commented copy into an isolated string. Require detection of the active loop, swap, rounding and alias only. No credit for finding the planted syntax.

The release utilities increment y rather than carrying state. As a conditional discriminator, at every exact d=0 match among the 18 fixed locations, actual coupled placements and room/frame menus, compare all 82 post-draw PM states to independent SetRandomSeed(ws,x,y+k) plus one Next, k=0..81. Check exact index-vector equality separately under real rounded Next and integer Random(0,i) on those coordinates. Apply to the same ten targets. Perk d=133 and any d>0 are outside this comparison. Count complete equalities only, and use an ordinary persistent stream as the positive control. This tests whether the procedural calls starting at an exact state witness could reproduce the stream. It does not search arbitrary coordinates for the deck.

### Follow-up 8 — independent Lua syntax check

Line matching can miss multiline swaps or count commented code. Tokenize the same 1,895 public texts once, skipping strings, single-line and long-bracket comments, retaining newlines only for location. Collect all direct Random(0,i), Random(1,i), Random(i), paired indexed assignments, literal descending for-steps and 234899046 literals in executable tokens. Include a split-line test with decoy strings/comments. Inspect additional candidate sites before attributing a routine, with the original exact-index standard unchanged. Independently count the release and later perk records via braces and top-level field values and compare the default schedules. Differences unresolved by reading the corresponding sources will remain UNKNOWN.

### Follow-up 9 — exact whole-shuffle offsets without a backward walk

A short prelude might itself be another deal. Freeze exactly 18 new distances, 82k and 83k for k=1..9, allowing one to nine complete previous deals without or with the unused final singleton call. Use A and the 108 known (world, initializer) examples from the placement controls, retaining duplicates for accounting. Compute each position's exact forward distance modulo p−1 by prime-power subgroup logs and CRT, no 10⁷ rewind. Check every distance by direct forward powering. Independently search only the 18 exact offsets via the existing raw-hash filter or a direct hash-set lookup against all 1,000 targets. Require exact agreement on all matches, also verify d=0..9 against A. Report only matches on the declared offsets. The any-match plus-one control tail uses the full new 18-distance menu. This diagnostic cannot satisfy the original rule for joint attribution. Arbitrary distances are uninformative since 16807 generates the nonzero states.

### Follow-up 10 — check the transition between published versions

A final historical counter-hypothesis is a matching helper changed before or after 1.0. Freeze every untagged row in the [WUOTE manifest table](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md) (42 rows with a blank third field, 2019–2023) at the six relevant paths under scripts — gun/gun.lua, gun/procedural/{gun_procedural,gun_procedural_better,wand_petri}.lua, perks/perk.lua, lib/utilities.lua. Test each available distinct text with the independent lexical detector and inspect different loop bodies, including changes in one-argument semantics at call sites. Pin content and versions, count unavailable paths separately. No inferred results for missing files or beta-only changes. The same source-hit definition applies.

### Follow-up 11 — strengthen the coupled-world control

The target exceeded all nine initial counts for each map and the deduplicated world/slot union. The original exploratory plus-one upper tail is 1/10. Before the new run, freeze a second disjoint panel of 1,999 uniform targets from Python Random(6741101), sampling 1..p−1 with replacement independently of the first generator. Repeat all coupled worlds, both masks, d=0..9 exactly. Also replay the original ten targets and require the full count table to agree. No effect on the original joint criterion. The question here is whether the *number* of hits merits independent follow-up. For each new target, score the two individual maps, union by (world,slot), distinct (world,x,y), and raw coupled calls, for d=0 and any d=0..9. For the other five target families inspected (A, B, rooms, frame, perk), allow another ten comparisons. Report upper plus-one ranks and Bonferroni ×20 for the ten coupled counts with thresholds .05. This is post hoc and only an exploratory check, with no attempt to call the exposed counts new evidence of the original routine. Use a high-bit hash filter and aggregate exact counts by target without logging the simulated worlds. Timing budget 38 minutes for two partitions. If incomplete, report UNKNOWN for this stronger comparison and retain the original nine controls.

## What was run

All scripts are in [scripts/work/W674](../../scripts/work/W674/). Compact receipts are in [results/work/W674](../../results/work/W674/). From repository root, use the system Python 3.9.6 standard library, curl, and Apple clang++ 21, without installing anything. Reproduction commands follow. W674_REPLAY retains the recorded timing decisions on faster or slower machines. Logs use seconds from monotonic timers. Source files are read as data only.

```sh
export PYTHONDONTWRITEBYTECODE=1 W674_REPLAY=1
S=scripts/work/W674
G=generated/work_W674
mkdir -p "$G" results/work/W674
printf '*\n' > "$G/.gitignore"
export TMPDIR="$PWD/$G" CLANG_MODULE_CACHE_PATH="$PWD/$G/modules"
for prog in position inverse coupled triples distance
do
  clang++ -O3 -std=c++17 -ffp-contract=off -Wall -Wextra "$S/$prog.cpp" -o "$G/$prog"
done
for prog in sources release lua rounding positions inverse coupled sites ports triples
do
  python3 -B "$S/$prog.py"
done
python3 -B "$S/remaining.py" get
python3 -B "$S/remaining.py"
python3 -B "$S/lex.py"
python3 -B "$S/triples.py" 0 96
python3 -B "$S/triples.py" 96 128
python3 -B "$S/audit.py"
python3 -B "$S/procedural.py"
python3 -B "$S/distance.py"
python3 -B "$S/history.py"
clang++ -O3 -std=c++17 -ffp-contract=off -Wall -Wextra -DCOUNTS "$S/triples.cpp" -o "$G/counts"
python3 -B "$S/nulls.py" 0 &
first=$!
python3 -B "$S/nulls.py" 1
wait "$first"
python3 -B "$S/nulls.py"
python3 -B "$S/verify.py"
```

Main source selection and hashes are in [sources.json](../../results/work/W674/sources.json) and [release.json](../../results/work/W674/release.json). The first uses repository/revision paths relative to raw.githubusercontent.com. Lua Git blob identities are checked, including reused identical blobs. Acquisition times were 414.6 and 228.5 seconds including network waits. The public Binoculars text was served with LF. Its first comparison to the historical Windows hash failed. Reproducing CRLF gave the recorded digest, and the numeric mask digests matched byte for byte. No program from the mirrors ran.

| Component | Count | Measured seconds |
|---|---:|---:|
| Initial Lua, omitted Lua, independent tokenizer | 1,875 + 20, then 1,895 | 12.69 + 10.52 + 6.94 |
| Historical call-site retrieval and scan | 252 paths | 94.01 |
| Index rules | 11 × 82 widths | 4.99 |
| A and B low, independent repeats | 7,499,776 and 301,989,888 position seeds | 0.71 + 7.36, then 1.05 + 7.09 |
| B extension | 77,007,421,440 position seeds | 988.57 |
| Rooms, frames and later perk schedule | 101,711,872 + 36,864,000 + 4,294,967,296 position seeds | 3.05 + 2.49 + 47.35 |
| Coupled low, grouped parts 0–95 and 96–127 | 1,073,741,824 + 2,415,919,104 + 805,306,368 worlds | 1,574.68 + 1,381.50 + 483.02 |
| Port comparison, partition reconciliation, procedural calls | 1,048,576 zero products plus positive replays, 559 streams | 45.47 + 1.10 + 1.81 |
| Full distances and 28-offset check | 7,499,884 inputs | 50.23 |

Independent jobs overlapped with at most two compute-heavy processes. Durations above are for individual runs. The declaration of each follow-up preceded its computation. Late follow-ups are grouped above for reference.

## Results

### Which shuffle is actually in the sources?

* [Noitool's integer dispatch](https://github.com/TwoAbove/noita-tools/blob/d9d6137d22d6970a685e797bcb585bfd875fc017/src/services/SeedInfo/random/rngWasm.ts#L9-L20) sends integer bounds to [RandomInt](https://github.com/TwoAbove/noita-tools/blob/d9d6137d22d6970a685e797bcb585bfd875fc017/src/services/SeedInfo/wasm/entries/rng.zig#L18-L32). The adjacent rounding code rounds noninteger **bounds**. [NollaPrng](https://github.com/TwoAbove/noita-tools/blob/d9d6137d22d6970a685e797bcb585bfd875fc017/src/services/SeedInfo/wasm/core/nolla_prng.zig#L77-L146) takes one Next and truncates a positive range of size max−min+1. [C++](https://github.com/TwoAbove/noita-tools/blob/d9d6137d22d6970a685e797bcb585bfd875fc017/src/services/SeedInfo/noita_random/src/noita_random.cpp#L39-L53) agrees. Both [Wand](https://github.com/TwoAbove/noita-tools/blob/d9d6137d22d6970a685e797bcb585bfd875fc017/src/services/SeedInfo/infoHandler/InfoProviders/Wand.ts#L478-L486) and [Perk](https://github.com/TwoAbove/noita-tools/blob/d9d6137d22d6970a685e797bcb585bfd875fc017/src/services/SeedInfo/infoHandler/InfoProviders/Perk/index.ts#L182-L192) use the descending swaps with Random(0,i). [Telescope shuffleTable](https://github.com/Lymm37/noita-telescope/blob/9e8b8a085649115630225b1b74563f91a53c02b4/js/utils.js#L141-L148) and [its PRNG](https://github.com/Lymm37/noita-telescope/blob/9e8b8a085649115630225b1b74563f91a53c02b4/js/nolla_prng.js#L241-L282) do the same.
* [The release wand generator](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/gun/procedural/gun_procedural.lua#L371-L380) swaps with Random(1,i) in Lua. For remaining length n=i+1 in the zero-based description, subtracting one from Random(1,n) gives the same inclusive rule. Its actual variable lists have four and two elements. [Release gun.lua](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/gun/gun.lua#L161-L178) seeds with frame/frame, **removes** the chosen element, appends it into a fresh array and includes a final singleton draw. [Utilities](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/lib/utilities.lua#L6-L55) supply a real-valued rand, plus coordinate-based helpers that increment y and reseed. A reverse pass chooses a weighted entry without shuffling.
* [Release perks](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/perks/perk.lua#L16-L139) contain commented-out shuffle_array calls. The active routine repeatedly samples from an initially 74-entry eligible pool, retains stackables, refills as needed, and rotates the 100 selections. [Later perks](https://github.com/oshinop/noita-data/blob/c3f3395ed51aad825cf63b40e0f6bba5d3a7c17c/scripts/perks/perk.lua#L32-L120) and [Telescope](https://github.com/Lymm37/noita-telescope/blob/9e8b8a085649115630225b1b74563f91a53c02b4/js/perks.js#L678-L723) agree on the default schedule. Of 106 definitions, 103 enter the pool, 54 stack, and 25 stackable entries add a bound draw. Two calls per stackable plus 25 consume 133 steps even when a bound is one. Length before the shuffle is 103–126 by the per-entry bounds. This rules out the literal 83-entry default deck.

### Exact index comparison

[Lua locators](../../results/work/W674/lua.json) cover 321 early, 610 release and 944 later files (1,875 file versions). After approximate comment removal they have 3/7/8 descending loops, 2/3/4 indexed swaps, 49/127/163 procedural-call matches, 3/4/5 direct or aliased calls with upper argument i, and 2/2/9 literal integer seed pairs. I checked the swap, descending, alias, rounding and constant candidates in context. There are zero target literals in the raw scan. The three later PM-constant matches use the signed-int limit in other contexts. The [early helper](https://github.com/defektu/noita-early-access-data/blob/a3937039fbdb2b743672bebe11088e4c694c4b4a/data/scripts/gun/procedural/gun_procedural.lua#L371-L380) and [wand_petri](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/gun/procedural/wand_petri.lua#L393-L402) have Random(n) on a one-based table. Modern [one-argument semantics](https://github.com/vitaminmoo/noita-tools/blob/5fc3513393dea45efabf33e57b1a61d03e6a02b8/crates/noita-rng/src/rng.rs#L279-L306) allow zero. On the posted stream the hypothetical 83-element call selects zero at remaining lengths 35, 18, 3 and 2. Interpreting it instead as uniform 1..n gives the ordinary inclusive path. This does not resolve historical engine behavior.

[Boundary counts](../../results/work/W674/rounding.json) span 82 × 2,147,483,646 = 176,093,658,972 legal (i,s) pairs per rule. Binary search locates each of 3,403 monotone transitions per rule. The exact nearest transition into j is ceil((2j−1)p/(2i)), the inclusive one ceil(jp/(i+1)). Check neighboring states and sum lengths of differing intervals, independently checking the sum of absolute boundary shifts. C denotes the [Rust port](https://github.com/vitaminmoo/noita-tools/blob/5fc3513393dea45efabf33e57b1a61d03e6a02b8/crates/noita-rng/src/rng.rs#L279-L337) scale 4.656612875e−10 and f is binary32. All rows except “even” round nearest by adding ½ and flooring where applicable.

| Rule | Disagreements with exact nearest | Posted swap differences |
|---|---:|---:|
| Integer reference | 0 | 0 |
| Inclusive floor((i+1)·s/p), Noitool/Telescope | 41,505,943,882 | 15 |
| Inclusive floor((i+1)·(s·C)), Rust | 41,505,943,787 | 15 |
| Round i·Next() in double | 0 | 0 |
| Round i·(s·C) in double | 209 | 0 |
| Round i·f(s/p), Wasm zero-argument | 75,263 | 0 |
| Round i·f(s·C), Lua-style rand | 75,263 | 0 |
| Round f(i·f(s·C)), Randomf | 169,115 | 0 |
| Even round f(i·(s/p)) | 156,892 | 0 |
| Pair bins of Random(0,2i−1), quotient scale | 0 | 0 |
| Same construction, stored scale | 209 | 0 |

Noitool's integer rule differs from the posted rule in 23.57% of all pairs. The Rust inclusive rule differs from exact inclusive on just 185 pairs. At i=2, s=536870912, inclusive picks 0 and nearest picks 1. At i=7, s=1994091958, scaled double nearest picks 6 and reference nearest picks 7. On the supplied state, two independent implementations (direct swaps and Schrage steps with a position map) agree on the entire 83-slot permutation and state 278659395. I checked the nine index-zero values from trigrams.csv in native order. The inclusive negative control gives E1=51 instead of 50. With uniform s/p, floor((1+floor(2i·s/p))/2) equals floor(½+i·s/p) identically. That and double Next demonstrate how the exact rule could be built. Neither composition was found as a shuffle in the scanned sources.

### Position arithmetic and calibration

The [integer seed model](../../scripts/noita_native_rng.py) adjusts x and y using the two low twelve-bit fields of ws XOR 0x93262e6f, forms two truncating words, mixes them with ws, maps the hash g to an initial PM value and takes 1+(ws mod 4) warm-up steps. Hence at distance d the required mapped value is target × 16807^(−1−(ws mod 4)−d) mod p. The C++ filter retains a superset around twice each such value. The [map](https://github.com/vitaminmoo/noita-tools/blob/5fc3513393dea45efabf33e57b1a61d03e6a02b8/crates/noita-rng/src/batch.rs#L560-L581) adjusts g by −17..+3 before a right shift then adds at most one. Testing offsets −6..+19 modulo 2³² covers both parities. The independent pass builds exact hash preimages, checks the low bits instead of high bits and changes the arithmetic order and world iteration. It reuses coordinate inputs across 256 high bytes. Every hit receives an independent forward check.

* [Controls](../../results/work/W674/controls.json) passed 10,053 seed comparisons including eight published states and ten four-draw vectors, both planted distances and the one-step-outside rejection through both filter sizes. All 11,176 A row sums, all 18 B row sums for the low 24 bits, and all hit lists agreed on replay. The first 2²⁴ pilot took 0.521 s, projecting 2,401 s over 18 full ranges. The grouped 2²⁶ benchmark took 0.633 s, projecting 730 s. The pilot and control inputs receive no additional search credit.
* [A](../../results/work/W674/primary.json) made 7,499,776 position calls, 7,425,792 distinct triples. Grid, temple, cell, west and east counts were 4,460,544 / 458,752 / 860,160 / 860,160 / 860,160. **Zero target hits**. Of 999 random states 29 matched at least once. The any-hit plus-one upper tail is 1 for the observed zero, and the union bound on a random target matching is 0.034924.
* [B low](../../results/work/W674/broad.json) and [remaining high bytes](../../results/work/W674/extension.json) cover 77,309,411,328 position seeds. All 364 target hits fell above the 24-bit pilot. Counts at d=0..9 were **46, 31, 34, 31, 32, 34, 40, 40, 37, 39**. Nine uniform controls gave 318, 387, 362, 369, 332, 370, 356, 388 and 380 hits, with 27–46 immediate. The exact mean over uniform targets is 360.0000003 by linearity, even with repeated candidate states. For example, world 44038437 at (−32,1410) reaches 234899046 immediately. A world selected for matching has little evidential value here. W671’s 10,028 × 59 grid overlaps 20,992 distinct A triples and 110,308 B triples. B contains 469,248 A triples. Counts remain separate.
* [97 room and literal pairs](../../results/work/W674/rooms.json), 101,711,872 calls, gave one hit versus three of nine control targets with one each. World **451203** at **(35818,6530)** gives **1426112823**, then reaches the target at d=3. This is the first perk position in the fourth temple of the first east parallel world under [Telescope's layout](https://github.com/Lymm37/noita-telescope/blob/9e8b8a085649115630225b1b74563f91a53c02b4/js/perks.js#L850-L886). The corresponding [pickup code](https://github.com/oshinop/noita-data/blob/c3f3395ed51aad825cf63b40e0f6bba5d3a7c17c/scripts/perks/perk.lua#L320-L329) uses a single destruction roll. No three-draw handoff to a shuffle is shown. [Frame pairs](../../results/work/W674/frames.json) gave zero hits on 36,864,000 calls across all ten targets.
* [Later perk schedule](../../results/work/W674/perk_replay.json) over all worlds at d=133 gave **3406958068** and **3801724666**. Both seed to 1401469469 and reach exactly 234899046 with **111 entries**. Nine controls gave 4, 2, 4, 3, 1, 1, 2, 1 and 0 matches. Direct scaled sampling and independently indexed powers with division agree on all twenty matched deck lengths. None can start the posted shuffle.

### Cross-port controls and direct initialization

[Telescope](https://github.com/Lymm37/noita-telescope/blob/9e8b8a085649115630225b1b74563f91a53c02b4/js/nolla_prng.js#L73-L112) maps g by truncating (g/4294967295)·2147483639+1. Monotone lower bounds give exactly the same hash preimage sets as the integer method for each of the ten targets at all required warm-ups and d=0..9. The Rust table has a defined padding entry at g=0xffffffff. The shorter Zig table as printed has no index 17, so this search uses Rust's definition there.

The JS assignment of the second input word substitutes 2 for an exactly zero floating product, where the integer port uses 0. No cancellation of a nonzero y product is possible on A/B (checked by inverting the odd x coefficient for every possible negative adjusted y). Adjusted y=0 occurs in B at the origin on 2²⁰ worlds. All these states differ between ports, with zero hits on either side. A has no such inputs. The [port receipt](../../results/work/W674/ports.json) checks B and the initial coupled partition. The final audit checks positive cases across all partitions.

Direct initialization always has an inverse. For a required effective state v in 1..p−1, take n=v, or n=2v and 2v+1 when those words are ≥p. The latter pair halves to the same effective integer before the next step. For placement, first undo one additional step and XOR n with 0x0e4bc7e0. Thus the direct and placement paths each admit 16 exact world/d pairs for the target. At d=0 they give world 234899046 itself and world 1055879349 respectively. Neither supplies a reason to choose that world. W671’s later placement follow-up also reports the immediate inverse, considers longer placement offsets, and checks 180,504 versioned positions for its 10,028 worlds. That subset of the full scan here, including its 95,801 distinct triples, adds no independent evidence.

### Coupled worlds

Using the normal array from [Binoculars](https://gitlab.com/realgonzogames/lymms-binoculars/-/blob/96e233eccdb6738485cd17f0f7ad6a498501643d/lymmsbinoculars.py) plus the [recorded cell changes](../../results/eye_placement_trace_20261025/MAP_AND_COMMUNITY.json), I reproduced both mask hashes and all 108 [example initializer positions](../../results/eye_placement_trace_20261025/EXAMPLE_LOCATIONS.csv). The placement control also checked 200 random worlds and boundary cases against Python. The literal PM scale, unsigned XOR, one initial advance, candidate retries and two independent static masks matter here. A shared stream produces the E/W cell before the side-dependent translation. Each accepted position is then independently seeded with the unmodified world. These are hypothetical offline inputs for authoring. The [placement trace](../EYE_PLACEMENT_TRACE_20261025.md) shows that the game selects existing content by ID.

The first 2²⁰ coupled worlds took 1.067 s and projected above 40 minutes, so the first implementation covered 2³⁰. Replaying the pilot via the grouped implementation gave the same 12,022,488 candidate attempts, 10,029,938 position calls, 18,874,368 versioned positions and hit lists. The grouped pilot on ten fresh timing targets took 1.718 s, projecting 1,760 seconds on one CPU for all remaining triples. Its 319 control worlds include the three singleton exceptions and boundary triples. The full extension uses the original ten targets. When both masks choose the same cell on the same attempt, one position-hash call serves both versions on that side, even if they assign different slots.

Both masks placed every slot in every modeled world. The [partition audit](../../results/work/W674/audit.json) accounts for 49,239,066,937 world-weighted cell attempts, 41,082,453,148 position hash calls and all 77,309,411,328 versioned positions. Its first total check failed because the grouped output stores missing counts separately and the first summary code read elapsed seconds in their place. Correcting that field reference reconciled the counts without changing or rerunning the searches. No matched input in these menus disagreed with the floating route. No same-target direct-initialization world also matched at the examined positions.

| Exact target hits within 0..9 advances | d=0 | d=0..9 | Range for nine controls, d=0..9 |
|---|---:|---:|---:|
| Historical static mask | 26 | 214 | 157–202 |
| Later static mask | 25 | 212 | 157–198 |
| Distinct (world, slot) across masks | 31 | 241 | 179–233 |
| Distinct (world, x, y) | 27 | 222 | 165–214 |
| Combined calls | 27 | 223 | 165–215 |

For example, **world 44541219** places E3 at **(20528,10304)** in both masks and gives the exact state immediately. The 222 distinct inputs belong to 222 different worlds. Two of the 364 fixed hits are selected in their worlds, both at different slots from the reference example. The W3 reference coordinate becomes W2 in world 554453822 (d=9), and E5’s becomes E3 in world 4235364544 (d=8). Zero retain the reference slot. Full records for the original ten targets are in [low pilot](../../results/work/W674/coupled_pilot.json), [low remainder](../../results/work/W674/coupled.json), [grouped part one](../../results/work/W674/part_0_96.json) and [part two](../../results/work/W674/part_96_128.json).

### Additional source and stream controls

The [20 additional texts](../../results/work/W674/omitted.json) contain 13 distinct Git blobs. They add 30 variable-range and nine procedural sites, with no additional shuffle, literal pair, descending loop or rounding candidate. The multiline [tokenizer](../../results/work/W674/lex.json) confirmed all nine swaps, 18 descending loops, four Random(i) and five Random(1,i) spellings, zero Random(0,i) in these Lua files, and no decimal target token. It reproduced both perk lists field by field. The independent string/comment controls passed. These counts describe file versions and exact variable spellings.

The [historical check](../../results/work/W674/history.json) found 219 available paths and 48 distinct texts. All six paths were unavailable on the final 2023 row, and gun_procedural_better.lua was missing in 27 earlier rows. Within this sample, the ordinary generator changes from [Random(i) on 20 November 2019](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2114008103684897778/scripts/gun/procedural/gun_procedural.lua) to [Random(1,i) on 29 November](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/8897896561223404786/scripts/gun/procedural/gun_procedural.lua). The perk helper with that inclusive swap appears between the [15 April](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/9097083208358153741/scripts/perks/perk.lua) and [22 April 2021](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5216866469007282729/scripts/perks/perk.lua) snapshots. The removal loop, reverse weighted pick and duplicate cleanup supply no nearest-index shuffle.

[Procedural continuity](../../results/work/W674/procedural.json) failed on all 559 immediate starts, including 73 for the reported state. Incrementing y never preserved all 82 states or the posted-rule indices for that start, under either tested adapter. Every persistent-stream control passed.

[Exact distance calculation](../../results/work/W674/distance.json) uses the coprime factors 2, 9, 7, 11, 31, 151 and 331 of p−1. For each factor m, powers of 16807^((p−1)/m) give m distinct residues. Project the start and target into each subgroup, subtract logs, combine by the Chinese remainder theorem and verify the resulting displacement by powering. All 7,499,884 checks passed. There were **zero** hits at 82k or 83k, k=1..9, versus 50 hits across 49/999 control states (upper tail 1). The independent state lookup agreed for all 28 distances. The 29,999,536-byte little-endian uint32 distance vector stays in ignored generated storage, ordered by primary.log row, then the 108 example rows, worlds ascending per row.

### Fresh coupled-world calibration

The two [replay partitions](../../results/work/W674/nulls.json) took 1,207.56 and 1,355.33 seconds in parallel. The first comparison of the original ten hit lists failed because the replay output omits the redundant start-state column. I recomputed that state from world and coordinates and independently from the target and distance, then compared like fields. Every original record agreed. The following cells give the upper rank including the observation out of 2,000, then the corrected probability.

| Count | Any d=0..9 | Immediate only |
|---|---:|---:|
| Historical | 20 / 0.20 | 82 / 0.82 |
| Later | 24 / 0.24 | 132 / 1.00 |
| World and slot union | 53 / 0.53 | 67 / 0.67 |
| Distinct position inputs | 37 / 0.37 | 94 / 0.94 |
| Combined calls | 32 / 0.32 | 96 / 0.96 |

Nineteen fresh targets gave at least 214 historical hits. The nominal 20/2000 = .010 becomes .20 after the declared 20 comparisons. Neither map supplies a convincing excess. The two masks are closely related and cannot be treated as independent confirmations.

The [final check](../../results/work/W674/verified.json) replayed all 383,041 positive calls from coordinates to targets, independently recomputed 20,090 counts and their ranks, and checked source and bulk digests in 16.55 seconds. Its initial log check expected the wrong key names for the extension receipt, corrected before the successful full check. All 35 JSON files parsed and totaled 1,021,871 bytes. The largest was 305,154 bytes. Python syntax and both C++ compilation modes passed. No changes were staged.

## Limits

This tests the provenance of the published deal. [W671](WORK_W671.md) separately reports the uniquely matching state for the posted rule. The negative attribution here leaves that result intact. The game’s native authoring tools, missing or beta-only revisions, calculated aliases, alternative salts, arbitrary fractional inputs, custom maps, delayed starts outside the menu and unrelated methods remain open. The public ports and unpacked mirrors are third-party evidence. The source checks cannot certify the behavior of every historical executable. The null randomizes the proposed PM target, conditional on the coordinate sets and two maps. It cannot measure the probability of developer intent. The coupled count check was motivated by the exposed data.

This was a verification screen, with no fitted keys, body decryption, candidate plaintext or recovery gate. Only the nine first labels entered the shuffle comparison. No downloaded program was executed or posted, no software was installed, and staging and committing are left to the job script.

## Next

If a dated author-side implementation becomes public, trace its initial state and its conversion of one unit draw into a swap index against all 82 posted draws. Allow 30–60 minutes. The present source samples and full unsigned scans give no reason to prioritize another arbitrarily chosen world.

WORK_SUMMARY id=W674 verdict=NOTHING readable=no gate=none eye_data=yes minutes=74
