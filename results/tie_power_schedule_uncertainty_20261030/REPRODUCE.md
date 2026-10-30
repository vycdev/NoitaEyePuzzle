# Reproduction

Run from the repository root with Python 3.12, NumPy and SciPy installed. The script sets all numerical-library thread limits to one before imports. The N7 observations and all model assumptions were fixed in the task specification and code before main generation; see the accompanying note for the posterior, strict threshold, formulas, controls, and the pilot timing deviation. Python RNG is NumPy `default_rng` (PCG64). Schedule seeds are 578010000 through 578010255; pilot 578001000 through 578001007; pilot simulation 578000000; validation seeds 578100000 + 1000*schedule-index + n with schedule indices fresh=0, all-two=1, all-three=2, alternating=3 and n=40,90,561. Each beta cohort samples one common probability. Null simulation samples independent grouped binomials with success probabilities 1/2 and 1/3. No draws are retained; seeds and exact settings reproduce them.

```sh
/Users/vycdev/eyeloop/venv/bin/python results/tie_power_schedule_uncertainty_20261030/projection.py controls
/Users/vycdev/eyeloop/venv/bin/python results/tie_power_schedule_uncertainty_20261030/projection.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/tie_power_schedule_uncertainty_20261030/projection.py main
rm -rf results/tie_power_schedule_uncertainty_20261030/generated/rebuild
/Users/vycdev/eyeloop/venv/bin/python results/tie_power_schedule_uncertainty_20261030/projection.py rebuild
```

Main extracts only POS material flags, widths and win indicators from the completed 549 `RECORDS.json`, creates the saved schedules and canonical main files, writes compact summaries and validates simulations. Rebuild uses saved schedules and the frozen code without reading the records. `REBUILD.json` reports byte identity for the two canonical tables. Timestamped checkpoints and measured runtimes are expected to vary; floating point output is pinned to the original local Python/SciPy environment, not promised byte-identical across versions. `GENERATED_MANIFEST.json` records the original generated files. Rerunning commands appends checkpoint entries.
