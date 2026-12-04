# W285 — Check whether one suspect pair per panel pair rescues the two tracks (Codex worker, GPT-6.2 Sol, 2026-12-04 19:42:03–20:12:15 UTC)

## Result

The full late atlas had no 42/41 split across 327,888 panel-sign and deletion policies.
Trimming four cells from each passage end left two feasible policies across 145,008 trials. Both spent one deletion per panel pair and used equal panel signs.
Without panel quotas, the full and trimmed graphs need at least eight and two coordinate deletions, respectively.
The matched relabeling tail was .260. The trimmed result establishes conditional membership feasibility and leaves copy identity and phase ordering open.

## Test as fixed before running

Fixed at 2026-12-04 19:43:04 UTC, before loading either numeric Eye input or running controls. Register the zero-based half-open body coordinates in P10–P18 of the [October 29 atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md). Use both the published intervals and the same intervals with four offsets removed at each end. Drop each panel's frame at raw index 0 and retain the opening 66 at body index 0. Keep all 83 labels, including any absent from the atlas. Use the CSV for the primary graph and reconstruct its coordinates and labels separately from the rows in the JSON.

Let a glyph have one global track bit, with exactly 42 one-bits and 41 zero-bits. Fix the E4 panel sign to zero and exhaust the four W4/E5 assignments in lexicographic order. Each retained coordinate pair `(i,j)` adds the equation `track(glyph(i)) XOR track(glyph(j)) = sign(panel(i)) XOR sign(panel(j))`. The three unordered panel-pair buckets are E4/W4, E4/E5, W4/E5. In each bucket enumerate no deletion or deletion of one distinct aligned coordinate pair. Erasing a coordinate pair removes every atlas incidence of those two endpoints, while another coordinate pair carrying the same glyph labels remains in force. Coordinates and deletion choices are sorted within each bucket. The full menu is four sign conventions times the product of one plus the unique comparison count in each bucket, separately for both trims.

For every policy, close the signed glyph graph by parity union-find. If consistent, form the two sizes of each component's relative parity classes and compute every attainable total by selecting either size independently. Compare the full per-policy parity and attainable-weight output to an independent graph traversal with an explicit set of sums, and reproduce any reported 42-label witnesses against the physical pairs. Compare the zero-erasure row with W259, and reproduce the trimmed P10/P11/P18 control of seven feasible no-flip single erasures out of 68, including E4[91]/W4[94], with neither zero-erasure partition nor an assumption that glyph arrows identify coordinate pairs.

Before the Eye census, check 24 seeded small signed packets, 12 feasible and 12 infeasible, against an oracle that enumerates every exactly balanced membership and tests every deletion policy using its violated coordinate IDs. Use seeds 28500–28523 and cover all four panel-sign patterns in the positive set, intentional one-pair repairs, repeated incidences, repeated arrows at distinct coordinates, parity-inconsistent cases, and parity-consistent capacity failures. Also check a planted eight-label counterexample where local deletions are legal in each bucket and the combined graph still forces a five-label class into a track of capacity four. Qualification requires complete agreement on feasibility for every policy and an independently retained membership for any advertised witness.

An exhausted trim arm with zero fits rejects the stated error-tolerant two-track membership premise conditional on those registered comparisons. Any full 42/41 split keeps the premise feasible in that arm and leaves phase order untested. A cap, replay disagreement or failed qualification leaves the affected arm UNKNOWN. Allocate up to 450 CPU seconds each for primary and independent enumeration per trim arm, totaling at most 900 per arm. These are exact conditional feasibility claims with a counted finite menu. The controls qualify the implementation and give no sampling tail for the Eye result. No decryption, key fit or gate is in scope.

The targeted [idea ledger](../IDEAS.md) and [research map](../../data/research-map.json) searches identified I2133-1, I2240-15 and the related SPACETRIM partition and pair-loss checks. SPACETRIM used a different repaired coordinate set and capacity rule. [W259](WORK_W259.md) already ran zero erasures on both late-atlas arms and erased pairs on the smallest disjoint witness. Its constraints and 4-cell trim carry forward through `scripts/work/W259/{signed,disjoint,screen,replay}.py`. The new test applies a quota to the distinct coordinate pairs across all nine late passages jointly and exhausts all body-consistent reversals.

Owned paths are this note and `scripts/work/W285/`, `results/work/W285/`, and `generated/work_W285/`. Input allowlist is the named atlas, W259 note and scripts, idea/checker and queue references, research rules and brief, `data/README.md`, `scripts/corpus.py` as a framing reference, and the two derived Eye files. The corpus generator writes shared files and is outside this run.

### Follow-up — Remove the per-panel quota and measure the exact repair cost

Fixed at 2026-12-04 19:48:29 UTC after the untrimmed primary census, before calculating any unconstrained minimum. In both existing coordinate arms and for each of the same four fixed panel-sign conventions, minimize the count of distinct coordinate comparisons that a 42/41 membership violates. Impose no per-panel deletion quota. Each distinct coordinate counts once, including a parallel equation carried by different coordinates. The optimum is the smallest unrestricted erasure budget. Report it for each sign, along with a minimizing membership and its coordinate deletions and bucket counts. A verified minimum greater than three rules out reallocating the original total budget. A minimum of at most three says a redistribution can restore feasibility; the original one-per-bucket result stands.

Use exact min-cost elimination on the glyph graph with cardinality and a deterministic minimum-fill order. Independently check the claimed minima with a separate bounded-cost reachability computation using a minimum-degree order and cardinality sets for each cost. Check every minimizing witness by listing all and only its violated coordinate IDs from physical rows. Use 32 fresh tiny signed multigraphs with isolated vertices, self-loops and repeated comparisons seeded 28540–28571, comparing both methods and witness costs to a direct enumeration of all exactly balanced assignments. As a different check on the three-erasure conclusion, also exhaust every at-most-three unrestricted coordinate deletion policy by signed closure and exact capacity. Apply the same unrestricted census to the W259 three-leg positive control for zero and one deletion.

Allow at most 180 solver CPU seconds per trim for each of the exact-minimum and bounded-check passes across all four signs, plus 120 solver CPU seconds per trim for the unrestricted small-budget census, using only the time remaining under the 900 CPU-second trim-arm allowance. Stop on a time or memory cap and keep affected optima UNKNOWN unless independently established. A directly checked witness only supplies an upper bound when its lower bound is unverified.

### Follow-up — Restore end cells to the two trimmed repairs

Fixed at 2026-12-04 19:53:06 UTC after the census showed two trimmed fits, before computing which end cells they can retain. Keep the primary one-per-bucket quota. Add back zero through four contiguous original comparisons at each left and right end of P10–P18, always abutting the retained core. Each extended fit projects to a trimmed fit. Both trimmed policies already spend all three deletions, so every extension must reuse one of those two coordinate triplets. For each policy, enumerate all exactly balanced component orientations and derive each one's maximum restoration at all 18 ends by scanning outward to its first surviving violation. Keep every undominated restoration profile. A profile counts once even when several memberships generate it, and certifies every componentwise smaller restoration vector. Report the smallest feasible uniform trim, maximal distinct comparisons restored, and any individual outer comparison that cannot be added even in isolation.

Check orientation coverage against the exact component assignment counts, with a 90 CPU-second search cap and a 100,000-membership cap. Separately rebuild the union of original-coordinate comparisons for each maximal profile, every immediate upward neighbor, every singleton restoration and every uniform trim, and verify feasibility by parity union-find and exact capacity across both fixed deletion policies. A capped profile census stays UNKNOWN for completeness. The result concerns boundary sensitivity of the membership premise.

### Follow-up — Calibrate the trimmed rescue against panel-matched relabelings

Fixed at 2026-12-04 19:55:30 UTC after the primary result and before drawing any null packets. Independently permute the eligible label names within E4, W4 and E5, using only exchanges among labels with exactly the same count in that panel's body. Pin every label appearing in each panel's first 24 body cells. Leave the other six panels unchanged. This preserves the observed per-panel glyph counts, within-panel repetition patterns and adjacency inequality, registered alignment geometry and opening glyphs. It disrupts shared naming beyond the pinned labels. Use 199 draws from one Python `Random(28580)` stream, drawing one permutation per eligible count class in ascending panel, count and label order. Rerun the whole original quota selector on each draw, with both trim arms and all four sign conventions. Rank by the lexicographic pair (untrimmed feasible policy count, trimmed feasible policy count). Report the inclusive upper tail with denominator 200 if all 199 draws finish. Because the calibration was fixed after observing the rescue, its tail is descriptive and grants no new SIGNAL or recovery-gate credit.

Qualify the selector independently with a direct balanced-membership oracle on 32 new small signed packets, seeds 28600–28631. Verify exact agreement with every original Eye count and for three common-renaming controls drawn from `Random(28581)`. Compare its full output on the first two matched draws by the original exhaustive Python census with remaining budget. Limit native selection to 150 CPU seconds per trim arm and all runs to the original 900 CPU seconds per trim. Close the diagnostic as incomplete if the controls or menu do not finish.

### Follow-up — Find the minimum common per-panel quota

Fixed at 2026-12-04 19:58:15 UTC after the unconstrained optimum, before computing any larger uniform quota. In each trim arm and sign convention, find every attainable exact three-bucket deletion count vector with each coordinate at most five, using 42 one-bits and counting each violated physical comparison once. Any legal deletion policy can omit additional satisfied comparisons, so its existence under a quota is decided by these violation vectors. Report the least common quota and all componentwise minimal vectors inside the declared cube, with a physical witness for the minimum quota. Zero vectors certifies a minimum quota of at least six for that sign. Compare to the unrestricted totals and original exact quota arm.

Use frontier dynamic programming in two different glyph orders to check the full set of count vectors, with both generators minimizing live frontier sizes using different tied degree/label orders. Check both native results against direct balanced membership enumeration on 32 new signed multigraphs seeded 28700–28731. Independently count the selected physical witness's violations and verify its 42/41 split. Limit each ordering to half of 120 CPU seconds per arm across four signs, using only the budget left under 900 CPU seconds per arm. Storage is limited to 96 MiB of frontier tables per worker. Any unfinished sign remains UNKNOWN for its frontier.

At 2026-12-04 20:02:09 UTC the first all-layer implementation hit the storage cap on both untrimmed orders and the second trimmed order. The first attempt receipts are retained. Rerun the same transition rules and glyph orders using rolling tables and exact regeneration from checkpoints for witness recovery. Charge the first attempt against the same CPU allowance and keep the same storage cap. Requalify before the rerun.

At 2026-12-04 20:05:23 UTC the checkpointed second order still hit the untrimmed storage cap. Keep its capped status and replay the identical quota cube through the minimum-degree tree decomposition from the unrestricted check. Store reachable populations by three-cost vector, joining disjoint child subtrees. Compare all vectors against the completed first order and directly replay its physical witnesses. Use the same 96 MiB table limit, the CPU remaining from the previous two attempts, and the same 32 independent small controls before the Eye replay.

### Follow-up — Localize an untrimmed obstruction by whole passages

Fixed at 2026-12-04 20:01:16 UTC after seeing the full-arm rejection and before testing any proper subset of the untrimmed atlas. Exhaust the 512 subsets of P10–P18 under the original one-per-bucket quota and all four signs. Keep coordinate pairs that occur in any selected passage. Find the first rejecting minimum-size subset in ascending passage-ID order. In that subset, visit unique coordinate pairs in ascending order, independently then in descending order, removing a pair permanently only when the smaller retained graph still rejects. Return the smaller of the two remaining coordinate certificates, with lexicographic coordinates breaking ties. Verify all four sign conventions on this certificate by independent physical-replay graph traversal. Show inclusion-minimality by finding an independently checked balanced split after removing each single certificate pair. Verify balanced witnesses for every whole-leg subset of size one below the minimum, which by monotonicity verifies all smaller subsets. Report exact distinction between whole-leg minimum and coordinate inclusion-minimality. The two trimmed witnesses project to every trimmed subset, so no additional trimmed search is required.

The quota solver is the matched-calibration implementation, as qualified there. Limit the entire follow-up to 120 CPU seconds in the untrimmed arm or the remaining allowance under 900 CPU seconds, whichever is smaller. A count or minimality certificate that fails to finish stays UNKNOWN.

At 2026-12-04 20:10:12 UTC after the coordinate core was sealed, fix a proof audit on that core. Across its no-flip policies, tabulate the largest surviving component and the intersection of largest-component glyphs when the largest is unique. For each nonzero sign, recover one physical-coordinate odd circuit under every policy, validate the circuits by glyph degrees and parity, and cover the policy menu greedily by the circuits that survive each deletion. Break greedy ties by the shortest circuit and then lexicographic coordinates. Allow up to 30 CPU seconds within the original cap. The selected core stays fixed.

## What was run

All commands ran from the repository root with Python 3.9.6. The primary solver used W259's parity union-find. Its separate replay reconstructed all 1,036 trigrams, including the nine frames, by sorting and partitioning the physical row-pair pupils. It compared all CSV columns and all 1,027 body labels, then independently regrouped raw coordinates and recomputed each policy by traversal and cardinality sets. All eight spectrum digests agreed. The older `screen` import uses W011's `recount.py` for conventions.

| Entry point under `scripts/work/W285/` | Scope | Measured time |
| --- | --- | ---: |
| `qualify.py` | 24 signed packets, 32,880 policies plus the 800-policy counterexample | 2.19 CPU s, 2.08 CPU s on rerun |
| `census.py` | CSV-based original quota menus, untrimmed and trimmed | 57.77 / 25.84 CPU s |
| `replay285.py` | Independent physical and graph replay of both quota menus | 26.69 / 12.13 CPU s |
| `follow285.py controls`, `follow285.py eye` | Unrestricted minimum, bounded replay and through-three census | 1.54 / 5.74 wall s |
| `endpoints.py` | All trimmed witnesses, all feasible extension profiles and their boundaries | 0.07 CPU s |
| `calibrate.py` | 32 controls, three common relabelings, 199 matched draws and four exhaustive replay arms | 211.42 wall s |
| `larger_quotas.py controls`, `larger_quotas.py eye`, `larger_quotas.py tree` | Exact vector frontier, checkpoint rerun and independent tree replay | 1.16 / 9.58 / 0.18 wall s for final runs |
| `certificate.py`, `certificate.py audit` | Whole-leg census, repair witnesses and physical core proof | 23.93 / 0.80 CPU s |

Build the three local executables and run the entry points with `python3 -B` in the table order. Give `follow285.py`, `larger_quotas.py` and `certificate.py` the stage arguments in the table. The budgeted rerun reads the archived original frontier attempts so these inputs remain in the receipts. The generated executables were removed after verification.

```sh
mkdir -p generated/work_W285 results/work/W285
export TMPDIR="$PWD/generated/work_W285"
clang++ -std=c++20 -O3 -Wall -Wextra -Wpedantic scripts/work/W285/cut.cpp -o generated/work_W285/cut
clang++ -std=c++20 -O3 -Wall -Wextra -Wpedantic scripts/work/W285/unrestricted.cpp -o generated/work_W285/unrestricted
clang++ -std=c++20 -O3 -Wall -Wextra -Wpedantic scripts/work/W285/frontier.cpp -o generated/work_W285/frontier
```

Final checks rebuilt all 1,036 trigrams by a direct triangle formula and rechecked 93 positive certificate witnesses and all 2,484 odd-circuit policy coverage obligations. The 18 compact receipts occupy 177,962 bytes in total, with a largest file of 60,888 bytes. No files were staged.

## Results

### Qualification and primary atlas census

The exhaustive membership oracle and both graph implementations agreed on every attainable capacity of all 32,880 seeded small-packet policies. Twelve packets had a fit and twelve did not. The explicit local-repair counterexample had 8, 5 and 5 feasible no-flip policies when the three buckets were solved alone. Their joint 800-policy menu had zero fits, because the surviving zero-sign equations force labels 0–4 together. The W259 trimmed P10/P11/P18 control reproduced zero fits without deletions and seven of 68 single deletions, including E4[91]/W4[94]. The physical replay independently verified one membership for every passing control deletion and matched W259's partition counts. [Small qualification](../../results/work/W285/qualification.json) · [Physical control replay](../../results/work/W285/replay_trim4.json)

| Trim per end | Atlas incidences | Unique E4/W4 · E4/E5 · W4/E5 comparisons | Policies per sign | Parity conflicts | Parity-consistent capacity failures | Feasible |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 0 | 267 | 26 · 43 · 68 | 81,972 | 245,916 | 81,972 | 0 |
| 4 | 195 | 18 · 35 · 52 | 36,252 | 108,756 | 36,250 | 2 |

The three nonzero panel-sign conventions always had a parity conflict. All-zero signs always passed parity closure. Their two trimmed fits each used exactly three deletions and had a single 42-label choice. The retained graph in each case has a 42-label connected component, with 41 labels outside it. The two 42-label choices differ by exchanging labels 13 and 29. [Untrimmed census](../../results/work/W285/eye_trim0.json) · [Trimmed census](../../results/work/W285/eye_trim4.json) · [Both physical memberships](../../results/work/W285/replay_trim4.json)

| Deleted comparison | First policy | Second policy |
| --- | --- | --- |
| E4/W4, P10 | E4[98] ↔ W4[101], glyphs 23 ↔ 29 | E4[100] ↔ W4[103], glyphs 13 ↔ 60 |
| E4/E5, P11 | E4[66] ↔ E5[67], glyphs 26 ↔ 54 | Same |
| W4/E5, P18 | W4[44] ↔ E5[43], glyphs 65 ↔ 69 | Same |

### Repair cost and boundary dependence

| Panel signs E4/W4/E5 | Untrimmed unrestricted minimum | Trimmed unrestricted minimum | Trimmed unrestricted fits with exactly 2 / 3 deletions |
| --- | ---: | ---: | ---: |
| 000 | 8 | 2 | 1 / 116 |
| 001 | 12 | 3 | 0 / 9 |
| 010 | 13 | 5 | 0 / 0 |
| 011 | 10 | 5 | 0 / 0 |

The unrestricted census exhausted 1,714,696 untrimmed and 772,104 trimmed policies through three deletions, including all signs. It independently confirmed zero untrimmed fits. The two-deletion trimmed fit spends both deletions in E4/E5. The minimum of eight in the full atlas uses bucket counts (1, 1, 6), in E4/W4, E4/E5, W4/E5 order. Both exact minimum-cost methods agreed on all eight optima. Every minimizing membership was checked against the physical coordinates and all of its violated pairs are in the receipts. [Cut qualification](../../results/work/W285/cut_qualification.json) · [Untrimmed cut](../../results/work/W285/cut_trim0.json) · [Trimmed cut](../../results/work/W285/cut_trim4.json)

The two trimmed memberships produce one undominated contiguous restoration profile. It restores 61 atlas incidences covering 21 of the 32 distinct outer coordinate pairs. Full restoration at 15 of 18 ends is compatible with that same membership. P10's right end and P18's left end still require four trimmed cells, and P15's left end requires three. Uniform trims of 0, 1, 2 and 3 fail after allowing the original three deletions. Seven of the 32 outer coordinate pairs cannot be restored even one at a time. The independent graph replay checked the maximal profile, its three immediate upward neighbors, all singleton restorations and all five uniform trims. [Endpoint frontier and witness](../../results/work/W285/endpoints.json)

### Matched null and localized certificates

Zero of the 199 matched packets fit untrimmed and 66 fit after trimming. Fifty-one tied or exceeded the observed rank (0, 2), giving the inclusive descriptive tail `52/200 = .260`. Seven matched packets tied it exactly. All three common-renaming controls reproduced the Eye rank and both initial matched draws replayed exactly across both arms and all four signs. [Whole-menu calibration](../../results/work/W285/calibration.json)

The minimum common quota was four without trimming and one after trimming. For zero panel flips, a full-atlas optimum within a common quota of four uses (2, 2, 4) deletions. The minimum common quotas by sign were (4, 4, 5, 5) untrimmed and (1, 2, 2, 2) trimmed, in E4/W4/E5 sign order 000, 001, 010, 011. The completed frontier and independent tree replay agreed on all 37, 16, 1 and 5 untrimmed cost vectors in the declared cube. The two trimmed frontier orders agreed on all 187, 174, 135 and 139 vectors. Every reported minimum has a physical witness. The second untrimmed streaming order remains memory-capped, with its independent check supplied by the completed tree replay. [Untrimmed frontier](../../results/work/W285/frontier_trim0.json) · [Untrimmed tree replay](../../results/work/W285/frontier_tree_trim0.json) · [Trimmed frontier](../../results/work/W285/frontier_trim4.json)

The 512-subset census found six rejecting three-passage sets. The first uses P11, P15 and P18. All 36 two-passage sets had a directly replayed split. The smaller of the two greedy reductions kept 57 coordinates, with 22 E4/E5 and 35 W4/E5 comparisons. Its 3,312 policies failed across all four signs. Every individual comparison removal from that core had a directly replayed repair, establishing inclusion-minimality. With equal panel signs, a component of at least 43 labels survived every policy, including six policies that leave exactly 43. For signs 001, 010 and 011, respectively four, three and seven verified odd circuits cover the policy menu by surviving the allowed deletions. This obstruction uses only two of the three panel pairs. [Whole-leg and coordinate certificate](../../results/work/W285/certificate.json) · [Physical circuit and capacity audit](../../results/work/W285/certificate_audit.json)

## Limits

Each negative concerns registered P10–P18 coordinate comparisons and one global 42/41 membership with panel-consistent sign flips. Trimmed feasibility rests on the original quota and the specified cuts. A deleted comparison is a missing constraint, and the same two glyph labels at another coordinate still constrain membership. The atlas records ciphertext isomorphs. Their equal-source interpretation, the true location of any alignment errors, the order or phase inside tracks, and plaintext remain unknown. The calibration conditions on the atlas and pinned openings and uses the observed rescue diagnostically.

The original policy menus, the boundary restoration frontier, the whole-leg subsets and the declared larger quotas all reached a verified result. Further useful testing needs independent evidence about which coordinates are copies or a phase model, so this item ended before the hour.

The Eye data were used for structural comparisons only. No plaintext was generated, no key fit or planted recovery gate ran, and no private fixture, historical answers, raw game files or network sources were accessed.

## Next

Fix any newly supported copy boundaries from independent evidence before reusing the 42/41 test. A predeclared comparison set with supplied-track and matched relabeling controls would take about 45 minutes once such coordinates are available.

WORK_SUMMARY id=W285 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=30
