# Step 414 checkpoints

- Start 2026-10-30 01:40:11 UTC; single worker, numerical thread limits 1, repository-local temporary and cache directory.
- 01:40:21: packet field/stratum discovery; original en/fi 32 each, null en/fi 32 each, Boolean control.
- 01:41:11: development controls completed; later audit found end-to-end coverage incomplete as described in report.
- Freeze: `recount.py freeze`; pinned code, comparison code, inputs, IDs, selector, event, bounds, resampling. Historical pilot began at 01:41:35, outputs sealed before producer score comparison.
- 01:41:44: pilot comparison reviewed; gate failure identified, no enlarged study. Forecast and seal in PILOT.json. Stop verdict INCOMPLETE.
- Exact stage commands, from repository root, with TMPDIR, PYTHONPYCACHEPREFIX under results/k0_joint_corner_independent_recount_20261030/generated/tmp, and OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1:
  - `/Users/vycdev/eyeloop/venv/bin/python results/k0_joint_corner_independent_recount_20261030/recount.py controls`
  - `/Users/vycdev/eyeloop/venv/bin/python results/k0_joint_corner_independent_recount_20261030/recount.py freeze`
  - `/Users/vycdev/eyeloop/venv/bin/python results/k0_joint_corner_independent_recount_20261030/recount.py pilot`
  - `/Users/vycdev/eyeloop/venv/bin/python results/k0_joint_corner_independent_recount_20261030/compare.py pilot`
- Dependencies: Python 3.12.15, NumPy 2.5.4, SciPy 1.18.1, macOS arm64. SciPy beta quantiles serve solely as binomial inversion oracle; NumPy provides medians/quantile cross-checks.
- The script's `main` and `rebuild` modes are implementation drafts, not authorized completion routes after this failed gate. A fresh task must fix and rehearse the whole route before a new pilot.
