# W659 — Calibrate false alias calls on the Finnish control graphs (Codex worker, GPT-6, 2026-12-14 04:07:33–05:19:17 UTC)

## Result

Selecting the supposed alias first produced false calls on 122 of 1,000 draws, above the 5% limit. Finnish controls were flagged on 80 draws and English controls on 44.
Matching before labeling gave 41 calls. Its primary interval crossed 5%, leaving that decision UNCLEAR.
On 30,000 new draws with the same graphs and flips, blind matching qualified at 2.40%. On a separate pooled 256-key cohort it gave 2.60% versus 34.53% for the original.
The reusable tool is a conditional calibration test and a stricter matcher with a verified sign symmetry. Neither establishes power to identify aliases or says anything about the Eyes.

## Test as fixed before running

I2151-2 motivates alias inference. Targeted searches of notes/IDEAS.md and data/research-map.json for I2151-2, W635, pseudo-map and false alias found no prior family calibration. W635 follow-up 2 ranked one observed contrast against reassigned labels. Here each reassignment itself gets the W635 sign test and a full family decision. No Eye data, fits or gate.

Rebuild W635 primary 64 keys per EN/FI × cycle/iid from local Kalevala pg5186/7000 (W589 seats and tokenization, W635 streams, W619 static spans, 199 M shuffles per graph). Require packet digests, rows and all 12 original contrasts to agree. Freeze D/E one-to-one graphs. For each of 1,000 draws d=0..999 independently sample each key's 83 labels without replacement using Python Random seeded by big-endian SHA256 of W659|primary|d|CELL|i. Use identical draws for both matchers. Recompute D top-34 true-first matching via W635 placebo preferences and W635 fresh.blind matching (top-34 disjoint pair comparisons, sorted count L1 ≤2 and absolute score gap ≤.25 before labeling). Directly recompute both for every key of first 20 draws. Use E residual differences, key means, empty zero. Keep W635 flip-CELL-E sign streams fixed across draws and methods, 9,999 flips with inclusive upper tail plus one and exact integer ties. Use original eight B/C raw p-values fixed in each 12-test Holm family at .05.

Count any E rejection per draw per method, including breakdown by language and cell. Bonferroni simultaneous 95% Clopper–Pearson intervals for two rates (each tail .0125). Lower >.05 disqualifies, upper ≤.05 qualifies only on this conditional null, otherwise UNCLEAR. Neither subsamples nor follow-ups alter this rule.

### Follow-up 1 — independent replay

The replay requirement was fixed before reading the simulated family counts. Require all 256,000 observed and shuffled A–E graphs to pass W635 check.py using regenerated positions and Python neighbor sets. Independently reconstruct every primary draw from raw D/E vectors by count buckets, forbidden-pair sets and direct label-blind edge ordering. Recount flips by a different exact implementation. Check Holm by integer step-down, and verify interval endpoints via integer binomial sums. Any disagreement blocks use of the affected result until resolved.

### Follow-up 2 — test exact symmetry and fresh flips

The fixed four B values all pass .05/12 and C exceeds .05. Thus any E call is exactly min(ge+1) ≤62. Independent uniform p-values on that grid would give 1−(1−.0062)^4, a benchmark only. A label-blind edge exchanges its two sides marginally, but shared endpoints may obstruct simultaneous exchange of all edges for a key. On each original D graph, test whether there exists a rank permutation swapping the two unordered rank pairs in every retained comparison. Require both directions. As a positive calibration control, scan the same sorted eligible blind edges, admitting an unused pair comparison only if the accumulated comparisons still allow simultaneous exchange. Call this the symmetric matcher. Produce explicit permutations and verify them on all 256 graphs. Failure of this construction for the unrestricted matcher alone does not establish bias.

Use 20,000 new paired draws on the same D/E graphs with fresh sign matrices per draw and cell, shared across original, blind and symmetric matchers. Map stream 'fresh', otherwise primary seed formula. Flip stream uses Python Random with SHA256(W659|flips|d|CELL), 9,999 64-bit words. Same Holm condition. Give simultaneous 95% exact intervals across these three secondary rates and use the same .05 classifications separately. Also report retained coverage, mean contrasts, calls by cell and paired differences descriptively. Verify every symmetric key swap on sampled labels, independently recount first 20 fresh tails per cell and method. These rates integrate over flips. No revision to the primary.

### Follow-up 3 — resolve the fixed-flip uncertainty

The primary blind interval crosses .05. Use 30,000 new independent complete draws (stream 'precision', d=0..29999) on the original D/E graphs with the original frozen sign matrices and eight fixed p-values. Test blind alone, two-sided 95% Clopper–Pearson (one secondary endpoint). Same classification thresholds. Keep the primary results separate. Check against the W635 direct matcher on the first two complete draws, check tails by independent packed arithmetic on first 20, and check the integer step-down against W635 Holm. Report unadjusted grid tails and per-cell rates descriptively, to distinguish a chance cluster from systematic excess.

### Follow-up 4 — does the failure travel to other fixed control graphs?

W635 follow-up 3 reported clean control decisions on a separate larger sample. Test conditional rates there. Reconstruct the W635 fresh-CELL 256 keys/cell, keep their one-to-one D/E graphs fixed and take four consecutive blocks of 64 plus the pooled 256. Within each, use both W659 primary matchers with 10,000 complete relabelings (stream 'transport', i=0..255, paired across methods and pooled/blocks), the same eight fixed B/C values and 12-test correction. Use the original flip tags at 64 bits for each block and 256 bits for the pool. This isolates graph and sample-size sensitivity, distinct from W635's 24-test comparison. Simultaneous 95% exact intervals over ten rates, same .05 decisions. Require rebuilt W635 fresh hashes and a second independent graph replay. Directly check assignments on the first two draws and pooled sign counts by W635 on the first two per method and cell. No new graph selection by outcome.

### Follow-up 5 — exact check on small blind comparison sets

In the first three cells the smallest blind sets had 5–6 comparisons. On every primary key with ≤7 blind comparisons (a computational cutoff of 2^14 subsets, independent of held effect), compute the entire sign distribution exactly under uniform fixed-seat maps. For each subset of the compared rank pairs, union their endpoints to force equality. Count injective assignments of seats to the resulting nonsingleton components, allowing components to use the same letter. Invert the inclusive counts to get probabilities of exact alias patterns. Compute the key sum S of signed held gaps, number N of discordant comparisons and W635 key mean S/max(1,N). Require normalization, nonnegative masses, exact agreement with every marginal seat-collision probability, and E[S]=0. Verify against enumeration on a tiny repeated-seat example and against independent inclusion–exclusion for the actual component counts. A nonzero mean or unequal reflected masses disproves exact sign symmetry for that key. Report frequency within this computational subset and largest absolute mean. No family rejection inference from individual asymmetries.

## What was run

Run from the root with sh scripts/work/W659/build.sh and python3 -B scripts/work/W659/NAME. System Python 3.9 standard library and clang++ (C++17, -O3). No installs. The shell lacked python and system NumPy/SciPy. At most two compute processes overlapped. All times below are elapsed seconds. Temporary shared libraries and regenerated vectors live under generated/work_W659/. No changes to W635 files.

- base.py EN and base.py FI ran W635 main with W659 output paths. W635 common adapts W619 transfer with static spans only. W589 builds seats and token vocabulary from Kalevala I–XVI, D and E use distinct groups XVII–XXXIII and XXXIV–L. Each token has one rank, shared across D/E. The four cell names refer to the sources of pseudo-labels. Neither D nor E uses homophones. The 448 positions and 429 within-span steps are the same in all cases. Residual numerator = 199 times observed shared predecessor plus successor count minus its sum across 199 M shuffles. Four vector hashes match W635 manifest.json byte for byte, as do the packet digests and all stored row fields. Vector generation 28.62/29.78/28.55/30.23 s in EN cycle, EN iid, FI cycle, FI iid order throughout.
- sim.py took 267.73 s. For each of 3,403 unordered rank pairs, the D residual determines top-34 membership, numeric pair order breaks ties. Original selects pseudo-aliases in order then the first unused unlike pair minimizing sorted endpoint count L1, absolute D gap, pair index. Cache 229 choices per candidate since ≤195 pairs can be aliases and ≤33 foils used. Blind sorts eligible top-list comparisons by count gap, residual gap, then ordered pair indices. It greedily uses each pair once, retaining discordant comparisons oriented alias minus unlike. Both allow shared ranks. All 5,120 maps in draws 0–19 checked directly for both matchers including W635 sign counts. sign.cpp sums negated subsets by byte using checked integer scaling. draws-CELL.json stores [tail exceedances, sum of scaled key effects, matches, empty keys] per method in original/blind order. Divide the sum by 64 × 199 × lcm(1,…,34) for Δ.
- audit.py took 205.63 s. It sampled via manual extraction from a shrinking pool, ranked by count buckets, built alias sets from letter groups, and used wide integers with a guarded 64-bit lane per flip. All 8,000 sign counts, contrast sums, match and empty counts, 2,000 family masks and interval endpoints agreed. intervals.py inverts normalized binomial probabilities. audit.py brackets the boundaries independently with integer tail sums on a 10⁻¹⁰ grid.

- verify.py took 258.92/257.76/262.23/258.78 s. W635 check.py independently reconstructed all 1,280 packets, 256,000 observed and shuffled graphs and 2,590 original matches, using alternate position shuffles and neighbor-set intersections. All checks passed.
- symmetry.py took 1,500.67 s. It generated 80,000 new sign matrices and scored three matchers on each. Direct 64-term signed sums agreed on the first 20 draws per cell per method. Explicit swaps were checked on every graph and on all keys for the first 20 draws and every thousandth draw.

- precision.py took 1,231.63 s. It checked the first two draws directly and the first 20 by wide integers, then compared Holm against an integer step-down on all 30,000 families.
- transport.py EN and transport.py FI regenerated W635 fresh vectors in 130.42/136.21/135.55/67.08 s and independently recounted them via W635 verify_fresh.py in 34.30/39.52/36.99/35.13 s. The four W635 fresh hashes and row fields agree. All 1,024,000 observed and shuffled graphs passed the alternate position and neighbor replay. Run transport.py without arguments after both languages for matching and signs. This simulation took 2,412.07 s. pooled.cpp uses 128-bit sums for 256 keys. W635 direct assignments and signs for all blocks and pooled keys agreed on the first two draws.
- exact.py took 32.58 s. It cross-checked forced component counts by both assigning each component to a letter and assigning subsets of components to each letter. Direct inclusion–exclusion on selected joint patterns agreed with full subset inversion. All normalization, marginal, mean-sum and seven-seat brute force checks passed.
- manifest.py records input and regenerated file sizes and hashes in results/work/W659/manifest.json. Regenerate in the order above. Timing fields vary. The 28 compact results total 511,650 bytes, largest 66,120 bytes. Cell order for masks is EN cycle at bit 0 to FI iid at bit 3. In fresh.json each metrics row contains mean Δ, matches and nonempty keys for original, blind and symmetric in order.

## Results

### Reproduction of W635

All 12 key-weighted contrasts and their raw and adjusted p-values agreed. Each entry gives Δ / raw p / Holm p. The last column changes only E matching and gives Δ / raw p, with the original eight B/C values fixed. No blind E hit.

| Cell | B | C | E | Blind E |
|---|---|---|---|---|
| EN cycle | 1.0389 / .0001 / .0012 | −.0354 / .8185 / 1 | −.0198 / .5623 / 1 | −.2036 / .9600 |
| EN iid | 1.0242 / .0001 / .0012 | .0111 / .3948 / 1 | .0194 / .4467 / 1 | .1195 / .1966 |
| FI cycle | .2357 / .0018 / .0162 | −.0187 / .6310 / 1 | .3959 / .0024 / .0192 | −.0491 / .6642 |
| FI iid | .3202 / .0001 / .0012 | −.0098 / .5639 / 1 | −.0887 / .7405 / 1 | .0553 / .3615 |

### Fixed primary decision

| Matcher | Any E / 1,000 | Simultaneous 95% interval | Decision | EN any | FI any | EN cycle | EN iid | FI cycle | FI iid |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| Original | 122 | 9.97–14.71% | Disqualifies |44|80|12|33|51|30|
| Blind | 41 | 2.82–5.74% | UNCLEAR |25|16|13|13|8|8|

Both methods called on 14 draws. Language and cell counts can overlap. Original mean null Δ was +.0562, +.0911, +.1113, +.0784. Blind means were +.0073, +.0040, −.0006, −.0008. The original FI cycle hit is in the cell with the largest null shift. Pair counts on the original labels dropped from 71/79/134/135 to 38/35/83/73 under blind matching.

All B values clear even .05/12 and no C value clears .05. Hence a family has any E call exactly when its smallest E p is ≤.05/8, or ge ≤61 after the plus-one correction. This shortcut and full step-down agreed. Independent continuous-uniform ranks rounded up to this grid would give about 2.46% for any E. The requested qualification threshold is 5%.

### Follow-up 2 results — fresh flips and an exchangeable control

| Matcher | Any E / 20,000 | Simultaneous 95% interval | EN cycle | EN iid | FI cycle | FI iid |
|---|---:|---|---:|---:|---:|---:|
| Original |2,353|11.23–12.32%|360|616|1,016|484|
| Blind |530|2.39–2.93%|135|123|152|130|
| Symmetric |494|2.21–2.75%|118|123|131|131|

Original alone versus blind alone in paired comparisons was 2,204 versus 381. Blind alone versus symmetric alone was 430 versus 394. Original fails and both alternatives qualify under this secondary null. The shifts in the original survived new flips. Original Δ averaged .0569/.0895/.1144/.0734. Absolute mean Δ was ≤.0014 for both alternatives in each cell.

A simultaneous swap exists exactly when every rank incidence pattern occurs as often as its mirror. The pattern lists membership in each left and right pair, and reflection exchanges the two slots in every comparison. Necessity follows by mapping the ranks. For sufficiency, pair corresponding buckets in order, leaving self-mirrored ranks fixed. No unrestricted blind graph among 256 passed. The symmetric matcher admits a verified permutation on all 256, with 1,428 comparisons versus 2,449 before labeling. Mean retained matches per 64 keys for original, blind and symmetric were respectively 72.8/72.9/124.6/124.6, 38.2/39.3/68.7/65.7 and 22.1/22.6/41.1/38.2.

Under uniform fixed-seat relabeling, applying that permutation preserves map probability, swaps each discordant comparison, keeps the denominator and negates the key mean. Independent keys therefore admit arbitrary key sign changes. With fresh uniform sign matrices the observed and resampled statistics are exchangeable under this null, including zero effects. The inclusive Monte Carlo p-value is conservative with ties. Thus any E call has probability at most 4 × .0062 = .0248 by the union bound under this specific eight-value conditioning. This argument averages over flips. It gives no such guarantee for an arbitrarily fixed sign matrix.

### Follow-up 3 results — blind matching with fixed flips

The independent precision sample gave **720/30,000 (2.40%, 95% exact interval 2.23–2.58%)**, qualifying on the specified conditional null. English had 384 calls, Finnish 342 and six draws had both. Cell calls were 203/182/162/181. Raw p ≤.0062 occurred 202/182/161/179 times. Holm can admit additional cells after the first rejection. Raw p ≤.05 occurred 1,522/1,474/1,410/1,512 times. The 41/1,000 primary estimate was high relative to both larger samples. Its formal decision stays UNCLEAR.

### Follow-up 4 results — independent fixed graph cohort

Each entry gives calls per 10,000 and a simultaneous 95% interval in percent, corrected over the ten rates. EN and FI counts can overlap.

| Key indices | Original | EN / FI | Blind | EN / FI |
|---|---|---|---|---|
| 0–63 | 1,128 (10.41–12.19%) | 550 / 626 | 231 (1.91–2.76%) | 122 / 111 |
| 64–127 | 1,481 (13.83–15.83%) | 571 / 989 | 262 (2.19–3.10%) | 128 / 136 |
| 128–191 | 1,162 (10.74–12.55%) | 497 / 715 | 276 (2.32–3.25%) | 146 / 132 |
| 192–255 | 742 (6.70–8.18%) | 380 / 381 | 244 (2.03–2.91%) | 118 / 127 |
| All 256 | 3,453 (33.20–35.88%) | 1,554 / 2,312 | 260 (2.17–3.08%) | 143 / 119 |

All five original rates disqualify and all five blind rates qualify conditionally. The pooled false-call rate for the original exceeds every block rate. More keys can make a persistent selection advantage easier to detect even under random labels. The pooled sample contains the four blocks, so these are dependent comparisons.

### Follow-up 5 results — exact small cases

All 29 eligible blind keys (10/8/6/5) had exactly zero expected signed sum before division. All 29 had nonzero expected key means after division by the retained count with empty zero. The largest absolute mean was +.00441010 shared neighbors at FI cycle key 35 (zero-based). The total variation distance between each law and its sign reversal ranged from .000797 to .015630. exact.json contains the exact fractions and rank-pair indices. Shared ranks and the random denominator can break symmetry even with labeling delayed until after matching. The small effects here are consistent with good empirical family calibration. The 29 keys were selected by comparison count and do not estimate the prevalence or size of asymmetry elsewhere.


## Limits

The rates condition on fixed Kalevala graph realizations, uniform fixed-seat pseudo-maps, the W635 ranking and eight fixed non-E p-values. They do not measure error for a wholly null twelve-test family or for dependent pseudo-labels learned from the graphs. The intervals cover simulation uncertainty within each declared family. There is no joint coverage claim across follow-ups. Selection order, eligible foils and coverage all change between matchers, so the comparison cannot isolate order alone.

The symmetric matcher supplies a null calibration control with fresh flips. Its ability to detect genuine aliases at the reduced coverage stays UNKNOWN. The blind sign test has empirical support on these controls despite small exact asymmetries. No Eye data, plaintext candidates, readability decisions or recovery gate.

## Next

- Measure power and retained comparisons of the symmetric matcher against label-blind matching on separate supplied-key English and Finnish alias graphs, with matched one-to-one controls. About 30–45 CPU minutes for 256 keys per cell with graph replay.

WORK_SUMMARY id=W659 verdict=TOOL readable=no gate=none eye_data=no minutes=72
