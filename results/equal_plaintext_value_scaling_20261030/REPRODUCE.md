# Step391 reproduction — expected FAILED_CONTROL

Python3.12 and python-sat/Cadical195 are required. There are no external inputs, packages or corpora to fetch. All numerical pools are1 and only one serial solver child runs. The task-local331 and332 source copies are byte-identical to the historical paths pinned in SCOPE.json; historical files are not modified. The exact finite control seeds are391900500..502 and391900600..602, each with K0 and LF4. Failing rehearsal seed391999000 is preserved. The391000000+ main namespace and391800000..001 pilot seeds were never generated.

Preserve the first-pass receipts. Reproduce in a new directory, keeping the failed source unchanged:

```sh
replay_dir=results/equal_plaintext_value_scaling_replay
mkdir -p "$replay_dir/generated/tmp"
cp results/equal_plaintext_value_scaling_20261030/*.py "$replay_dir/"
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/$replay_dir/generated/tmp"
/Users/vycdev/eyeloop/venv/bin/python - "$replay_dir" <<'PY'
import datetime, pathlib, sys
sys.path.insert(0, sys.argv[1])
import study
study.START=datetime.datetime.now(datetime.timezone.utc)
try:
    study.controls()
except RuntimeError as error:
    assert str(error)=='source conditioning exhausted'
    study.dump(study.H/'FAILED_CONTROL.json', {'error':repr(error)})
    print('EXPECTED FAILED_CONTROL')
else:
    raise AssertionError('the preserved failing rehearsal unexpectedly passed')
study.manifest()
PY
```

The driver clock origin is reset only in memory for replay. The first12 physical fibres and132 independently SAT-exhausted class sets should agree exactly; the source-conditioning exception then occurs before capped/UNSAT/report rehearsal branches. A solver timeout caused by host load is an incomplete control, not an exact match. Do not run the driver's pilot or main entry: neither was authorized by a passed gate. `deliver.py` rebuilds only the saved first-pass controls/summary and checks the failed map algebra without solving; it writes the task report at a fixed path and should not be run from a replay copy without adjusting that report destination. All published first-pass sets are exposed controls, not blind main evidence.

CONTROL_COUNTS.json and CONTROL_TABLE.md retain every completed level, with distinct named plaintext counts separate from joint class counts. Empty false sets have infinite log count ratios, never a fabricated finite slope. GENERATED_MANIFEST.json pins the ignored full class sets, source plants, per-fibre seals, tables and first-pass log. The final report records the mandatory early stop and does not extrapolate to the Eye.
