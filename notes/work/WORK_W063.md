# W063 — Test the binomial block invariant without a glyph chart (Codex worker, GPT-6.2 Sol, 2026-12-03T09:43:18Z–2026-12-03T10:16:55Z UTC)

## Result

No shared glyph naming gives the four specified Eye transports a common fixed glyph and two blocks of 41.
Closed walks force every transport to preserve the blocks, which puts 69 glyphs in one block.
Two three-passage sets already fail. Deleting any one aligned cell leaves the four-passage contradiction.
The three two-cell repairs that restore the block condition all fail the stronger affine condition.
The conclusion depends on the selected windows being genuine fixed transports. Their historical plaintext-copy validation failed.

## Test as fixed before running

Frozen at 2026-12-03T09:44:58Z, before opening either derived Eye input or running controls. [W005](WORK_W005.md) rejected all four arrows in the increasing-value chart. Targeted ledger and map checks found the declared-chart I2247-6 proposal, the older copy-core validation stop and a separate two-partition crossing test (W016). W063 asks for one shared invariant partition with a common singleton under **any** naming. The Eye cells and arrow direction are unchanged. Read canonical forward `values[1:]` from `data/derived/messages.json`, with body cell 0 at glyph 66, and use the exact W005 slices below. Independently extract the same 101 aligned cells from the positional `data/derived/trigrams.csv` using index `body_cell + 1`. Reuse W005's monic permutation census, input conventions and arrow extraction. The sorted values in the receipt are label identifiers and have no input quadratic signs.

| Passage | Source | Target |
|---:|---|---|
| 8 | E4[71:97] | W4[74:100] |
| 10 | E4[60:85] | E5[61:86] |
| 14 | W4[71:96] | E5[69:94] |
| 17 | W4[37:62] | E5[36:61] |

Validate a partial bijection per passage, keep the first occurrence of every repeated pair and retain the original positional rows for replay. For each of 83 possible singleton labels z and all 16 vectors b of preserve (0) or swap (1) bits, reject any pair with exactly one endpoint equal to z. Allow z to map to itself under either mode. Otherwise impose c(x) XOR c(y) = b_i for every directed pair of map i off the singleton. Propagate on the undirected signed graph and use an exact integer subset-sum over component orientations, including unused isolated labels, to count sides of size 41. Count each unnamed partition once by dividing labelled colorings by two. Report viable singleton/mode combinations and exact counts, plus one explicit balanced witness per viable mode and singleton if any. This screen has 1,328 cells and one joint endpoint. The equations are necessary for the permutation products and their inverses because each primitive fixes zero and permutes the square and nonsquare classes. They are also sufficient to extend the four partial arrows to abstract permutations of this block type, since remaining source and target capacities match separately. No plaintext or specific cipher key is fitted.

The independent route reads the CSV, builds equivalences among two literals per glyph for each mode, detects literal collisions and uses independent coefficient arithmetic to count balanced completions. It must agree cell by cell, including exact counts and rejection stages. Check any witness directly on all original aligned rows, and separately check any independently generated witness on its saved pairs. Compare both solvers to exhaustive balanced namings at orders 5 and 7 on 512 four-arrow packets each, split equally between block-permutation plants and unrestricted partial bijections, seed 20261203063, at full through empty supports sampled uniformly. Also use all single partial bijections at order 5 and all full permutations at order 7, and explicit tiny inputs isolating a forced singleton, a parity contradiction and a balance-only failure.

Generate eight positive packets. Each has one uniform shared renaming and four independently drawn W005 products, restricted to the exact four source supports, with factor counts 2, 3, 4 and 5, rotated by packet index. Draw with replacement from the 1,620 W005 maps, including its 20 monomial controls, with seed 20261203163. Require the exact planted singleton and modes to pass and the true balanced witness to replay in every packet. Generate eight unrestricted controls at the same labeled supports by restricting four independent uniform permutations per packet, seed 20261203263. Run both solvers on every control. Null compatibility is a descriptive benchmark for the binary endpoint and does not provide power for .05 with eight packets. It conditions on observed source supports and omits the copy-window selection procedure.

A replayed zero-witness result is NOTHING for the joint four-transport premise in every shared chart, conditional on the four windows being genuine fixed transports. A replayed witness retains the necessary condition and yields UNCLEAR at this stage. Report the upper add-one tail for the binary endpoint. A calibration or replay mismatch gives UNCLEAR until resolved and recorded. No window selection, tuning, decipherment or owner-gate run.

### Follow-up 1 — Locate and stress-test the contradiction

Protocol recorded at 2026-12-03T09:48:38Z, before computing subset, omission or structure-matched results. The primary run had no solution for the joint four arrows. This follow-up tests which passages matter and whether the result rests on one questionable cell.

Keep the same rows and inventory. Test all 15 nonempty passage subsets under the same exact rule and replay every subset in both implementations. Report all inclusion-minimal incompatible passage sets and give an explicit witness for each maximal compatible subset. For every eligible singleton in the full packet, give four closed walks whose map-incidence vectors independently force all the modes to preserving, or the corresponding independent set of any size implied by that singleton. Give a spanning tree on any same-color component exceeding 41 labels. Derive and verify these from the original aligned pairs, interpreting arrows in reverse only while traversing the symmetric XOR equations. Also find an inclusion-minimal incompatible distinct-pair core by greedy deletions in the fixed passage then first-occurrence order. A core must fail both solvers and every single-row deletion from it must admit a witnessed split. This is a deterministic core and makes no minimum-size claim.

Test all distinct-pair deletions at distances one and two, independently replay every survivor, and compare by removing one or two actual aligned positions (repeated occurrences continue to constrain the pair). If no repair appears by distance two, report the corresponding lower bound. If a repair appears, report exact minimum distance within this menu and independently verify at least one full witness per winning deletion set. Validate the omission rule on a tiny repairable packet with repeated rows. This addresses robustness to individual wrong correspondences, with no change to the primary four-window decision.

For the second null use 1,023 independent packets, seed 20261203363. Per passage and packet, randomly conjugate the arrow within the four strata determined by membership in its source and target support. Sample a separate such bijection for each passage. This preserves exact directed path and cycle lengths and the pairwise and higher-order overlaps among the eight endpoint support sets. It randomizes the particular correspondence between passages. Replay all packets with both solvers. Report binary compatibility and the distribution of largest component sizes under all-preserve on the full join. These are descriptive controls for the frozen selection, without a population or unconditioned significance claim.

### Follow-up 2 — Test affine cycle constraints on surviving passage sets

Protocol recorded at 2026-12-03T09:52:22Z, before computing these results. Use only the maximal compatible passage subsets from Follow-up 1. In primitive-root coordinates write each nonzero field element as g^(s+2t), with s=0 or 1 and t in F41. Each W005 move acts as (s,t) -> (s XOR d, n*t + k_s) with the same nonzero slope n on both blocks. The group consists of these affine maps with a common fixed singleton. Verify containment for all 1,620 W005 maps. Certify the reverse inclusion using the (1,2) map for a nonzero translation on one block, a swapping slope-1 primitive for a translation on the other by conjugation, and at least one primitive of every slope. These facts give both independent translations and the full slope/swap quotient. Check the analytic cycle inventory for every quotient cell by enumerating all 134,480 abstract affine maps.

For each surviving passage subset of size k, enumerate all reduced words of lengths 1 through 4 in the k maps and inverses, extending a partial word only where every intermediate arrow is observed. Declare one menu of 2k + 2k(2k-1) + 2k(2k-1)^2 + 2k(2k-1)^3 words per subset. Because the group is closed, each resulting partial bijection must fit some complete cycle inventory at its quotient, including the fixed singleton. Force observed closed cycles exactly and pack each directed open path as a contiguous interval of distinct vertices in available cycle capacities. Account for the singleton as an extra fixed vertex if unseen by the word. Check path packing by two independently coded exact methods and use exhaustive completions of all partial permutations at order 5 as a toy oracle.

For each viable singleton and mode vector in the unchanged block screen, test all words jointly for consistent slopes in the quotient. Use the algebraic product of generator slopes and inverse slopes per word, with the mode XOR from the same word. In this conditional scope, a subset loses compatibility only if no singleton/mode cell admits slopes across all its words. Independently restart the quotient check for every disposition. Restrict eight fresh, arbitrarily renamed W005 product packets to the same supports, seed 20261203463, checking their known quotients, and run 32 fresh support-and-arrow-shape-matched packets per subset, seed 20261203563 continuing across subsets. Report compatibility descriptively and keep any exclusions conditional. The quotient screen contains no affine coordinates, decryption or plaintext search. Agreement with the cycle invariants leaves simultaneous affine realizability unresolved.

### Follow-up 3 — Test for coordinates forced to collide

Protocol recorded at 2026-12-03T09:56:44Z, before computing these results. Follow-up 2 retained every block-compatible cell of the maximal surviving subsets, so test the stronger local consequence of the same affine action, again on those subsets only. For each viable singleton and mode vector, and each slope vector admitted by the frozen word-quotient test, keep the relative block coloring forced inside each connected component. Every observed off-singleton edge x -> y of map i requires t_y = n_i t_x + k_(i,c(x)) in F41. Only use equations inside each connected component, with independent translation variables per component. If two distinct labels of the same relative color are forced by those equations to have identical coordinates, reject that slope vector. A flip of the whole component merely swaps the two shift variables of every map, leaving the collision test unchanged.

Use a spanning tree to express each coordinate in terms of one root and up to two translations per map. Reduce those expressions modulo the non-tree consistency equations. Verify the disposition and every forced pair sampled for the receipt with an independent elimination on the full edge equations. Independently enumerate the quotient candidates that must be exhausted for a rejected cell. Use the existing frozen word menu and earliest valid slope in lexicographic exponent order for decision, stopping a cell at the first no-collision certificate. A rejected cell must exhaust all candidates, with an overall 480-second per-subset bound and UNKNOWN for unfinished cells. This is a linear implication screen. It does not choose, solve for or export any coordinate assignment. Even if every pair can be distinct for some solution, that does not establish one solution with all distinct simultaneously.

Before screening the Eye subsets, compare reduced and direct equations and exhaustive coordinate projections on 256 order-7, three-coordinate, synthetic tiny packets, seed 20261203663. Check a fixed and moved point forced into the same block of a translation using a second arrow as the link. Restrict eight fresh, arbitrarily renamed W005 product packets to the same supports, seed 20261203763, and require every planted slope and zero/mode cell to survive. Run 32 fresh support-and-arrow-shape-matched packets per subset, seed 20261203863 continuing across subsets. Report descriptive survival conditional on support selection. Also independently replay all one- and two-pair omissions from Follow-up 1 with the two-literal solver and rederive the aligned-cell repairs from row multiplicities.

### Follow-up 4 — Preserve the shared-panel alignments in the null

Protocol recorded at 2026-12-03T10:00:27Z, before computing these results. In the frozen coordinates, passage 8 followed by 14 and passage 10 use the same positions on their three-way overlap. The independent arrows in the first two nulls need not preserve this coincidence. For a complementary null, permute labels independently per panel E4, W4 and E5, within the strata given by incidence in every selected source or target support on that panel. Use one relabeling across all positions of that panel. This retains the exact eight support sets, all within-panel equality patterns across the selected windows and every positional triangle identity. Cross-panel label identifications may change. Test 1,023 packets with seed 20261203963, for the four-arrow conjunction and the two minimal triple obstructions from Follow-up 1. Replay all dispositions by both block solvers. Report binary survival and largest all-preserve component descriptively, and compare them with the earlier support/shape-matched null.

Calibrate this route with eight new planted packets at the same four coordinate windows. Use independent W005 products for 8, 14 and 17, and the composed transport 14 after 8 for 10. Assign a uniformly drawn root glyph per connected component of panel positions and propagate the legal products forward or inverse with one shared arbitrary renaming. Verify all 101 position pairs, the physical triangle compositions and the exact planted block split, using seed 20261204063. This calibration preserves the positional overlap and need not reproduce the Eye equality pattern or support counts.

### Follow-up 5 — Check whether the two-cell repairs survive the affine tests

Protocol recorded at 2026-12-03T10:09:00Z, before computing these results. Use precisely the three positional omission sets from Follow-up 1. Keep the four maps, 83 labels, directions and all other aligned rows. Recheck the block cells, then apply the same length-four word menu and component collision rule. In each repair, verify that 14 after 8 and 10 continue to agree at three or more distinct nonzero inputs for every eligible singleton. Two such affine maps with different shared slopes can agree on at most one input per block. Therefore the slope of 10 is the product of those of 8 and 14. This is a necessary relation derived from position overlap. Enumerate the resulting 40^3 slope choices using the slope classes of 8, 14 and 17, and independently replay in multiplicative field representation.

Reuse the eight fresh overlap-positive packets from Follow-up 4, with one of the three named omission sets per packet in cyclic order. Require the exact known quotient to pass all tests, including the direct affine edge equations. For the Eye repairs, report block cells and how many still have an affine slope passing both screens. Stop at the first no-collision certificate per cell and independently full-replay it, or report a rejection only after both enumerations exhaust. Cap each repaired packet at 90 seconds and keep unfinished cells UNKNOWN. This is an exact omission sensitivity test and supplies no new statistical claim.

## What was run

The primary command was `python3 -B scripts/work/W063/run.py` from the repository root, using Python 3.9.6 and its standard library. Run the follow-ups in order with the same invocation pattern and `localize.py`, `affine_cycles.py`, `replay_repairs.py`, `affine_collisions.py`, `panel_overlap.py` and `affine_repairs.py`. Rerun `affine_repairs.py --certify` for the slope-independent certificates. The two independent block implementations are `blocks.py` and `replay.py`. The receipts contain the input digests, seeds, actual ordered pairs, witnesses and elapsed times. [Primary script](../../scripts/work/W063/run.py) · [Independent replay](../../scripts/work/W063/replay.py) · [Primary receipt](../../results/work/W063/block_invariant.json)

The primary test took 6.917 s. JSON and positional CSV agree on all 101 aligned cells, comprising 94 distinct arrows, and the JSON physical replay covers all nine panels. Both exact solvers agreed with exhaustive charts on 7,613 tiny packets including 1,024 random four-arrow packets, all 1,546 order-5 single partial bijections, all 5,040 order-7 single full permutations and three targeted fixtures. All eight order-83 plants retained their exact planted zero and modes. The eight unrestricted packets all failed.

## Results

| Passage | Aligned cells | Distinct arrows |
|---:|---:|---:|
| 8 | 26 | 23 |
| 10 | 25 | 24 |
| 14 | 25 | 24 |
| 17 | 25 | 23 |
| **Total** | **101** | **94** |

| First failing requirement | Cells |
|---|---:|
| Singleton incident to a non-loop | 1,136 |
| Contradictory parity equations | 180 |
| Balance of 41 plus 41 | 12 |
| Feasible | **0** |

The two solvers agree on every cell. Each of the 12 eligible singletons admits the same four independent closed-walk masks 15, 6, 5 and 2, using passage order 8, 10, 14 and 17 with passage 8 as the low bit. Hence all four mode bits are zero. The same 68-edge tree puts 69 labels in one class, exceeding 41. The receipt certifies the 71 disqualified singleton labels with incident non-loop arrows and checks the four walks and tree against the retained arrow pairs for each remaining label. The observed binary score is zero, giving add-one upper tail 1. This is a feasibility contradiction.

The 15-subset replay finds two inclusion-minimal failures, `{8,10,17}` and `{8,14,17}`. Every pair passes. The three maximal compatible subsets have replayed witnesses. The greedy 45-arrow core is inclusion-minimal and each of its 45 single-arrow removals has a balanced witness. Among 94 single-pair and 4,371 two-pair deletions, three repair the packet, all at distance two. The same three repairs are realizable by omitting exactly two of the original positional comparisons. The 101 single-cell and 5,050 two-cell omissions give the following three possibilities. These are sensitivity tests, with no change to the original alignment.

| Omit this passage 10 comparison | Omit this passage 17 comparison |
|---|---|
| E4[60] → E5[61] | W4[50] → E5[49] |
| E4[64] → E5[65] | W4[50] → E5[49] |
| E4[66] → E5[67] | W4[44] → E5[43] |

The independent two-literal sweep replayed all 4,465 pair omissions and recounted the positional omissions from row multiplicities in 372.118 s. It recovered exactly the same three repairs. [Omission replay script](../../scripts/work/W063/replay_repairs.py) · [Omission replay receipt](../../results/work/W063/replay_repairs.json)

The 1,023 support-and-shape-matched packets all fail at the full four-arrow endpoint. Their largest all-preserve component ranges from 58 to 71. It is at least the Eye value of 69 in 372/1,023. The local certificate, omission sweep and this null took 110.048 s in total. [Localization script](../../scripts/work/W063/localize.py) · [Localization receipt](../../results/work/W063/localize.json)

The W005 generators span the full fixed-singleton group with independent block translations and a common nonzero slope. The complete census confirms 17 cycle types in 80 slope/swap cells, and 3,636 tiny path-packing checks agree with exhaustive completions. All eight planted quotients pass in each subset. None of the three maximal compatible Eye subsets loses a singleton/mode cell under the word-cycle and joint slope test. The complete group and word checks took 24.873 s. [Cycle script](../../scripts/work/W063/affine_cycles.py) · [Cycle receipt](../../results/work/W063/affine_cycles.json)

| Passages | Block cells | Length 1–4 words | Nonempty words | Cycle-quotient cells | Shape-matched packets remaining |
|---|---:|---:|---:|---:|---:|
| 8, 10, 14 | 24 | 936 | 688 | 24 | 0/32 |
| 8, 17 | 92 | 160 | 74 | 92 | 32/32 |
| 10, 14, 17 | 14 | 936 | 480 | 14 | 5/32 |

This table reuses the same selected windows. The null proportions are descriptive and the individual subset rows supply no fresh statistical claim. No component of the test emits text for reading.

The component affine check rejects all 24 cells for `{8,10,14}` after exhausting 1,049 slope choices per cell. All 92 cells for `{8,17}` and all 14 for `{10,14,17}` retain a slope with no forced pairwise collision under the local relaxation. No Eye cells capped. The same two linear implementations and exhaustive synthetic projections agree on 486 tiny components, including 135 with collisions. All eight known plants pass in each subset. The respective shape-matched binary survivals are 0/32, 32/32 and 1/32. The completed run took 205.985 s. The first implementation was interrupted while repeatedly solving alternate control cells. The completed implementation checks the known planted cell, stops each null at its first compatible cell, reuses equivalent component systems, and independently eliminates the full edge equations for all rejected Eye slope choices. The Eye menu and cap were preserved. [Affine equation script](../../scripts/work/W063/affine_collisions.py) · [Affine equation receipt](../../results/work/W063/affine_collisions.json)

The shared-panel check verifies 14 positional triangles, spanning 13 distinct Eye input labels. All eight overlap-planted packets retain their known singleton, modes and split. Of 1,023 matched nulls, 7 pass all four arrows, 100 pass `{8,10,17}` and 184 pass `{8,14,17}`. Their four-arrow largest all-preserve component ranges from 39 to 71, with median 65 and 213 at least as large as the Eye's 69. Keeping the positional overlap changes the calibration compared with independently conjugated arrows. The complete shared-panel run took 227.328 s. [Panel replay script](../../scripts/work/W063/panel_overlap.py) · [Panel replay receipt](../../results/work/W063/panel_overlap.json)

The three exact two-cell block repairs each retain 12 singleton/mode cells before the affine screen. All 36 cells fail the stronger screen. The first, second and third repair retain 41,960, 41,960 and 36,999 slope choices per cell after word-cycle filtering, respectively, and each such choice forces a collision. Eight known overlap-planted quotients pass after the same designated omissions. The finite run took 120.484 s with no capped repaired cells. This checks only the three two-cell sets, so it leaves the minimum affine repair distance beyond two unresolved. [Repair script](../../scripts/work/W063/affine_repairs.py) · [Finite repair receipt](../../results/work/W063/affine_repairs.json)

The independent 7.347-second replay certifies all 36 repaired cells and all 24 block-compatible cells for `{8,10,14}` directly from the rows. For example, in the unedited triple compare inverse 14 with the walk inverse 14, inverse 14, inverse 8, then 10. The shared input overlaps force the slope of 10 to equal the product of those of 8 and 14. The two words therefore have the same slope and swap bit. They both send label 10 to 6, but send label 22 to 73 and 54, respectively. In all 24 cells, a checked path forces input labels 10 and 22 into the same block, where equal slope and one agreement force identical shifts. This gives a contradiction without selecting any numerical slope. The three repaired packets have separate certificates in the receipt. The eight overlap plants produce no such contradiction in either scope. [Algebraic certificates](../../results/work/W063/affine_repair_certificates.json)

## Limits

The exact exclusion covers four fixed partial transports under a single naming, including products of the W005 monic binomials and any wider family with the same joint block invariant. [Copy cores](../COPY_CORES_20261105.md) reports only 5/12 whole-window-clean validation plants against the required 10/12. Whether these windows are genuine repeated plaintext with fixed transport remains UNKNOWN. The result leaves position- and context-dependent transport, different namings per passage and other cipher families open. The follow-ups test necessary conditions only and remain conditional on their chosen passage subsets. There was no fitted recovery, plaintext trial or recovery gate.

The item stops before the one-hour target after exhausting the declared subset and two-cell repair menus and independently certifying the additional affine contradictions. Further relaxations of the same four alignments would leave the underlying copy and entering-context premise untested.

## Next

- Validate the copy and entering-context premise on fresh synthetic packets before treating these contradictions as evidence about the encoder. Estimated cost 45–60 minutes.

### Follow-up 5 independent algebraic replay

Protocol recorded at 2026-12-03T10:12:54Z, before computing these certificates. Use the same three repaired packets and the same reduced words. Independently compose each partial word by walking its original directed or inverse arrows. Use the already proved overlap slope relation to identify words with identical symbolic slopes. For a known relative block inside any connected component, two same-slope words with the same mode must have the same shift there if they agree at one observed input. If they disagree at a second observed input in that relative block, give the two words, equal-output comparison and distinct-output comparison as a slope-independent certificate. Verify the certificate directly on the original rows. Check the same eight overlap plants with the same omissions for absence of any such certificate. Report this replay as incomplete if any of the 36 repaired cells lacks such a certificate. The finite slope test is separately reported.

At 2026-12-03T10:14:11Z, after the rank test rejected the `{8,10,14}` cells and before running this certificate search, extend the identical replay to that triple. It already has the required overlap. Apply the same control check on the three corresponding maps from the eight overlap plants.

WORK_SUMMARY id=W063 verdict=NOTHING readable=no gate=none eye_data=yes minutes=34
