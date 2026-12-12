# W499 — Price perfect copies under a stepping gear (Codex worker, GPT-6, 2026-12-12 04:36:16–05:00:03 UTC)

## Result

Under the printed gear, identical inputs at distinct phases had average output pattern match rates of 0.194–0.665% across the six source and width combinations in the confirmation.
The original 512-unit screen was underpowered. In an independent larger run all six simultaneous upper limits fell below 1%.
Some fixed phase pairs and affine alphabets exceed 1% at width 24. The average does not describe every setting.
Only one of 14 atlas patterns could be produced from identical ranks at distinct phases, and its required phase difference contradicts the shared-reset displacement.
This gives a filter for the printed gear. It identifies no Eye plaintext or undocumented mechanism.

## Test as fixed before running

G2231 F2231-15 and I2231-9 report an objection based on repeat gaps. CHECK_2231 distinguishes the earlier mean imperfection from the zero tail and says the original settings were lost. Targeted searches of notes/IDEAS.md and data/research-map.json for Kryha, stepping gear, gear phase, gear cipher and imperfect isomorphs found no identical screen. W060 tested affine recovery. Reuse its explicit increments and verse extraction only. This is a forward simulation, with no fitting, reserved holdout, key recovery or decryption.

- Reconstruct all physical triangles from E rows, verify against JSON and CSV, discard raw 0 only, keep clock 0 = 66, use sorted body ranks. Take both legs of all 18 A spans at atlas coordinates. Slide each width 24,26 by one, retain width minus distinct count ≥4, deduplicate by first-occurrence encoding, sort lexicographically. Treat these observed output shapes as hypothetical source patterns. No claim that these were actual inputs.
- K is W060 EN and FI verse, NFC uppercase, W060 punctuation and spacing, joined halves with one space. For each width and language sample 512 uniform eligible window starts independently with replacement (same repeat criterion), weighting starts equally. Batch 24 SHA-256 seed as big-endian integer for Python Random on W499|arm|case, arms starts, ranks, perm, boot, cases width-bank (A, EN, FI), in ascending shape or sampled order. Use 512 uniform injections (random.sample from range(83)) per shape including each K window. Also show the first assignment per K window as the literal 512-single-draw version.
- Two copies share ranks. Emit rank plus cumulative offset modulo 83 starting at zero, then advance cyclically by 7 6 7 5 6 7 6 8 6 10 5 6 5 7 6 5 9 starting at each phase 0..16. Compare all 136 unordered distinct pairs, keeping only pairs whose outputs both lack adjacent duplicates. Per draw average indicators of identical complete output equality matrices (primary) and, separately, both equal to input (stronger). Record single-output preservation too. Redraw if fewer than two phases remain, report count. Average draws within shape then shapes equally. Record offset aliases up to constant translation. Check all offsets against direct W060 wheels, equal phases must agree, independent fresh output permutations must keep each matrix, fresh independent input injections per copy as a negative comparator on the first assignment per shape. Test valid and corrupted patterns before interpreting.
- Six primary cells (two widths × A, EN, FI), one-sided simultaneous 95% upper bounds with Bonferroni .05/6. For independent bounded observations use mean + sqrt(2 sample variance log(2/delta)/n) + 7 log(2/delta)/(3(n−1)), clipped at 1. K uses 512 independent window means including rank draws. A uses 512 independent replicate means across all fixed shapes. Also bootstrap these units 1,999 times, upper nearest rank 1−delta, requiring both upper limits strictly below .01 everywhere. Stronger event inherits primary upper limits by inclusion. Report equal-language K means. The Bernstein additive term alone exceeds .01 at n=512, so a low estimate alone cannot qualify. If the point rate exceeds .01, the predicted rarity lacks support for that cell. Otherwise a bound straddling .01 is inconclusive. An independently calibrated synthetic method can earn TOOL only, no Eye SIGNAL from this conditional exercise.

## What was run

Scripts live in [scripts/work/W499](../../scripts/work/W499/). The original screen scored 1,055,744 accepted assignments, 87,265,226 valid pairs, and 13,582,332 valid single phases. The separate confirmation scored 393,216 assignments and 32,136,112 valid pairs with 135,255 matches. The replay reconstructed all 1,448,960 assignments and matched every per-draw count digest. It used the same deterministic random streams and a different equality computation. Independent histogram arithmetic also reproduced the confirmation bounds.

Elapsed seconds per script, with at most two single-thread jobs overlapping, were screen 337.0, confirm 346.5, audit 585.2, controls 13.1, geometry 17.5, census 413.9, exception 51.8, fixed 130.3, direct 10.7 and sequential 157.1. These times are for the completed runs and exclude editing, the duplicate-row reporting correction and final checks.

### Follow-up 1 — independent confirmation and replay

The fixed Bernstein penalty at 512 units is about .025. After seeing the first A24 result and before the fresh run, fix 65,536 new independent draws per cell, same six cells, same .05/6 and .01 decision, same 1,999 bootstraps. Each draw chooses one uniform A skeleton or one uniform eligible K start with replacement and one new injection. Redraw only the injection if necessary. Use arms confirm-start, confirm-rank, confirm-boot. No combining with the first screen. For speed sample K by rejection of ineligible starts. This tests the same equally weighted shape mixture, including source sampling variation. Use the same one-sided bound on 1−score to diagnose high rates separately. Confidence refers to this fresh family alone.

Independently replay every original draw using direct wheel increments and lists of matching position pairs, compare counts per draw via SHA-256, including the number of phase pairs agreeing with ≥4 output repeat positions. Recover per-draw means for single and joint input preservation. Independently re-extract eligible spans from the atlas signatures, and verify K starts by counting first occurrences. Recheck all confirmations by a second scoring route. No new Eye sample.

### Follow-up 2 — which perfect copies could be observed?

Freeze before computing compatibility. For every eligible A shape as a putative *output*, enumerate all 136 phase pairs. If a pair of positions repeats then the phase-offset difference must be equal at both positions, independently of underlying text and ranks. Require this for every repeated pair. Count surviving phase pairs and prove sufficiency for unconstrained common rank streams by a greedy construction, checking exact forward replay. This uses only shape geometry and synthetic witnesses, never fitting Eye labels. Also test whether any phase can preserve every input equality via zero offset gaps for A and all eligible K starts. For both widths report all time gaps and phase starts that permit one repeated rank to survive. Check the necessity and sufficiency test against exhaustive small rings including an impossible pattern.

On original draws split perfect matches by output repeat count 0,1,2,3,≥4. Report the draw-weighted probability of a perfect match with ≥4 repeats, and its ratio to the probability both valid outputs have ≥4 repeats (conditioning after sampling the draw and valid pair). Also report the probability of a perfect match given that the first output has ≥4 repeats, randomizing copy order. These descriptive cuts quantify resemblance to selected passages. They cannot change the primary rule or supply a significance test for the atlas.

### Follow-up 3 — W060 alphabet countercheck

Before running, fix a finite sensitivity test. Uniform injections need not behave like W060's affine chart. Take every eligible K start at both widths in each complete normalized edition. For each window take all slopes 1..82 on its actual verse ranks. The intercept cancels. Average all admissible distinct pairs within slope, average over slopes with a valid pair, then over windows. Report empty slopes, pooled rate, rich-output matches, slope range, unscaled slope 1, and number of slopes above .01. Compare the exact finite mean to .01 separately for each edition and width. No population inference or change to the original decision. Check the full enumeration by reversing the scan and comparing integer counts grouped by number of valid phases. Replay the original 512 sampled windows per edition and width with a direct calculation over all slopes. No use of Eye ranks for this test.

### Follow-up 4 — phase sensitivity and independent permutations

Before replay fix these diagnostics. Use the same fresh confirmation assignments, count successes separately for each pair among draws admitting it. Report the range, number of estimates above .01 and simultaneous two-sided empirical Bernstein limits (.05/(2×6×136) per tail) for rates clearly above .01. These are pair-specific conditional rates, not a replacement aggregate. Check also whether the actual offsets between the two atlas starts could support each eligible output under any common reset, using only the necessary repeated-position differential, and extend that check to the 18 complete cores. No Eye key selection. A contradiction applies only to identical underlying rank sequences with this gear and reset. Verify by direct incremental gap sums.

Use an independent-per-position permutation comparator. After conditioning on no doubles, independent uniform streams are uniform proper path colorings. Count matching skeletons by class count with a recurrence, verify by exhaustive short paths, and simulate 65,536 pairs per width (arm independent, case width) to check agreement within five binomial standard deviations. Report overall and ≥4-repeat mass. Include a same-phase positive and a one-cell corruption negative for every phase and width, each with a fresh global permutation per output. This distinguishes static relabeling from independently refreshed maps.

### Follow-up 5 — price the lone geometrically possible pattern

Only the last P18 shape admits any distinct phases (7,9). Before running, bound the probability of producing that particular output pattern from each A source and every eligible K start under the same random injection prior, allowing arbitrary distinct phase choices. For each required repeat, its two source classes must have a fixed rank difference. Reject inconsistent cycles, equal ranks forced on distinct classes, and forced extra output equalities. Group remaining systems by number r of independent differences. Given one rank per component, r further values are forced, so the probability is at most 1/(82 falling r) if a connected tree, or bound component by component, accounting for previous exposures. Use the conservative 1/((83−d+r) falling r) for d distinct input classes, then divide by a lower bound on eligibility via the union bound on adjacent doubles at phases 7 and 9. Also bound the mixture allowing arbitrary valid-pair selection. Check both phase orders. Replay difference consistency via a separate path-closure calculation on every retained rank stratum and verify the bound exhaustively on small alphabets. These are selection-conditional calculations for a named shape, not discovery probabilities.

### Follow-up 6 — can a fixed pair exceed 1%?

Five EN and six FI estimates at width 24 crossed .01 in the fresh pair diagnostic, none decisively. Before another sample, fix a fresh independent 2^22 draws per 24-cell bank (A, EN, FI), all 136 pairs per bank, simultaneous two-sided empirical Bernstein bounds with tail area .05/(2×408). This tests whether specific distinct phases escape a blanket 1% statement. No extension of the phase average or regrading of the main result. For each fixed pair condition on the two outputs being double-free by discarding draws invalid for that pair. Use uniform random A shapes or uniform K starts, shared uniform injections, no common validity redraw needed since pair validity implies at least two valid. Use mt19937_64 seeded by the first 64 bits of SHA-256 on W499|fixed|24-bank, uniform rejection of surplus words followed by reduction modulo the requested range. Check all 17 outputs and all pair decisions for the first 512 draws per bank against direct Python encryption and independently replay all decisions with predecessor distances versus a bijection test. Report the full 408-pair menu. A positive conclusion applies to individual fixed pairs under this source prior alone.

### Follow-up 7 — verify the unscaled exception

The full English 24-cell census at slope 1 is just over .01. Before further checks, fix an independent full recount of the unscaled chart in both languages and widths. Use direct local windows, prefix sums, and equality of full matrices via first-occurrence codes. Compare integer totals by number of admissible phases to the streaming census. Show the original 512 starts at slope 1 as well. If the exhaustive totals agree, a value above .01 refutes rarity for that specific finite unscaled source and width. It does not regrade the uniform-rank test.

### Follow-up 8 — precision for the eight unresolved fixed pairs

After Follow-up 6, freeze a new estimator for only EN (2,12), (3,13), (8,9) and FI (1,2), (1,11), (2,3), (3,13), (8,9) at width 24. Use 2^21 independent uniform K starts per pair, with replacement. Keep first-occurrence class order. On each newly named class exclude occupied ranks, both values that would create a one-sided equality against any earlier class, and any value causing an adjacent double. If the class itself forces inconsistent equality, return weight zero. Choose uniformly among the surviving ranks. Multiply the fractions of available distinct ranks that survived at each step. This sequential importance weight W estimates the joint probability of eligibility and match. Independently name the same source with an ordinary uniform injection and record D, its pair eligibility. Test the sign of E[W − .01D] using empirical Bernstein bounds with range 1.01, both tails and eight pairs (.05/16 per tail). Ratio of means only for the point estimate. No further expansion for cells still crossing. Use the fixed.cpp generator and seed rule with arm sequential and case bank-p-q. Validate on small alphabets by exact summation over complete injection paths and replay the candidate sets by direct encryption on the first 128 draws per pair. This precision diagnostic does not alter any earlier interval.

### Reproduction

Run from the root with Python 3.9.6, standard library only, and the installed C++17 compiler. The W060 imports are its verse, alphabet and forward routines. No W060 packet or answer is read.

```sh
mkdir -p results/work/W499 generated/work_W499
for step in screen confirm audit controls geometry census exception fixed direct sequential check
do
    python3 -B "scripts/work/W499/$step.py" || exit 1
done
```

The four C++ builds use `-std=c++17 -O3` with assertions enabled. The temporary bulk files under `generated/work_W499/` were removed after verification to keep them out of source control. The commands regenerate them. Input hashes and timing totals are in [summary.json](../../results/work/W499/summary.json). The census and fixed receipts record bulk byte counts and hashes. The sandbox denied a compiler-launcher cache write outside the worktree on the census and fixed-pair builds. Both succeeded. The scripts now prefer the local compiler directly. No installation, network, cipher fit or decryption.

## Results

### Original six cells

A has 202 and 130 leg-windows before filtering, 26 and 14 after, and **seven distinct shapes at each width**. K has 733,859 and 733,857 English starts, 544,372 and 544,370 Finnish. All met the input repeat threshold. The 512-start samples have 512 distinct shapes except FI24 with 511. Repeated starts or shapes in the random verse sample keep their weight. No double-free condition was imposed on the input. All 1,036 raw triangles (3,108 eyes) agree, including the nine external symbols.

Percentages below are draw means. The integer columns pool pairs only to document coverage. Both limits are one-sided, with Bonferroni across the six cells. Each bootstrap resamples whole independent units with replacement, and uses sorted replicate 1,983 of 1,999 (one-based).

| Width | Input | Matched / eligible pairs | Mean % | Bootstrap upper % | Bernstein upper % | Redrawn |
|---|---|---:|---:|---:|---:|---:|
|24|A|1,513 / 294,178|0.51431|0.57242|3.08844|0|
|24|EN|138,357 / 21,861,118|0.64474|0.65426|3.16100|228|
|24|FI|145,677 / 22,313,034|0.66810|0.67914|3.18583|226|
|26|A|495 / 277,650|0.18049|0.21079|2.72342|5|
|26|EN|51,900 / 21,046,189|0.25301|0.25828|2.76285|309|
|26|FI|54,610 / 21,473,057|0.26226|0.26830|2.77257|338|

The original rule is **inconclusive**. The additive term at 512 units is 2.50 percentage points. Bootstrapping alone would pass but cannot meet the specified joint requirement. Balanced K means are 0.65642% and 0.25763%. Taking only the first injection for each of the 512 windows gives 0.67806% and 0.79602% for EN and FI at 24, then 0.23209% and 0.25416% at 26. The independent second injection control on these same windows gives 0.12221%, 0.18629%, 0.06406% and 0.02114%, respectively. A gives 0.26212% and 0% on just seven shapes per width in that control.

### Follow-up 1 — fresh, separately powered test

| Width | Source | Mean % | Bootstrap upper % | Bernstein upper % | Redrawn |
|---|---|---:|---:|---:|---:|
|24|A|0.52117|0.53327|0.55888|33|
|24|EN|0.65356|0.66977|0.69474|59|
|24|FI|0.66499|0.68220|0.70709|58|
|26|A|0.19356|0.20064|0.22291|51|
|26|EN|0.25363|0.26225|0.28531|66|
|26|FI|0.26840|0.27894|0.30253|97|

**All six pass in the independent confirmation.** Balanced K gives 0.65927% and 0.26102%. This bounds probability under the stated input and phase mixture. It is not a p-value against the Eye corpus. Assignments giving fewer than two valid phases were replaced at fixed source, preserving equal source weights.

### Follow-up 2 — exact repeat constraints

Write g_p(i) for the cumulative shift at position i. Input equality at i and j survives if and only if g_p(i) = g_p(j) mod 83. At width 24 there is no nonempty zero gap. Through width 26 the only such gap has length 25 and starts on tooth 2 (zero-based). Hence **no input with four repeat positions can survive even once**. This includes all 14 A shapes and all eligible K starts. Zero single and joint preservations are forced. Phase starts with identical offsets up to translation are exactly equal phases modulo 17, since a whole cycle of increments is visible and the unique 10 pins the rotation. The gear adds 111 per cycle, or 28 modulo 83. Absolute position advances of 17 therefore alias for equality, while the full state returns after 17 × 83 = 1,411 steps.

For two copies of any common rank stream the outputs differ by D(i) = g_q(i) − g_p(i) plus a constant. If both outputs have a prescribed equality partition, D must be constant within each class. Conversely, assign each class one first-output label. Each prior class forbids at most two labels, one in each output. With at most 26 classes fewer than 83 labels are forbidden. Subtract the first wheel to obtain a synthetic common stream. This proves sufficiency only with unrestricted source ranks. Exhaustive checks of 369,075 tiny streams gave 54 reachable and 363 unreachable pattern/pair cases, all predicted correctly.

All 7 × 136 width-24 combinations and 951 of 952 width-26 combinations fail. The sole surviving shape is P18, W4[40,66) and E5[39,65), with local repeats (13,20), (12,22), (15,23), (0,25). Its only distinct phase pair is {7,9}. Their relative phase must be ±2, whereas those starts differ by −1. With a common reset, none of 13 eligible 24-cell or 7 eligible 26-cell paired windows can come from identical inputs. At full span length, 12 of 18 fail this necessary test, while P06, P08, P13, P14, P16 and P17 each admit one common rotation individually. A shorter or edited source and different reset laws are separate questions. See [geometry](../../results/work/W499/geometry.json) and [clock checks](../../results/work/W499/controls.json).

The original replay splits match probability by number of repeated positions in the **output**. First five columns give matches per million draws of a valid pair, with the original equal-draw weights. The last columns are match percentages conditioned on one randomly designated copy or both copies having ≥4 output repeats.

| Input | 0 | 1 | 2 | 3 | ≥4 | Given one % | Given both % |
|---|---:|---:|---:|---:|---:|---:|---:|
|24 A|2046.25|2060.77|823.98|191.40|20.65|0.00704|0.01926|
|24 EN|2582.24|2530.55|1042.66|249.34|42.64|0.01574|0.04531|
|24 FI|2708.00|2600.54|1082.51|249.07|40.85|0.01519|0.04395|
|26 A|678.02|691.37|281.01|112.02|42.44|0.00976|0.01956|
|26 EN|802.98|988.61|533.75|164.44|40.29|0.01009|0.02172|
|26 FI|846.09|1031.25|544.11|162.34|38.83|0.00979|0.02115|

Only 3,466 of 392,552 pooled matches had four or more repeats. An all-distinct pair always matches. The much smaller last-bin probabilities explain why counting every perfect match overstates how often they look like the selected atlas passages.

### Follow-up 3 — affine census

Every slope and window was checked in both directions. A nearest-equal predecessor link represents one repeat position. If the two predecessor links at an endpoint disagree, the matrices disagree for any window including the endpoint and at least one of those links. Tracking the latest such predecessor gives all suffix answers. The fourth most recent link start tests ≥4 repeats. Reversing the traversal gives the same counts per valid-phase count, width, slope and edition. The sampled-window prefix replay agreed for all 167,854 distinct window/slope checks.

| Width and edition | Window × slope cases | No valid pair | Window mean % | Pooled pair % | Slope range % | Mean with ≥4 matching repeats % |
|---|---:|---:|---:|---:|---:|---:|
|24 EN|60,176,438|75,482|0.65590|0.63658|0.36846–1.00957|0.00430|
|24 FI|44,638,504|54,415|0.66870|0.65230|0.41884–1.08891|0.00449|
|26 EN|60,176,274|106,483|0.25852|0.24993|0.13870–0.39834|0.00401|
|26 FI|44,638,340|78,236|0.26412|0.25673|0.15438–0.45575|0.00423|

Every window retained a slope. At 24, EN slope 1 and FI slopes 1, 37, 76 and 82 exceed 1%. No slope does at 26. The [full census](../../results/work/W499/census.json) prices the W060 chart with an intercept that cancels, preserving the W499 different-phase comparison.

### Follow-up 4 — controls

The equal-phase plants passed 34/34 with independent global output permutations. All 34 one-cell corruptions failed. The original code also checked direct wheels and fresh label permutations at all 17 phases on the first injection of every shape or sampled window. A preliminary reporting loop listed P10 twice as a full span because its length is 26. Explicit full versus subwindow flags and a rerun restored 18 full rows. This did not affect the original source selection or any scores.

For independently refreshed permutations the number T(n,k) of proper path skeletons with k classes satisfies T(1,1)=1 and T(n+1,k)=(k−1)T(n,k)+T(n,k−1). Each can be named in (83 falling k) ways. Sum T times squared naming counts, divide by (83 × 82^(n−1))². Exhaustive checks for 3–5 colors and lengths 2–6 agreed. The exact probabilities are 0.11613% and 0.03065%, with ≥4-repeat joint mass 4.26 × 10⁻¹⁰ and 3.04 × 10⁻¹⁰. Simulations gave 77 and 15 matches in 65,536 pairs each, within five standard deviations, none with four repeats. The shared gear produces more agreement than independent streams even though agreement is rare.

Among 816 preliminary pair estimates, 5 EN and 6 FI at width 24 exceeded .01 and none had a simultaneous lower bound above it. At 26 the largest estimate was 0.53568% and even the largest simultaneous upper limit was under 1%. Pair counts and limits in [the results directory](../../results/work/W499/) are ordered p, q, eligible, matches, mean, lower, upper.

### Follow-up 5 — an upper bound for P18

At phases 7 and 9 the four forward gap sums, in the order listed above, are 48, 66, 53, 81 mod 83 on **both** wheels. Each repeat fixes the later source rank minus the earlier one to the negative of that sum. None of the 80 nonzero signed combinations with coefficients in {−1,0,1} vanishes. A loop or cycle among these four edges on source classes would make such a sum vanish. Thus either a given source is impossible or the four edges form a forest.

Expose the root rank of each nontrivial component first, at most four roots. Four further ranks are forced. Their probability is at most 1/(79 × 78 × 77 × 76), since these ranks are sampled without replacement. Extra inequalities can only reduce the probability. Each of the 50 adjacent comparisons in the two outputs has double probability at most 1/82, so both phases are valid with probability at least 32/82. The original redraw event is at least this likely. Thus even allowing the best valid distinct phase choice, the conditional probability of producing this specific shape is at most **7.107 × 10⁻⁸**. Swapping the phase order imposes exactly the same differences.

[Per-source bounds](../../results/work/W499/exception.json) retain the number of roots, reject forced extra matches and average over the source bank. The upper bounds are 5.889 × 10⁻⁸ on A, 4.040 × 10⁻⁸ on EN and 3.625 × 10⁻⁸ on FI. The more conservative all-class exposure bound is also recorded. Separate closure checks covered each retained rank/component stratum. Exhaustive small examples counted 196 hits in 17,924 injections and respected the bounds. None of these probabilities corrects for selecting a pattern from a large search.

### Follow-up 6 — fixed phases at width 24

The [fresh test](../../results/work/W499/fixed.json) used 4,194,304 independent assignments per bank. All 136 A pairs had upper limits below .01. In EN 132 did, and in FI 129 did. Three lower limits exceeded .01 and eight intervals crossed it. The table shows the three exceptions, with simultaneous two-sided bounds across all 408 pairs.

| Bank | Phases | Matches / valid | Mean % | Interval % |
|---|---|---:|---:|---:|
|EN|0,1|27,276 / 2,444,994|1.11559|1.08397–1.14720|
|FI|0,1|28,241 / 2,503,522|1.12805|1.09665–1.15945|
|FI|2,12|27,474 / 2,665,366|1.03078|1.00166–1.05989|

All eligible comparisons agreed between predecessor codes and direct two-way label mappings. Python checked 26,112 output streams and 208,896 pair decisions. Fixed-pair conditioning changes the source mix among retained draws. It is not the average of the draw-wise ratios used in the original screen.

### Follow-up 7 — unscaled verse

The [direct recount](../../results/work/W499/direct.json) agreed exactly with both streaming directions in every valid-phase bin. For slope 1, EN24 gives 1.00957% on 733,246 eligible windows, FI24 1.08891% on 542,964, EN26 0.39834% on 732,936 and FI26 0.43107% on 542,208. Corresponding 512-start estimates were 0.91619%, 1.05566%, 0.42510% and 0.33280% on 511, 510, 512 and 504 usable windows. The small EN24 sample misses the full-edition exception.

### Follow-up 8 — precision on borderline pairs

For each legal path with k available choices at a class, the proposal contributes a factor 1/k and the weight contributes k divided by the remaining alphabet size. Their product equals the ordinary uniform injection probability at that step. A dead end contributes zero. This proves unbiasedness for the numerator. Since eligibility has positive probability, the sign of the mean contrast decides whether the conditional rate exceeds 1%. The [eight fresh tests](../../results/work/W499/sequential.json) used 16,777,216 draws in total. Candidate masks agreed with direct partial encryption on the first 128 draws per pair. Exact summation on 7,290 small cases agreed with enumeration of 1,282,230 injections, including 118,023 joint hits.

| Pair | Point rate % | Simultaneous interval for 10⁶ E[W − .01D] |
|---|---:|---:|
|EN 2,12|1.004370|7.23 to 47.23|
|EN 3,13|0.974816|−178.62 to −138.77|
|EN 8,9|0.972715|−178.82 to −138.54|
|FI 1,2|0.981987|−127.52 to −87.08|
|FI 1,11|0.998329|−30.74 to 9.24|
|FI 2,3|0.977832|−152.24 to −111.82|
|FI 3,13|0.998760|−27.93 to 12.01|
|FI 8,9|0.990674|−75.72 to −35.31|

One additional pair clears 1%, five fall below it, and two FI pairs remain unresolved. The 95% statements for this fresh eight-pair family, the earlier 408-pair family and the six-cell confirmation are separate.

## Limits

The atlas was already selected for perfect copies. Its windows overlap, and there is no estimate here of how many opportunities the original search had. No probability in this report is the probability of discovering the atlas. The exact differential filter only assumes identical input ranks, this additive gear and injective output charts within each copy. Its displacement check additionally assumes a common reset and uninterrupted stepping. Different edits, interruption schedules, same-phase copies or undocumented gears can behave differently. Equal-phase agreement is automatic even if the absolute offset differs. The verse populations are two particular editions and the W060 normalization. There was no readable output to judge and no gate.

## Next

No further W499 run proposed. All requested shapes and phase pairs have been covered, both finite affine verse populations exhausted, and the single geometric exception bounded. Refining the last two secondary pair estimates cannot change the confirmed average or the demonstrated exceptions. A different gear or an edited-copy hypothesis would change the question.

WORK_SUMMARY id=W499 verdict=TOOL readable=no gate=none eye_data=yes minutes=24
