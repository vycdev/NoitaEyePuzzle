# Reproduce COPYRUNG

Use Apple Clang and Python 3.12 with NumPy. The required local historical assets, revealed development control and geometry are pinned in [STAGE0](STAGE0.json). The four captured public book bodies are pinned in [PROTOCOL](PROTOCOL.json). The body paths and hashes refer to the same prose captures used by step 1279. Use a separate checkout with those exact assets if the original run artifacts must remain in place.

Create `generated/cr1413/` and write a new task clock for the replay. The experiment uses macOS `CLOCK_UPTIME_RAW`, a single native worker, and the same four-hour awake limit.

```sh
PY=/Users/vycdev/eyeloop/venv/bin/python
"$PY" -B - <<'PY'
import datetime, json, pathlib, time
out = pathlib.Path('results/copyrung_1413_20261118')
out.mkdir(parents=True, exist_ok=True)
(out / 'START.json').write_text(json.dumps({
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'monotonic': time.clock_gettime(time.CLOCK_UPTIME_RAW),
    'awake_limit_seconds': 14400, 'workers': 1,
}) + '\n')
PY
"$PY" -B -c 'import sys; sys.path.insert(0, "scripts"); import cr1413_common as c; c.setup(); c.stage0()'
"$PY" -B scripts/cr1413_prepare.py
# Commit the fresh replay clock, protocol, input pins and S3 coordinates.
"$PY" -B scripts/cr1413_check.py
# Commit the exact toy and frozen branch-prefix checks.
"$PY" -B scripts/cr1413_run.py pilot
"$PY" -B scripts/cr1413_dispatch.py
"$PY" -B scripts/cr1413_close.py
```

The preparation step rebuilds the tie-aware binary from the verified 1393 source and the task patch. Packet and answer hashes come from the fixed sources and seeds. The native logs, cutoff counts, and progress times depend on available compute. The first 5,000 empty-tie branch records must match the historical digest at equal work. The null recipes are generated before decoding, and the executed rung is chosen by the predeclared plant-return rule.
