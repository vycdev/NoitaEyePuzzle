# W208 — Check a shared command grammar at physical crossings (Codex worker, GPT-6.2 Sol, 2026-12-04T00:19:39Z–2026-12-04T01:18:01Z UTC)

## Result

The nominated modulo-3 chart crossed twice on W4 and had zero crossings on E4 and E5.
The local-order comparison met its synthetic cutoffs at 18/24 positives and 2/24 in each negative arm. Both Eye null tails were 1.000.
Even with command-cell reuse, the complete modulo-3 menu permits at most one crossing in each of any two held-out panels. The wider 450-map census permits two, and its statistical calibration missed the role-order cutoff.
This closes the stated replicated crossing prediction for the calibrated screen and bounds the literal density for the surveyed maps. Other visual grammars and sparse command layouts remain unresolved.

## Test as fixed before running

Frozen 2026-12-04T00:21:43Z. W208 operationalizes I2144-3 and F2144-5 in [GATHER_2144](../gather/GATHER_2144.md). The earlier [prose versus command streams](../PROSE_VS_COMMAND_STREAMS_20261024.md) study compared one-dimensional sources under supplied encoders. Targeted ledger and map searches for crossings, command grammar, shared axes and I2144-3 found that comparison, prefix/escape grammars and the gathered proposal. W086 replay verifies the physical tiles for a terminal-marker test. None of these runs the shared horizontal and vertical role chart below.

- Use only `data/derived/messages.json` and `data/derived/trigrams.csv` as ciphertext inputs. Use natural order E1,W1,E2,W2,E3,W3,E4,W4,E5 and keep E4,W4,E5 out of chart nomination. This split is a new prediction of the chart over previously published panels. In the archived JSON coordinates, use the integer centroid `(sum(2*column + row%2), sum(row))`. Same-orientation steps are (18,0) horizontally and (0,6) vertically. Keep only native groups containing both a full up and a full down triangle, then mask canonical indices 0 through 24 inclusive (the frame and 24 body glyphs). A window is three consecutive unmasked cells of a single orientation, always read in increasing column or row. Its predecessor, when present, starts one physical step earlier on the same axis. Do not bridge holes.
- Test 18 charts, ordered by canonical pupil position (first, second, third), then by lexicographic `(O,V,A)` tuple of remainders from 0,1,2. A chart accepts exactly the corresponding ordered sequence of residues modulo 3. Count distinct glyph cells occupied by at least one accepted window of each axis, summed over E1 through W3. Nominate the first chart maximizing that sum. Save all 18 training scores. Count all accepted interior starts with an existing rejected predecessor by axis and count the horizontal subset participating in crossings. An accepted O,V,A forces its immediately preceding window to fail because its O and V would occupy that window's second and third slots. This count therefore localizes accepted starts beyond an edge.
- For each held-out panel let C be its number of shared cells. Compute its expected crossing count under independent uniform placements of each axis's observed number of accepted windows, separately by orientation and without overlapping accepted windows on the same axis. Two O,V,A starts one or two steps apart are impossible. For each cell, multiply the two conditional axis coverage probabilities and sum these products across cells to obtain the exact rational expectation. This expectation is a geometry and count baseline. The glyph null below calibrates intrinsic cross-axis role compatibility. A panel qualifies if C exceeds that expectation and at least one of its crossing horizontal windows has an accepted interior start. The packet statistic is the second-highest qualifying crossing excess, or zero when fewer than two panels qualify. Score ties inclusively.
- Run 399 independent whole-packet null draws per scored packet, rerunning all 18 training charts each time. Uniformly permute labels within each eligible panel/orientation stratum and reject independent proposals containing any canonical adjacent equal labels, including at a fixed/movable boundary. Freeze excluded cells. Use at most 4,096 attempts per panel per draw. Exact same label multiplicities are retained. The reference tail is `(1 + null statistics >= observed)/(399 + 1)`. The primary menu contains 18 charts, one selector, one geometry, one score and one tail. This tail compares excesses after applying the count-conditioned baseline to each draw's own margins.
- Calibrate 24 paired nine-panel packets per arm on that same geometry. For each packet sample one true pupil and role tuple uniformly. Sample a bank of 83 distinct labels from the 125 base-5 triples, taking 29 from each of residues 0 and 1 at the true pupil and all 25 from residue 2. In each panel shuffle the possible equal-slot horizontal/vertical plus motifs, greedily take up to five disjoint five-cell motifs and assign O,V,A on both axes. The horizontal-only arm swaps the two vertical-only residues of each motif. The role-order arm rotates all three residues by a common phase within each panel, with phases 0,1,2 independently permuted in each consecutive three-panel group, so only one withheld panel uses each phase. A single global role permutation would simply rename a chart in the menu. Use the same motif locations in the three arms. In each panel/orientation fix near-equal residue quotas (extra cells allocated in random residue order), then fill each arm's unconstrained cells uniformly from its remaining quota. Use one shared concrete-label bag per panel/orientation/residue, drawn uniformly with replacement from the packet bank, and permute these bags independently onto each arm's role positions. Fix excluded cells across arms with a no-double background from the same bank. Reject no-double violations, with a 4,096-attempt cap on each fixed-role fill. Check motif truth, mask, exact panel/orientation glyph bags and no-doubles. The three arms share bags and placements, with background role locations independently drawn subject to the quotas.
- A packet passes at two or more qualifying held-out panels and tail ≤ .05. Eye SIGNAL requires this packet pass, movable null and usable geometry, plus ≥18/24 positive passes and ≤2/24 in each control arm. A calibrated Eye result with nonempty crossings and movable placements that misses the rule is NOTHING for this spatial prediction. Empty geometry, empty held-out observed crossing set, immovable placements, failed calibration or any unresolved cap leaves the comparison UNCLEAR. Report individual counts and all training ties. This is a structural screen and has no recovery gate or plaintext selector.
- Seed roots are 208010 for the paired plants, 208020 for their nulls and 208030 for the Eye null. In the synthetic null arm use seed `208020 + 3*packet_index + arm_index` (arms in the order above). Audit the exact count baseline against tiny subset enumeration and use the read-only `physical_panels()` from `scripts/work/W086/replay.py` for an independent raw-row/csv check. Replay every Eye window, crossing, predecessor and whole-selector statistic by explicit slot and glyph comparisons. Only the W208 note, scripts and receipts are owned here. Use `python3 -B` from PATH and the standard library.

### Follow-up A — Test the nominated chart against local role orders and row phases

Frozen 2026-12-04T00:27:56Z, after primary calibration (24/24 two-axis, 0/24 horizontal-only and 12/24 role-order) and before measuring any Eye score. The role-order controls can create accepted crossings under a chart different from their planted chart, for example when a cyclically shifted run extends into background cells. The primary statistic can reward such crossings in two withheld panels. Ask whether the nominated chart also has a stronger local footprint than every alternative order of the same pupil.

- Use the same geometry, 18-chart training selector, axis margins and interior-start requirement. For each of the six orders of the nominated pupil in each withheld panel, define its local score as the primary crossing excess when that order qualifies and zero otherwise. The selected order's local margin is its score minus the maximum of the other five scores, floored at zero. The packet statistic is the second-largest of the three margins. Require two strictly positive margins and an inclusive tail ≤ .05 under each of two 399-draw whole-selector nulls.
- The first null is the original exact bag shuffle. For the second, preserve cyclic horizontal ordering in each eligible row pair. Within every maximal consecutive run of fully eligible up/down tiles, draw one uniform cyclic offset of whole tiles, shared by both orientations. Hold all other cells fixed. Reject canonical adjacent doubles with the original 4,096-attempt cap. The joint offset proposal set is a finite product of cyclic rotations. Its legal accepted layouts are uniform on the allowed orbit because the offset representations have equal multiplicity. Calibrate both nulls on the same fresh 24 paired nine-panel packets per arm from seed 2081010, with their original five-motif limit. Use null seed roots 2081020 and 2081120, each plus `3*packet_index + arm_index`. Use Eye seeds 2081220 and 2081320. Require ≥18/24 positives and ≤2/24 in each control under the combined rule before counting the Eye comparison. The requirement for both tails is a single intersection decision. The chart menu remains 18 and all within-pupil rivals are scored again in every null draw. Any failed power, empty selected crossings, immovable calibration or cap leaves the comparison UNCLEAR. A calibrated Eye result missing the combined rule closes the stated shared-order enrichment prediction only.
- Record the margins and accepted counts of all six orders for the selected pupil. Independently replay the competing orders and both Eye nulls using raw tile slots and explicit set intersections. In the row null check cyclic tile words, exact panel/orientation histograms and no-doubles. The original Eye packet, when measured, retains its original score and calibration status.

### Follow-up B — Certify crossing density even if the training selector chose poorly

Frozen 2026-12-04T00:31:23Z after the primary Eye result and before any held-out packing result or follow-up A Eye score. The nominee crossed on only one held-out panel. Test whether a different chart could nonetheless realize the sparse or dense versions of the concrete five-cell construction used in calibration.

- Use the same three held-out panels and all 18 fixed charts without using the training scores. A candidate motif is a registered H/V pair intersecting at the same role slot. Count at most one placement per five-cell set. For k=1 through 5, find the minimum number of pupil-residue changes needed to realize k pairwise cell-disjoint motifs on each panel under each chart. The cost of a candidate is its number of mismatching cells against the specified motif, counting the shared cell once. The costs sum for disjoint motifs. Keep a witness at each finite minimum. Give the best simultaneous minimum across any two held-out panels and across all three, always under one common chart, and repeat the summaries requiring every counted motif's horizontal start to be interior. Five is the primary positive density; lower densities delimit the slack in that conclusion. Report all exact settings. Zero cost witnesses a literal packing. A positive minimum rules out that density for this exact disjoint motif law. No probabilistic significance is assigned to this target-aware feasibility calculation. Hypothetical changes are to residues only and do not impose Eye glyph-count or stream constraints.
- Compare weighted clique branch-and-bound on centroid masks against a direct slot-based bounded-cost decision search for every optimum and its next lower budget. Cap each chart/panel/k/mask-case search at 250,000 visited nodes and record any unresolved certificate as UNKNOWN. Verify all witnesses by physical coordinates. Preflight 128 seeded small rectangular or holey footprint instances against combinations enumeration, with seed 2082010. Replay all 24 original positive packets at their true chart: their constructed five motifs per held-out panel must be admissible at zero cost under the unrestricted packing. The exact density certificate is a different question from the primary significance screen.

### Follow-up C — Condition the held-out null on exact axis counts

Frozen 2026-12-04T00:35:37Z, after B found no common two-panel packing of two disjoint motifs per panel and before the count-fixed comparison. The first two screens recompute the conditional geometry baseline at each null's own counts. This check directly holds the nominated chart's observed four per-panel counts (horizontal/up, horizontal/down, vertical/up, vertical/down) fixed.

- Use A's phase-margin score without changes and condition on the primary training nomination. The 18-chart training choice stays fixed in this auxiliary held-out test. On each withheld panel independently, use a lazy symmetric random-swap kernel. Choose uniformly from a list containing a null step for each same-orientation eligible unordered pair and one swap instruction for each such pair. Hold the frame, trimmed cells and incomplete tiles fixed. Reject any swap changing the nominated chart's four counts or introducing an adjacent double. Draw a common ancestor with 512 steps from each observed panel, then generate 399 independent replicate endpoints with 512 steps each from these ancestors. Against a uniform label arrangement conditional on the fixed bags, no-doubles and counts, the symmetric kernel is reversible. Conditional on the common ancestor the observation and the independently generated endpoints have the same kernel law, which permits the inclusive finite-sample rank without a mixing claim. Require at least 300/399 changes in the nominated pupil-role layout in at least two panels to count a packet as movable. Track proposal and acceptance counts. No alternative trajectory length is eligible for a result.
- Fresh dense synthetic calibration uses seeds 2083010 (plants) and 2083020 plus `3*packet_index + arm_index` (null), 24 paired nine-panel packets per arm from the original five-motif construction. Pass at two positive local margins and inclusive p ≤ .05, with the movement requirement. Qualify at ≥18/24 positive passes and ≤2/24 in each negative arm. If calibration fails, the Eye rank is descriptive. Use Eye seed 2083220 once. Also measure sensitivity to one and three motifs in every withheld panel with five motifs in each of the six training panels, 24 positive packets at each dose. Use plant seeds 2084010 and 2085010 and null seed roots 2084020 and 2085020 plus packet index. The altered dose changes the construction only in E4/W4/E5. These settings estimate detection loss and have no Eye decision.
- Exhaustively replay the one-step swap law on a tiny conditional state space. Independently reconstruct the raw-slot sampler and check every observed and retained Eye endpoint, axis margin, phase margin and inclusive tail. Calibrated low rank with replication would require separate confirmation because the follow-up was chosen after the primary Eye run. A failed gate, immovable layout, cap or empty crossing leaves no inference from this comparison. This stage uses at most 40 minutes overall, after which unfinished work is reported as UNKNOWN.

### Follow-up D — Allow shared command cells and small residue errors

Frozen 2026-12-04T00:41:07Z, after B's disjoint bound and A's Eye result, before evaluating any overlap-tolerant envelope. A legal chart could have one horizontal command intersect several vertical commands. Quantify how much this allowance can change the finite density conclusion.

- Use the same three held-out panels and 18 charts. Allow accepted motifs to reuse any cells consistently. For every chart and panel evaluate every distinct assignment of zero, one or two pupil-residue changes at eligible cells, with no change to physical slots. For each budget compute the maximum number of distinct crossing cells, and separately the maximum covered by an interior horizontal start. Report the maximum shared minimum across any two held-out panels and across all three under a single chart for each budget. A zero-budget maximum certifies the literal upper bound against overlapping commands. The other budgets measure a local structural perturbation only. No probabilistic inference or new decoder is eligible.
- Compute from motif mismatch and conflict sets. Independently replay every edit case by editing roles on the reconstructed native slot geometry, recomputing windows incident to an edited cell and intersecting accepted-cell sets. Check all tied maxima and exhibit a witness in each chart/panel/budget/objective. Include a toy grid with one horizontal run sharing distinct cells with multiple accepted vertical runs, and a tiny direct full-scan witness check. The replay must distinguish overlap from B's disjoint packing. Stopwatch cap 10 minutes for the envelope, with a cap yielding UNKNOWN.

### Follow-up E — Remove the arbitrary modulo-3 pairing of pupil directions

Frozen 2026-12-04T00:44:35Z after A's calibrated Eye non-pass and before computing any non-modulo chart result. A natural counter-hypothesis would keep the same axes and grammar but assign roles to eye directions by a different fixed grouping. This is the last expansion of the role map within W208.

- Use all 150 surjections from the five direction digits to O,V,A at one pupil position, hence 450 charts. Include both class-size profiles (1,1,3) and (1,2,2). Nominate by the original training crossing count, ties by pupil position and then lexicographic digit-to-role map. In A's local contrast compare the nominee with the other five assignments of its same unordered partition. Keep all geometry, margins, interior-start and two-panel replication requirements. Include all 450 charts in every shuffle selector. Require both 399-draw tails ≤ .025 for a replicated positive after this menu expansion. Use seeds 2086220 and 2086320 for the Eye shuffles. This follow-up would require separate confirmation for a lead.
- Calibrate on 24 fresh paired packets per arm from seed 2086010, with five disjoint motifs per panel and true charts uniform over the 450 maps. Use the same class-balanced quota construction with an 83-label bank. For role bins of sizes (1,2,2) sample (25,29,29) labels and for (1,1,3) sample (25,25,33), matched to each role's digit-set size. Apply the same control transformations in semantic role coordinates. Use seeds 2086020 and 2086120 plus `3*packet_index + arm_index` for the label-shuffle and row-rotation arms. Require ≥18/24 positive and ≤2/24 per negative under the combined rule before counting the Eye comparison. Report both partition profiles and planted chart nomination. Any failed power, immovable menu or cap leaves statistical inference on this wider menu UNCLEAR.
- Independent replay uses raw-slot windows and groups them by their exact direction triples, then takes set intersections under the 450 legal maps. Recompute the Eye nomination, panel margins and both 399-draw tails. Replay the combined calibration decisions separately if they can establish a conclusion. Cap calibration and comparison at 30 minutes. Use the same plaintext-free meaning of a crossing.
- Added 2026-12-04T00:50:50Z before the expanded Eye run. Also compare the raw number of crossing cells for every expanded chart on each withheld panel by both implementations. Report the largest shared minimum across two and across three held-out panels. This is a literal upper bound with selected charts included, even if the expanded screen misses its calibration. No tail or lead can be assigned to this target-aware bound.

## What was run

Run from the repository root with Python 3.9.6. Times below are program wall times. No package or source downloads were needed. The pupil and role triples in the receipts use zero-based digits and indices.

| Command after `python3 -B` | Work and receipt |
|---|---|
| `scripts/work/W208/screen.py geometry` | Nine-panel centroid inventory and 18 charts, 0.04 s. [Geometry](../../results/work/W208/geometry.json) |
| `scripts/work/W208/screen.py calibrate` | 72 packets and 28,728 whole-selector null packets, 166.5 s. [Primary calibration](../../results/work/W208/calibrate.json) |
| `scripts/work/W208/screen.py eye` | One Eye packet and 399 whole-selector nulls, 2.2 s. [Primary Eye run](../../results/work/W208/eye.json) |
| `scripts/work/W208/phase.py calibrate` and `phase.py eye` | Fresh 72 packets, 57,456 calibration null packets, 798 Eye null packets, 357.1 s and 5.0 s. [Calibration](../../results/work/W208/phase_calibrate.json) · [Eye run](../../results/work/W208/phase_eye.json) |
| `scripts/work/W208/independent.py --eye --phase` | Raw-row reconstruction and independent phase/primary Eye replay of all 1,197 null draws, 17.7 s. [Replay](../../results/work/W208/replay.json) |
| `scripts/work/W208/calibration_replay.py` | All primary and A calibration decisions, checking 6,480 planted motifs in the three arms. Replayed 86,184 null packets with direct placement generation and rescored all draws where the observed statistic was nonzero. The two replays took 258.7 s and 574.4 s. [Replay](../../results/work/W208/calibration_replay.json) |
| `scripts/work/W208/packing.py` | Exact disjoint-packing minima, 768 tiny brute-force checks and 72 planted held-out witness checks, 2.2 s. [Packing](../../results/work/W208/packing.json) |
| `scripts/work/W208/counts.py` and `scripts/work/W208/counts_replay.py --cohort-seconds 1150` | 120 calibration or sensitivity packets and one Eye packet, 74,342,400 lazy-kernel steps across the three held-out panels. The cohorts took 325.0 s, 114.5 s and 130.2 s, and the Eye run took 5.9 s. [Five motifs](../../results/work/W208/counts_dose5.json) · [One motif](../../results/work/W208/counts_dose1.json) · [Three motifs](../../results/work/W208/counts_dose3.json) · [Eye run](../../results/work/W208/counts_eye.json) |
| `scripts/work/W208/overlap.py` | Exact overlap and edit envelope with an independent check of 921,474 chart/panel/assignment combinations, 18.3 s. [Overlap envelope](../../results/work/W208/overlap.json) |
| `scripts/work/W208/expanded.py` and `scripts/work/W208/expanded_replay.py --calibration` | Fresh wider-menu calibration on 72 packets and 57,456 null packets, 911.8 s. The Eye comparison used 798 draws in 10.9 s, and the independent Eye replay took 26.2 s. [Calibration](../../results/work/W208/expanded_calibrate.json) · [Eye run](../../results/work/W208/expanded_eye.json) · [Replay and literal bounds](../../results/work/W208/expanded_replay.json) |

All 11 scripts compiled in memory and all 17 JSON receipts parsed. The receipts occupy 3,306,996 bytes in total, with a largest file of 872,403 bytes. The working tree changes were confined to the W208 note, scripts and receipts.

## Results

The raw-row replay matched all 1,036 trigrams and 1,001 eligible windows with their predecessor flags, and agreed with brute force on 685 tiny conditional placements. The held-out geometry has 92, 94 and 88 cells incident to at least one window on each axis before enforcing role-slot compatibility. There are 103, 109 and 91 equal-slot plus motifs. These are geometric opportunities, some sharing cells.

### Primary and local role competition

The E1–W3 nominee was the first pupil with remainder order `(2,1,0)` for O,V,A. It won outright with eight training crossing cells. The 18 training counts in menu order were `3,1,4,2,0,8,3,4,0,3,6,0,1,4,3,2,3,2`.

| Held-out panel | Accepted H / V | Interior H / V | Shared cells | Count-conditioned expectation | Positive role margin |
|---|---:|---:|---|---:|---:|
| E4 | 3 / 1 | 3 / 0 | 0 | 0.1905 | 0 |
| W4 | 4 / 2 | 3 / 1 | 2 (47, 53) | 1.1253 | 0.2565 |
| E5 | 0 / 5 | 0 / 0 | 0 | 0 | 0 |

W4 had one crossed interior start per axis. In E4 two other orders of the same pupil had two crossings each. Both W4 alternative orders that crossed had one crossing each. No role order at that pupil crossed in E5. The selected role won locally only in W4. The primary and A statistics were both zero, so every retained null scored at least as high and all three inclusive tails were 1.000. All 399 draws moved eligible role placements in each panel under each null. The largest per-panel proposal counts were 28 (primary), 24 (A bag shuffle) and 3 (A row rotation).

| Calibration | Two-axis plants | Horizontal-only | Changing role order | Qualifies |
|---|---:|---:|---:|---|
| Primary count score, label null | 24/24 | 0/24 | 12/24 | No |
| A local margin, label null | 21/24 | 3/24 | 2/24 | No |
| A local margin, row null | 18/24 | 2/24 | 2/24 | Yes |
| A combined decision | 18/24 | 2/24 | 2/24 | Yes |

The primary's 12 role-order passes make its Eye result descriptive. The combined phase test meets the three calibration cutoffs exactly and misses its Eye requirement on both replication and rank.

### B. Exact density with disjoint commands

All 540 chart/panel/size/mask minima and their witnesses were independently verified. The largest search visited 29 nodes in the optimizer and 31 in the paired reference decisions. Each cost below is the minimum **total** residue changes across the stated number of panels, allowing the best common chart and allowing any pair where the column says two.

| Required motifs per panel | Two panels | Three panels | Two, interior H | Three, interior H |
|---:|---:|---:|---:|---:|
| 1 | 0 | 1 | 0 | 1 |
| 2 | 1 | 3 | 1 | 3 |
| 3 | 3 | 6 | 3 | 7 |
| 4 | 5 | 10 | 6 | 12 |
| 5 | 8 | 15 | 10 | 18 |

A common fixed chart can literally place one disjoint motif on two withheld panels. Requiring two in each of two panels, or one in each of all three, needs at least one residue change under every chart. The five-per-panel planted law is therefore incompatible with the literal held-out placements for this exact menu.

### C. Exact count conditioning

The toy swap audit enumerated 12,528 proposals in 174 legal states across seven exact count strata. The registered sampler was movable on all 120 synthetic packets. It recovered the planted training chart in every positive case. The five-motif screen accepted 12/24 positives and 0/24 in each negative arm, below the required sensitivity. With one or three motifs in each held-out panel the positive scores passed 2/24 and 11/24 respectively. These samples indicate that exact margin conditioning can reduce power even when chart nomination works.

The Eye accepted counts were preserved at `(2,1,0,1)`, `(1,3,0,2)` and `(0,0,4,1)`. The nominated role layout moved on all 399 endpoints per panel. The recorded chains accepted 38,241, 35,357 and 34,171 swaps that changed the nominated pupil roles. The Eye statistic was zero and the inclusive tail was 1.000. The independent raw-slot sampler reproduced all 1,200 panel chains and their margin counts in 15.1 s. The Eye rank is descriptive because the fixed-margin calibration missed the power cutoff. [Fixed-count replay](../../results/work/W208/counts_replay.json)

The independent raw-slot sampler also reproduced all 72 dense and 24 one-motif calibration decisions in 855.5 s and 230.4 s. The supplemental replay reached its stopwatch after five of 24 three-motif decisions, all agreeing. The remaining three-motif replay is UNKNOWN. Its original 24-packet run completed and provided the descriptive 11/24 count.

### D. Reusing command cells

The overlapping toy has three crossed interior cells sharing a single horizontal command, so the disjoint version can count at most one. On the Eyes, allowing reuse leaves the literal bound at one crossing in each of two panels and zero common to all three. Two independent computations agreed on every edit assignment and its crossing counts. Both objectives gave identical joint bounds.

| Allowed residue changes per panel | Largest number in each of two panels | Largest number in each of all three |
|---:|---:|---:|
| 0 | 1 | 0 |
| 1 | 2 | 1 |
| 2 | 4 | 2 |

Even with shared cells and two role edits per panel, no common modulo-3 chart supplies five crossings in each of two held-out panels. The higher bounds are counterfactual and permit independent edits by panel.

### E. Expanded direction-role menu

The combined screen accepted 20/24 two-axis plants, 0/24 horizontal-only and 3/24 changing-role-order controls. The latter exceeds the frozen limit of two. Both partition profiles nominated all planted positive charts. The (1,1,3) profile passed 11/13 positives and 1/13 role-order controls. The (1,2,2) profile passed 9/11 positives and 2/11 role-order controls.

The first pupil map `(V,O,A,A,O)` on input digits 0 through 4 was first in a seven-way training tie at eight crossings. The nominee crossed on none of E4/W4/E5, produced zero positive local margins and had an inclusive tail of 1.000 under both nulls. The expanded comparison is unpowered under the predeclared specificity and nonempty-crossing requirements.

The independent implementation reproduced all 72 calibration decisions in 680.0 s, including the third role-order pass. The two literal implementations agreed in all 1,350 panel/chart cells. The best common minimum is two crossings across any pair, attained only by the second-pupil map `(O,V,A,A,O)` with counts 2/1/3 in E4/W4/E5. The best common minimum across all three panels is one, attained by four of the 450 maps. These are target-aware compatibility bounds.

## Limits

The withheld panels were held out only from chart nomination. Their contents and physical geometry were already public. The bag null conditions on each panel's orientation counts and native no-double rule. The row null also retains cyclic horizontal tile words within runs. Later cross-panel copy relationships are outside both nulls' conditioning.

The calibrated result concerns excess crossings of the stated O,V,A chart on complete native tiles with fixed direction and framing. Power came from five deliberately placed motifs per panel. The fixed-margin sparse controls show poor power for genuinely sparse layouts, and the literal bounds allow isolated instances. Other geometries, roles depending on multiple pupils or context, and cipher families outside this visual chart remain open. No plaintext stream was produced. Every selected accepted triple, shared cell and predecessor was checked as glyph data.

## Next

The fixed native-axis menu has a literal bound, two whole-selector nulls and an exact-margin power check. Both nominated charts have zero replication statistics, which determine their inclusive tails. A new task could test a source-backed role rule that uses two pupils, with its finite map and one held-out prediction specified in advance. Allow about 60 minutes for fresh matched controls and a physical replay.

WORK_SUMMARY id=W208 verdict=NOTHING readable=no gate=none eye_data=yes minutes=58
