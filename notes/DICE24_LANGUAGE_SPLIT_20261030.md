# DICE24 language split — step 586, October 30, 2026

**Pilot PASS; main completed. No readable text appeared or was sought.** Paired K0-minus-DICE24 E8 is positive in both language cohorts. This is a synthetic comparison conditional on reused books, language-specific alphabet/prototype, source, canonical passage detector, and protected-null feasibility; it is not a family exclusion, Eye-origin test, independent cipher signal or recovery-gate credit.

## Design and timing

Start 2026-10-30T07:56:55Z, elapsed UTC charged as awake; three-hour cap. [Clock](../results/dice24_language_split_20261030/CLOCK.jsonl) records stage boundaries. One serial generation and null sampler; a fixture helper briefly overlapped the pilot process due to an orchestration mistake and was immediately interrupted, then rerun serially. This violates the requested one-worker limit for that brief interval. No other processes or settings were touched.

[Freeze](../results/dice24_language_split_20261030/FREEZE.json) pins 16 fresh groups/language at 586100000+; excluded pilot is 8/language at 586000000+. In each block the two ciphers share the exact source and inherited base key draw; DICE24 and K0 retain their distinct legal key derivations. The unchanged source edit namespace is 523000000, separate from trial IDs. The public fixed A27/A30 DICE24 prototypes, TB3/A+BE3 source, K0, canonical detector, 461/523 block null and all dependency pins are retained. Nine public books are reused; language, books, alphabet and public actions cannot be separated causally. No redraw or natural-source substitution.

Each null preserves its carrier’s openings and fork, body histograms, detected block kernels under a common legal relabelling, and no doubles. It uses 2,048 feasibility-conditioned proposals and up to 100,000 residual shuffle attempts per body; no uniformity or mixing claim. All executed nulls passed independent constraints; zero sampler failures, maximum observed body attempts 20 pilot / 48 main.

## Pilot and controls

The fixed one-sided alpha .05 projected power at n=16 for paired E8 difference .15 was EN 0.936 (SD 0.181) and FI 0.988 (SD 0.146); zero undefined pairs in either cohort. This is a conditional sample-size check, not evidence of a language difference. The explicit one-return-path shift control detected 1000/1000 whole-group simulations at n=16. Its simplified independent-pair fixture tests sensitivity, not realism of the source. Conservative twice-main forecast 624.3s plus closeout was below 90 minutes.

Independent lag counting passes hand cases for no fork, lag 2, lag 9 and truncation/zero denominator; independent graph aggregation passes 21 predeclared truth rows and detects all 15 threshold-swap mutants. Two saved 523 K0 and two DICE24 controls, including their nulls, reproduced exact packets, lag counts and floor/corner decisions. The separately implemented materialized-deck/position replay checked all 96 pilot/main originals; independent lag and graph counters checked all 192 original/null carriers. Passage discovery remains shared. UNKNOWN closure cannot pass; the 69-certificate stopping count is a lower bound, not an exact census. Main independent graph counts have 118 AT_LEAST, 10 EXACT, 0 UNKNOWN.

A reporting-only scipy/NumPy integer JSON serialization bug stopped the initial gate writer after all pilot packets and scores were saved. One type-conversion fix and rerun finalized the original rows; no observations or thresholds changed. The same serialization issue in the fixture receipt was corrected and rerun once. Status-branch fixtures passed through disk JSON before main, but the fixture implements the branch expression separately from the actual gate writer; this is a validation limitation rather than a full execution-path rehearsal. Actual language/family/null label combinations were checked after scoring.

## Main results

Individual-group 2.5/50/97.5 percentiles, all pooled counts/opportunities, per-floor exact Clopper–Pearson intervals, and all whole-block bootstrap intervals are in [TABLES.json](../results/dice24_language_split_20261030/TABLES.json); [ROWS.json](../results/dice24_language_split_20261030/ROWS.json) holds the independent group rows. Percentiles are individual-group distributions, not cohort-median confidence intervals or an individual Eye-origin test. All counts below are out of 16.

|Language / family|S2 2.5 / 50 / 97.5%|E8 2.5 / 50 / 97.5%|Occupancy medians 1–4 / 5–8 / 9–16 / 17–32 / 33–64|Joint (95% CP)|Corner (95% CP)|
|---|---|---|---|---|---|
|EN DICE24|30.500 / 60.500 / 90.250|0.066 / 0.163 / 0.295|0.028 / 0.031 / 0.052 / 0.062 / 0.039|5/16 [0.110, 0.587]|4/16 [0.073, 0.524]|
|EN K0|45.125 / 83.000 / 145.250|0.334 / 0.432 / 0.620|0.132 / 0.139 / 0.069 / 0.039 / 0.018|7/16 [0.198, 0.701]|0/16 [0.000, 0.206]|
|EN DICE24_NULL|7.375 / 16.000 / 47.625|0.000 / 0.193 / 0.646|0.007 / 0.007 / 0.014 / 0.015 / 0.015|6/16 [0.152, 0.646]|0/16 [0.000, 0.206]|
|EN K0_NULL|16.375 / 32.500 / 76.375|0.049 / 0.453 / 0.789|0.024 / 0.076 / 0.021 / 0.015 / 0.018|12/16 [0.476, 0.927]|1/16 [0.002, 0.302]|
|FI DICE24|37.500 / 56.500 / 106.125|0.010 / 0.182 / 0.397|0.021 / 0.042 / 0.056 / 0.052 / 0.046|8/16 [0.247, 0.753]|5/16 [0.110, 0.587]|
|FI K0|53.750 / 67.000 / 118.875|0.246 / 0.381 / 0.640|0.104 / 0.104 / 0.078 / 0.031 / 0.017|9/16 [0.299, 0.802]|1/16 [0.002, 0.302]|
|FI DICE24_NULL|5.375 / 17.500 / 60.125|0.000 / 0.122 / 0.635|0.003 / 0.000 / 0.005 / 0.015 / 0.016|9/16 [0.299, 0.802]|1/16 [0.002, 0.302]|
|FI K0_NULL|15.000 / 36.000 / 58.000|0.037 / 0.249 / 0.682|0.021 / 0.028 / 0.038 / 0.024 / 0.016|11/16 [0.413, 0.890]|1/16 [0.002, 0.302]|

|Language / family|Floor passes: passages / extras / offsets / closures / noncommuting / triangle|Pooled hits / opportunities by bins 1–4 / 5–8 / 9–16 / 17–32 / 33–64|
|---|---|---|
|EN DICE24|13/13/6/13/13/13|74/2304 / 107/2304 / 263/4608 / 557/9216 / 746/18432|
|EN K0|16/16/16/16/16/7|317/2304 / 325/2304 / 424/4608 / 350/9216 / 333/18432|
|EN DICE24_NULL|13/13/6/13/13/14|30/2304 / 56/2304 / 118/4608 / 153/9216 / 290/18432|
|EN K0_NULL|16/16/16/16/16/12|118/2304 / 152/2304 / 170/4608 / 163/9216 / 328/18432|
|FI DICE24|14/14/10/14/14/12|69/2304 / 104/2304 / 323/4608 / 498/9216 / 874/18432|
|FI K0|16/16/16/16/16/9|235/2304 / 259/2304 / 422/4608 / 293/9216 / 343/18432|
|FI DICE24_NULL|14/14/10/14/14/13|42/2304 / 25/2304 / 113/4608 / 154/9216 / 302/18432|
|FI K0_NULL|16/16/16/16/16/11|100/2304 / 92/2304 / 183/4608 / 179/9216 / 308/18432|

The paired estimates below use K0 minus DICE24; 95% percentile intervals resample complete paired blocks 10,000 times independently within language. Early and late denote the 1–4 and 5–8 occupancy rates, respectively. EN minus FI compares those paired effects.

|Effect|EN mean [95% bootstrap CI]|FI mean [95% bootstrap CI]|EN minus FI [95% bootstrap CI]|
|---|---|---|---|
|S2|25.938 [8.188, 45.500]|13.438 [-1.875, 28.000]|12.500 [-10.188, 37.312]|
|E8|0.280 [0.225, 0.339]|0.230 [0.153, 0.311]|0.050 [-0.049, 0.145]|
|early|0.105 [0.066, 0.144]|0.072 [0.039, 0.104]|0.033 [-0.018, 0.086]|
|late|0.095 [0.064, 0.124]|0.067 [0.034, 0.105]|0.027 [-0.021, 0.072]|

The E8 effect has the same positive sign in both cohorts, and DICE24 has lower median S2 and greater occupancy in later bins than K0 in both. English’s paired S2 interval is positive; Finnish’s includes zero. The EN–FI E8 difference interval includes zero, which does not establish equivalence. DICE24’s joints are 5/16 EN and 8/16 FI; its nulls reach 6/16 and 9/16, so floor survival remains sensitive to the protected null. Full corners are 4/16 and 5/16, versus 0/16 and 1/16 for DICE24 nulls. These finite descriptive counts do not create a candidate verdict or scoreboard change.

## Replay and provenance

Four main blocks per language were regenerated in an empty owned directory: 32 original/null carrier packets and independent score JSON matched exactly, with physical replays and null checks repeated. Tables were rebuilt from the committed group rows and matched canonical parsed JSON. [Regeneration](../results/dice24_language_split_20261030/REGENERATION.json), [controls](../results/dice24_language_split_20261030/CONTROLS.json), [saved-carrier replay](../results/dice24_language_split_20261030/REPLAY_CONTROLS.json), [pilot gate](../results/dice24_language_split_20261030/PILOT_GATE.json), [reproduction](../results/dice24_language_split_20261030/REPRODUCE.md) and [bulk manifest](../results/dice24_language_split_20261030/GENERATED_MANIFEST.json) give the precise scope. Synthetic only; no Eye input read, hash or fit.

NEXT: Independently replicate the paired language split with matched action tables across alphabets and fresh book allocations, while retaining the same detector and protected-null controls.
