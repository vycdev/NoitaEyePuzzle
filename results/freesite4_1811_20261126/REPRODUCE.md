# Reproducing step 1811

Use the Mac Python 3.12 environment with NumPy and PySAT, and materialize the historical files pinned in Stage 0 and in steps 1795, 1805 and 1808. Use a clean checkout and fresh ignored and receipt directories for a new run. Preserve the committed artifacts. In a clean replay checkout, initialize the replay clock before launching any case.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
mkdir -p generated/freesite4_1811 results/freesite4_1811_20261126
python -B - <<'PY'
import datetime, json, pathlib, shutil, time
p = pathlib.Path('generated/freesite4_1811/start.json')
with p.open('x') as stream:
    json.dump(dict(utc=datetime.datetime.now(datetime.UTC).isoformat(),
                   awake=time.clock_gettime(time.CLOCK_UPTIME_RAW),
                   free=shutil.disk_usage('.').free), stream)
PY
python -B scripts/fs1811_run.py 0
python -B scripts/fs1811_run.py 1
python -B scripts/fs1811_run.py 2
```

The rule files should be present. Start with empty run receipts and scratch worker outputs. The runner checks its awake deadline and free disk before each launch. It copies the frozen step 1808 assets and uses the unchanged step 1805 worker for the controls. Stage 1 runs the existing three-start proposal checkpoint on both corrected banks. Stage 2 takes only the corrected-site menus and baseline and re-proposed move hints. The worker writes a terminal snapshot before the controller reads the synthetic evaluator, independently certifies any key and reranks under the selected rows. A capped run retains the lowest-contradiction prefix it saw and may be timing sensitive.

The kept files and native binary digests are in [RETENTION.json](RETENTION.json). The stage clocks and the pre-evaluator decisions are separate receipts. The observed gate stops after Stage 2.
