# Independent recount and provenance reproduction

These commands read only the specified step 532 synthetic files and the exact 50-file closure listed in its bulk manifest. They write an empty owned directory; no historical writer is run. Use one numerical thread and run each command sequentially from the repository root:

```sh
TASK_DIR=results/repeat_estimator_power_provenance_independent_audit_20261030
mkdir -p "$TASK_DIR/generated/reproduction2/generated"
cp "$TASK_DIR"/{audit.cjs,audit_module.cjs,provenance.cjs,regenerate.cjs,controls_plus.cjs,scientific.py,window_compare.cjs,prepare_closure.py} "$TASK_DIR/generated/reproduction2/"
/Users/vycdev/eyeloop/venv/bin/python "$TASK_DIR/generated/reproduction2/prepare_closure.py"
node --single-threaded --v8-pool-size=1 "$TASK_DIR/generated/reproduction2/audit.cjs" controls
node --single-threaded --v8-pool-size=1 "$TASK_DIR/generated/reproduction2/controls_plus.cjs"
node --single-threaded --v8-pool-size=1 "$TASK_DIR/generated/reproduction2/audit.cjs" census
NOITA_DATA_ROOT="$PWD/$TASK_DIR/generated/reproduction2/generated/closure" node --single-threaded --v8-pool-size=1 "$TASK_DIR/generated/reproduction2/provenance.cjs"
NOITA_DATA_ROOT="$PWD/$TASK_DIR/generated/reproduction2/generated/closure" EDIT_NAMESPACE=489000000 node --single-threaded --v8-pool-size=1 "$TASK_DIR/generated/reproduction2/regenerate.cjs"
/Users/vycdev/eyeloop/venv/bin/python "$TASK_DIR/generated/reproduction2/scientific.py"
node --single-threaded --v8-pool-size=1 "$TASK_DIR/generated/reproduction2/window_compare.cjs"
cmp "$TASK_DIR/generated/scientific.json" "$TASK_DIR/generated/reproduction2/generated/scientific.json"
cmp "$TASK_DIR/generated/provenance.json" "$TASK_DIR/generated/reproduction2/generated/provenance.json"
cmp "$TASK_DIR/generated/window_comparison.json" "$TASK_DIR/generated/reproduction2/generated/window_comparison.json"
```

The output tree and all actual bytes are checked in REBUILD_COMPLETE.json; the timing-bearing pilot is excluded from deterministic comparison. The producer detected array and tables were read only after the original numerical seal, but the original correction-helper inspection occurred before that seal. The extended controls and ancestry code were added after exposure, and cannot restore pre-pilot blinding. The historical scientific stop is unchanged.
