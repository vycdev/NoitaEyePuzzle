# W172 — Check the 17-step signal after guarding atlas edges (Codex worker, GPT‑6.2 Sol, 20:47:52–21:30:45 UTC)

## Result

The eight-cell atlas guard qualified on both synthetic cohorts. It correctly declared 121 of 128 planted clocks, with four phase flags among 128 clock-free controls.
The four-cell Eye result declared 17 at a phase-blind tail of 19/400. The eight-cell Eye result missed at 79/400, giving a qualified miss for the guarded replication.
The eight-cell mask leaves 27 held-out cells, 24 of them in E4. Period-17 excess is slightly negative in the early part and positive in the late part.
The result bounds the claimed replication under the named short-copy law. The Eye period, source mechanism and plaintext remain unknown.

## Test as fixed before running

Fixed 2026-12-03T20:49:14Z. The targeted checks of I2244-11 and I2158-2 in the ideas ledger and of `periodic-substitution` in the research map found the phase and harmonic precedents. W129 nominated 17 on six bodies and saw masked recurrence within the other three, including two positive physical subsets. Its separate controls found false flags from short unregistered copies. W151 E qualified a six-to-three conditional comparison with external copy footprints on synthetic inputs. Neither tested the union of fixed atlas-edge guards on the Eyes with the corresponding synthetic edge-copy qualification. This screen uses the previously selected 17/34 hypothesis and the published nine-body geometry. It does not treat the atlas or the Eye packets as newly sampled. [W129](WORK_W129.md) · [W151](WORK_W151.md)

- Use the published P01–P18 leg coordinates, the nine W129 body lengths in natural order, and body index zero at physical trigram index one. Keep W129's `t < 24` opening mask and every atlas tract. For each of the 36 legs independently mask `g` cells immediately outside each side and the next one-cell guard, clipped to its body, for separate `g=4` and `g=8` masks. Union the masks even where legs overlap. Fix every terminal body glyph as W151 E does. Keep original physical residues after masking. The early part is `t < 46`, the late part is `t >= 46`. Compute each regional excess separately using pairs wholly in that part, as in W129's physical split. The pooled W151 E statistic also includes cross-region pairs.
- Use W151 E's Cartesian cross-product from E1, W1, E2, W2, E3, W3 to E4, W4, E5. Let `C_p` be the equality rate among same-phase pairs modulo `p` and `C_*` the rate among all cross-product pairs. Test `max(C_17, C_34) - C_*` against the phase-blind law. For the harmonic statistic use `C_34` minus the rate among pairs congruent modulo 17 but incongruent modulo 34. Use exact inclusive randomization tails by adding one to the number of reference values at least as large as observed and dividing by 400. The phase-blind shuffle permutes eligible labels within body and side of 46. The harmonic shuffle permutes eligible labels within the training or holdout pool and physical phase modulo 17. Both fix every mask cell and condition on no within-body adjacent equality. Run 399 independent draws per law per mask using the unchanged W151 E native rejection kernel with 65,536 attempts per block, seeds under `W172|main|`. Declare a phase flag at phase-blind rank at most 20/400, then declare 34 at harmonic rank at most 20/400 or 17 otherwise. Regional excesses are assessed at the shared declaration, with strict positivity required under the eight-cell mask. The two-period maximum covers period selection for each mask and requiring both masks is a conjunction. These are conditional tails on the already nominated menu.
- Before loading either derived Eye file, generate 32 fresh matched layouts at each copy displacement alias 17 and 34. A layout contains both nominated edges, one donor tract beside a training leg and one receiver tract beside a holdout leg. Use W151's Kalevala occurrence-pair donor law: runos I–XV weight raw length/absolute-separation pairs, XVI–L supply no-double repeated word tracts in the matching length/band, and a fresh injective relabelling converts letters to 0–82. Enumerate starts of equal-length 4–8-cell tracts wholly inside the eight immediately adjacent outside cells at each nominated edge, excluding W129 base-masked cells and requiring each tract to stay on one side of 46. Require nonzero start displacement divisible by the relevant alias. Use W151's nearest-alias rule generalized to 17 or 34 with ties toward the smaller signed multiple. Pool candidate raw offsets with the calibration weights and deduplicate identical coordinate layouts across overlapping leg annotations. Select 32 distinct layouts without replacement per alias with weight proportional to their supported raw-offset sums. Within each layout choose an offset by its weight and its source pair uniformly. Allow one substitution per receiver by selecting any of its positions uniformly and replacing its value by a uniformly chosen label absent from the source word. Apply that same edit, donor and location in the three donor-bearing arms.
- The matched primary arms are edited clock-free copy, neither (no copy and no clock), edited copy on a .70 period-17 carrier and edited copy on a .70/.60 period-34 carrier. Reuse W151's blank-stretch uniform carrier and its W129 clock builder, with matched seed starts within layout. Reject realizations with a resulting adjacent equality, at most 4,096 attempts per arm. Seal predictions before joining the arm truth. Qualify the eight-cell guard separately at each alias with at least 24/32 correct declarations per clock arm and at most 2/32 phase flags per null arm. No cap or zero denominators qualifies. Independently count the smaller mask's donor-cell and full guard coverage, both-site coverage, and residual aligned offsets. Its call frequencies are descriptive and impose no extra eligibility threshold.
- Independently reconstruct the published geometry using physical trigram indices, replay all observed pair counts with literal cross-body loops, do the same for reference indices 0, 198 and 398 for every test and all reference draws on the Eye input, and audit every shuffle's fixed labels, prescribed multiset and within-body adjacency. Recompute inclusive ranks from stored integer rows with rational arithmetic. Check the no-double native sampler against literal tiny supports and compare synthetic geometry and one-edit replay before using the qualification. Before opening the Eyes, record the completed synthetic seal and qualification. If the audit succeeds, score both actual masks once even if qualification has missed, with the latter case graded UNCLEAR. For the Eyes independently rebuild every trigram from the physical JSON rows and compare with the CSV and JSON coordinates and values. Claim SIGNAL only if qualification passes, both masks phase-flag with the same declaration, and both regional excesses at that declaration are positive under the eight-cell mask. A qualified and complete miss is NOTHING for the guarded replication. Missing power, a cap or a degenerate required test is UNCLEAR. The scope is phase recurrence under the named edge-copy law. There is no unknown-key recovery, language trial or use of the owner gate.

Inputs are the named W129 and W151 notes and their imported script helpers, the published atlas passage table, the local Kalevala text, and the two derived Eye files at the final structural step. Owned paths are this note, `scripts/work/W172/`, `results/work/W172/`, and `generated/work_W172/`. Run at most one CPU-heavy process at a time for the primary test.

Geometry preflight amendment fixed 2026-12-03T20:53:46Z. The first launch stopped before generating any matched packet because the distinct-placement requirement was infeasible. The coordinate-only menu has 31 supported geometries at alias 17 and 19 at alias 34. Preserve the donor law and exact geometry restrictions. Exhaust each alias's menu in weighted random order without replacement, then start a second weighted pass through it to reach 32 independently seeded donor, edit and carrier draws. Keep one matched source layout across the four arms. Retain the first freeze as a preflight receipt. The Eye files, matched-arm predictions and significance outcomes were still unopened. The mask, score, null, qualification and Eye decision rules are unchanged.

## What was run

- Ran `python3 -B scripts/work/W172/run.py calibrate` on 64 matched four-arm keys. The completed run took 536.55 seconds from 2026-12-03T20:54:02Z to 2026-12-03T21:02:58Z. It used the W129 carrier, W151 source pools, W151 E's pair score, and the W151 native shuffle compiled with Apple Clang 21.0.0, `-O3 -std=c++17 -dynamiclib`. The two masks and two laws produced 408,576 accepted references. Scoring was keyed by opaque case IDs. The prediction file was sealed before joining the arm labels. [Freeze](../../results/work/W172/freeze.json) · [Layout receipts](../../results/work/W172/layouts.json) · [Synthetic seal](../../results/work/W172/synthetic_seal.json)
- Ran `python3 -B scripts/work/W172/run.py eye` once for the primary comparison, after the synthetic seal and qualification. The read and score took 5.98 seconds from 2026-12-03T21:03:20Z to 2026-12-03T21:03:26Z. The physical replay recovered 1,036 trigrams from the JSON rows and checked them against the JSON's records and the CSV. All 1,596 reference draws were checked for literal pair counts, fixed labels, the two shuffle margins and adjacency. All 399 draws in each Eye batch were distinct. The selected output was the structural declaration under each mask. No text was generated. [Access receipt](../../results/work/W172/eye_access.json) · [Eye comparison](../../results/work/W172/eye.json)
- Ran `python3 -B scripts/work/W172/verify_receipts.py`. A separate integer cross-product implementation recomputed every rank from the saved 408,576 synthetic and 1,596 Eye rows, then reconstructed the synthetic qualification and Eye verdict. [Independent verification](../../results/work/W172/verification.json)

## Results

### Qualification and copy coverage

Each arm in each row has 32 cases. The narrower mask was descriptive.

| Copy alias | Guard | Correct 17 | Correct 34 | Clock-free copy flags | Neither flags |
|---:|---:|---:|---:|---:|---:|
| 17 | 4 | 32 | 32 | 1 | 0 |
| 17 | 8 | 32 | 30 | 1 | 0 |
| 34 | 4 | 31 | 31 | 3 | 1 |
| 34 | 8 | 31 | 28 | 2 | 1 |

The eight-cell guard covered all 638 donor and receiver cells and both adjacent guard cells at every tract. At four cells, the alias-17 cohort covered 215/330 tract cells and both tracts in 2/32 layouts. None had both entire guarded footprints covered. The alias-34 cohort covered 200/308 tract cells and both tracts in 7/32 layouts. Both guarded footprints were covered in 2/32. The narrower guard left post-edit aligned matches in 11/32 layouts per alias, totaling 18 matches at alias 17 and 14 at alias 34. All generated sequences satisfied the no-double check, with at most two attempts in any arm. [Qualification](../../results/work/W172/synthetic.json) · [Layout receipts](../../results/work/W172/layouts.json)

The four narrow-mask copy-only flags all occurred in layouts with zero exact aligned donor offsets visible at both sites.

The independent mask replay confirmed all 36 legs and their 72 edges. Across the synthetic run the literal pair route matched all 512 observed comparisons and 3,072 sampled reference comparisons. The separate margin check verified every native draw. The tiny exhaustive reference check gave equal masses in all 224 guarded conditional groups, including 32 with multiple possible arrangements. Removing the guard or terminal condition gave 36 or 56 unequal-mass groups respectively. Five shuffle fixtures reproduced the exact support with 4,096 draws each. [Synthetic audits](../../results/work/W172/synthetic.json)

### Frozen Eye result

| Guard | Cells train / held out | All equal / pairs | Equal at 17 / pairs | Equal at 34 / pairs | Phase-blind tail | Harmonic tail | Declaration |
|---:|---:|---:|---:|---:|---:|---:|---|
| 4 | 314 / 49 | 199 / 15,386 | 22 / 945 | 11 / 477 | 19/400 | 235/400 | 17 |
| 8 | 286 / 27 | 108 / 7,722 | 10 / 472 | 6 / 244 | 79/400 | 174/400 | Abstain |

The maximum excess was +0.010347 at 17 with the four-cell guard and +0.010604 at 34 with the eight-cell guard. The similar maximum effect sizes occurred on very different pair support. The conditional harmonic contrast was −0.000443 and +0.007046 respectively. Both harmonic tails missed .05.

| Eight-cell part | All equal / pairs | Equal at 17 / pairs | Equal at 34 / pairs | Excess at 17 | Excess at 34 |
|---|---:|---:|---:|---:|---:|
| Early | 32 / 1,870 | 2 / 122 | 2 / 85 | −0.000719 | +0.006417 |
| Late | 11 / 1,005 | 2 / 61 | 1 / 30 | +0.021842 | +0.022388 |

The remaining six-to-three comparison has 228 pairs congruent only at 17. The early and late parts have 37 and 31 of these pairs. The eight-cell phase tail alone is sufficient for the qualified miss. Period 17 also misses the positive-early requirement. [Eye counts and exact ranks](../../results/work/W172/eye.json)

For the primary phase-blind Monte Carlo exceedance rates, exact 95% binomial intervals are .027–.070 at four cells and .158–.238 at eight cells. These intervals describe reference-sampling uncertainty around the fixed packets. The four-cell flag is close to its cutoff, while the eight-cell tail remains well above it.

### Follow-up A — Locate the change to W129's phase excess

Fixed 2026-12-03T20:55:44Z while the synthetic primary was scoring and before opening the derived Eye files. Compare two pair graphs on the same origin and masks: W129's three unordered pairs among the holdouts and W151 E's eighteen training-to-holdout pairs. Tabulate the four coordinate cases on each graph: the original W129 mask, that mask with W151 E's terminal convention, and the two primary guards. In each case count all, early-to-early, late-to-late and cross-region opportunities and equalities at 17 and 34. Decompose where the positive or negative shifts in each rate come from by subtracting the nested masks' integer pair rows. A support of zero stays undefined. The first graph at the original mask must reproduce W129's published period-17 counts. The transfer graph at the guarded masks must reproduce the primary.

Use two finite placement references to distinguish targeted edge deletion from general thinning, with 399 trials per law and guard. Begin with the W129 mask with terminals fixed. In each body and half, either rotate the primary mask's vector of retained/nonretained flags uniformly over the eligible slots, or uniformly choose the same number of retained slots in each physical residue modulo 34. The former preserves the count and cyclic order of flags per body and half. The latter preserves exact period-17 and period-34 opportunities in each pair graph and region. Audit those margins and replay both pair routes at trials 0, 198 and 398. Compare period-17 excess and the harmonic contrast on each graph and summarize the inclusive upper and lower ranks, equalities and placement mobility. These are geometric comparisons on fixed glyphs from an atlas-guided hypothesis. They are descriptive and have no additional SIGNAL threshold or effect on the primary decision. Seed namespace `W172|placement|`.

#### Follow-up A results

The diagnostic ran in 12.39 seconds with `python3 -B scripts/work/W172/placement.py`. The direct and distance-based counts reproduced both the published W129 values and the primary W172 values. Ordinary guard thinning and the change in pair graph both affect the size of the available comparison.

| Mask | W129 holdout-only equal at 17 / pairs | Excess at 17 | W151 six-to-three equal at 17 / pairs | Excess at 17 |
|---|---:|---:|---:|---:|
| W129 original | 8 / 137 | +0.046596 | 38 / 1,866 | +0.007260 |
| W129 with terminal convention | 8 / 125 | +0.051730 | 37 / 1,771 | +0.007835 |
| Four-cell guard | 3 / 39 | +0.067151 | 22 / 945 | +0.010347 |
| Eight-cell guard | 0 / 6 | −0.013889 | 10 / 472 | +0.007200 |

Within the original three holdouts, the eight-cell mask leaves no early-to-early pairs of any phase and none of the six late-to-late pairs share phase 17. All six surviving phase-17 opportunities are cross-region. The later guard removes all three remaining same-phase equalities along with 33/39 same-phase opportunities from the holdout-only graph. On the six-to-three graph it removes 12/22 equalities and 473/945 opportunities.

For six-to-three period-17 excess the guarded masks' inclusive upper ranks among coordinate placements were 62/400 and 78/400 under flag rotation, and 135/400 and 176/400 under fixed residues. Under fixed residues the holdout-only result hardly moves. The narrower mask's reference moved no held-out slots, and the wider mask's moved at most two and generated ties on the holdout-only statistics. The geometry references give no specific attribution to copied labels in the excluded edge cells. [Placement results and mobility](../../results/work/W172/placement.json)

### Follow-up B — Matched copies that extend past the eight-cell footprint

Geometry feasibility rule fixed 2026-12-03T20:58:29Z before inspecting any such placements or seeing the Eyes. For each primary-menu coordinate layout, try translating both tracts outward by the same signed shift of 1–8 cells. Both nominated edges must be on the same side of their respective atlas legs, so the translation retains the copy displacement and phase relationship. Use the smallest shift that keeps both tracts inside the respective first 16 outside positions, inside the W129 base mask gaps and on their original sides of 46, with at least two aligned offsets visible at both occurrences under the eight-cell mask and at least one offset still covered. Independently enumerate the support. Use this same-source stress test only where at least four distinct covered/translated placements have source support at an alias. If an alias lacks support, report the geometric restriction. Do not relax the eligibility rule to manufacture examples.

The two enumerators agreed on zero admissible paired translations among 31 covered placements at alias 17 and 19 at alias 34. The coordinate check took about one second with `python3 -B scripts/work/W172/spillover.py geometry`. This geometry supplies no such matched stress cohort. Different displacements and other unregistered positions remain open. [Geometry script](../../scripts/work/W172/spillover.py)

### Follow-up C — Power of the full two-mask rule and dependence on E4

Fixed 2026-12-03T21:00:37Z while the primary matched-arm scoring was still in progress. The eight-cell guard leaves 24 cells in E4, none in W4 and three in E5. Test whether the full two-mask rule can distinguish a common clock across all three holdouts from a clock aligned only in E4. Use 96 freshly seeded matched layouts at each copy alias, with the primary donor geometry, weights, one-edit distribution and weighted passes through the finite layout menu. Within each layout pair the same covered donor and edit with eight arms: neither, clock-free copy, aligned period 17 and 34 at preferred mass .70, aligned period 17 and 34 at .50, and period 17 and 34 at .70 with W4 and E5 shifted one cell later in the phase chart. Keep .60 refinement for every period-34 arm. The shifted clocks use the same phase banks and seed starts as the matching .70 aligned arm, and E4 stays aligned. The alternate origin builder must reproduce W151's aligned carrier and its all-holdout +1 stress case on 16 seeds per period and mass before drawing the fresh layouts.

Use the two primary masks and both unchanged 399-draw laws and replay complete ranks, with literal pair counts and margin checks on the observed packets and reference draws 0, 198 and 398. Seal predictions before joining the arm labels. Report eight-cell declarations and the full two-mask decision, including same declaration and positive early/late excess under eight. For each alias and mass call the full rule sensitive at a clock only if at least 72/96 aligned packets receive the true declaration and each null arm has at most 6/96 full false flags. Compare the shifted-W4/E5 arms to the aligned .70 arms as matched outcomes. Treat the full rule as unable to distinguish these two designs at a period if both reach 72/96 and the paired correct-call rates differ by at most 10 percentage points, descriptively. Report both discordant directions. Count a cap as UNKNOWN and keep the primary result fixed regardless of this follow-up. Use seed namespace `W172|fullrule|` and stop before a new matched layout after 1,800 seconds of scoring. This is a synthetic-only scope check.

#### Follow-up C results

`python3 -B scripts/work/W172/full_rule.py` took 1,534.03 seconds from 2026-12-03T21:03:37Z to 2026-12-03T21:29:11Z. All 128 carrier replays matched W151 byte for byte. The fresh suite completed 192 matched layouts, 1,536 packets, 3,072 observed comparisons and 2,451,456 reference draws. The table gives correct declarations for each clock and false flags for each null in 96 packets per entry. [Power study](../../results/work/W172/full_rule.json) · [Prediction seal](../../results/work/W172/full_rule_seal.json)

| Arm | Alias 17, eight only | Alias 17, full rule | Alias 34, eight only | Alias 34, full rule |
|---|---:|---:|---:|---:|
| Aligned 17 at .70 | 94 | 91 | 94 | 90 |
| Aligned 34 at .70 | 75 | 72 | 78 | 74 |
| Aligned 17 at .50 | 96 | 93 | 91 | 75 |
| Aligned 34 at .50 | 48 | 35 | 48 | 37 |
| E4 aligned, 17 at .70 | 93 | 70 | 92 | 82 |
| E4 aligned, 34 at .70 | 75 | 51 | 74 | 57 |
| Clock-free copy | 5 | 2 | 4 | 0 |
| Neither | 2 | 1 | 3 | 0 |

Both aligned .70 clocks and the .50 period-17 clocks met the full-rule sensitivity criterion at both aliases. The .50 period-34 clocks missed at both aliases. The eight-cell declarations alone were similar for the aligned and shifted-W4/E5 arms. Using both masks and the regional rule gave 22 versus 1 discordant correct calls for period 17 at alias 17, 25 versus 4 for period 34 at alias 17, 10 versus 2 for period 17 at alias 34, and 17 versus 0 for period 34 at alias 34, in aligned-only versus shifted-only order. Only period 17 at alias 34 met the predeclared indistinguishability criterion. These are finite differences for the specified one-cell origin shift. The separate integer verifier reproduced all 6,144 reference ranks and the paired outcomes from the sealed files. [Independent follow-up verification](../../results/work/W172/full_rule_verification.json)

### Follow-up D — Condition the narrow-mask score on the extra edge cells

Fixed 2026-12-03T21:05:19Z after the primary result and placement analysis, before evaluating this contrast. The four-cell mask's 50 extra eligible cells might influence its small phase tail even when surrounding structure is held fixed. Use the saved eight-cell reference packets to score the four-cell pair graph while holding all 50 cells fixed at their observed labels. Recompute the same two-period maximum against the phase-blind law and harmonic contrast against the conditional period-17 law. Use the original four-cell observed score as target, 399 draws per law and the inclusive 20/400 convention. The phase-blind result shows whether the narrow-mask flag persists after conditioning on those edge labels. Also partition the observed narrow graph into inner-only, one extra-cell and two extra-cell pairs, and count equality opportunities at both phases. Reproduce the primary eight-cell ranks from the saved draws and check both sets of counts via a separate literal pair loop. This is a directional conditional diagnostic on previously scored Eye data with no effect on the verdict. The fixed edge labels may include copies, shared phase structure or other dependencies.

#### Follow-up D results

The four-cell phase-blind tail was 25/400 when the 50 extra labels were held fixed, above the 20/400 cutoff. The harmonic tail was 257/400. Among the 22 equal phase-17 pairs under the narrower mask, 10 stay inside the wider comparison, 11 use one of the extra cells and one uses two. Both counting routes and both conditional margins agreed on all 798 saved draws. The diagnostic took 6.81 seconds with `python3 -B scripts/work/W172/fixed_edge_labels.py`. [Conditioned comparison](../../results/work/W172/fixed_edge_labels.json)

### Follow-up E — Longer contiguous copies at the registered edges

Geometry feasibility rule fixed 2026-12-03T21:12:07Z while C was scoring. Test the distinct possibility of a 9–16-cell Finnish donor and receiver straddling the large guard. Enumerate starts within the first 16 outside positions of each leg, wholly in the W129 retained gaps and within an early or late part. Require one training and one holdout occurrence, a nonzero alias-17 or alias-34 displacement and the W151 length/separation source support. Each tract must contain both masked and visible cells under the eight-cell guard. Count every geometry with at least two jointly visible aligned offsets, before any substitution. Audit both the geometric menu and the subset with donor support independently. Start a same-packet covered-versus-uncovered control only if four distinct qualifying geometries exist at either alias. This feasibility step uses only coordinates and the Finnish reference corpus.

#### Follow-up E results

The two enumerators found one supported nine-cell geometry with two visible aligned offsets. It belongs to both alias menus. This fell short of the four-placement prerequisite. The coordinate check took about one second with `python3 -B scripts/work/W172/long_edges.py`. [Longer-edge feasibility](../../results/work/W172/long_edge_geometry.json)

## Limits

The qualified miss applies to this six-to-three comparison, the previously selected 17/34 menu, the two fixed atlas-edge masks and the stated short-copy and clock carriers. W129's published recurrence claim uses a different pair graph. The atlas and period nomination came from the same Eye corpus used here. Both the phase-blind and harmonic tails are conditional on the specified margins and legality. The harmonic argument assumes a common chart within each pool in physical coordinates and fully covered donor tracts with guards and terminal glyphs fixed.

The larger mask sharply reduces the holdout support. The smaller mask's near-threshold result depends on how its 50 extra labels are conditioned. The source of those labels remains unknown. The full rule had low sensitivity to the weaker period-34 controls and could still flag many packets where only E4 shared the training origin. Other strengths, intermittent clocks, transition-only clocks and different reset laws remain open, as do arbitrary unregistered copies, the actual period and the plaintext. Meaningful further replication needs independently justified location constraints or new support from more than one held-out body. The two outer-edge geometry searches exhausted their specified menus.

## Next

- Budget 60–90 minutes for independently justified short-copy location bounds that leave useful phase opportunities in at least two held-out bodies. Qualify the resulting geometry on fresh mixed-origin and edited-copy controls before using it on the Eyes.

WORK_SUMMARY id=W172 verdict=NOTHING readable=no gate=none eye_data=yes minutes=43
