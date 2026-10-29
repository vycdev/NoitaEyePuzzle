# Onset and discordance power map — October 29, 2026

No readable Eye text appeared or was sought. This is a supplied-key synthetic rate and power study; no Eye evaluation, family probability, key bits, recovery credit, or joint-card pass is claimed. Step 240, lane 15, namespace 240000000; one serial worker, numerical pools one. Start 18:19:38 UTC; UTC elapsed conservatively charged as awake on the owner-described never-sleep Mac, three-hour cap. Stage clocks and checkpoints are in [CLOCK.jsonl](../results/onset_discordance_power_map_20261029/CLOCK.jsonl).

## Exact test and power

The four cells are neither, reference-only, candidate-only, both. For discordance D and candidate-only wins W, the inclusive upper-tail numerator is `sum(comb(D,j), j=W..D)` and denominator `2**D`; rejection requires integer numerator ×100 < denominator. Zero discordances yield p=1, and six versus seven favorable discordances yield 1/64 versus 1/128. Conditional floor is 2^-D; unconditional floor is 2^-n. Exact power sums `Bin(n,D; p_refonly+p_candonly) * Pr(Bin(D, p_candonly/(p_refonly+p_candonly)) >= cutoff(D))`, with zero discordance handled separately. The strict cutoff is integer-exact; probability summation uses double precision, clamped at [0,1] for roundoff.

At n=128 the reconstructed TB3-S1 table [29,0,1,2] gives exact power **0.10735**; 229's 184/2000 = 0.092 is a noisy simulation estimate, consistent within four binomial standard errors plus .005. At n304 the exact conditional planning power is 0.839278, reproducing 229's .82-margin calculation. It is a plug-in estimate, not a guaranteed power. Symmetric null exact rejection at n64/128 is .00363/.00591; simulations are .00415/.00708. The strong table [22,0,8,2] has exact power .99855 at n64 and passes the >=.8 stop. Full multinomial enumeration for n<=12, edge cases, and the pilot checks pass. [PILOT_CHECKS.json](../results/onset_discordance_power_map_20261029/PILOT_CHECKS.json).

The table below fixes reference onset 2/32. The three numbers in each range are overlaps 0,1,2; n is searched only in 64..512 in steps of 16. All 435 table/n rows, including the six reconstructed historical tables, have at least 4096 multinomial simulations and agree with exact power within the prespecified four-standard-error-plus-.005 bound. [POWER.csv](../results/onset_discordance_power_map_20261029/POWER.csv) gives all four cells, simulations, floors and exact values.

| Candidate onset | Power at n64, range over overlaps | Power at n128, range | First n >= .8, overlap 0 / 1 / 2 |
|---|---:|---:|---:|
| 6/32 | .279–.703 | .653–.997 | 176 / 128 / 80 |
| 8/32 | .598–.968 | .935–1.000 | 96 / 80 / 64 |
| 10/32 | .835–.999 | .994–1.000 | 64 / 64 / 64 |

Observed paired tables versus TB3-S0 are TB3-S0 [30,0,0,2], DP2-S0 [22,2,8,0], GX-S0 [21,1,9,1], TB3-S1 [29,0,1,2], DP2-S1 and GX-S1 both [21,1,9,1]. First n >=.8 in the grid is respectively NOT_REACHED, 96, 64, 304, 64, 64. Their respective exact n128 powers are 0, .93487, .99945, .10735, .99945, .99945. As a local uncertainty sensitivity, moving a single observation between cells gives n128 power ranges 0–.10735, .53201–.99945, .93487–1, 0–.69453, .93487–1, .93487–1 respectively. These are perturbations, not confidence intervals or guaranteed power. [SUMMARY.json](../results/onset_discordance_power_map_20261029/SUMMARY.json).

## Two independent physical cohorts

The pre-draw pilot table predicts, under an iid plug-in approximation, reference onsets mean 4, central 95% count range 1–8; candidate 16, range 9–23; discordances 20, range 13–27. [PREDICTIONS.json](../results/onset_discordance_power_map_20261029/PREDICTIONS.json) was written before either draw. These ranges omit pilot uncertainty and treat pairs as iid despite fixed 32 EN/32 FI balance; they are descriptive approximations.

| Cohort | Table | Reference / candidate / discordances | Deviations from predicted means |
|---|---|---|---|
| 1 | [42,1,20,1] | 2 / 21 / 21 | -2 / +5 / +1 |
| 2 | [48,2,13,1] | 3 / 14 / 15 | -1 / -2 / -5 |

All six totals fall inside their respective plug-in predictive ranges. Individual 95% Clopper–Pearson intervals for the three proportions are in SUMMARY.json; these also use a binomial approximation and are not simultaneous intervals. TB3 versus DP2 medians: cohort 1 S2 35.5 versus 17.5, b 201.86 versus 159.51, E8 .4161 versus .2247; cohort 2 S2 34 versus 19, b 198.83 versus 155.63, E8 .4444 versus .25. DP2 S2 ranges were 6–44 and 4–49, both below 66. An onset gain alone is not a joint-card pass. These two cohorts check extrapolated rates; they neither measure rejection power nor establish exchangeable discordant signs.

## Provenance and checks

The exact manifest-named 229 packet file has SHA-256 `f4fb699a9d12505996f98f6c992e2e0cecd49c1353d821a540289a30c78bedad`; CASES.csv SHA-256 `ab378370a6700d1ec2c48219788c73be5d2cc91960c93fc66e94f7a2c4c68b2b` matches its tracked blob at commit `b3eb869ae8c9e2fcdddb455c687815d5d345b710`. 384 packet records were reconstructed from saved ciphertexts; integer numerator/denominator comparisons implement b>=110.904, C6>=32.5091324, S2<=66, and defined early1–8/S2<=227/1000. Reconstruction was sealed before reading saved flags: zero flag differences. Rounded CASES floats were never treated as exact counts. [RECONSTRUCTION_CHECK.json](../results/onset_discordance_power_map_20261029/RECONSTRUCTION_CHECK.json) and sealed numerator records preserve the comparison.

Four saved TB3/DP2 pairs replayed exactly; eight separate fresh rehearsal pairs passed. All 256 production packets independently decoded and re-encrypted by the Python scatter implementation and had b/C6/S2 independently recounted; E8 and onset are recounted from integer lag hits. Sixteen packet replays cover eight deterministic paired seeds. Complete paired identities and source/base-key sharing passed; the actual CSV exports were checked for missing and duplicate identities and injected duplicate/missing identities were rejected. No physical/scalar mismatch occurred. [VALIDATION.json](../results/onset_discordance_power_map_20261029/VALIDATION.json) includes SHA-256/size manifests for closed bulk outputs; packets remain ignored. Production worker access logs and the frozen full input closure cover the nine producer-pinned public books and allowed synthetic provider files. No step 236, 238 or 239 output was consumed.

An initial grid pass halted before output or physical draws because floating-point power rounded slightly above one, making the simulation tolerance's square root invalid. The first protocol and code are retained as PROTOCOL_v1.json and study_v1.py. The revised code clamps this rounding at [0,1], and was frozen with its closure before the successful map and any physical draw; no physical study was repaired or resealed. The pilot's expected 9.2% and the exact 10.7% are explicitly different quantities. [PROTOCOL.json](../results/onset_discordance_power_map_20261029/PROTOCOL.json) and protocol.sha256 record the revised freeze; sensitivity/export summarization was added afterward and is descriptive.

To regenerate in a new ignored location, copy `study.py`, `worker.cjs`, `physical.py`, `physical214.py` into a new directory under this task's `generated/`, create its `generated/tmp` and `generated/cache`, update the copied `START` to the new UTC start, and run `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python <new-directory>/study.py`. It uses `NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle`, exact pinned providers and new task-local destinations; never overwrite these original packets. Run `summarize.py` against the generated receipts to reproduce the descriptive sensitivity and CSV checks. The pre-draw forecast reserved up to 7000 seconds for serial generation; the successful validation checkpoint was at 317.4 charged seconds. No game, private fixture, historical answer, external contact or system setting was accessed or changed.
