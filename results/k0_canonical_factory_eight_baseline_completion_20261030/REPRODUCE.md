# Reproduce the frozen audit

From this repository root, on the owner-described Mac with Python 3.12 and Node available, choose a new nonexistent name such as `replay_2`. The exact read-only historical book, specification and selected-carrier paths and SHA256 pins are in CONTRACT.json and SOURCE_MANIFEST.json. The replay verifies the frozen code, generates and seals each group before selecting its corresponding NAT rows, and stops on the first mismatch. It reads no other arm or null. It writes only the new ignored directory. Its clock starts anew for this reproduction; the original run's recorded deadline and receipts are unchanged.

```sh
mkdir -p results/k0_canonical_factory_eight_baseline_completion_20261030/generated/replay_2/generated
cp results/k0_canonical_factory_eight_baseline_completion_20261030/{factory.py,face_location.py,measurement.py,pipeline.py,comparator.py,selector.py,audit.py,shared_detector.cjs,detector_source.cjs,counters.py,graph.py,CONTRACT.json,development.py,supplement.py,instruments.py,rehearsal.py,FREEZE.json} results/k0_canonical_factory_eight_baseline_completion_20261030/generated/replay_2/
env PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 TMPDIR="$PWD/results/k0_canonical_factory_eight_baseline_completion_20261030/generated" /Users/vycdev/eyeloop/venv/bin/python -c 'import sys,datetime; sys.path.insert(0,"results/k0_canonical_factory_eight_baseline_completion_20261030/generated/replay_2"); import pipeline; pipeline.START=datetime.datetime.now(datetime.timezone.utc); import audit; audit.run()'
```

Compare `PILOT_COMPARISON.json`, `REMAINING_COMPARISON.json`, `SUMMARY_COMPARISON.json`, `REBUILD_COMPARISON.json`, and `generated/rebuild/report.md` against their corresponding originals; forecast and clock values are timing-dependent. This command was independently exercised in `generated/replay`; the replay is included in the generated inventory. The 410 frozen old controller is never invoked, and 410's discrepancy is not regraded.
