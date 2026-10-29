# Independent fork-relative kernel rebuild — step 276

**Result: informed computational reproduction; KERNEL FAIL, 9/28 against 22 required.** Of the 28 saved external cells, 26 pass the relative S2 tolerance, 10 pass the absolute E8 tolerance, and 9 pass both. The original decision is reproduced, not a new blind experiment or a rejection of the entire source family. No Eye input, Eye fit, decryption, readable output, or recovery-gate credit occurred. The conditional inversion and fresh stages remain unrun.

The 229 and 234 study arms provide 32 and 256 groups. The namespace 260000000 hash split yields 144 training and 144 held-out groups, stratified by study/language; all 288 split IDs match the original. We found no identical plaintext or identical physical deck/read/action key across the split. The corrected 252 external candidate grid contributes 448 packets in 28 cells of 16. Assignment/T0, initial quarantined 252 draws, unrun stages and steps 256/271 outputs were excluded. All ten exact input files match step 260's size and hash, and all four streams match their producer manifests: [input audit](../results/fork_kernel_independent_rebuild_20261029/INPUT_AUDIT.json).

The single bounded L-BFGS-B fit uses 165,888 training opportunities and converges in 16 iterations; the objective is 20355.360390534195. The six coefficient differences from the original have maximum absolute magnitude 6.56e-15; objective difference is 3.64e-12. The split, published convergence fields, all 736 packet observed counts, all 736 packet forecasts including lag-bin sums, five held-out and five training tables, 28 external tables, 36 response-calibration rows, and verdict agree within the predeclared tolerances. The maximum packet-prediction difference is 1.85e-13 and maximum external table difference 1.67e-13. The original fit did not publish optimizer status, evaluation count or gradient, so those fields cannot be compared. All 5,677 nonzero differences are listed with row identities in the ignored `generated/all_differences.json`, pinned in [manifest](../results/fork_kernel_independent_rebuild_20261029/GENERATED_MANIFEST.json); none exceeds tolerance. [Comparison summary](../results/fork_kernel_independent_rebuild_20261029/COMPARISON.json), [all cells](../results/fork_kernel_independent_rebuild_20261029/CELLS.csv), [held-out tables](../results/fork_kernel_independent_rebuild_20261029/HELDOUT.json), [result](../results/fork_kernel_independent_rebuild_20261029/RESULT.json).

All 736 packets, 755,872 characters and 847,872 pair opportunities passed independent inverse-position decoding, forward physical replay, action-permutation/ejection legality, first-divergence correspondence and source-clock comparison. A separate direct scalar oracle checks each packet's probability sums: maximum discrepancy from the vector exporter 6.40e-13. Source-only forecasting takes plaintext clock features and coefficients; ciphertext is used only for training outcomes and subsequent evaluation. The S2 forecast sums probabilities, and E8 is first-eight mass divided by total expected mass; this is a ratio of expectations, not the expectation of a random ratio. Missing/no-fork and zero-total cases are explicit in the implementation. The physical pilot used the first four trial-sorted groups in each study/language stratum: 16 packets, 16,432 characters, maximum independent sum error 8.39e-13. The conservative pilot-based full-runtime forecast included fitting/checks and a 1,200-second closeout reserve.

Preparation exhaustively checked 1,020 short histories, fork, lags 1/4/8/16/32, clipping, zero/no-fork and both agreement branches. The largest analytic versus finite-difference gradient discrepancy was 5.03e-8; direct scalar versus vector likelihood differed by zero in that check. The fixed-seed instrument test used 128 independent-response replicates with 16 varied groups and 16 histories per group, a strong planted first-lag contrast of 0.744, and the prespecified success rule of recovering at least half that contrast. It passed 128/128, one-sided 95% binomial lower bound 0.9769; matched no-effect controls crossed the threshold 0/128. This demonstrates instrument capability for that contrast, not power for the physical source law. The nonidentical synthetic route rejected missing, duplicate, truncated, switched-identity and valid-hash scientifically altered records, and tested a forbidden predictor input, zero totals and changed verdicts; schema-only comparison controls ran before freeze.

## Order and limitations

The historical headline and numerical diagnostic lines were inadvertently exposed before freeze during the authorized ledger/report review. There is no blindness claim. The fit and all 736 total/early-mass forecasts were sealed before this rebuild aggregated external outcomes. The frozen evaluator then failed before aggregation because it incorrectly assumed consecutive cell IDs 0–27; the actual candidate IDs are 0–23 and 26–29. The separately saved post-freeze evaluator amendment enumerates the 28 actual IDs and requires 16 packets each; the model, original forecast file and finalizer were unchanged. The corrected audit was rerun in full. See [freeze](../results/fork_kernel_independent_rebuild_20261029/FREEZE.json), [forecast and output seal](../results/fork_kernel_independent_rebuild_20261029/OUTPUT_SEAL.json), and [amendment](../results/fork_kernel_independent_rebuild_20261029/AMENDMENT.json).

The first seal did **not** include the four lag-bin predictions or fully rebuilt historical-style tables. Those bins were independently reconstructed and sealed after historical numerical outputs had been opened, and the comparison/aggregate construction was completed after that exposure. Consequently this is a successful numerical reconstruction with a material sequencing qualification, not a fully pre-frozen independent validation. Calibration compares response counts and probabilities; the original F and reader-bank diagnostic columns were not independently rebuilt or compared. The saved cohorts and their aggregate results were previously exposed; within-group pairs and the five overlapping held-out summaries are dependent and are not five independent replications. The result does not establish that every fork-relative source law fails.

## Reproduction and dependencies

Start 2026-10-29 19:40:01 UTC; machine awake-time assumption is supplied in the task. Python 3.12, NumPy and SciPy versions and code/input SHA-256 pins are in `FREEZE.json`. One worker and `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1` were used. Synthetic seeds are 27601, 276021 and 276022. All writes are in this task's directory; inputs in the other clones are read-only. With the four authenticated streams present, run the commands below from the repository root; outputs are overwritten only under this task's ignored `generated/` directory. Run the initial frozen `full.py evaluate` to reproduce the documented failed assertion, then the amended evaluator.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/Users/vycdev/eyeloop/venv/bin/python
D=results/fork_kernel_independent_rebuild_20261029
$P -B "$D/rebuild.py" > "$D/generated/prep.json"
$P -B "$D/capability.py" > "$D/generated/capability.json"
$P -B "$D/route_test.py" > "$D/generated/route_test.json"
$P -B "$D/comparison_test.py" > "$D/generated/comparison_test.json"
$P -B "$D/cohorts.py" > "$D/generated/cohorts.json"
$P -B "$D/pilot.py" > "$D/generated/pilot.json"
$P -B "$D/full.py" seal
$P -B "$D/evaluate_repair.py" evaluate
$P -B "$D/derive_bins.py"
$P -B "$D/calibration.py"
$P -B "$D/compare_results.py" > "$D/generated/compare_log.json"
$P -B "$D/receipt.py"
```

The `FREEZE.json` and output seals are historical receipts and should not be regenerated or overwritten in a replay. `receipt.py` regenerates compact derived receipts; preserve the originals when performing a later replay. Numerical libraries or CPU versions may change low-order floating-point results; the predeclared tolerances are coefficient absolute 1e-4, probability/sum/median absolute 1e-5 plus relative 1e-8, and exact counts, split IDs and verdicts.
