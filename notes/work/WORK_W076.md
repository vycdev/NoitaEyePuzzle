# W076 — Distinguish cyclic Latin moves by partial commutators (Codex worker, GPT-6.2 Sol, 2026-12-03 11:00:20–11:31:06 UTC)

## Result

The four-edge certificate distinguished all eight nonlinear Parker plants at 48 rows per letter and seven at 24.

The cyclic and affine controls gave zero certificates. Independent replay confirmed the witnesses, so W076 qualifies as a supplied-transition tool.

Removing the starting base cell improved detection at 24 rows from 136 to 252 of 256 fresh quadratic cases.

The sparse six-change plants needed more disclosure to meet the same detection target, reaching 243 of 336 at 24 rows and all 336 at 32.

The work used synthetic transitions throughout. The Eye cipher, its plaintext and the availability of the required transition labels remain unknown.

## Test as fixed before running

Protocol recorded at 2026-12-03T11:02:02Z before generating any W076 case.

**Prior overlap.** I2246-2 in the ideas ledger and the 2246 checker establish the single-cycle obstruction. W038 found a proper cycle in 2/8 Parker controls at 48 rows and proposed this four-edge test. Targeted searches of the research map found historical defined commutators of copy or tracker maps, where the maps have a different provenance from common-base ratios of known Latin letter moves. W076 tests the new certificate on true supplied Latin cells. It uses W038's Latin and proper-cycle routines for the matched comparison. [W038](WORK_W038.md), [2246 check](../check/CHECK_2246.md), [ideas ledger](../IDEAS.md), [research map](../../data/research-map.json).

**Plants and controls.** Use Python `random.Random(20261203076)` and replicate W038's sampling process at order 83. In lexicographic order enumerate ordered distinct slopes `(q,n)` from 2 through 82 with both `qn` and `(q−1)(n−1)` nonzero squares mod 83. Exclude the eight W013 pairs listed in W038 and W038's eight reported pairs. Draw eight pairs without replacement, then for each draw a uniform shift `s`, independent uniform axis permutations `R,C,S` via `random.sample(range(83),83)` in that order, and a sorted uniform six-letter sample. In ascending letter order draw a sorted 24-row and an independent sorted 48-row sample without replacement per letter, using `random.sample`. Also use complete disclosure at 83. A pair shares the same drawn chart, letters and masks, as in W038. Each independently drawn chart isotopes the cyclic addition table. In field coordinates the nonlinear Parker arm uses `x+θ(b−x)` with `θ(d)=s+qd` on nonzero squares and `s+nd` on nonsquares, all mod 83 and with `θ(0)=s`. The two controls use `x+b` (cyclic) and `x+s+q(b−x)` (affine Parker). Observe all arms at external cell `(x,b)` as `S[L(R[x],C[b])]`. The affine arm is a second control in the same construction. Raw affine field moves can fail to commute, while their ratios still commute. Verify the orthomorphisms, all full Latin tables and the cyclic/noncyclic status by normalized-loop associativity.

**Detector.** For each base `c`, target `b≠c`, and shared state row `r`, record `M_c(r)→M_b(r)` with its row provenance. For each unordered pair of other letters `b<d`, use the resulting partial ratios `F=M_b M_c⁻¹` and `G=M_d M_c⁻¹`. For every glyph `y`, count a defined check only when both `G(F(y))` and `F(G(y))` are defined. A difference is a certificate. In a cyclic isotope each ratio equals the conjugate by `S` of translation by `C[b]−C[c]`, and the two orders give the same result. The four edges of the certificate use seven distinct cells. Their base cells occur at the three rows for `y,F(y),G(y)`, and each other letter contributes two cells. The three rows differ by Latin injectivity and the fact that unequal letters disagree in any one row. A full witness survives an independent `k`-row mask per letter with probability `[(k)_3/(83)_3] [(k)_2/(83)_2]^2`, where the parentheses denote falling factorials. Apply the same probability to all fully defined checks for descriptive count expectations. Witnesses may share cells and these expectations do not give case detection probabilities.

**Menu and decision.** The binding menu is 8 pairs × 2 arms × 3 doses, with 60 unordered target-pair choices over all six bases and 83 possible input glyphs per packet. Require at least 6/8 Parker certificates at 48 and zero cyclic certificates at every dose for `TOOL`, with valid plants and clean replay. Complete-only or weaker partial results are `UNCLEAR`. The affine-control arm adds 24 packets with the same menu as a guard against ratio/chart mistakes and must also produce zero. An audit failure leaves qualification `UNCLEAR`. Compare the commutator and W038's proper-cycle counts on the same disclosures as a secondary descriptive comparison, with no change to the threshold. No population p-value and no Eye lookup or plaintext-recovery gate.

**Independent checks.** Exhaust all 216 independent order-3 axis charts and all 512 cell masks per chart. Verify the full translation identities, both composition orders and the disclosed-cell condition. Use W038's order-5 Latin fixture with rows `01234 / 10342 / 23401 / 34120 / 42013` for a positive control on base 0, target letters 1 and 2, starting output 1. Its orders end at 2 and 4. Check all subsets of its seven cells, with the selected square visible only at full support. Reproduce the main seed draws and full tables via a separate implementation. For each packet independently iterate the starting state row and recover the other two rows via the inverse full base column. Gate each path by membership of the seven individual cells. Compare all tested and failing counts and a digest over all certificate records, and retain the first certificate per packet for inspection. Use the complete Latin tables only in this replay and in the complete-dose screen and descriptive expectation.

### Follow-up 1 — Cancel the starting base cell and test both directions

Fixed at 2026-12-03T11:06:21Z after the main replay and before drawing the fresh cohort.

For a fixed triple `c,b,d`, cancel the final `M_c⁻¹` from the comparison of the two ratio products. The resulting equality for cyclic isotopes is `M_d M_c⁻¹ M_b = M_b M_c⁻¹ M_d`. The two sides can be observed starting at a shared *state row* of `b,d`, even when `M_c` is missing there. Take inverses of the equality for the second certificate `M_d⁻¹ M_c M_b⁻¹ = M_b⁻¹ M_c M_d⁻¹`, starting at a shared *output label* of `b,d`. Either violation refutes cyclic isotopy. Each variant needs two cells in each of the three letters, for a fixed support visibility `[(k)_2/(83)_2]^3` under independent uniform row disclosure. The ordinary seven-cell screen is the forward comparison with the starting base cell required. Compare those original, forward six-cell, reverse six-cell and six-cell union case counts without selecting a variant after the run.

Use `random.Random(20261203176)` to draw 256 nonlinear slope pairs without replacement from the W076 pool excluding the eight main pairs, followed by shift, three axis permutations and six letters in the same order as the main study. Per selected letter draw one full random row permutation, using sorted prefixes of sizes 12, 16, 20, 24, 28 and 32. Letters have independent masks within each dose. The nested dose masks and the chart are shared across nonlinear, cyclic and affine arms. The menu is 256 × 3 × 6 = 4,608 packets, each with 60 ratio pairs × up to 83 checks per orientation. The binding follow-up rule requires at least 230/256 Parker cases detected by the six-cell union at dose 24, an improvement of at least 26 cases over the ordinary screen on those same masks, and zero witnesses in either control at every dose. If any count misses, the gain is unqualified at that dose. Dose 20 is a predeclared sensitivity check against 205/256 detections. Report all other doses and both individual variants descriptively. These rules do not change the main W076 qualification.

Independently replay the fresh row draws and plant cells, then check both directions by iterating full path supports and filtering them by the actual observations. Reconcile defined counts, failure counts and case-level summaries, plus a digest of every failed comparison in each orientation. Check all 64 subsets for each of the explicit six-cell positive supports in the order-5 fixture: forward start state 1 ends at 2 and 4, reverse start output 1 ends at 4 and 2. Compare the three known-cell methods on identical disclosures. All data are synthetic.

### Follow-up 2 — Exhaust the full-dose test over the quadratic Parker law

Fixed at 2026-12-03T11:09:25Z before running the exhaustive census.

A low-dose miss may reflect missing cells, or a triple of letters that commutes even with complete moves. Enumerate all 1,560 legal ordered unequal slope pairs, retaining historical multiplier settings in this finite census. Set the shift and base to zero and the first target to 1. Check every second target `t=2,…,82` at each of the 83 start rows. This covers every triple in the quadratic law. Simultaneously translate rows and letters to send the base to zero, scale both by `(b−c)⁻¹`, relabel the outputs by the same scaling and appropriate translation to absorb the shift, and swap the two slopes when the scaling factor is a nonsquare. The law and legal pair pool are closed under that swap. At complete disclosure the failed comparison count is invariant under the chart and under taking inverses.

The menu is 126,360 nonlinear configurations × 83 start rows and all 6,561 normalized triples with equal slopes `q=n=2,…,82` as cyclic-isotope controls. The claim that every nonlinear triple has a full witness requires at least one failure in every configuration and zero control failures. Any zero is a complete counterexample to that claim. Report the full minimum and maximum, their settings, and the histogram rather than fitting a lower threshold. Recompute all counts using the algebraic inverse of the base column and composed ratios on glyph labels. Check the normalization on 512 independently generated full charted cases using `random.Random(20261203276)`, a legal slope pair, a uniform shift, an ordered triple of distinct field letters and three independent axis permutations per case. Require the exact set of failed start rows after relabelling to match its normalized counterpart.

### Follow-up 3 — Allocate a fixed observation budget and check continuous traces

Fixed at 2026-12-03T11:12:18Z before generating this cohort.

Use 192 fresh matched triples of plants with `random.Random(20261203376)`, excluding the main and Follow-up 1 multipliers from the original fresh pool. After the usual shift and three axis permutations, draw an ordered 12-letter sample for each group. Use its first 3, 4, 6, 8 or 12 letters, sorted within each setting, and respectively 32, 24, 16, 12 or 8 rows per letter. Each setting budgets 96 cells or steps. Within each setting, in this order draw one full random row permutation for each chosen letter, one shared uniform row sample of size `k`, one uniform initial state, and `k` independent permutations of the selected letters. Reuse these draws across the three matched arms. The four disclosure designs are independent per-letter prefixes, shared rows across all letters, the distinct cells from the continuous trace, and independent prefixes matched to the trace's realized distinct row counts per letter. Trace simulation observes the true column at each step and uses the resulting output label as the next state. There are no intermediate resets, forced repeats, strings or Eye-derived schedules.

The counted event is a six-cell union certificate. The menu is five allocations × four mask designs × three arms × 192 groups = 11,520 packets, plus a replay of every packet. The decision rule requires zero false certificates in either cyclic-isotope arm across the whole menu. The fixed-budget concentration claim additionally requires at least 39 more Parker detections at independent 3×32 than at independent 6×16. The shared-row advantage requires at least 183 detections and a gain of at least 77 at 6×16 versus its independent design. Treat an absolute gap of at least 20 paired cases at 6×16 as a material trace effect under the declared schedule, with the matched per-letter row-count control as the reference. Report all designs, allocations, distinct-cell counts and paired discordances descriptively.

For a concrete sampling contrast, one forward certificate uses three distinct true rows, so common-row visibility is `(k)_3/(83)_3`. A reverse failure uses four rows: the first two have a common output in different columns, and neither of its two different endpoints can equal either first row by the Latin property. Common-row reverse visibility is therefore `(k)_4/(83)_4`. Under the independent design the visibility of either support remains `[(k)_2/(83)_2]^3`. Replay detector paths by directly indexing independent reconstructed partial columns, without constructing observed ratio dictionaries. Check unique trace cells and chronological state updates by replaying the complete schedule. Reconcile all packet counts and certificate digests.

### Follow-up 4 — Construct sparse nonlinear Parker controls

Constructor test fixed at 2026-12-03T11:15:08Z before the search.

The quadratic alternatives change a large part of each affine move. To test the weakness of that plant prior, first construct legal nonlinear orthomorphisms obtained by changing as few outputs as possible in `θ(x)=ax`. For each slope `a∈{2,…,82}` and support size 2–7, write the distinct affected points as `x_i`. Permutation of `θ` and of `θ−id` requires two permutations `π,σ` of the support with `a x_{π(i)}−x_i=(a−1)x_{σ(i)}`. Both have no fixed indices, and they disagree at each index, because all affected values change and the points differ. Enumerate `π` by one canonical representative per cycle type and every compatible `σ`. Renaming support indices covers the other representatives. One altered entry is impossible for a permutation.

For each template, solve the linear equations over F₈₃ with `x_0=0,x_1=1`, using translation and scaling of distinct support points. Determine whether any pair of coordinates is forced equal. If none is forced equal, the union of at most 21 proper affine hyperplanes cannot cover the solution space, since each forbids at most 1/83 of it. Construct one deterministic distinct solution for each feasible template by assigning free coordinates in order, discarding parameter values when their assignment would force an equality. Verify the resulting `θ` and `θ−id` as permutations and check the number of altered values. Replay feasibility using the homogeneous equations and an independently updated kernel. Check existence by direct enumeration of affected sets and possible θ values at orders 7 and 11 for supports up to 4, including every legal affine slope.

The result is the smallest verified attainable support in the frozen 2–7 menu and all feasible template counts. The claim of minimality requires exhaustive agreement of both routes at smaller supports. Record the first four distinct normalized orthomorphisms per slope and support for a separate, subsequently frozen dose test. Failure to find a construction in the finite menu closes that menu only. No sampled masks or disclosure results enter this construction.

#### Sparse dose study

Fixed at 2026-12-03T11:18:09Z after the constructor replay and before drawing disclosure cases.

Use all 84 distinct stored six-change orthomorphisms from the minimum-support constructor, ordered by slope, then by receipt order. Pair each with its unchanged linear orthomorphism and one fresh quadratic Parker alternative. Use `random.Random(20261203476)` to draw 336 quadratic slope pairs without replacement, excluding all previous W076 sampled quadratic settings and the W013/W038 exclusions. Use four independent charts per sparse orthomorphism. For each chart draw the usual uniform shift, independent row, letter and output charts, a uniform six-letter sample, and one independent full row permutation per chosen letter. Use nested prefixes of 16, 20, 24, 28, 32, 40 and 48 rows. Pair all three arms on the chart and row prefixes. The binding menu is 84 × 4 × 3 × 7 = 7,056 packets. As separate dose rules, transfer at 24 or 32 requires at least 303/336 verified sparse detections using the six-cell union and zero control witnesses at every dose. Report other doses, the matched quadratic comparison and misses by sparse template. Verify every sparse `θ` and every input chart, then independently replay each disclosure by its complete constituent supports. Also require a complete sparse witness in every generated six-letter case to interpret low-dose misses as missing observations.

Separately, for each of the 84 stored orthomorphisms, evaluate all 3,321 unordered target pairs away from base 0 at all 83 rows at complete disclosure, with shift 0. Translation sends any base to zero without changing `θ` in this law. Compare complete move composition in the row chart with explicit composed ratios in the glyph chart. The rule is to report whether any triple commutes and the exact failure-count range. A support of size `m` changes each move on `m` rows. The two compositions with the inverse base both agree with their affine counterparts outside a union of at most `6m` starts, by pulling the (m)-row differences back through their respective unchanged prefixes. Thus an observed complete count above 36 at support 6 would invalidate the implementation or that bound.

### Follow-up 5 — Check the remaining coordinate orientation

Fixed at 2026-12-03T11:20:04Z before drawing this cohort.

Cyclic isotopy permits transposing the state and letter coordinates. Define a row move `N_r(b)=M_b(r)` from letter to glyph. The six-cell reverse comparison for three distinct rows `c,r_1,r_2` requires `N_{r_2}⁻¹ N_c N_{r_1}⁻¹=N_{r_1}⁻¹ N_c N_{r_2}⁻¹`. A failure uses three rows, three output glyphs and four distinct letter labels. The two letter-move comparisons already tested use either three letters and four glyphs, or three letters and four rows. The remaining transposed comparison therefore detects a different type of six-cell support. For a fixed witness with all four letters sampled, the independent visibility probability is `[(k)_2/(83)_2]^2 (k/83)^2`. Two letters supply two cells each and two supply one each.

Draw 192 fresh quadratic cases with `random.Random(20261203576)`, excluding all previous sampled W076 pairs and the W013/W038 exclusions. Use the same three arms. After shift and axes, draw an ordered 36-letter sample and one full row permutation per chosen letter in ascending label order. Use prefixes of the ordered letters of sizes 6, 12, 24 and 36 and the corresponding first 20, 12, 9 and 7 rows per letter. Compare all variants on the identical cells within each of the 192 × 3 × 4 = 2,304 packets. A reproducible incremental benefit at the broadest setting requires at least 13 Parker cases detected only by the new orientation at 36×7 and zero witnesses in either cyclic-isotope arm at any setting. Report all four settings and both incremental and overlapping detections, including wider budgets as distinct settings.

Independently replay the new paths by starting from each candidate base row and its two known letters, then joining the equal output in those columns. The producer starts instead at an output shared by two target rows. Replay both prior orientations from their individual cells as well. Test all 64 partial subsets of the explicit order-5 fixture support with base row 0, target rows 1 and 2, start glyph 0. Its two terminal letters are 4 and 2 and its support uses letters 1, 2, 3 and 4. A certificate must appear only when all six support cells are disclosed. This experiment uses synthetic data throughout.

### Follow-up 6 — Benchmark local certificates against all linear consequences

Fixed at 2026-12-03T11:23:24Z before drawing this cohort.

A local six-cell certificate forces two distinct labels of one axis to share a coordinate in an additive chart. For comparison, give each supplied cell the equation `R_x+C_b=Z_y` over F₈₃, where `Z` inverts the output chart. Use a spanning forest on the row–output bipartite graph. Each remaining edge gives a linear equation in the letter coordinates. Reduce the forest potentials modulo the resulting letter equation span. Two distinct labels on the same axis are forced equal exactly when their reduced coordinate forms agree, including the free component offset for rows and outputs. A single such equality is a certificate. In the forward six-cell case the two paths both force output coordinate `R_x+C_b+C_d−C_c`. The other two orientations give the analogous equality after interchanging axes and changing signs. Thus the linear benchmark should contain every local rejection. This benchmark uses only disclosed cells and tests consequences of cyclic isotopy, without using any fitted plaintext or building a decoder.

Draw 128 matched groups with `random.Random(20261203676)` from the remaining fresh quadratic pool, excluding sampled pairs from every previous W076 cohort. Use the same three arms, shift and axes, six uniform letters and independent row permutations. Observe nested doses of 12, 16, 20 and 24. Screen all 1,536 packets with the union of the three six-cell orientations and the linear benchmark. Require zero false certificates in either control, coverage of every local rejection and at least 26 additional Parker detections at 16 for a qualified gain at that dose. Report all four doses without a selected population threshold. Independently recompute the full forced-equality sets by sparse elimination of the original cell equations rather than graph potentials. On the first linear-only Parker detection at dose 16, if one exists, extract one explicit signed combination of disclosed equations and independently sum it. Check the three positive six-cell fixture supports and the order-5 W038 two-letter intercalate by both routes. A packet with no forced equality may still have no injective completion, so this is an exact benchmark for linear equality consequences.

### Follow-up 7 — Exact compatibility when two moves are complete

Fixed at 2026-12-03T11:26:52Z before the tiny compatibility census.

Two complete supplied columns give an exact cyclic-completion test at prime order. Choose one as the base and another as the anchor. Their complete ratio must be a full prime-length cycle. If it is, traversing its orbit from an arbitrary start assigns an additive glyph coordinate. The base column then fixes the row chart. Every further supplied letter must give one fixed offset on every observed row, with all observed offsets distinct. The remaining unused offsets can fill unobserved letters. This also follows from the linear equations. A solution with distinct anchor letter coordinates makes the multiset of output coordinates invariant under a nonzero translation, because both complete columns contain every output. That multiset must contain all field values exactly once. Once the two complete moves pin the charts up to gauge, additional observed columns fix their own offsets.

Verify on every reduced order-5 Latin square, each of ten complete column pairs, and zero, one or two extra cells from the other columns. Independently index every cyclic order-5 square generated by axis charts normalized to `R[0]=C[0]=0, C[1]=1`. A bitset intersection gives exact compatibility with the disclosed cells. Require this result, the anchor construction, and the forced-equality screen to agree in every two-complete-column packet.

For a separate limitation check, use `random.Random(20261203776)` to draw 64 uniform cell masks per reduced square and dose 8, 10, 12, 14 and 16, in ascending dose and square order. Exclude cases with two complete columns. Report any packet that has no forced equality yet admits no cyclic completion in the enumerated universe. For the first such case in protocol order, delete cells in increasing row-major order whenever incompatibility remains. Independently replay the remaining packet and each single-cell deletion by enumerating the output and letter charts and deriving allowable row coordinates. A counterexample is cell-minimal only if every deletion is compatible. This addresses tiny order 5 and the logical limits of the certificate, independently of any Eye data.

## What was run

Commands below used Python 3.9.6 with `python3 -B scripts/work/W076/<command>` from the repository root. Runs used at most two CPU-heavy processes. The standard scripts and compact receipts contain the full settings, cases and verification data.

| Test | Start, UTC | Script runtime, seconds | Commands and receipts |
| --- | --- | ---: | --- |
| Main screen and independent replay | 11:04:04, 11:04:53 | 4.917, 3.841 | [qualify.py](../../scripts/work/W076/qualify.py), [replay.py](../../scripts/work/W076/replay.py), [screen](../../results/work/W076/qualification.json), [replay](../../results/work/W076/replay.json) |
| Six-cell dose comparison and replay | 11:07:18, 11:08:21 | 8.216, 31.622 | [six_cell.py](../../scripts/work/W076/six_cell.py), [six_cell_replay.py](../../scripts/work/W076/six_cell_replay.py), [screen](../../results/work/W076/six_cell.json), [replay](../../results/work/W076/six_cell_replay.json) |
| Complete quadratic census, second calculation and chart checks | 11:10:21 | 15.747 | [exhaustive.py](../../scripts/work/W076/exhaustive.py), [receipt](../../results/work/W076/exhaustive.json) |
| Fixed-budget and trace comparison | 11:13:41, 11:14:22 | 16.951, 26.759 | [allocation.py](../../scripts/work/W076/allocation.py) with and without `--replay`, [screen](../../results/work/W076/allocation.json), [replay](../../results/work/W076/allocation_replay.json) |
| Sparse constructor with two feasibility calculations | 11:16:03 | 41.688 | [sparse.py](../../scripts/work/W076/sparse.py), [receipt](../../results/work/W076/sparse.json) |
| Complete sparse census, dose screen and replay | 11:19:17, 11:19:17, 11:21:07 | 15.621, 31.964, 46.341 | [sparse_dose.py](../../scripts/work/W076/sparse_dose.py) with `--census`, default and `--replay`, [census](../../results/work/W076/sparse_census.json), [doses](../../results/work/W076/sparse_dose.json), [replay](../../results/work/W076/sparse_dose_replay.json) |
| Third orientation and replay | 11:21:07, 11:22:30 | 73.189, 91.393 | [orientation.py](../../scripts/work/W076/orientation.py) with and without `--replay`, [screen](../../results/work/W076/orientation.json), [replay](../../results/work/W076/orientation_replay.json) |
| Linear benchmark with direct equation replay | 11:24:40 | 12.143 | [linear.py](../../scripts/work/W076/linear.py), [receipt](../../results/work/W076/linear.json) |
| Tiny exact compatibility census | 11:27:46 | 17.087 | [compatibility.py](../../scripts/work/W076/compatibility.py), [receipt](../../results/work/W076/compatibility.json) |

## Results

### Main qualification

| Rows per letter | Parker cases with a four-edge certificate | Parker failures / defined checks | Parker cases with a W038 proper cycle | Cyclic defined checks | Affine defined checks |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 24 | 7/8 | 13 / 13 | 1/8 | 7 | 10 |
| 48 | 8/8 | 891 / 917 | 4/8 | 884 | 944 |
| 83 | 8/8 | 38,385 / 39,840 | 8/8 | 39,840 | 39,840 |

All cyclic and affine failures were zero. At 24 rows the one case missed by the commutator had the only proper cycle. At 48 the commutator found four cases beyond the proper-cycle screen on the same disclosures. The expected visible Parker failures under independent row sampling were 5.562 at 24 and 793.918 at 48. The realized counts were 13 and 891. These expectations count individual witnesses, which can share cells.

For a concrete 48-row witness, case 1 used base letter 4 and targets 12 and 35. The disclosed cells determine both paths.

| State row | Letter 4 | Letter 12 | Letter 35 |
| ---: | ---: | ---: | ---: |
| 39 | 18 | 45 | 67 |
| 79 | 45 | | 34 |
| 18 | 67 | 13 | |

The two paths from output 18 were `18 → 45 → 34` and `18 → 67 → 13`. Replay reconstructed all eight cases, checked 122,295 defined comparisons and all 39,289 failures, and confirmed every arm's normalized loop classification. Tiny audits covered 3,888 translation identities, 110,592 chart-by-mask packets and all 128 subsets of the positive support. The main result qualifies as `TOOL`. [Main receipt](../../results/work/W076/qualification.json), [independent replay](../../results/work/W076/replay.json).

### Six-cell support and dependence on disclosure

| Rows per letter | Original | Forward | Reverse | Six-cell union |
| ---: | ---: | ---: | ---: | ---: |
| 12 | 1 | 12 | 4 | 14 |
| 16 | 12 | 50 | 40 | 75 |
| 20 | 46 | 142 | 139 | 191 |
| 24 | 136 | 237 | 236 | 252 |
| 28 | 224 | 254 | 256 | 256 |
| 32 | 252 | 256 | 256 | 256 |

Counts are Parker detections out of 256 per cell. At dose 24 the union added 116 detections on the same masks and cleared both fixed thresholds. Dose 20 fell short of 205. Both controls had zero detections in all 3,072 control packets. The independent replay checked 7,649,280 complete supports against the actual masks. The first Parker case at 24 illustrates the removed condition. Both target cells were disclosed at row 47, at letters 66 and 82, giving 43 and 68. Base 53 returned 43 at row 75 and 68 at row 7. The two terminal cells `(75,82)=55` and `(7,66)=8` force a difference with the base cell at row 47 missing. [Dose study](../../results/work/W076/six_cell.json), [independent replay](../../results/work/W076/six_cell_replay.json).

The exhaustive quadratic census found 69–83 failures per 83 starts for every one of the 126,360 nonlinear configurations. Six configurations attained 69, including `(q,n,t)=(24,66,18)`. The 6,561 affine configurations gave zero. The two calculations agreed across 11,032,443 starts, and 512 independently charted cases matched their normalized failure sets, including 255 with a slope swap. Thus each choice of three distinct complete moves exposes the entire tested quadratic Parker law. [Complete census](../../results/work/W076/exhaustive.json).

### Fixed budget and traces

| Letters × rows | Independent | Shared rows | Continuous trace | Count-matched independent | Mean distinct trace cells |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3×32 | 119 | 192 | 56 | 60 | 80.23 |
| 4×24 | 111 | 192 | 74 | 65 | 83.54 |
| 6×16 | 60 | 192 | 28 | 39 | 88.02 |
| 8×12 | 32 | 192 | 17 | 21 | 89.91 |
| 12×8 | 8 | 192 | 5 | 7 | 91.94 |

Each count is out of 192 Parker plants. At 96 independent cells, 3×32 beat 6×16 by 59 paired detections, clearing the required 39. At 6×16 shared rows gained 132 and cleared both thresholds. At 6×16 the trace gave 24 trace-only cases versus 35 count-matched-only cases. The net gap of 11 fell below the material-effect rule of 20. Both controls stayed clear. The replay matched all 11,520 packets and 276,480 chronological synthetic steps. [Budget comparison](../../results/work/W076/allocation.json), [independent replay](../../results/work/W076/allocation_replay.json).

### Sparse six-change alternatives

The constructor found no trade of size 2–5 and found 272 feasible size-6 templates across 30 slopes. Size 7 had 1,338 feasible templates across 60 slopes. Its two linear routes agreed on all 216,351 slope-and-template settings, and direct enumeration matched all 42 small-order feasibility checks. The stored size-6 sample consists of 84 distinct normalized orthomorphisms. Across their 278,964 normalized complete triples, there were 13–36 failures per 83 starts and zero commuting triples. The complete result holds for the 84 stored alternatives. [Constructor](../../results/work/W076/sparse.json), [complete sparse census](../../results/work/W076/sparse_census.json).

| Rows per letter | Six-change Parker | Paired quadratic Parker | Paired affine |
| ---: | ---: | ---: | ---: |
| 16 | 45 | 93 | 0 |
| 20 | 119 | 237 | 0 |
| 24 | 243 | 329 | 0 |
| 28 | 322 | 336 | 0 |
| 32 | 336 | 336 | 0 |
| 40 | 336 | 336 | 0 |
| 48 | 336 | 336 | 0 |

Counts are out of 336 per arm and dose, using four fresh charts per sparse orthomorphism. The 24-row transfer rule failed on sparse moves. All sparse cases passed at 32, clearing 303. Complete moves gave 1,482–1,932 failures per sparse case out of 4,980 candidate comparisons, so the low-dose misses occurred even though those complete moves are distinguishable. Independent replay agreed across all 7,056 packets. [Sparse dose study](../../results/work/W076/sparse_dose.json), [independent replay](../../results/work/W076/sparse_dose_replay.json).

### Third orientation and linear benchmark

| Letters × rows | Original two six-cell orientations | Third orientation | Third only | Union of three |
| --- | ---: | ---: | ---: | ---: |
| 6×20 | 129 | 6 | 0 | 129 |
| 12×12 | 99 | 5 | 2 | 101 |
| 24×9 | 114 | 30 | 13 | 127 |
| 36×7 | 105 | 38 | 15 | 120 |

Counts are out of 192 Parker cases. The third orientation cleared the required gain at 36×7 and produced zero detections in the two control arms. Replay agreed across all 2,304 packets and the 64 positive-fixture subsets. [Third orientation](../../results/work/W076/orientation.json), [independent replay](../../results/work/W076/orientation_replay.json).

| Rows per letter | Local union | Linear equalities | Linear only |
| ---: | ---: | ---: | ---: |
| 12 | 9 | 11 | 2 |
| 16 | 36 | 50 | 14 |
| 20 | 96 | 118 | 22 |
| 24 | 125 | 128 | 3 |

Counts are out of 128 Parker cases. The benchmark contained every local rejection and gave zero false control certificates. The 16-row gain of 14 fell below the required 26. In case 12 at dose 16, five positive and five negative cell equations sum to `R[1]−R[82]=0`. Both direct elimination and the explicit signed sum certified the contradiction. The linear comparison also captures the W038 proper-cycle obstruction. A cycle of length `ℓ<83` forces `ℓ(C[b]−C[c])=0`, hence equality of distinct letter coordinates. [Linear benchmark and signed certificate](../../results/work/W076/linear.json).

### Exact compatibility check at order 5

The anchor construction, linear screen and independent chart census agreed in all 67,760 partial packets with two complete columns. Of these, 29,760 had a cyclic completion. Among 17,818 eligible packets without two complete columns, 2,848 were incompatible despite having no forced equality. The first shrank to six cells, `(0,1,1), (1,4,2), (2,1,3), (2,3,0), (3,4,0), (4,3,1)`, written as row, letter and output. Independent enumeration found a valid cyclic chart after each of its six single deletions, certifying cell-minimality in that instance. [Exact compatibility receipt](../../results/work/W076/compatibility.json).

## Limits

A replayed certificate excludes cyclic isotopy conditional on the accuracy of the supplied transitions and their common row, letter and output labels. Copy-window maps and unlabeled ciphertext transitions do not establish those premises. All inputs here were synthetic. No Eye measurement, plaintext or recovery-gate result was produced.

The empirical detection counts are for the frozen masks, generator and finite menus. Sparse partial detection depends on the plant and disclosure process, as shown by the 24-row transfer failure. Incomplete packets with no local or linear certificate retain unknown compatibility at order 83. The quiet incompatibilities were demonstrated at order 5. The full quadratic census covers its 1,560 unequal slope settings, and the sparse full census covers the 84 stored trades. Other nonlinear orthomorphisms remain outside those complete censuses.

The screen and seven follow-ups covered the planned disclosure, sparsity and compatibility questions. Further progress requires actual established letter transitions or a separate exact-completion study on partial order-83 tables.

## Next

- If independently established transition cells become available, choose the local union or linear certificate test from that disclosure pattern and replay any contradiction from the original cells. Estimated cost 15–25 minutes once the transitions are supplied.
- Test exact cyclic completion under a fixed finite budget on quiet, synthetic order-83 packets with at most one complete column. Estimated cost 45–60 minutes for a calibrated pilot.

WORK_SUMMARY id=W076 verdict=TOOL readable=no gate=none eye_data=no minutes=31
