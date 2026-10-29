# Reproduce in an empty owned generated destination

The exact pinned public books must exist at the two paths listed in ALLOWLIST.md/339 DEPENDENCIES; their SHA-256 values are in the scientific report's earlier precheck and 339 dependency manifest. The following uses one worker and numerical pools of one. It regenerates the already-exposed samples; it does not make them fresh or repair the documented barrier-order deviation.

```sh
D=results/reader_burst_action_prior_sensitivity_20261029
mkdir -p "$D/generated"
git show 8b158e2e:results/reader_bursts_independent_redteam_20261029/engine.cjs > "$D/generated/reference_wrong.cjs"
git show 8b158e2e:results/reader_bursts_independent_redteam_20261029/engine_corrected.cjs > "$D/generated/reference_core.cjs"
node "$D/factory_check.cjs"
node "$D/precheck.cjs"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/fixtures.py"
node "$D/mutation.cjs"
node "$D/export.cjs" "$D/generated/fixture.jsonl" 352000000 64
node "$D/validate.cjs" "$D/generated/fixture.jsonl"
OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/calibration.py"
"$D/runfinal.sh" "$D/generated/calibration_shift.jsonl" "$D/generated/calibration_shift_out"
"$D/runfinal.sh" "$D/generated/calibration_self.jsonl" "$D/generated/calibration_self_out"
OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/disk_fixture.py"
"$D/runfinal.sh" "$D/generated/disk_fixture.jsonl" "$D/generated/disk_fixture_out"
node "$D/export.cjs" "$D/generated/pilot.jsonl" 352010000 128
node "$D/validate.cjs" "$D/generated/pilot.jsonl"
"$D/runfinal.sh" "$D/generated/pilot.jsonl" "$D/generated/pilot_out"
node "$D/export.cjs" "$D/generated/main.jsonl" 352100000 2000
node "$D/validate.cjs" "$D/generated/main.jsonl"
"$D/runfinal.sh" "$D/generated/main.jsonl" "$D/generated/main_out"
/Users/vycdev/eyeloop/venv/bin/python "$D/report.py" "$D/generated/main_out/TABLES.json" "$D/generated/main_out/REPORT.md"
cmp "$D/generated/main_out/TABLES.json" "$D/TABLES.json"
cmp "$D/generated/main_out/CASE_TABLE.csv" "$D/CASE_TABLE.csv"
cmp "$D/generated/main_out/REPORT.md" "$D/EVENT_REPORT.md"
```

Export opens data files exclusively; choose an empty destination or move old owned generated files aside before replay. The output tables are deterministic given the pinned Node, NumPy/SciPy, code and input books. Versions from this run are recorded in ENVIRONMENT.json. The temporary guard is applied to a copy of the deck; per-tick independent validation uses inverse face locations and reconstructs the transition.
