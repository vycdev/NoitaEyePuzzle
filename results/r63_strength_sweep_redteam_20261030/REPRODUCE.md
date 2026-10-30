# Exact reproduction

Run from the repository root in a clean checkout with this task's ignored `generated/` directory absent, the named lane-10 step 651 inputs and lane-1 step 632 physical inputs present. The manifests authenticate all copied inputs. For a later run, change only `START` in an owned copy of `runner678.py` to the new UTC Unix start and keep the same cap, reserve, other code, frozen IDs and thresholds. The original start is 1793359594. No Eye data is needed. Use only one worker and one numerical thread.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export STEP678_DIR="$PWD/results/r63_strength_sweep_redteam_20261030"
export TMPDIR="$STEP678_DIR/generated" XDG_CACHE_HOME="$STEP678_DIR/generated"
export EDIT_NAMESPACE=651000000 NOITA_DATA_ROOT="$STEP678_DIR/generated/closure/generated/public"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/precheck678.py"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/auth_closure678.py"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/prepare678.py"
node --single-threaded --v8-pool-size=1 "$STEP678_DIR/generated/closure/produce651.cjs" "$STEP678_DIR/generated/control/jobs.json" "$STEP678_DIR/generated/control/packets.jsonl" "$(( $(date +%s) + 10000 ))"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/controls678.py"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/counter_controls678.py"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/discovery_controls678.py"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/compare_controls678.py"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/consumer_controls678.py"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/full_controls678.py"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/stage678.py" pilot
```

Continue only if the controls and `PILOT_GATE.json` pass and its doubled forecast plus reserve fits. The runner checks the original elapsed-time limit; no partial main is authorized. Regenerated destinations are created empty and must not already exist.

```sh
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/stage678.py" main
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/reconcile678.py"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/language_pairs678.py"
/Users/vycdev/eyeloop/venv/bin/python "$STEP678_DIR/reconcile_language678.py"
```

`stage678.py` invokes the authenticated 651 factory and canonical detector solely for fresh seed replay, and a shared source generator for the baseline. Its own Python codec, counters, graph, discovery, report and reconciliation use no 651 reducer or reporting imports. The source audit independently verifies and applies all edit coordinates. Times and absolute path-dependent I/O receipts vary by machine; packet, row, numerical and rendering comparisons are deterministic. `GENERATED_MANIFEST678.json` authenticates the ignored bulk files from this run. The first pilot's duplicate-contrast discrepancy and the fixed rerun are described in `PILOT_ATTEMPT1.json`; the first attempted controls remain in the earlier receipts.
