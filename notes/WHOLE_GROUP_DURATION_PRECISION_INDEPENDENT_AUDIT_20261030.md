# Whole-group duration precision audit — stopped at failed control

Status: **FAILED_CONTROL; incomplete**. No readable plaintext appeared. This run used synthetic supplied-key carriers only. It did not fit the eyes, conduct a recovery gate, or support a family exclusion or population claim. Step 490 remains UNPOWERED. The owner gate and all weights remain unchanged.

The requested audit cannot be described as independently blinded or complete. While finding the source law, I opened the step 490 source file beyond the source definitions and saw its moment and count functions, as well as the pilot orchestration. Thus the recurrence below was written after exposure to the earlier formulation. I also inspected the 522 CSV header and the top-level JSON field names to construct the adapter; I did not read the 522 values, 490 expected/count rows or other historical comparisons. No independent pre-exposure derivation was sealed.

The orchestration incorrectly started the census after a two-carrier pilot even though the required pre-freeze exercise of the **real 48-row adapter**, empty reconstruction, and numerical report had not happened. I interrupted the process promptly. It had begun processing census carriers, but did not write or seal a complete census, so none of that partial pass is counted. The explicit failure-stop rule prevents continuing the main audit here. The code file is retained as the frozen forensic artifact, not as an authorized command to resume the census. Its current main function does not enforce all required preflight checks and must not be run as-is.

Start 2026-10-30 06:27:43 UTC; controls 06:30:59–06:31:12; two-case pilot 06:31:12–06:31:23; erroneous census start 06:31:23, interrupted approximately 06:31:25. The pilot measured 11.376 seconds, including the direct recurrence and fault checks; doubling its per-carrier time projected about 546 seconds for two 48-carrier passes, comfortably within the cap. That forecast did not cure the missing preflight controls. The process was stopped; no worker remains.

## Estimands and bounds

For each nine-body group, let Z = early hits / 144, L = late hits / 144, and D = L − Z. Z and L lie in [0,1], D in [−1,1]. The independent observation is the complete group, not each tick or each pair. The saved packets are eight realizations for each family and law, with four groups in each language and one fixed key per family/language. The eight realized duration plans are distinct from a hypothetical empirical-plan experiment that samples independently and uniformly from the four saved plans within each language, and independently generates new letters for each group. Neither is the original fresh-K population, and neither incorporates fresh-key variation.

For n even, n/2 independent groups per language, the balanced mean is the equal-weight mean of the two stratum means. Hoeffding gives two-sided half-width w sqrt(log(2/alpha)/(2n)), where w is the variable's range width, regardless of within-group dependence. For a fixed null mean and a predeclared positive alternative gap g, midpoint discrimination has both one-sided error bounds exp(−n g²/(2w²)). With alpha=.025 and desired power at least .8, the sufficient even n is 2 ceil([2w² max(log(40), log(5))/g²]/2). A nonpositive gap gives NO_POSITIVE_GAP; this is a sufficient guarantee, not an estimated exact power or minimum sample size. No empirical variance is used to tighten it.

| n | Z or L half-width | D half-width |
|---:|---:|---:|
| 8 | 0.523333 | 1.046665 |
| 16 | 0.370052 | 0.740104 |
| 32 | 0.261667 | 0.523333 |
| 64 | 0.185026 | 0.370052 |
| 128 | 0.130834 | 0.261667 |
| 256 | 0.092513 | 0.185026 |
| 512 | 0.065417 | 0.130834 |
| 1024 | 0.046257 | 0.092513 |

For a unit-range variable the midpoint sufficient even n for gaps .01, .02 and .04 is 73,778, 18,446 and 4,612 respectively. For D, multiply the underlying requirement by four and round upward to even. No eight-plan empirical K0 gap or its n was rebuilt; the two pilot plans cannot substitute for all eight. The bound remains mathematically valid for independent bounded whole groups under the stated fixed-key, balanced-stratum sampling law, regardless of whether this physical instrument is representative. It does not establish a power result for a fresh-key/fresh-K population or the Eye group.

## Physical and toy checks

The frozen source law says that intervals [d,d+K_d) are unioned; at event ticks distinct active prefix classes get distinct uniformly sampled letters, otherwise the bodies share a uniformly sampled letter. The supplied-key replay emits the current card at the reader and replaces the deck by the selected action's site permutation. For a pair, H[x,y] is the probability that the two decks have equal labels at sites x,y. After letters a,b, H transforms by H'[x,y] = H[U_a(x),U_b(y)]; a reward is evaluated at the current reader sites before that tick's action. The audit's second, direct ordered-letter sum agreed with its matrix recurrence to below 1e−11 on the first eight expectations for both pilot carriers. This is a consistency check after exposure, not a blind independent derivation.

The deterministic toy uses seven sites, three injective readers and three actions formed from a common cycle with one swap of odd output sites. Before path enumeration it checks every action is a permutation and U_a(read[b]) != read[a] for all a,b. Its prior is this particular deterministic construction, not a typical K0 draw. Three exhaustive rational two-body path calculations, including shared, distinct and nonuniform laws, cover the fork plus eight subsequent ticks; worst error versus the numerical recurrence was 2.78e−16. This does not establish the requested explicit overlapping-interval fixture.

For its separate three-body, three-post-fork-tick source tree, all 162 paths yield group hit counts 3 with probability 2/3 or 6 with probability 1/3. The group count mean is 4 and variance 2; the recorded 9×9 covariance matrix sums to 2. A four-group exact convolution is in TOY_OWN.json. The actual group probability of at least six hits is 1/3, versus 60964864/387420489 (about .1574) under a deliberately wrong iid-tick calculation with the same mean. A constant half and a perfectly dependent Bernoulli half have the same mean but variances zero and 1/4, respectively; their tails differ. These examples show why first moments and eight plans alone cannot identify fresh-K power, unknown-key variation or H-ratio power.

For the toy alternative mean 4/9 and fixed null threshold 1/4, the gap is 7/36 and the midpoint is 25/72. The actual four-group convolution and the n=196 binomial convolution for this two-point group law are separate calculations; at n=196 the alternative miss probability is 6.10e−24, while the generic Hoeffding bound is .024595. This verifies the bound route for this declared toy and does not generalize the toy prior.

The two K0-natural pilot carriers, group 0 EN and group 4 FI, were authenticated against the supplied manifest, rebuilt from their saved plaintext and legal key, and matched their saved ciphertexts exactly. Their early/late physical counts were 4/1 and 0/1; expected early/late fractions were .0141866644/.0210593523 and .1796272936/.0198280273 respectively. These two rows are not a balanced eight-plan estimate. Unit and pilot fault probes rejected the listed rehashed key, plan, stratum, row, moment, n, range and report changes; they do not demonstrate end-to-end rejection by the unexercised historical comparator.

The generic old 522 toy arithmetic and cipher legality were not audited, nor were the complete 48 row/moment comparisons, empirical-plan gap, pooled/within-stratum covariance, empty reconstruction or historical numerical prose. Therefore there is no agreement or discrepancy finding against 522's result, including 2164. No sealing-before-comparison claim is made for a finished audit.

## Receipts and preservation

Owned receipts and the exact frozen script are under `results/whole_group_duration_precision_independent_audit_20261030/`. `FREEZE_OWN.json` pins the script; `CLOCK.jsonl` records stage times and stop; `PILOT_OWN.json`, `PILOT_FAULTS.json`, `SEMANTIC_CONTROLS.json`, `ADAPTER_CONTROL.json`, and `TOY_OWN.json` record the completed controls. The 48-row comparator and reconstruction were not exercised. The command used to start the run was `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/whole_group_duration_precision_independent_audit_20261030/audit537.py`; it was interrupted and must not be rerun unchanged. No task bulk outputs were retained. Inputs outside this clone were read only; no new keys, plans or groups were generated.
