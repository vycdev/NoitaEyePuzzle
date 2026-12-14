# W688 — Trace the deal through dated Poro routines and seed calls (Codex worker, GPT-6, 2026-12-14 07:42:13–08:28:43 UTC)

## Result
No documented Poro shuffle examined here produces all nine Eye labels. The named shuffle first appears in 2017, after the integer sampler changed to truncation.

The parent of the September 2014 change has both required operations. A caller-written loop using its rounded integer draw and swap-pop reproduces all nine from 234899046.

The 2020 math helpers also work in a hand-written loop. Seven ordered cards force the same pre-deal state across all eight tested PM rules, but they do not identify the caller or when it stopped.

No second from the eight UTC minutes reaches that state under the tested setups. This supplies no authoring date, attribution or plaintext.

## Test as fixed before running

Initial protocol written before source classification, seed calculations or Eye replay. The nine c0 labels and S are public. The queue and the community [handoff](https://github.com/lamia-zamia/Noita_eyes/blob/main/noita_research_handoff/HANDOFF.md) already suggest that the old integer rule rounded. [W671](WORK_W671.md) counted the deal and [W677](WORK_W677.md) checked truncation and the menu. [W674](WORK_W674.md) tested ports, Lua, coordinates and scale differences. Targeted ledger and research-map searches (Poro, VectorShuffle, VectorRandomElement, LGM, Park-Miller, 16807 and the posted state) turned up earlier literal PM removal work including the October 11 independent letter-seeded GAK entry, no equivalent dated call and seed test. No new credit for rediscovering the tail.

* Inspect public text only in gummikana/poro, revisions b18bd501, d8290a6b, fd625d35, d6b5388e, 1036cad2, 873a488a, fa1c1e61 and each first parent. Pin full SHAs and the three files under source/utils (random/random.h, random/random.cpp, vector_utils/vector_utils.h). Trace enabled defaults, free versus explicit global/local calls, precision, seed types, startup advances, singleton and loop direction. Distinguish a source-defined matching shuffle from a possible same-revision caller assembling VectorRandomElement plus swap-pop, a hand-written descending loop, or a splice across versions. Require a documented same-revision path through seeding, sampling and ordering and exact nine-card agreement to attribute a routine. Distinguish a construction from evidence the author used it. Missing history stays open.
* Read c0 from data/derived/messages.json in engine order E1,W1,E2,W2,E3,W3,E4,W4,E5 and reconstruct from data/derived/trigrams.csv independently. Check W671/deck.json against separate arithmetic. Use identity 0..82, swap i down from 82 with the selected j. Tail slots 74..82 in ascending order must match exactly. For swap-pop reverse the removal order into those slots. Check both nine-step and full endpoints, including exhaustion where supported. Baseline S=234899046, p=2147483647, multiplier 16807, advance first, R(i+1)=floor((i*s+floor(p/2))/p). Truncation is a negative control. No plaintext or fitted-key work.
* For every PM seed path, invert the fixed state S before the deal over 1..p−1 (check p separately if admissible), after actual seeding and no setup or one prior shuffle of 9,27,30,74,82,83 distinct items on the same stream. Include actual draw counts, separate constructed variants and deduplicate aliases. A prior shuffle consumes draws on a separate array. No arbitrary offsets, dates or worlds. Forward-check every inverse, all swaps, states and ten subsequent draws at each stop with independent scalar arithmetic. Include 1, p−1 and both sides of index and seed conversion boundaries. Reject or qualify unsupported compiler/library assumptions.
* Time test only against explicitly UTC-labelled minutes of the Stage 3 table in notes/gather/GATHER_2232.md. Take the eight minute tokens immediately followed by UTC, including the final updated 14:42 on its row's date. Do not silently add built 14:03, other unzoned times, later sections or version strings. Count seconds 00..59 inclusive each. Report the exact union of states reached just before the deal from those seconds over all paths and setups divided by p−1, under a uniform nonzero-state null. Include a known-hit timestamp control and independent enumeration. Require a replayed exact second reaching S, nine matches and coverage ≤.01 for a time candidate. No credit for the year or a near miss. A covered negative closes just its menu. No new SIGNAL for source compatibility alone.

### Follow-up 1 — Close gaps in the source timeline

The sampled files place the rounded sampler and both named vector helpers at different dates. Before a wider history check, fix the scope to the three paths on the ancestry of fa1c1e61, the public default and any additional public Poro branch/tag tips with distinct path history, subject to anonymous API availability. Trace file-changing revisions between the snapshots, including the first default-global change and first vector pick. Check the two missing path observations against directory or history data and inspect the direct Poro macro include where present. Check whether a rounded global/local integer or template implementation actually coexists with either helper. Require source agreement to extend the sample conclusion. No inference to missing revisions or private code.

### Follow-up 2 — Quantify exact-path ambiguities

Fix before numeric replay. Primary named shuffle uses a fresh local and includes i=0. Its internal state after return is diagnostic only. Two same-seed named calls restart. For possible continuing loops, cross no warm-up / one warm-up with setup N−1 / N draws plus zero setup. Separate R with a forced warm-up as a splice if absent from source. Also test rounding the public Randomf(0,i) result half up by hand in its actual binary32 precision, and the equivalent double route through Randomd when present. Include free FastRandom under explicit wrapping assumptions and the old C rand path only under a named model, never count those as PM time evidence. Test the direct argument S as well as aligning to S. Keep aliases separate in meaning, merged in coverage.

For all source PM samplers, determine whether **any** other state could rescue the named path. Derive monotone first/second-pick intervals and filter exact modular intersections to all nine, including the displaced-label swap. Cross-check by an independent complete route and controls from synthetic, shuffled and boundary seeds. Count all 82 widths' exact cut differences, map every differing stored-scale state back to its pre-deal state, and check if any such state agrees on the first nine while changing the undealt order. Repeat for float rounding if feasible. Require exact agreement for equivalence, report disagreement witnesses. No statistical reinterpretation of the public nine.

### Follow-up 3 — Seed type sensitivity

A later path-history entry after the requested 2020 snapshot changes the shuffle argument from unsigned int to a template. Test one extra, explicitly hypothetical conversion, integer Unix seconds or 1..p through binary32 before the new double setter. Use the same setups, inversion, time union and pass rule, with an additional combined coverage bound. This is separate from direct integers, which need no binary32 conversion in the requested versions. Include all preimages of p-related jumps and singleton controls. For FastRandom, cover the full wrapped recurrence if practical to test whether an older free call could produce the nine at some other seed. No clocks added.

### Follow-up 2 implementation choices

For the additional all-state check use independent filtering from opposite ends of the forced pick vector, then physical replay. Use 32 random ordered nine-tuples without replacement and 32 common seed plants per rule (Python Random(688), including 1, p−1 and first-width boundaries). For the non-PM wrapping control check the full mod 2³¹ output quotient, control it on 1, S and p−1 and a permuted tuple, and cross-check through a second pair of draws. Count no evidence from null attrition alone. For stored versus exact comparisons enumerate all reachable disagreements at each width, independently verify each exceptional seed's two full permutations and classify nine-slot and full-order differences. No extension into other message fields.

### Follow-up 4 — Look for caller evidence

The 2014 parent contains VectorRemove alongside the rounded free function. That can implement the observed order if someone supplies the loop. Check the strongest counter-hypothesis, a caller actually doing so. Inspect small public source texts scoped to Poro's utility implementations, tests and examples for randomness and container/deck handling in 217562cf (last requested rounded snapshot) and fa1c1e61 (requested later branch). Select by relevant path, include direct companions, and log selection and missing paths. Seek a documented descending shuffle or repeated swap-pop with the matching sampler, or a call site showing a different seed conversion / draw count. Require source and exact replay before credit. No general absence claim from a filename filter, no unrelated repositories, release binaries or outside date search.

### Follow-up 5 — When could precision distinguish a continuing stream?

W674 counted conflicting bins. A stronger question asks when the very first such bin is reachable from this deal. Freeze three comparisons, Poro rounded vs exact rounded, Poro inclusive vs exact inclusive, and hand-rounded Poro Randomf vs exact rounded. For widths 1..83, find the earliest differing index after each of 9, 82 and 83 draws from S, allowing any width per draw. Separately find it for repeated complete descending 83-card decks with and without a singleton. Use complete modular-cycle arithmetic over the exceptional bins. Require discrete-log verification, independent arithmetic at both sides and independent first-hit checking. Check synthetic cases reaching discrepancies immediately and after a phase wrap. This supplies precision limits, no new label test or source attribution.

### Follow-up 6 — Test arithmetic robustness and reconcile W677

The two float first-bin counts differ by one between W688 and W677. Compare W677 V06's actual operation order with Poro Randomf rounded by hand across all i=1..82 transitions and record a witness. Check whether ordinary binary64 rounding vs retaining wider intermediate precision can change either of the source integer laws, with the same decimal scale. Bound the exact distance from every integer cut using rational arithmetic, replay both sides with 53 and 64 significant bits and separate/fused final addition. If the bound fails, limit any result to the explicitly replayed models. As a second check on the first achievable disagreement, scan forward from S to the first visited exceptional state for each of the three schedules with unrestricted widths, with no discrete logs.

### Follow-up 7 — Remove the filename filter on utility callers

The first caller sample was sparse. Search both entire utility trees (source/utils and source/game_utils) and the top-level source/poro/tests at the same two pins, C/C++ text as in Follow-up 4, files ≤64 KiB, deduplicating by blob and retrieving serially. This checks for anonymous callers in utilities with unrelated filenames. Record all occurrences of random, seed, shuffle, rand, LGM and the named vector removal routines plus the generator constants. Inspect positive contexts and apply the same source and replay criterion. No extension into bundled third-party engines or other projects.

### Follow-up 8 — Poro's own paired math helpers

The utility scan located adjacent as::Math::round and as::Math::random functions. Check both pins and the declared Number type. Freeze a hand-written descending loop with three candidate j rules, Math::round(i * Math::random()), Math::round(i * Rndm::Random()), Math::floor((i+1) * Math::random()). Rndm::Float(0,i) then Math::round is the already tested binary32 product when the defaults agree. Use each published return type and constant, no clamping. Compare S and every nonzero PM state via the two exhaustive routes with 1, p−1 and boundary plants, the same time menu where applicable, all swaps and next ten draws, and the first disagreement versus exact arithmetic. Only an observed loop qualifies as a documented shuffle. A wrapper alone earns no provenance or time credit.

### Follow-up 9 — State lifetime, removal direction and reuse

In the two public vector signatures the identity array and state lifetime are distinct choices. Make an explicit dispatch table from the 14 requested snapshots. For the published local shuffle replay a prior call on each of the six sizes with the same argument. Check that the second invocation restarts and that a separate global stream remains untouched. For the global swap-pop pair also check chronological removals (E1 taken first) against the full stored-scale PM domain with a native-orientation plant. W677 already covered reversal for exact arithmetic. As a sensitivity check on the primary separate-array assumption, let a prior 83-card shuffle persist on the deal array. Use the same rule for both passes and only the aligned inputs already defined, for continuing N−1/N and fresh named calls. For N=9, check whether using that prior permutation as the panel order (in either direction) would retain the nine matched slots. Use the fixed R,T,F rules. No other orders, initial decks, dates, additional seed search or significance credit. Independently compose permutations and replay physically. No caller inference without source.

### Follow-up 10 — Could a different PM seed hide behind a different sampler?

W671 proved that two exact rounded deals sharing six picks have one state. Generalize to the union of eight PM laws (exact rounded and inclusive, stored rounded and inclusive, F and the three as:: wrappers), allowing even independent per-draw law choices. Use the maximum same-index spread across the union of exact integer state bins at each i as a necessary bound on the circular difference between two streams. Propagate differences analytically from both ends of each prefix. Require no positive surviving difference for a universal state-uniqueness claim. A survivor alone is inconclusive. Check tiny and planted controls. For the five nearest variants and separately the three inclusive variants, quantify exactly how many starting states let some pair agree on all nine yet differ on the full permutation, by pulling back all cut disagreements. Check projection onto the nine and full sequence independently, then replay witnesses physically. This addresses whether further observation of the same deal could specify the call.

### Follow-up 10 — Sharpness check

The difference test leaves four possibilities at six picks, none at seven. Test whether any of the four actually permit two different starting states with six matching dealt cards under the same eight-law menu. Intersect their translated index bins for fixed pairs first, then for the looser per-step union if needed. If a pair cannot pass even one width, reject it. Otherwise seek a replayable witness with at most 1,000,000 deterministic samples per surviving difference (Random(688)). Caps remain UNKNOWN. If six is proved impossible also try five. Require distinct legal starts, identical ordered tail of the stated length and independent replay.

### Follow-up 10 — Exact six-card ambiguity for dated integer calls

Separately settle sharpness for just the two documented PM integer laws, old R and later T. For every surviving six-step difference and both orientations, intersect the translated bins and start from the sparsest adjacent pair of support sets. Enumerate modular quotient intervals and check all remaining draws. Cross-check using a second traversal, independent inverse arithmetic and physical witnesses. Require at least one pair with distinct states to establish sharpness for the two dated laws alone. The random pilot remains separate with its original cap.

### Follow-up 11 — Reflection check

The d=18,016,853 six-card count differs by one between the two orientations. Under exact arithmetic replacing both states by p minus the state and swapping sides preserves the positive difference and equality of their indices. Test whether the stored scale accounts for the complete asymmetry. For each of the four positive differences and both orientations, enumerate all pre-deal state pairs where the first six picks can change between stored and exact integer sampling. Compute the net collision change, check both laws by independent physical replay, and require equality of the corrected counts under reflection. Any unexplained difference invalidates the affected six-card census. Check S and its reflection separately. No new Eye input.

## What was run

All code is under [scripts/work/W688](../../scripts/work/W688/). Run from the repository root with `python3 -B scripts/work/W688/NAME.py` for each name below. Python 3.9.6 standard library, curl without login and BSD `date -u`. Public C++ was read as text. No external code was built or executed. Computation times are elapsed seconds per script, with at most two heavy processes. They overlap. The source survey used serial public text requests. [Compact receipts](../../results/work/W688/) use the same names except `history` → `source`, `pins` → `parents` and `boundaries` → `boundary`. After the listed scripts, run `python3 -B scripts/work/W688/audit.py --sources --complete`. This checks the source cache against the [594-file text manifest](../../results/work/W688/public_text.json), cross-checks the numerical receipts and rebuilds the clock union. Without `--sources` the final check works offline from the receipts. Source regeneration uses the recorded branch tips.

| Order | Scripts | Work and measured elapsed seconds |
|---|---|---|
| 1 | history, timeline, pins | Seven changes and parents, 33 path logs across 11 branch tips, source and direct macro checks |
| 2 | callers, utility | Targeted sample then both full utility trees. Broader scan 238.75 s including network |
| 3 | replay, lifetime | Inputs, setups, clocks, call dispatch, lifetime and direction, 9.38 and 2.43 s |
| 4 | census | Two-ended PM enumeration 215.43 s, wrapping control 111.19 s |
| 5 | boundaries, future, precision | Exceptional states and full permutations 307.44 s, phase analysis 38.20 s, independent scan and arithmetic 11.05 s |
| 6 | wrappers | Three helper compositions 61.07 s |
| 7 | ambiguity, sharp, six | State uniqueness and ambiguity 51.71 s, capped witness pilot 186.66 s, exact six-card comparison 1091.14 s |
| 8 | reflection, audit | Sparse scale correction and final cross-check |

`independent.py` is imported. A first pass of boundaries and future was interrupted because the auxiliary cutoff for the exact floor reference started from a nearest threshold and stepped one integer at a time. Corrected its starting point to the analytic floor threshold and replayed both from scratch. No rule or output was selected on that basis. The preliminary rounded counts agreed. The source cache under generated/work_W688 was temporary. The reproducible receipts preserve source pins and digests. The only Eye inputs were data/derived/messages.json and data/derived/trigrams.csv, and the only reference deck read was results/work/W671/deck.json. No fitted key, body analysis, recovery gate, game or world search.

## Results

### Which calls coexist

Full IDs are linked below. Dates are Git committer dates in UTC. [Source manifest](../../results/work/W688/source.json) contains the blob IDs, sizes and SHA-256 values. [Parent checks](../../results/work/W688/parents.json) identify actual changed paths, including two absent 2012 vector directories. R here means the old integer rule with the stored scale, T means its inclusive truncating successor. Both draw once at i=0.

| Change and first parent | Evidence from the two revisions |
|---|---|
| 2012-03-21 [b18bd50168b969c642ff1b338bbc592cca535aa3](https://github.com/gummikana/poro/commit/b18bd50168b969c642ff1b338bbc592cca535aa3) after [114e6ed331791bcfe063e32ead8b5482797da601](https://github.com/gummikana/poro/tree/114e6ed331791bcfe063e32ead8b5482797da601) | Parent free integer uses C rand modulo range. Parent shared LGM via TemplateRandom rounds. Child free integer calls FastRandom. Explicit global and local LGM round without warm-up. No vector header at either path. |
| 2013-01-30 [d8290a6b95ffae729b41512a7da6cd2def098af9](https://github.com/gummikana/poro/commit/d8290a6b95ffae729b41512a7da6cd2def098af9) after [717af7cab0b7e71999b83a26b94993015a47ef7a](https://github.com/gummikana/poro/tree/717af7cab0b7e71999b83a26b94993015a47ef7a) | Default free integer already uses global R, local R also has no warm-up. Only the fast seed changes, to XOR 12 by operator precedence. Neither vector header has a random picker, removal or shuffle. |
| 2014-09-15 [fd625d355b9be4932ddfa5464d0b16aa5c36d97d](https://github.com/gummikana/poro/commit/fd625d355b9be4932ddfa5464d0b16aa5c36d97d) after [217562cf79fab3b9263bddef0f11ad5b4b40a8d9](https://github.com/gummikana/poro/tree/217562cf79fab3b9263bddef0f11ad5b4b40a8d9) | Header changes R to T in both classes and the template, hence also the default free call. VectorRemove exists on both sides. No random element helper or named shuffle. |
| 2016-02-10 [d6b5388e04315451c55bb0ef60e26d9ecc39757a](https://github.com/gummikana/poro/commit/d6b5388e04315451c55bb0ef60e26d9ecc39757a) after [8e94d8d956653aa7cb01b106ccd3cd394250d39b](https://github.com/gummikana/poro/tree/8e94d8d956653aa7cb01b106ccd3cd394250d39b) | Local SetSeed now advances once. Global still zero. T at both. Only removal present among the three vector operations. |
| 2017-12-01 [1036cad24e0dc84908af09de5f3b12a3aec0eb59](https://github.com/gummikana/poro/commit/1036cad24e0dc84908af09de5f3b12a3aec0eb59) after [a2f42ea08790066a9871118a3a91659e703a61e1](https://github.com/gummikana/poro/tree/a2f42ea08790066a9871118a3a91659e703a61e1) | Both have global VectorRandomElement and VectorRemove. Only the child has VectorShuffle, which constructs local T with an unsigned argument converted to double, warms once and includes slot zero. |
| 2019-10-04 [873a488ae71b73e70cf8aab06c30526b9ca92bb7](https://github.com/gummikana/poro/commit/873a488ae71b73e70cf8aab06c30526b9ca92bb7) after [6d225482e0327f32b98528db5c28ea422e208848](https://github.com/gummikana/poro/tree/6d225482e0327f32b98528db5c28ea422e208848) | Both setters now halve arguments ≥p once. Truncation to long is at Next. Neither the warm-up counts nor T changes. Both vector paths present. |
| 2020-03-16 [fa1c1e615161b9125f9c3988b8914de27928b8cb](https://github.com/gummikana/poro/commit/fa1c1e615161b9125f9c3988b8914de27928b8cb) after [97e3f1e7a3fd89e0157cfb16be183dde729b6198](https://github.com/gummikana/poro/tree/97e3f1e7a3fd89e0157cfb16be183dde729b6198) | Each of the three files matches its previous version byte for byte and is unchanged since 873a488a. This is the fix_20200313 tip, distinct from master. |

**Follow-up 1.** The [community chronology](https://github.com/lamia-zamia/Noita_eyes/blob/d375c4a636961beb160977677d9aa7b39a09809b/noita_research_handoff/HANDOFF.md) checks out. The [path histories](../../results/work/W688/timeline.json) cover 50 distinct changes including 46 reachable from fa1c1e61. The full union with tips and requested parents contains 67 snapshots. No tags returned. Of the 50 changes, 18 snapshots have the random element helper and nine have the shuffle. Every one uses T for its integer draw. No enabled C or fast override was needed for any claimed default. External compiler defines remain open.

* [March 2012 rename](https://github.com/gummikana/poro/commit/db767068570783dac73bce2a9803550fa96dcc6b) addresses the b18bd501 local class/free function name clash. [April switch](https://github.com/gummikana/poro/commit/8deca3d190ec1f32c73e49bae2aca975fa73a661) sends free Random through the LGM function. [June selector](https://github.com/gummikana/poro/commit/b4ad6b8e4c08280bdc8358d1d7db9dc0ff8b2acd) names a missing global member on the default branch until the [October correction](https://github.com/gummikana/poro/commit/67b6ceacc53be502e463871f76ee4a26aa365f80). No silent correction or build claim for those sources.
* [VectorRemove](https://github.com/gummikana/poro/commit/3cffa27b3d2f395cca9c3e2b552f01ca3180c0a3) arrives later on January 30, 2013. The [local seeded constructor](https://github.com/gummikana/poro/commit/3850519a2d9fe147ad7033e9ea4425c557e24daf) appears in 2015. [VectorRandomElement](https://github.com/gummikana/poro/commit/c578cd7164fe123e2c1389fc407edbb4c56f0adb) arrives on July 27, 2016. Combining that name or the 2017 loop with the 2014 parent’s integer rule is a cross-version construction.

### Dated replay and the setup menu

In the [last rounded snapshot](https://github.com/gummikana/poro/blob/217562cf79fab3b9263bddef0f11ad5b4b40a8d9/source/utils/random/random.cpp#L33-L105), static initialization takes a separate time reading for the global PM generator. An explicit `SetRandomSeeds(int)` also seeds the C and fast generators, without advancing PM. Either route stores the integer exactly as double. The local object needs its own setter. The 2012 parent’s separate RandomizeValue multiplies a float input by 1024 and computes a one-off value. It has no persistent stream to invert. Both generators advance by Schrage's quotient/remainder step with divisor 127773 and remainder 2836, giving s ← 16807s mod p on 1..p−1. Return u = binary64(s × 4.656612875e−10). The [header](https://github.com/gummikana/poro/blob/217562cf79fab3b9263bddef0f11ad5b4b40a8d9/source/utils/random/random.h#L110-L175) computes R as integer part of i·u+½. T uses (i+1)·u. At i=0 both use a draw. The separate safe free wrapper can skip equal bounds, but neither named path calls it.

**A working same-revision construction.** In 217562cf, seed the global stream with 234899046. For each of nine picks use the [free integer call](https://github.com/gummikana/poro/blob/217562cf79fab3b9263bddef0f11ad5b4b40a8d9/source/utils/random/random.cpp#L124-L137) on 0 through last active slot. Copy the chosen card, call [VectorRemove](https://github.com/gummikana/poro/blob/217562cf79fab3b9263bddef0f11ad5b4b40a8d9/source/utils/vector_utils/vector_utils.h#L34-L50) and store the copy at the descending slot. On a permutation, removing by value finds exactly that slot and fills it from the back. The sequence of removed labels is **33 77 27 34 63 76 36 80 50**. The pick indices are **33 77 27 34 63 76 36 27 50** because the third pick moves 80 to slot 27. In increasing order the tail is **50 80 36 76 63 34 27 77 33**, matching JSON, CSV digits and the physical rows. The loop, choice to stop and placement of copies are supplied here. No evidence for this specific caller surfaced.

**The named paths.** [VectorShuffle and VectorRandomElement](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/utils/vector_utils/vector_utils.h#L177-L198) use [different objects](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/utils/random/random.cpp#L65-L111). VectorShuffle(83,S) warms to 873322936, deals **41 51 81 36 77 64 35 27 78** in increasing tail slots and ends internally at 995601075 after 84 advances. Using **816101205** warms to S. That gives **51** for E1 and matches the other eight, as does global VectorRandomElement followed by swap-pop from S. Draw nine has state 1465118639, giving R=50 and T=51. The T deck differs in 15 swap indices. VectorRandomElement alone leaves its vector untouched. It draws on a singleton and returns a default value without drawing on empty. A named local shuffle discards its object, so the state reported for it cannot be read from the global generator.

| Stop from aligned S | Final state | Next ten raw states in order if the object is retained |
|---|---:|---|
| 9, tail only | 1465118639 | 1201469171 303624256 591725320 130683983 1677415047 149377113 172754848 92839592 1281895022 1253688050 |
| 82, stop at one card | 278659395 | 1914101305 995601075 2022173748 597985214 114023738 841551442 627786552 621421753 1022427310 1919139523 |
| 83, include the singleton | 1914101305 | 995601075 2022173748 597985214 114023738 841551442 627786552 621421753 1022427310 1919139523 1921068768 |

The [replay](../../results/work/W688/replay.json) includes the permutations, indices, hexadecimal Next outputs and example width-83 choices for each continuation. Both 9 and 82 swaps agree with the posted tail. The exact and stored R decks agree everywhere at S. The independent port reduces by folding high Mersenne bits, rounds significands in integer arithmetic, and searches for the chosen value before removal. All 82 W671 states and both swap lists, the permutation and control tail check. No later card was observed in the Eye inputs here.

**Inversion.** For warm-up w and k prior draws on the same object, the required argument before any exceptional conversion is S·16807^(−w−k) mod p. It is unique by invertibility. The second port solves each reverse step by choosing the unique multiple of p that makes the numerator divisible by 16807. For a prior shuffle on N elements use k=N−1 when stopping at one or N when exhausting. Thus for w=0 use the first two columns below and for w=1 use the last two. The middle column is shared. In each cell the advance count precedes its argument.

| Setup size | N−1 | N | N+1 |
|---|---|---|---|
| No setup | — | 0 → 234899046 | 1 → 816101205 |
| 9 | 8 → 12764508 | 9 → 1563305479 | 10 → 340736283 |
| 27 | 26 → 315037197 | 27 → 416942594 | 28 → 1407190715 |
| 30 | 29 → 1152981028 | 30 → 1649875756 | 31 → 2076412158 |
| 74 | 73 → 2079756922 | 74 → 904630005 | 75 → 559189211 |
| 82 | 81 → 54854256 | 82 → 733165706 | 83 → 2025887213 |
| 83 | 82 → 733165706 | 83 → 2025887213 | 84 → 670035262 |

There are 26 ordered schedules and 18 distinct advance counts. The old explicit integer R has w=0. One warm-up followed by old R is a splice unless the caller burns a draw or explicitly rounds a floating value. The later global T has w=0 and the later local T has w=1. The N+1 column models **reuse of a local object**, never two named shuffle calls. A fresh named shuffle has only the w=1 no-setup inverse for alignment regardless of the previous call on a different array. Reaching S says nothing about whether that path deals the nine.

Argument p is a fixed point of the old Schrage code. The later guard sends p to p/2 and truncates on first advance, so its effective integer is 1073741823. Neither adds a solution. The global stored value before the first advance can still be fractional. Zero is outside the domain. The 174 inverse checks include each schedule, both setter eras, three rules and applicable float-argument alternatives. They check setup traces, the complete deals and ten draws at each stop. An additional 5,076 runs use 94 boundary arguments, including 1, p−1 and p.

### Clock test

The [Stage 3 table](../gather/GATHER_2232.md#stage-3--public-build-dating) supplies the following UTC minutes. Every second from 00 to 59 was included, **480 seconds** total.

| UTC minute | Unix start | UTC minute | Unix start |
|---|---:|---|---:|
| 2019-10-11 15:55 | 1570809300 | 2020-11-24 17:58 | 1606240680 |
| 2020-02-24 17:54 | 1582566840 | 2021-04-23 17:11 | 1619197860 |
| 2020-07-15 11:45 | 1594813500 | 2024-08-12 19:13 | 1723489980 |
| 2020-10-29 15:38 | 1603985880 | 2025-01-25 14:42 | 1737816120 |

**Zero hits.** The 18-offset integer union contains exactly **8,640 / 2,147,483,646 = 0.000004023314** of the nonzero PM states. Each separate stop convention and warm-up has 3,360 states. Combining both stops for the global R loop without a warm-up covers 5,760. Either no-setup route alone covers 480. The coverage is the probability of membership for a uniform pre-deal state under this fixed menu. It measures coverage only. Modular powers agree with stepwise evaluation at every tested second. All 576 injected endpoints (first and last second × 8 × 18 × 2 conversions) invert back to a set containing the injected second. The receipt contains all inverse timestamps. In particular 1563305479 after nine setup draws corresponds to 2019-07-16 19:31:19 UTC. It misses every tested minute.

**Follow-up 3.** A [May 2020 template change](https://github.com/gummikana/poro/commit/4a8f27bf0d5b54265e0922f8716834156fd3c53a) allows a caller to pass a float. Integer arguments remain exact. For the hypothetical binary32 conversion, two independent preimage methods (bounded ULP neighborhoods and monotone segment searches) find only 12764508 at offset 8 and 54854254..54854258 at offset 81. Neither is the fresh named w=1 inverse. The minute inputs narrow to 14 distinct arguments. Across all offsets the extra model covers 252 states, with 36 shared with the integer test. The combined union is **8,856 / 2,147,483,646 = 0.000004123896**, again zero hits.

### All-state check and alternate callers

**Follow-ups 2, 4, 7 and 8.** The [targeted caller screen](../../results/work/W688/callers.json) checked 78 path instances, 50 distinct texts. The [wider scan](../../results/work/W688/utility.json) checked 583 C/C++ path instances across 217562cf and fa1c1e61, 379 distinct texts, 2,023,217 bytes, zero files excluded by size. These overlap. The [color utilities](https://github.com/gummikana/poro/blob/217562cf79fab3b9263bddef0f11ad5b4b40a8d9/source/utils/color/color_utils.cpp#L33-L58) pick by index without removing. Hotloader removes listeners. [CRandomValues](https://github.com/gummikana/poro/blob/217562cf79fab3b9263bddef0f11ad5b4b40a8d9/source/utils/random/crandomvalues.h#L45-L61) samples a weighted list without changing it. The [2020 easing code](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/utils/easing/easing.cpp#L14-L22) initializes a local generator with 42589, absent from the inverse table. No matching shuffle caller surfaced. This is a token and context check, with neither a complete call graph nor a scan of all Poro history for callers.

A second compatible construction survives even in 2020. In [2014](https://github.com/gummikana/poro/blob/217562cf79fab3b9263bddef0f11ad5b4b40a8d9/source/game_utils/actionscript/as_math.h#L32-L41) and [2020](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/game_utils/actionscript/as_math.h#L32-L41), `as::Math` supplies both a positive half-up round and a random draw with upper bound `0.9999999f`. [Number is double](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/game_utils/actionscript/actionscript_types.h#L33), but the draw is computed as float. [Rndm](https://github.com/gummikana/poro/blob/fa1c1e615161b9125f9c3988b8914de27928b8cb/source/game_utils/actionscript/actionscript.h#L48-L55) also exposes a unit float widened to double. Write f for binary32 rounding, v=f(u), m=f((1−2⁻²³)·v) and round for positive half-up. These are possible calls in a manual loop, including the versions where free Random truncates.

| Rule on slot i | States matching first 1 / 2 / 3 / 4 picks | States after picks 5 through 9 | Full deck at S |
|---|---|---|---|
| R, round(i·u) | 26188825 / 323376 / 4049 / 50 | 1 1 1 1 1 | D |
| T, floor((i+1)·u) | 25873297 / 314760 / 3899 / 48 | 1 1 1 1 0 | inclusive |
| F, round(f(i·v)) | 26188864 / 323377 / 4049 / 50 | 1 1 1 1 1 | D |
| Math, round(i·m) | 26188864 / 323375 / 4049 / 50 | 1 1 1 1 1 | D |
| Rndm, round(i·v) | 26188864 / 323376 / 4049 / 50 | 1 1 1 1 1 | D |
| MathFloor, floor((i+1)·m) | 25873344 / 314758 / 3899 / 48 | 1 1 1 1 0 | inclusive |
| FastRandom modulo range, conditional wrap | 25886720 / 315200 / 3896 / 58 | 2 0 0 0 0 | neither |

Every nine-pick PM survivor is S. Global Randomd(0,i) rounded by hand is R where available. Rndm::Float(0,i) rounded by hand is F. [Census](../../results/work/W688/census.json) and [wrapper cases](../../results/work/W688/wrappers.json) cover each PM rule over 1..p−1. For a required pair of first states x,y the allowed indices give monotone bins. Intersect the x bin with the y bin pulled back through y=16807x−qp for each feasible integer q. Filter the surviving x on the remaining seven bins. The second pass starts at picks eight and nine, enforces divisibility of y+qp by 16807 and reverses the earlier steps. One route obtains required indices by deletion and the other by updating positions. Known inverse seeds were replayed by both. For each of R,T,F all 32 planted packets had a unique correct hit. The same 32 distinct-label nulls got at most six in each rule. All eight plants per wrapper returned their input states.

For the conditional FastRandom model, step by 214013x+2531011 in wrapping 32-bit arithmetic and take bits 16..30 modulo the active length. Toggling bit 31 never changes a choice, and XOR 12 only relabels seeds. Enumerate all 2³¹ output-relevant states by intersecting the first two high-word constraints via the carry from the low word. A reverse pass starts from every legal ninth high word and low word. All three planted cases recover, a permuted-label control stops at four. This also covers a C rand implementation **if** it uses that recurrence. Signed overflow in the old source and other C libraries are outside the conclusion.

**Follow-up 9.** Reading global T removals E1 first instead of E5 first leaves 25,873,297 / 316,316 / 3,911 / 50 / 1 / 0 PM states, independently checked with two chronological plants. The [lifetime tests](../../results/work/W688/lifetime.json) include 60 fresh-call controls. A second named call on identity restarts. On the same array it composes the permutation with itself and the aligned tail becomes 20 27 38 36 52 0 14 76 28. With a continuing stream and a first shuffled 83-card array, all six R,T,F × singleton choices miss. Using a prior nine-item shuffle as the panel permutation in either direction gives 0/12. R and F alias in those particular trials. These are checks at the aligned arguments only.

### What the last 74 cards and subsequent draws could distinguish

**Follow-ups 2, 5 and 6.** [Boundary results](../../results/work/W688/boundary.json) cover all 3,403 internal cuts over i=1..82. Binary search agrees with exact reference thresholds adjusted by integer-emulated floating arithmetic. Both sides of every boundary were replayed. Each different post-step state at slot i pulls back to one pre-deal state by multiplication by 16807^(i−83) modulo p. Two different index sequences must give different full permutations because the first differing pick freezes a different card forever. Every exceptional seed for R,T,F was replayed through the singleton and ten more draws.

| Compared with the corresponding exact ratio rule | Differing (i,state) pairs | Distinct initial states with different decks | Of those, equal nine-card tail | First possible differing draw from S, then width |
|---|---:|---:|---:|---|
| R | 209 | 209 | 160 | 5,841,083 at 42 |
| T | 185 | 185 | 143 | 5,841,083 at 82 |
| F | 169,115 | 169,113 | 134,021 | 15,096 at 11, 31, 51 or 71 |
| Math | 427,471 | 427,444 | 338,651 | 1,589 at 58 |
| Rndm | 75,263 | 75,262 | 60,289 | 26,805 at 49 |
| MathFloor | 417,679 | 417,653 | 328,957 | 6,389 at 67 |

**Even an adaptive choice among widths 1..83 cannot separate the five nearest variants for the first 1,588 draws from S.** That includes 83 draws during one shuffle followed by another 1,027 draws. It assumes one PM step per choice and the same stream and widths. The first possible Math difference occurs at state 1262117583 and width 58, where it selects 33 instead of 34. This is an upper limit on what such a test could identify. It supplies no evidence for a body rule.

The [phase calculation](../../results/work/W688/future.json) finds each exceptional state's unique draw index e modulo p−1 by projecting onto coprime factors 42,966 and 49,981 of p−1 and combining discrete logs by CRT. The order of 16807 is checked against every prime divisor and every exponent is verified by exponentiation. For a start after h draws, the least positive delay d satisfies d ≡ e−h modulo p−1. For fresh identity decks dealt repeatedly on the same stream it must also satisfy d ≡ 83−i modulo 82 or 83. A second calculation steps through all possible phases, with 2,460 synthetic checks. For example after D at draw 82, repeating 82-draw shuffles first separates R from exact at additional draw 800,777,132. Including the singleton in those subsequent shuffles changes that to 5,841,001. [Direct scans](../../results/work/W688/precision.json) confirm the first unrestricted differences for R,T,F. The helper comparisons also check every earlier draw directly.

The exact decimal products for R and T stay at least 4.69955×10⁻¹² and 9.3991×10⁻¹² from an integer transition respectively. Four correctly rounded normal operations of at least 53 significant bits on these nonnegative quantities incur at most 84·((1+2⁻⁵³)⁴−1) < 3.74×10⁻¹⁴ absolute error. Replaying 165,336 endpoint evaluations with 53/64 significant bits and separate or fused addition changes zero choices. These bounds cover stored-scale integer calls under those precision assumptions. W677's [V06](../../scripts/work/W677/w677_menu.py) instead converts s and p separately to float, multiplies in double and narrows **after** adding ½. It differs from F at 1,897 (i,state) pairs. At i=82 the first-state bin for j=33 ends at 877325599 for F and 877325600 for V06, both inclusive. This accounts for the one-state difference without changing D.

### Seven cards identify the state even when the sampling rule is unknown

**Follow-up 10.** This is a finite statement about descending swaps on a known permutation with one PM advance per pick. In W671, six cards suffice for exact nearest alone. For the union of the eight PM rules in this note, **seven suffice and six can fail**, even when comparing just the two documented integer calls.

1. An ordered dealt prefix fixes each index. Find the card in the current active array and replace it by the last card. The array for the next pick is then known.
2. For each slot i and each required index j, take the earliest and latest integer post-step states producing j under any of the eight PM rules. Use the maximum of latest minus earliest over j as bound Bᵢ. These are inclusive endpoints. Every bound is smaller than p/2.
3. Orient any two distinct states by increasing first post-step state. Their first difference d lies in 1..B₈₂. At later step t+1 the circular distance of 16807ᵗd modulo p to zero cannot exceed B₈₂₋ₜ. This is necessary even if either program switches rules at every step.
4. The surviving positive differences by prefix length 1 through 7 number **38,652,385 → 1,408,261 → 51,981 → 1,939 → 68 → 4 → 0**. Forward modular bands and a backward calculation agree on the decisive sets. All 160 tiny exhaustive controls pass. Empty at seven forces the same pre-deal state by invertibility. It leaves seeding conventions, setup and rule ambiguous.

The [random witness pilot](../../results/work/W688/sharp.json) reached its one-million cap for d=3958695, so that pilot cell is UNKNOWN. For d=18016853 trial 298 found MathFloor from 654956770 and F from 1662832597 both dealing 77 70 17 82 79 34. The separate [exact two-law census](../../results/work/W688/six.json) resolves the first difference too. **R from 1930563662 and T from 386936246 deal 25 78 67 21 66 45, then 42 versus 14.**

For each d, let δₜ be 16807ᵗd reduced into [−(p−1)/2,(p−1)/2]. The second stream's raw state must equal the first plus δₜ as an ordinary integer, since matching bins span less than half the modulus. Intersect the first rule's intervals with the second's translated back by δₜ for every j. Take the union at each width. Start with the adjacent pair minimizing the product of support sizes, enumerate its modular intersections and test the four remaining widths. A second traversal starts from the other interval, steps backward through the resulting ranges and directly evaluates both calls. The two ordered pair lists agree before hashing. The first and last pairs in each cell also pass physical replay. The counts below exclude identical pre-deal states. Each row orders the states by the first **post-step** value.

| d | R first, T second | T first, R second |
|---:|---:|---:|
| 3,958,695 | 115 | 115 |
| 18,016,853 | 1,420,439 | 1,420,438 |
| 22,361,559 | 76,828 | 76,828 |
| 25,936,334 | 75,787 | 75,787 |

The two traversals each checked 131,516,828 candidate pairs and found **3,146,337** distinct-state pairs with equal first six cards. None can match seven.

**Follow-up 11.** Exact mirror symmetry follows because x and p−x select complementary indices i−j and j. No legal state hits an exact tie. Mirroring and exchanging the two streams preserves d. Among the first six steps 32 first states can change an R pick and 23 can change a T pick under the stored scale. Translating those sparse sets by each d in both directions isolates [one lost collision](../../results/work/W688/reflection.json). From 1306580073, draw four has state 1825361100. Exact inclusive picks 68 but T picks 67. The earlier draw at 68 placed card 81 there. The exact result agrees with the rounded stream from 166972253 on 64 68 2 81 75 51. T changes 81 to 67. Restoring that one collision equalizes both orientations in every row. At S all 82 reflected picks still agree with the complementary indices.

The [ambiguity counts](../../results/work/W688/ambiguity.json) also separate state identity from deck identity. For exactly **472,374** starts, all five nearest rules agree on the nine cards while at least two give different remaining orders. For the three inclusive rules this happens at **328,957** starts. To count the sets, split each integer transition at the sorted cutoffs across rules. Transport the resulting unequal index pairs back to the start, then compare their union for all slots with their union over the nine tail slots. A separate pair-by-pair pass and physical witnesses verify the counts. S belongs to neither set.

## Limits

No documented same-version shuffle passed. This negative concerns the public source paths, dated defaults, fixed identity deck and stated seed/clock assumptions. The helper constructions can be written in one version. Neither their existence nor the lack of an observed caller decides what a private tool did. File histories are the public API's path-filtered lists. Missing commits, other names or forks, external build flags, C libraries, atypical arithmetic and other seeding or draw schedules remain open. No tag or installed binary was required or authenticated.

The eight minutes date public updates. They do not date asset creation. No probability was assigned to seeing a superficially plausible calendar year. Only c0 was evaluated. No readable text was sought or selected. The existing public deal is prior information, so neither its replay nor the synthetic identifiability result earns a new Eye signal. The fitted-key gate is untouched.

The 17 result files total 631,373 bytes. The largest is 154,726 bytes. The checks passed offline after the temporary public downloads were removed. Nothing was staged or committed.

## Next

I stopped before the hour because the public paths, six setup sizes and permitted clock minutes are exhausted. The ambiguity proof also rules out rescuing the named shuffle by trying other PM starting states. More offsets or dates would change the question. A newly published authoring call site or independent trace would make it useful to check object lifetime and the singleton against the three continuation vectors here (about 15 minutes).

WORK_SUMMARY id=W688 verdict=NOTHING readable=no gate=none eye_data=yes minutes=47
