# W463 — Decide two-class feasibility on the aligned-pair graph (Codex worker, GPT-6, 2026-12-11T22:15:45–2026-12-11T22:35:09 UTC)

## Result

No global 41/42 partition works on the 246 registered pairs. Swap fails even after ignoring identities.
Clock parity gives opposite requirements for labels 57 and 5, while preservation joins all 78 participating labels.
Even allowing each window its own swap or preserve rule forces every one to preserve.
Only ten equality forecasts were forced, below twelve. These are conditional exclusions, with no cipher identification or plaintext.

## Test as fixed before running

Use only the repaired 246 unique physical pairs from results/fixsize_2041_20261128/STAGE0.json. Replay against the pinned 2013 STAGE0 layout via scripts/fx2041_geometry.py. Use natural order, zero-based body clocks after dropping the first glyph (raw index = clock + 1), verify all first differences, widths, offsets and within-window partial bijections. Read data/derived/messages.json and independently rebuild labels from trigrams.csv digits. No 250 or 336 arm. Prior searches in notes/IDEAS.md and data/research-map.json for I2309, bipartite, two-face, C07 and signed colouring found no completed equivalent. C07 tested adjacency. I2298-4 concerns window phases. SPEC_2309_twoclass and I2309-1/2/TC propose this screen. The registration and opening facts are exposed.

For every pair of labels a,b demand x[a] XOR x[b] = 1 (swap), signed offset mod 2 (common reset), or 0 (preserve). Keep all parallel edges and loops per W463, additionally report R1 swap ignoring loops. Use parity union-find and independent binary elimination, verify odd-XOR closed walks by coordinate and direct XOR, count all 83 labels including isolates and compute the class-size generating polynomial by independent component flips. Only contradictions exclude, conditional on exact registrations and a single global label partition. Equality always allows constants, so distinguish a genuine split on incident labels and nominal 41/42 from unconstrained feasibility.

Pilot before Eye access, Python Random seed 46301. Check physical geometry first. If odd physical cycles make a swap plant impossible, certify that obstruction and plant swap at the edge level with independent endpoints instead. Use 24 plants per predicate, random 41/42 partitions, site-consistent no-double bodies with opening tree for physically possible arms. Require every planted relation recovered up to component flips and invariant under global renaming. Require rejection of 24 single-edge contradictions per predicate (alternating negative loops and reversed-sign parallel copies). Require at least 23/24 shuffled plants inconsistent for swap and parity. Failures halt for diagnosis. No cipher recovery.

Shuffle the multiset of labels over sorted distinct physical endpoints 399 times (Random 46302), keeping every use of a site together. Also condition on no within-body adjacent doubles including fixed neighbours by rejection from the same permutation law (399 accepted, seed 46303). Compare consistency, components, largest size and loops descriptively including central 95% order statistics (10th and 390th). These nulls condition on geometry, not window discovery. Train on all odd-numbered windows, withhold only even pairs touching no training site. Count forced signs by connectedness with consistent training, including trivial loops separately. Score number of forced nonloop physical pairs if every forced sign is correct, full graph consistent and both classes possible among incident labels, otherwise zero. Report raw equality forecasts even if degenerate. Lead requires at least 12 forecasts, positive score and inclusive (1 + null maxima >= observed)/400 at most .05 against both controls, maxima over three arms plus R1. No statistical promotion by contradiction or component size. No key fit or language trial.

### Follow-up 1 — independent proof and arbitrary window signs

Before computing this extension, rebuild the graph independently via CSV base-5, fork-relative coordinates and BFS. Check every saved walk, ranks, sizes, forecasts and full null histograms. Seek shortest contradictions including loop-free ones. Then allow a separate unknown constant sign for each of the 18 windows, retaining all occurrences (shared pairs impose both equations). Compute the entire feasible sign space by eliminating labels with cycle sums. Cross-check by eliminating the joint binary system in a different order. Emit proofs of all forced window signs by equation IDs. Test all relative reset phases among participating bodies against that space. Success for this relaxation means a nonzero feasible sign vector or an incident split, with 41/42 separately reported. This is a feasibility bound only, no lead, parameter selection or fresh transfer claim.

### Follow-up 2 — sensitivity to registration errors

Before subset analysis, exhaust all 2^18 subsets of whole windows for each fixed arm. Count consistent subsets and those admitting a 41/42 split by retained window count. Give minimum discarded windows and minimum discarded unique pairs (union cost) to restore feasibility and balance, with example deletion sets. Cross-check optimal boundaries independently. Also give conservative lower bounds for arbitrary individual edge errors by packing contradictory walks with disjoint physical pair IDs, and separately disjoint endpoint sites. These diagnostics measure robustness only, never license dropping edges for the original test.

### Follow-up 3 — condition on label repetitions

The distinct unordered label-edge count is below the central bands of both site shuffles. Those shuffles break the repeat structure used to select the panel. Before further comparison, randomize by independent within-body bijections of the labels present on endpoint sites (399 accepted, seed 46304, reject adjacent doubles, preserve all per-body endpoint histograms and within-window equality patterns). Report same structural statistics, plus the number of repeated edges forced even before names are assigned, by counting distinct (body pair, ordered label pair) tuples. Treat divergence as descriptive only. No detector rerun or new significance test.

For Follow-up 3, permute within equal endpoint multiplicity strata in each body so each label's exact count stays fixed.

### Follow-up 4 — robustness of the arbitrary-sign result

Before enumerating subsets also ask how many whole windows or unique pairs must be lost before free per-window signs admit a balanced partition. Exact search by decreasing retained coverage or by monotone subset pruning. Independently check the boundary with an alternative search. Additionally check whether omitting any one physical pair (all its occurrences) or all pairs at one site can restore a nonzero sign pattern or a balanced split. Report effects of losing isolated labels separately. These are sensitivity certificates, with no transfer claim.

### Follow-up 5 — clock schedules beyond strict alternation

Before running, test a superset of every common-reset clock-only face function, including arbitrary periods and skipped ticks. At all occurrences impose x[a] XOR x[b] = F(s) XOR F(t) XOR z[w], where F is any binary function on observed body clocks and z is arbitrary per window (absorbs independent body reset complements). Also test the stronger relaxation adding an independent alternation slope per body, then replacing z by independent even/odd signs per window (subsumes those slopes). No arbitrary per-site signs. Use joint binary elimination and independent column projection to compute the dimension of feasible incident colourings. Report forced-equal label groups, balanced feasibility by exact subset sums for forced groups or enumeration of independent incident bits if needed, and check a synthetic nonconstant witness plus single-row corruptions. A split is survival of a necessary condition only, never evidence of a cipher. If even/odd signs fail, bound the onset of flexibility by allowing independent signs per window and local position modulo p for p=1..25 (maximum repaired width), together with F. For large solution spaces accept constructive balanced witnesses, never infer impossibility from an incomplete search. This is one nested sensitivity study, no target p-values or fitted key.

### Follow-up 6 — localize which evidence forces the result

Before running, separate the body-pair network into connected sets of participating bodies. Test all nonempty subsets of the seven participating bodies, retaining all internal pairs, for the four original predicates, free constant signs and the clock-plus-constant-sign model above. Report inclusion-minimal body sets refuting each exact arm or preventing balance, plus whether each full body component alone forces preservation. Compare with the graph on physical sites before labels are identified to distinguish geometric from glyph-dependent obstructions. Check by direct independent solving. No subset may be used for promotion.

### Follow-up 7 — check survival at high flexibility

The increasing-subset search capped at a million checks for each p=11..25. Preserve these UNKNOWN entries. For any capped positive-witness search try up to 1,024 uniform linear combinations of the computed basis (seed 46306 per case). Independently verify every constructive split by fixing the colours and solving the remaining nuisance equations directly from the window clocks. Assess p=1,2,3,4,5 and the first balanced period among those five on the same 399 repeat-preserving controls. For small dimensions count every balanced assignment at the first viable period, modulo whole complement and ignoring how unused labels are filled. Treat as descriptive power only, no promoted period. Also use this constructive fallback for capped body subsets. Verify the common-clock rank result independently by deriving XOR chains for all forced colour equalities.

### Follow-up 8 — one phase slip or one faulty pair per window

Before running, test two local error models against the all-preserve conclusion. The sequence of label XORs down each window may (a) switch once at any boundary or (b) be constant apart from at most one arbitrary cell. Permit arbitrary independent initial signs. Require the restrictions in every original repaired window, including repeated use of a pair. This relaxes constant signs directly, without the additional common clock function. Eliminate initial signs by taking adjacent differences and select independent derivative rows by processing the window adding the most rank first (tie by ID). Enumerate every allowed restriction to this basis, reconstruct all other derivatives and test membership per window. Count incident colourings up to complement and those admitting a 41/42 extension, ignoring unused choices. Cross-check with a different basis/order and direct XORs, and tiny exhaustive controls. A split is survival only. Cap each method at 600 CPU seconds, no exclusion for incomplete work.

### Follow-up 9 — one contiguous exception block

Before running, subsume both local models with a single contiguous exception interval of arbitrary length and location per repaired window. Equivalently allow at most two transitions in each XOR sequence, with its initial sign free. Enumerate the complete normalized words in descending width using the star-equation checker, accelerated by precomputed parity contributions. Recheck with the reverse tie order, adjacent derivatives and opposite pivot direction. Verify against the one-slip and one-error counts and 24 exhaustive tiny instances. Require full agreement on minority-size counts for an exclusion. CPU limit 900 seconds per pass. No widening to arbitrary mismatches or recovering a key.

### Follow-up 10 — physical pilot and the role of repetition

Before running, strengthen the impossible physical swap control. Compute an exact minimum number of physical pair deletions needed for bipartiteness before assigning glyphs (enumerate binary choices independently per connected site component, quotient complement, verify by independent graph colouring and exhaustive smaller masks per component). This is a geometric bound, unrelated to a fitted key. On the full registration let within-class pairs of a minimizing site assignment carry identical labels, so R1 must pass. Test 24 plants (seed 46310), preserving opening, no doubles, injectivity in each window and exact shared physical sites. Test literal swap on the nonidentity subpanel, reject on the full panel, and require every remaining edge essential in the sense that reinstating any removed pair on its own forces a geometric contradiction. Also plant 24 parity and 24 equality settings preserving window bijections. Require the exact split to satisfy every equation and recover up to component flips, independently verify forecasts and class sizes. Separately test the actual graph using vertices (body,label) instead of global labels to isolate the effect of within-body repetitions. A contradiction at this level persists under all independent per-body bijections. Report coordinate walks and compare with the physical-only and global graphs. These are implementation and causality checks only.

### Follow-up 11 — how much sharing is essential?

Before computing, exhaust all 877 set partitions of the seven incident bodies. Identify equal labels within each block of bodies, with separate class inventories between blocks. Test parity consistency and simultaneous per-block 41/42 feasibility (each unused label independently free inside its block). Report the smallest number of inventories possible, counts by block number and the exact forced separations across all feasible partitions. Independent graph traversal and binary rank checks for consistency, component orientation plus exact capacity bounds for each block, verify each constructive balance witness and independently check failures. No fitting of permutations, key, or plaintext. The split-inventory model is a scope boundary only.

### Follow-up 12 — is the sharing boundary informative?

Before evaluating transfer, count the minimum number of inventories for parity consistency over all 877 partitions on each of the 399 repeat-preserving controls. Ignore capacities for this comparison on both sides. Compute the maximum number of forced nonloop test signs across all consistent partitions with perfect transfer, using the original odd/even endpoint split, no use of full edges to derive forecasts. A label in two different inventories is two variables. Record training-only counts by inventory number and the number of minimum-inventory full survivors. Compare maxima inclusively, purely diagnostic because the relaxation was suggested by the data. Use a second solver by contracting labelled body components first and joining equal names between bodies, and compare the full feasible list to Follow-up 11 and forecasts to direct per-partition traversal. No inferential upgrade.

## What was run

From the repository root with Python 3.9.6, standard library only. Paths below are relative to scripts/work/W463/ for code and results/work/W463/ for receipts. Use the following order so each checker has its inputs.

```sh
for script in screen replay signs walks subsets check_subsets clocks flex bodies slips check_slips block physical sharing transfer verify
do
    python3 -B "scripts/work/W463/$script.py" || exit 1
done
```

Measured successful wall seconds in that order, rounded, were 21.3, 12.2, 0.8, 1.0, 130.0, 16.2, 33.3, 10.4, 44.8, 1.5, 1.6, 3.3, 4.8, 3.2, 38.8 and 0.16. Some independent steps overlapped. The first independent subset comparison finished before its reference file existed and was repeated after completion. Python 3.9 needed binary string population counts in signs.py. No changed rule or rerun of the primary Eye screen. All 15 result files together occupy 203,057 bytes. For a short proof check run verify.py alone.

## Results

### Registration and short certificates

The 18 repaired widths in ID order are 17, 20, 17, 19, 17, 5, 20, 20, 13, 18, 2, 15, 2, 11, 25, 21, 19, 20. This gives 281 occurrences, 246 unique physical pairs, 278 distinct endpoint sites and 210 distinct unordered label pairs. Every pair follows the appropriate fork. Offset counts agree with the published geometry and CSV replay.

| Offset | −25 | −2 | −1 | +1 | +3 | +5 | +9 | +10 | +12 | +40 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pairs | 17 | 27 | 25 | 30 | 29 | 20 | 5 | 39 | 37 | 17 |

The following coordinates are **zero-based raw indices including the opening glyph**, followed by the label in parentheses. Subtract one for body clocks. Edge IDs are zero-based in [edges.csv](../../results/work/W463/edges.csv). Signs apply in either direction.

| Rule | ID | Windows | Left | Right | Required XOR |
|---|---:|---|---|---|---:|
| Swap | 7 | 1 | E1[64] (30) | E2[76] (30) | 1 |
| Swap without loops | 90 | 7 | E3[67] (1) | W4[79] (34) | 1 |
| | 226 | 16,17,18 | W4[79] (34) | E5[77] (80) | 1 |
| | 91 | 8 | E3[67] (1) | E5[77] (80) | 1 |
| Parity | 89 | 4 | W1[82] (57) | E2[92] (5) | 0 |
| | 187 | 14 | E4[95] (57) | W4[98] (5) | 1 |

XOR around any closed walk must vanish because each label variable cancels. The single loop, triangle 1–34–80–1 and parallel walk 57–5–57 each give one. Edge 7 is the only equal-label pair. The two parity constraints concern different physical positions, so collapsing parallel relations would lose evidence. The triangle already closes on physical sites. Independent BFS on the doubled sign graph found these shortest walks. The original signed union-find forest witnesses, including a different four-edge parity contradiction, are in screen.json. The coefficient rank is 77 in all four cases, augmented rank 78 for each contradiction and 77 for preservation.

Preservation gives six components including isolated 27, 28, 35, 61 and 82. The observed graph alone is connected. Component flips have polynomial **(1 + x⁷⁸)(1 + x)⁵**, giving 64 named colourings, 32 up to complement, with sizes 0–5 or 78–83. A nonconstant partition of the whole alphabet can use only unseen labels on its smaller side. The impossible nominal size follows from the component size, without a contradictory parity walk for equality itself.

### Transfer, pilots and controls

Odd windows supplied 130 unique training edges. Of the 116 others, 102 touch training sites, leaving 14 for testing. Swap, R1 and parity already contradict training. Equality forces ten correct nonloop signs (IDs 18, 19, 150, 152, 188, 189, 190, 192, 193, 224), all zero by construction. It cannot split incident labels. Scores and menu maximum are zero, inclusive p = 1 under both primary controls. No predictions were salvaged from an inconsistent training graph.

Each of the three pilot arms passed 24/24 plants, rejected 24/24 one-added-edge contradictions (12 loops, 12 opposite parallel copies) and preserved all outcomes under renaming. All 24 shuffled swap and 24 shuffled parity controls failed, all 24 equality controls passed as expected. Swap used independent endpoints because the site triangle precludes a literal plant. Follow-up 10 below supplies the physical R1 check.

| Statistic | Eyes | Site shuffle | No doubles | Repetitions retained |
|---|---:|---:|---:|---:|
| Loops | 1 | 0–7 | 0–7 | 0–6 |
| Distinct label pairs | 210 | 226–240 | 225–240 | 201–212 |
| Components on 83 | 6 | 6–7 | 6–7 | 6–7 |
| Largest | 78 | 76–78 | 76–78 | 76–78 |
| Equality forecasts | 10 | 8–14 | 8–14 | 8–14 |
| Connected on incident labels | yes | 371/399 | 374/399 | 351/399 |

Ranges are the fixed central order statistics. Every bank had 0/399 consistent swap, R1 or parity graphs, 399/399 consistent equality graphs and 0/399 balanced equality splits. The banks took 399, 16,140 and 471 draws respectively. The third bank preserves within-body endpoint identities up to relabelling and per-label frequencies. There are only 215 distinct ordered body-pair/label-pair tuples, forcing at least 31 repeated arrows. This explains why the apparent excess repetition under plain shuffling is a poor diagnostic. See screen.json and conditional.json. replay.py regenerated both original histograms independently and checked every recorded train and full proof.

### Follow-ups 1–4 — signs and robustness

For each label edge require the XOR of its ends to equal the window bit. A spanning tree expresses each label relative to its root. Each non-tree edge then contributes a cycle equation in window bits alone. All 281 occurrences give projected rank 18, joint rank 95, confirmed by separate column elimination. **Only the all-preserve vector survives among 262,144 possibilities.** signs.json gives a proof for each bit as a list of (edge ID, window ID) occurrences whose XOR cancels every other term. The 64 relative binary reset assignments on seven bodies produce 32 distinct sign vectors, none feasible.

The two subset algorithms agreed for every count by size, optimal cost, tie count and example across all 262,144 window subsets per arm. The first uses incremental elimination and component flips, the other uses BFS and monotone pruning. The table gives minimum losses, optimizing windows and physical pairs **separately**. A pair is lost only if no kept window uses it. R1 counts registered coverage before ignoring identities.

| Rule | Windows lost for consistency | Pairs lost | Windows lost for balance | Pairs lost |
|---|---:|---:|---:|---:|
| Swap | 10 | 165 | 10 | 165 |
| R1 | 10 | 163 | 10 | 163 |
| Parity | 9 | 126 | 9 | 143 |
| Preserve | 0 | 0 | 8 | 142 |
| Free signs | 0 | 0 | 8 | 134 |

For example, dropping windows 1, 2, 5, 9, 10, 12, 14 and 15 permits balance with free signs on 112 pairs. These costs apply to whole-window removal. Across all 246 single-pair and 278 single-site omissions, zero freed any sign or allowed balance. Five pair and fifteen site removals increased label components from six to seven. See subsets.json.

For individual errors, walks.json supplies greedy disjoint negative-walk packings. Swap, R1 and parity need at least 43, 42 and 33 individual pair removals respectively, or at least 27, 26 and 19 physical sites changed respectively. Each edit must hit each packed contradiction. These are separate lower bounds, with no assertion of optimality.

### Follow-ups 5–7 — clock flexibility and location

With an arbitrary common binary clock function plus independent window signs the joint rank is 165, of which 88 is nuisance rank. The difference 77 leaves just one incident colour bit. Independent body slopes give 170−93 and independent even/odd window signs give 182−105, with the same conclusion. chains.json certifies the latter with 77 explicit XOR combinations yielding label equality to a fixed root. Synthetic clock controls passed 24/24 and rejected 24/24 dependent-row flips.

With a separate sign for each local residue modulo p in each window plus the common clock function, p=1,2,3,4 force constant incident colour. At p=5 the dimension rises to seven, giving 41 balanced incident partitions up to complement. Every p from 5 through 25 admits a checked balanced witness. The first search capped for 11–25, recorded as null in clocks.json. The constructive fallback in flex.json resolved all of them by direct nuisance-equation checks. This family gains enough freedom to fit controls too. Of 399 repetition-preserving controls, 0, 0, 0, 21 and 399 admit balance at p=1 through 5 respectively. At p=5 the central range is 20–72 partitions, median 35. Period five is no evidence for a clock.

The two separate body networks E1/W1/E2 (90 pairs) and E3/E4/W4/E5 (156) each fail swap, R1 and parity on their own. Even free constant signs force preservation within each, with incident component sizes 51+2 and 74+2. Both networks separately allow balance once the arbitrary common clock function is added. Combining them removes this freedom. Of 127 nonempty body subsets the only inclusion-minimal obstructions to balance under that relaxation are E1/W1/E2/E4/W4/E5 and W1/E2/E3/E4/W4/E5. bodies.json uses zero-based natural body indices. W2 and W3 have no endpoints.

### Follow-ups 8–9 — imperfect windows

The adjacent XOR differences have rank 77. Counting their possible values therefore counts colourings on participating labels modulo complement. For one slip and one faulty cell the independent-row restrictions gave 3,670,800 and 9,504,000 candidates respectively before intersecting the remaining equations. A second traversal used complete normalized words and low pivots. It initially counted the same normalized error twice at width two. Deduplication gave agreement on every minority-size bin. The contiguous block pass used opposite pivot directions, star and adjacent equations and both tie orders. Both small exhaustive suites passed 24 instances each.

| Per-window allowance, free initial sign | Incident partitions | Largest smaller class |
|---|---:|---:|
| One sign change | 4 | 2 |
| One faulty pair | 2,295 | 10 |
| One contiguous exception of any length | 6,574 | 11 |

At least 36 incident labels must lie on the smaller side to reach 41 with five unused labels. None comes close. See slips.json and block.json. These models do not simultaneously include the arbitrary clock function.

### Follow-ups 10–12 — what the geometry forces

The physical graph has 93 components on 278 sites, each with at most five sites. Exhausting both colourings and edge deletions per component proves a minimum **25** pair deletions for bipartiteness. Seventeen four-site five-edge components and four triangles cost one each, two complete four-site components cost two each. Thus R1 needs at least 25 identities regardless of how labels are assigned. Only one occurs. All 24 full-geometry plants with 25 identities pass R1 and fail literal swap. All 24 parity and 24 equality plants also pass with no doubles, retained openings, per-window bijections and checked class counts and forecasts. See physical.json.

Identifying repeated labels within each body gives 216 vertices and 58 components, still compatible with parity. Requiring global sharing causes the parity contradiction. With independent inventories per group, the counts of consistent partitions for one through seven groups are 0/1, 0/63, 1/301, 71/350, 90/140, 19/21 and 1/1. All consistent cases allow simultaneous 41/42 completion. E1 must separate from E2, and E3 from W4. The only three-group solution is {E1,E3,E4}, {W1,E5}, {E2,W4}. It forces zero test edges. Even the maximum over 877 groupings is one, compared with 0/1/2 for 82/281/36 shuffles (inclusive 318/400). On 250/399 shuffles three inventories already suffice for consistency. See sharing.json and transfer.json.

## Limits

These are necessary conditions on a fixed, previously selected registration. No detector was rerun. Nulls describe exposure on that geometry. They do not measure the probability of discovering the windows. The proofs concern global label classes and the explicit relaxations only. Changing alignments, using hidden states without fixed label faces or changing the update rule can evade them. No fitted key, planted recovery gate or decryption was attempted. There was no selected plaintext to read.

## Next

None within W463. The three exact decisions have independently verified certificates, including the loop-free case. The robustness checks reached models that also fit the controls. Further widening would require a separately motivated update or alignment rule.

WORK_SUMMARY id=W463 verdict=NOTHING readable=no gate=none eye_data=yes minutes=19
