# Arc short-gap kernel — step869, lane3

No readable unknown text appeared or was sought. **NO_BANK_FOUND**: no eligible bank sampler was found in the bounded search. Stages3 and4 are skipped under the explicit stage2 exit; no I_BANK, pilot or main cohort was fabricated. The planner score change is zero.

**Gap2, gap4 and gap9 were chosen after exposure.** Bank/support optimisation, simple-class menus and the target region are post hoc. Everything remains conditional on the supplied map/sites being plaintext equalities. This is synthetic work, with no raw Eye read/hash or unknown-key method on the Eyes and no recovery-gate credit.

## Exact kernel and controls

Let U_a be the deck pull and V_a=U_a^{-1} its card-location action. The stationary reader is B[(x_d+r sum(x_0..x_{d-1}+1)) mod A]. Here x_j denotes the local letter at time t-d+j. At gap g the transport commits x_0..x_{g-1}; the final reader contains the fresh uniform x_{g+d}. Write M as the average of the V_a transition matrices and b as the bank indicator.

For g<=d, the two reader indices are independent uniform conditional on transport, so p_g=bᵀM^g b/A². At g=2 this is exactly 787’s bᵀC²b/A⁴; transposing C does not change that scalar. For g>d, start v=M^(g-d-1)b. Set W[0,p]=v[p], other residues0. In reverse coefficient order (1,r,…,r), update W_new[s+c a,p]+=W[s,V_a(p)]/A for every letter a. Then p_g=sum_s W[s,B[(s+r d) mod A]]/A. This finite residue/position dynamic program is exact for all gaps2–12 and arbitrary nonnegative depth/reader multiplier; its Float64 evaluation is numerically checked, not asserted to be exact rational arithmetic. Nonzero C83 advance steps are conjugacies when bank/support are transported together.

The separately written direct local-word composition passes **441 fresh exhaustive checks**, N11/19/23, A2/3, depths0/1/3/5, reader multipliers0/1/2, all gaps2–12 at A2 and gaps2–6 at A3. Maximum absolute evaluation error is **1.39e-17**. The original pull/inverse error was caught before source draws, fixed, and checked on fresh control keys. Another 32 full-size comparisons verify the independent native gap2–4 mass kernel. [KERNEL_FRESH_RECHECK](../results/arc_gap_kernel_20261102/KERNEL_FRESH_RECHECK.json), [mass check](../results/arc_gap_kernel_20261102/PRIOR_MASS_KERNEL_CHECK.json).

Empty-FIFO startup is included in the final finite-message calculation. For t<d set k=min(g,d−t). When g<=d use bᵀT_S^k M^(g−k)b/A². When g>d use the same residue DP with only t+1 correlated action letters, coefficient sequence (r,…,r,1), offset r t, and evaluate the starting reader after k inverse-S moves. Sum these start-clock probabilities and the stationary suffix over each actual body length. This is implemented in `expected_counts`; no initial clock is silently treated as stationary. **1224 fresh exhaustive startup checks** at N11/19/23 pass with maximum error 2.78e-17; another32 full-size native finite-count checks pass at maximum error 2.49e-14. [BOUNDARY_CONTROLS](../results/arc_gap_kernel_20261102/BOUNDARY_CONTROLS.json).

The redraw screen is explicitly an approximation for fixed repeated-letter keys after the exact short-depth identity stops applying. On 256 unselected keys, gap2/3/4 count RMSE is0.171/0.199/0.220 and maximum observed absolute error0.479/0.689/0.746. These are measured errors, not universal error bounds. All finalists use the exact kernel.

## Source correlations, measured once

64 fresh SB3L packets,32EN/32FI, rotate the inherited public books as 759 and use eight fixed keys. They are fresh source draws, not newly held-out book editions. The iid kernel is stationary; initial three clocks are separately removed for the stationary comparison. The kernel column includes every reset startup clock; the paired iid-draw comparison already included startup and is unchanged. These packets are calibration, not the planned cohort.

|Gap|Eye receipt|787 natural mean|fixed-key exact finite iid kernel|fresh SB3L mean|SB3L minus paired iid draw ± SE|
|---|---:|---:|---:|---:|---:|
|2|5|18.80|18.94|18.94|+0.33 ± 0.87|
|3|9|8.78|8.42|8.28|-0.27 ± 0.62|
|4|26|13.42|14.74|14.36|-1.45 ± 1.08|
|5|11|10.81|10.39|9.27|-1.06 ± 0.69|
|6|12|12.22|12.40|11.44|-0.88 ± 0.85|
|7|12|11.15|10.79|9.86|-1.28 ± 0.71|
|8|11|11.78|11.69|12.58|+0.73 ± 0.68|
|9|18|11.29|11.28|10.88|+0.08 ± 0.62|
|10|11|11.49|10.84|11.11|+0.30 ± 0.70|
|11|10|11.04|11.49|11.41|-0.09 ± 0.71|
|12|7|11.17|11.24|10.39|-0.61 ± 0.67|

The measured source shifts are not substituted into a universal iid proof. The fresh mean gap2=18.94 agrees descriptively with 787’s18.80; about 26 belongs to the Q4 corner context, not I_ARC. [SOURCE_EFFECT](../results/arc_gap_kernel_20261102/SOURCE_EFFECT.json).

## Feasibility and the exact trade-off

Fix the region at expected gap2∈[2,8], gap3∈[3,15], gap4∈[18,34]; gap9=18 reports only. Every lawful within-side swap maps the independent bank outside itself. A card-location chain under uniform stationary position therefore has no adjacent bank visits. A four-clock binary window has at most two visits. Inclusion-exclusion gives Pr(any visit)=4A/83−2h2/83−h3/83≤1, hence **2h2+h3≥4A−83**. For every FIFO depth>=3, the exact iid kernel has p_g=h_g/A² at gaps2/3. If gap2<=8, gap3 must be at least **18.436 at A27 or 25.254 at A30**, contradicting the fixed upper 15. This excludes the entire stationary uniform-iid, FIFO>=3 bank/support family, including I_ARC, under these expected-count targets.

The proof was independently rechecked by all eight admissible four-bit windows, direct enumeration of 199/9349/64079 independent cyclic subsets at N11/19/23, and64 separately sampled full-size transition kernels. CP-SAT plus the proved integer cut gives INFEASIBLE for both unswapped bank geometries; the earlier unstrengthened30-second solves remain UNKNOWN, not a proof. This is not a universal exclusion of FIFO0..2 or source-correlated SB3L, so it does **not** release NO_LAWFUL_BANK.

**The finite-message result does not rely on stationarity at reset.** In each four-clock window of the nonhomogeneous card-location chain, h2(t)+h2(t+1)+h3(t)>=4A−83. Every initial S and subsequent averaged legal inverse action preserves the uniform position marginal and has no adjacent bank visit. Sum over L−3 windows per body; the omitted endpoint h2 terms are nonnegative. Thus, for every FIFO depth>=3, **2 E[G2]+E[G3]>=1000(4A−83)/A²**, including empty-FIFO startup. The lower bound is **34.294 for A27 and41.111 for A30**, while the region permits at most31. This independently proves finite-reset iid I_ARC has zero region mass. 128 fresh full-size/depth calculations recheck this bound in addition to the separate binary-window truth table. It still says nothing universal about correlated SB3L or depths0..2.

A second stationary bound is h4<=83−3A+2h2. It follows by counting successive bank-visit gaps: lag4 visits are one4-gap or two2-gaps, and the rate of two2-gaps is at most that of one2-gap. For FIFO>=4, gap2<=8 forces gap4<=18.433 at A27 and<=8.007 at A30. Equivalently, at any gap4 level v, gap2 >= max(0,(v A²/991−83+3A)/2)1009/A². This is a necessary lower frontier, not a claim of attainability. [EXACT_BOUNDS](../results/arc_gap_kernel_20261102/EXACT_BOUNDS.json).

|Gap4 bin [v,v+1)|Lowest searched redraw gap2, A27|A30|
|---|---:|---:|
|8|8.96|11.53|
|10|8.23|11.33|
|12|7.47|11.21|
|14|7.47|12.33|
|16|8.30|13.45|
|18|9.39|14.57|
|20|9.69|15.66|
|22|11.37|17.27|
|24|15.22|19.06|
|26|not visited|not visited|

The search frontier is over visited proposals in unit bins, without a gap3 filter. It is a redraw screen, not a globally optimised exact FIFO3 frontier. The stationary analytic lower frontier and every visited bin are in [TRADEOFF](../results/arc_gap_kernel_20261102/TRADEOFF.json).

The corrected finite-reset search also supplies this observed frontier. Each point is the lowest exact-kernel **eight-key screen mean** in the gap4 unit bin, across the actual low-depth menu. It is a finite search estimate, not a proved attainable prior-mean frontier;64 fresh-key confirmations remain the reliable leading-candidate check.

|Gap4 bin [v,v+1)|Finite screen gap2 minimum, A27|A30|
|---|---:|---:|
|8|21.63|not visited|
|10|not visited|20.18|
|12|11.76|15.94|
|14|24.22|13.17|
|16|9.00|13.31|
|18|9.17|24.99|
|20|9.95|17.38|
|22|17.47|17.69|
|24|not visited|28.31|
|26|13.49|18.64|

## Search, prior mass and stopping branch

Two independent-bank alphabets on C83 were searched with first14/13 support, shared first6/6,8/8,20/20, full-side supports and spread support rules. Arithmetic chains, unions of step4 runs, power-residue greedy independent sets and difference-multiplicity greedy sets were included. Separate annealing used120,000 proposals per original setting, then2,000,000 per exact target-box setting (14 settings per pass); no proposal selected an individual key. Transported supports and cyclic bank phase were also checked. The original exact finalist menu covered depths1/3/4/6 and reader multipliers0/1/2/4; the expanded 2,176-setting menu covered depths0/1/2/3 and those four multipliers. After the startup correction it was rerun with new key namespaces, exact finite reset expectations, eight independently drawn keys per setting and24 leaders on 64 fresh keys each. The stationary screening pass is preserved separately. Its24 earlier finalists were additionally rechecked with exact finite reset counts on 64 fresh keys each, so the final comparison includes48 confirmations (3072 keys). No screened or confirmed mean was in the region.

|Alphabet|Best confirmed gaps2,3,4|Gap9|Depth / reader multiplier / support|
|---|---|---:|---|
|A27|9.54, 15.42, 17.77|7.93|0 / 0 / 14,13|
|A30|12.33, 16.67, 15.42|9.46|3 / 1 / 6,6|

These are best found by squared distance to the fixed box, not global optima. Complete eleven-gap spectra, banks, support descriptions, uncertainties and all48 finite confirmations are in [FINITE_SEARCH](../results/arc_gap_kernel_20261102/FINITE_SEARCH.json). No I_BANK is selected; its description and description cost are therefore **not applicable**, rather than zero bits. The failed fixed-bank candidates are fully explicit, randomly phased coordinate lists in that receipt. No key is fitted to or recovered from the Eyes.

An additional **1,000,000 unconditional I_ARC banks and action draws per alphabet** gave0/1000000 hits in each exact iid target region. In fact, no draw even passed both necessary gap2/3 bands, so the exact gap4 gate was never needed in those draws; its implementation separately passed32 full-size checks. Sampling alone gives a two-sided95% upper mass3.689×10⁻⁶ per alphabet, or at least18.048 bits. The independently proved FIFO>=3 iid contradiction establishes **exact prior mass0 (infinite negative-log2 cost)** for I_ARC’s expected iid region. Neither statement is a probability or recovered bit count for SB3L text, the Eye cipher or low-depth machines. A separate million-bank-per-alphabet redraw approximation also had zero hits, and is not used in place of this exact calculation. [PRIOR_MASS_EXACT](../results/arc_gap_kernel_20261102/PRIOR_MASS_EXACT.json), [conclusion](../results/arc_gap_kernel_20261102/PRIOR_MASS_CONCLUSION.json).

The paragraph above records the first, explicitly stationary mass calculation. A second **fresh million-bank/action sample per alphabet** evaluates exact full reset-message iid expectations, including startup: again0/1000000 region hits each. The finite kernel is independently checked on32 full-size keys. The same finite sampling-only95% upper bound is3.689×10⁻⁶, equivalent to at least18.048 bits; the finite-window proof establishes exact mass0 and infinite negative-log2 cost for FIFO3 iid. [PRIOR_MASS_FINITE](../results/arc_gap_kernel_20261102/PRIOR_MASS_FINITE.json), [FINITE_MASS_KERNEL_CHECK](../results/arc_gap_kernel_20261102/FINITE_MASS_KERNEL_CHECK.json). No zero-sample inference is presented as a proof.

## Controls, recount and unavailable cohort comparisons

48 final control checks pass: eight complete I_ARC source→key→encoder→separate decoder→detector→merged reducer→serialized row→final-label paths, eight matched own nulls, and32 generalized-depth/reader roundtrips. Five functional faults reach FAILED_CONTROL through the actual finalizer: wrong bank sampler, non-roundtripping key, wrong-machine null, off-by-one gap counter, and a closure counter that caps at one. The null keeps each detected isomorph block, body histogram, opening/fork and no-doubles. Every detector/reducer control is independently recounted. The counter is uncapped in final measurements. [CONTROLS](../results/arc_gap_kernel_20261102/CONTROLS.json).

At close, 16 balanced existing stage1 blocks and the one additional observed CMm5 corner were separately recounted, with zero disagreement. A fresh441-case stationary direct kernel replay and1224 startup controls also pass. The verdict table is rebuilt from 2,176 serialized search rows and the48 confirmation rows; canonical output is identical. [RECOUNT](../results/arc_gap_kernel_20261102/RECOUNT.json), [EMPTY_REBUILD](../results/arc_gap_kernel_20261102/EMPTY_REBUILD.json).

Because NO_BANK_FOUND mandates skipping stages3/4, there are no 2,048-trial I_BANK/I_ARC or 512-null cohort rows. Mean gaps, CMm5/LATE5 paired p values, whole-rule pilot power, cohort Omega placement and cohort closure/R percentiles are **not evaluated**, not zero or failed. The requested full S2/bins/E8/Omega/R/J/M/largest/passages/uncapped-closure/gaps/CMm/CMm5/CM5F/LATE4/LATE5 language tables belong to that skipped cohort and are not represented by the calibration packets. [SKIPPED_STAGES](../results/arc_gap_kernel_20261102/SKIPPED_STAGES.json).

For transparency only, the 64 existing fixed-key I_ARC calibration packets put Eye closure 69 at the 87.5th percentile (two-sided placement.25) and R 363 at 39.84th (.7969). Neither is a tail miss in that small fixed-key calibration. Its sole CMm5 corner has closure 16 and R 388: conditional percentile100%/0% from n=1 is uninformative, and cannot establish either a real miss or a fit after removal of the cap. No I_BANK percentile exists.

## Scope, timing and delivery

Start 2026-11-02T00:31:08Z. All elapsed UTC is charged awake under the never-sleeping-Mac contract. Kernel/source stage completed00:35:21Z; initial feasibility search00:38:39Z; both exact million-bank samples00:39:19Z; strengthened proof00:43:33Z; stationary low-depth search00:47:25Z. The final finite-reset search and fresh finite mass clocks are recorded below the earlier checkpoints in CLOCK.jsonl. Final clocks/checkpoints and delivery stay under the 3-hour cap. The initial stopwatch shadowing, empty-FIFO correction and pre-draw kernel/syntax/invocation corrections are preserved in [REPAIRS](../results/arc_gap_kernel_20261102/REPAIRS.json). [CLOCK](../results/arc_gap_kernel_20261102/CLOCK.jsonl) is authoritative for timing.

At most two numerical workers and one thread per numerical library were used. No subagents, installs, game/saves/login/private fixture/historical Eye answers, external posting/contact, unrelated-process intervention, system/power changes or power/event logs were involved. Only task-local files and the requested pending row file change. Other-clone public books are read only. Bulk, libraries, logs and caches remain in ignored generated storage; compact SHA256/size receipts and reproduction commands are retained. Shared ledgers/maps and historical files are untouched. The 98%+proven-equivalence gate remains unchanged and unused.

Unbuilt follow-ups; none started:

1. Derive a source-conditioned four-clock coverage bound for fresh SB3L public-book sources.
2. Derive exact action-prior reader/commit kernels for FIFO0..2 using repeated-letter partitions.
3. Optimise shared support under the exact low-depth kernel with a fixed description code and independent-key validation.

NEXT: Derive a source-conditioned four-clock coverage bound on fresh public SB3L text, without Eye fitting.
