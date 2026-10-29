# Ciphertext-only N9 sequential rung — step 289

**N9 development: 4/8; fresh rung: NOT RUN.** V2 validation: **PASS**. No readable text appeared; all sources are anonymous synthetic symbols. This is a synthetic solver rung, **zero owner recovery-gate credit; no Eye run**.

Owner/orchestrator Tier 1, lane 5, namespace 289000000. Conservative UTC start **2026-10-29T20:03:41Z**; total cap 14400 measured monotonic awake seconds. Documentation checkpoint **2026-10-29T21:06:56.864754+00:00**, **3795.857 seconds**; final artifact/Git checks remain charged. One computational worker and numerical thread pools 1. The owner describes a nonsleeping Mac; no power/event logs were inspected. `/usr/sbin/taskpolicy -b` was sandbox-refused (`setpriority(): Operation not permitted`); no priority or system setting changed. [Clock](../results/ciphertext_only_rung_n9_20261029/CLOCK.jsonl).

## Stage 1: frozen-v1 stall profile

The unchanged 270 sampler ran 60 native seconds per packet, with added phase timers and the first-contradiction depth histogram. Diagnostic profiling allowed 600 whole-case seconds to measure work beyond 270's180-second whole-case cap. This extension earns no new solver success. Six cases, including the four requested scaling packets, completed inside the 30-minute stage budget. Preparatory v2 source writing overlapped profiling; v2 compilation/controls/scoring began only after the profile checkpoint, with one computational worker throughout.

| Tag | N | Draws/s | Hits/s | Consistent prior mass: estimate [95% CI] | Native proposal / decode s | Verify / source s | Whole s |
|---|---|---|---|---|---|---|---|
| 197450000 | 7 | 69616 | 2.000 | 2.8727707e-05 [2.381818e-05, 3.43512e-05] | 55.004 / 2.059 | 0.010 / 0.381 | 60.984 |
| 197450001 | 7 | 76838 | 1.133 | 1.4748751e-05 [1.1453e-05, 1.8697519e-05] | 55.006 / 2.148 | 0.006 / 0.336 | 60.631 |
| 270400000 | 9 | 38829 | 529.182 | 0.013628568 [0.013480153, 0.013778191] | 56.310 / 2.088 | 68.062 / 25.249 | 161.073 |
| 270400001 | 9 | 40476 | 553.404 | 0.013672286 [0.013526697, 0.013819036] | 56.360 / 2.000 | 77.176 / 20.678 | 170.386 |
| 270500000 | 11 | 18479 | 58.307 | 0.0031552908 [0.0030517712, 0.003261418] | 58.475 / 0.696 | 9.980 / 265.717 | 337.999 |
| 270500001 | 11 | 21332 | 0.000 | 0 [0, 2.8819329e-06] | 58.734 / 0.468 | 0.000 / 0.000 | 60.249 |

Masses above condition on the first observed label lying in the reader bank. Multiply by A/N for unconditional masses. Intervals are pointwise 95% Clopper-Pearson intervals for independent v1 proposals; they are not simultaneous intervals. Exact conditional N7 masses are **2.75958610197e-05 / 1.37979305098e-05**, from 197's complete coefficient tallies. Raw exact fractions and unconditional intervals are in [PROFILE](../results/ciphertext_only_rung_n9_20261029/PROFILE.json).

| Tag | Failure depth p50 / p90 / p99 | Top depth:count | Complete hits | Draws |
|---|---|---|---|---|
| 197450000 | 2 / 4 / 9 | 1:2088252, 2:942698, 3:482666, 4:264003, 5:189895 | 120 | 4177152 |
| 197450001 | 1 / 4 / 11 | 1:2305659, 2:1040980, 3:532816, 4:291764, 5:173189 | 68 | 4610560 |
| 270400000 | 1 / 3 / 8 | 1:1457270, 3:566375, 8:166929, 2:75569, 4:15734 | 31784 | 2332160 |
| 270400001 | 1 / 2 / 8 | 1:1518615, 2:641156, 8:174728, 3:28701, 4:18792 | 33244 | 2431488 |
| 270500000 | 1 / 3 / 5 | 1:665655, 2:291031, 3:109540, 5:29143, 4:7424 | 3500 | 1109248 |
| 270500001 | 1 / 3 / 4 | 1:768319, 2:335438, 3:126814, 4:38828, 5:8532 | 0 | 1280000 |

Depth counts exclude complete hits. These packets do **not** show a monotone N7-to-N9 decline: N9's two consistency masses exceed the selected N7 masses. At N11 one packet's rate drops sharply and the other has zero hits. Native time is mostly key proposal; postprocessing additionally repeats physical verification for every distinct factor witness and source scoring for every distinct global text class. The first N11 packet spends **265.717s** in source scoring alone, explaining its old whole-case timeout. Full histograms and per-hit/class timings are retained; no population scaling law is inferred from two packets per N.

| Tag | Distinct verified witnesses | Text classes | Verification ms/witness | Source ms/class |
|---|---|---|---|---|
| 197450000 | 4 | 4 | 2.477 | 95.257 |
| 197450001 | 2 | 2 | 2.834 | 167.777 |
| 270400000 | 31784 | 648 | 2.141 | 38.964 |
| 270400001 | 33244 | 648 | 2.321 | 31.910 |
| 270500000 | 3500 | 3280 | 2.851 | 81.011 |
| 270500001 | 0 | 0 | — | — |

## Stage 2: prefix-conditioned action marginalization

Readers R, latent region F and shuffle S are drawn from the unchanged actual nonuniform TC prior, conditional on the first label being in R. For each sampled base B=(R,F,S), each action's ordered transposition recipes are grouped by their effective permutation; all recipe probabilities are added, then divided by that letter's unchanged no-double rejection normalizer. This is essential at m2: the representative recipe's probability never substitutes for the sum.

The native DFS advances all nine reset bodies until an unknown action is needed, tests exact next-label endpoint constraints, and explores only surviving action choices. A completed branch contributes the product of its conditional action probabilities to its global plaintext class. Thus w_B(t)=sum_T p(T given B)1[decode(B,T,C)=t]. Since bases are drawn from their actual conditional prior, E[w_B(t)] is the conditional consistent-key mass for t. This Rao-Blackwell importance weight has no missing resampling factor. Multiplication by the common A/N restores the unconditional mass and cancels in normalized posteriors. A finite normalized ratio is a consistent estimate, not literally an unbiased posterior estimator.

Exact conditional results are cached by base and accumulated natively with repeated base draws. One physical representative per global class is verified before scoring. At N7 the unchanged 270 distinct-key rule is retained through native integer prior-type coefficient tallies evaluated with 197's rational coefficients; the additional importance estimator is reported separately. This discovered exact catalogue is not a general completeness guarantee. At N9/11, class masses use the weighted Monte Carlo estimator. The action DFS can still have exponential worst-case branching; there is no full reader/shuffle/action census or polynomial recovery claim.

Scoring keeps 142/157/197's exact marginalized source likelihood and 270's lexicographic legal positive-source 98%-ball rule. Source-factor signatures use 197's proved exact memoization. Confusion-count matrix products preserve integer Hamming counts and reduce ball-selection overhead;24 independent brute-force ball comparisons pass. All source, framing, legality, anonymous alignment and null definitions remain unchanged. [Code](../results/ciphertext_only_rung_n9_20261029/search289.cpp), [solver](../results/ciphertext_only_rung_n9_20261029/solver289.py), [validation protocol](../results/ciphertext_only_rung_n9_20261029/VALIDATION_PROTOCOL.json).

Controls before scoring: **8/8 supplied-key 100% decodes and physical re-encryptions;8/8 corruptions detected;8/8 valid wrong-key mismatches;8/8 visits to at least 2 distinct legal keys**. Movement control means model legality, not complete-ciphertext consistency. All eight validation outputs closed before saved oracle/270 selection comparison. Only 197450000–007 individual posteriors were accessed; the other 56 were untouched. Cohort sealing uses process/dataflow withholding with evaluator files separate from solver inputs, not permission-isolated blinding.

| Tag | Actual posterior TV | Importance posterior TV (diagnostic) | Returned class =270 | Native extensions/s | Speed ratio | Whole s |
|---|---|---|---|---|---|---|
| 197450000 | 0 | 6.5801018e-05 | True | 760.782 | 380.41x | 120.335 |
| 197450001 | 0 | 0.00081373314 | True | 373.791 | 329.84x | 120.375 |
| 197450002 | 0 | 0.0036575605 | True | — | — | 120.406 |
| 197450003 | 0 | 0 | True | — | — | 120.309 |
| 197450004 | 0 | 1.8433503e-08 | True | — | — | 120.426 |
| 197450005 | 0 | 0.0024161356 | True | — | — | 120.302 |
| 197450006 | 0 | 0 | True | — | — | 120.419 |
| 197450007 | 0 | 0 | True | — | — | 120.420 |

Speed pass: **True**; TV/selected-class pass: **True**. V2's hit rate counts complete effective-action extensions under Rao-Blackwell proposals, including repeated cached base replays, whereas v1 counts one sampled complete factor recipe per successful draw. This is a throughput comparison, not new-distinct-witness discovery. Uncached leaf counts/base proposal counts are retained in each receipt. The optional independent m2 check, when present, compares all ordered single-action recipes with rational reference masses, effective permutations, legality flags and rejection normalizers on the four known scaling keys. [Controls](../results/ciphertext_only_rung_n9_20261029/CONTROLS.json), [validation](../results/ciphertext_only_rung_n9_20261029/VALIDATION.json).

The optional m2 harness initially used an absolute tolerance 2e-17. The measured maximum discrepancy 2.5165e-17 was ordinary Float 64 accumulation rounding: this Mac's compiler reports 53 mantissa bits/8 bytes for `long double`. Only that harness threshold was corrected to2e-15 absolute and 1e-12 relative (normalizers 2e-14); the production solver and all required controls stayed unchanged. The four cases pass with 547/1321 effective actions and maximum error 2.5165e-17. [Domain check](../results/ciphertext_only_rung_n9_20261029/DOMAIN_CHECK.json), [pre-N9 repair disclosure](../results/ciphertext_only_rung_n9_20261029/PRE_N9_CHECK_REPAIR.json).

## Stage 3: N9 development

Status **FAIL**. Fresh plants 289100000–007 are the gate cohort;270400000/001 are additional development packets. All use scale 4 length 476 and the 120 native/210 whole-case seconds fixed in the development protocol for unchanged use if the rung were authorized. All ten outputs closed before evaluator answers were read. Required gate: at least 6/8 at98% with physical re-encryption and equivalence, and at most one search-labelled miss. The observed 4/8 and two search misses violate both conditions; no four-plant rung freeze or draw occurred.

| Tag | N/L | Accuracy | Re-encrypt / equivalent | Recipe Δlog score | Miss | Hits / prefix | Seconds |
|---|---|---|---|---|---|---|---|
| 289100000 | 9/476 | 98.1092% | True / True | 2.136642 | — | 3661005 / 476 | 128.028 |
| 289100001 | 9/476 | 96.2185% | True / True | 0.575364 | information | 3489680 / 476 | 127.982 |
| 289100002 | 9/476 | 98.1092% | True / True | 0.000000 | — | 14 / 476 | 120.280 |
| 289100003 | 9/476 | 69.1176% | True / True | -20.450878 | search | 4056258 / 476 | 123.434 |
| 289100004 | 9/476 | 100.0000% | True / True | 0.863046 | — | 4432274 / 476 | 127.313 |
| 289100005 | 9/476 | 96.2185% | True / True | 1.124300 | information | 4207436 / 476 | 129.010 |
| 289100006 | 9/476 | 98.1092% | True / True | 0.000000 | — | 4037464 / 476 | 127.573 |
| 289100007 | 9/476 | 0.0000% | False / False | — | search | 0 / 25 | 120.222 |
| 270400000 | 9/476 | 100.0000% | True / True | 0.000000 | — | 4152075 / 476 | 127.751 |
| 270400001 | 9/476 | 96.2185% | True / True | 0.000000 | information | 3912875 / 476 | 128.998 |

For a miss, returned annotated-recipe prior times exact marginalized source likelihood >= planted is labelled information; lower score or no selected output is labelled search. This is270's stipulated diagnostic, **not** a complete class-posterior comparison or impossibility proof. Each successful residual certificate contains two complete legal key/text witnesses that re-encrypt the identical named ciphertext; it certifies this observed ciphertext, not all-word functional equivalence. Accuracy uses one global anonymous letter permutation over all nine bodies.

The fresh gate fails **4/8**, with **2 search/2 information** misses:289100001(96.2185%,information),289100003(69.1176%,search),289100005(96.2185%,information),289100007(no output,search). Fresh valid outputs re-encrypt 7/8; the seven residual certificates pass, even when accuracy fails. The historical cases remain 1/2 at98%:270400001 is96.2185%, now information-labelled by a tied annotated-recipe score, rather than 270's earlier negative recipe gap. This change of proxy label does not establish a complete Bayes/information result.

Post-seal static diagnostics find the planted class in7/8 fresh catalogues. In289100003 it was present: its estimated class posterior is.0613443 versus the selected class's.0382193, but the selected radius 9 ball has estimated mass.3210955 versus.2766322 around the planted class. Its recipe gap is−20.450878 nats, so the required rule still calls it search-labelled; it is not a missing-class failure. Packet 289100007 visits 939444 base draws and finds no complete class, reaching body-major prefix 25/476 (55 aggregate cells). Thus incomplete discovery and weighted 98%-ball choice are separate remaining issues. The two information labels are only stipulated recipe proxies. No additional proposals, re-selection or tuning were performed. [Stall attribution](../results/ciphertext_only_rung_n9_20261029/STALL_ATTRIBUTION.json), [static replay](../results/ciphertext_only_rung_n9_20261029/stall289.py).

## Stage 4: frozen fresh N9 rung

Status **NOT RUN**. Stage 3 binding development gate failed





No N9 rung plants or nulls were drawn and no null certificate was issued. The planned null construction retains 270's rule: preserve the matching plant's first 7 cells in every body, then sample uniform tail labels excluding the immediately preceding label; preserve lengths and the entire opening equality partition, with no redraw. Its planned bounded certificate would mean **no complete legal exact-re-encrypting positive-source witness found within the cap**, weaker than 270's exact N7 key census. It would not exhaustively exclude all N9 keys. A whole-pipeline timeout would prevent claiming a completed null check and prevent PASS.

## Stage 5: descriptive N11 probe

Status **NOT RUN**. Stage 3 binding development gate failed



## Replay, preservation and delivery

| Stage | Sum of case whole runtimes, seconds |
|---|---|
| V1 diagnostic profile | 851.322 |
| V2 N7 validation | 962.991 |
| N9 development | 1260.591 |
| N9 rung plants/nulls | NOT RUN |
| N11 descriptive probe | NOT RUN |

Independent seed regeneration and card-position physical replay pass for **24 plant exports**, **0 null exports**, and **5204 native v2 class representatives**. All selected paired residual witnesses replay exactly. A clean summary regeneration run twice produces identical content. All output seals and frozen code pins match. [Audit](../results/ciphertext_only_rung_n9_20261029/AUDIT.json), [summary](../results/ciphertext_only_rung_n9_20261029/SUMMARY.json), [reproduction](../results/ciphertext_only_rung_n9_20261029/REPRODUCE.md).

No Eye content was read, hashed or fitted; no private fixture, scratch search, historical Eye answer, game/save/login, external source download/research post/contact, package installation, other clone write, unrelated-process intervention, persistent setting or power/event-log access occurred. An exact own-helper process lookup was sandbox-unavailable and returned no process list; no process was touched. No shared ledger, AGENTS, README, research map, other pending file, lane 3 step 288 path or lane 6 step 275 path was edited. Every retained task/temp/cache/bulk artifact is task-local; generated data/executables/certificates remain ignored with size/SHA-256 manifest. Reporting/audit files were added after output seals; the scientific solver is unchanged. This work supplies no owner-gate credit, Eye run, readable passage or new cipher SIGNAL.

NEXT: Test N9 class-mass uncertainty and 98%-ball stability with independently seeded weighted runs on fresh synthetic development packets.
