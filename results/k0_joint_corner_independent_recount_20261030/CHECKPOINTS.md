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

## Explicit continuation after incomplete checkpoint

- User directed completion of missing controls and remaining stages under frozen scientific rules. Started 01:42:48 UTC, still within original measured-awake cap from 01:40:11; original failed ordering is retained, not regraded.
- Added `audit_route.py` only as supplementary comparison and validation code; original frozen `recount.py`, `compare.py`, protocol, event, selector, inputs, and resampling remain byte-identical to FREEZE.json. Supplementary controls and supplementary code hash were sealed before main.
- Commands, with original thread and cache settings, from this results directory:
  - `/Users/vycdev/eyeloop/venv/bin/python audit_route.py controls`
  - `/Users/vycdev/eyeloop/venv/bin/python recount.py main`
  - `/Users/vycdev/eyeloop/venv/bin/python audit_route.py main`
  - `/Users/vycdev/eyeloop/venv/bin/python compare.py main > generated/main_comparison_stdout.json`
  - `/Users/vycdev/eyeloop/venv/bin/python recount.py rebuild`
  - `/Users/vycdev/eyeloop/venv/bin/python audit_route.py rebuild`
  - `/Users/vycdev/eyeloop/venv/bin/python compare.py rebuild > generated/rebuild_comparison_stdout.json`
- At 01:43:33 UTC main started after sealed controls and doubled forecast 2,447.32 seconds versus 10,597.57 remaining. Own pilot and main measurement seals preceded producer score access. At 01:43:44 reconstruction began with reauthentication into an empty owned directory; deterministic products compared equal. At 01:44:10 independent file and score-manifest checks completed. No power, process or environment changes.
- Delivery exception: two transient report-assembly files were inadvertently written under `/private/tmp` rather than the required repository generated directory; both were deleted immediately after assembly. No scientific input or other clone was written there.
