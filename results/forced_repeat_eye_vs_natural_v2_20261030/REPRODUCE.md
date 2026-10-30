# Step 532 reproduction and scope

The binding verdict is ESTIMATOR_INSENSITIVE. Do not execute any Stage 2–5 scientific stage or open the Eye cache on this stopped run. This direction does not repair or overwrite step 524.

Python is `/Users/vycdev/eyeloop/venv/bin/python` (3.12). The numerical environment variables are one. Node uses `--single-threaded --v8-pool-size=1`; its numerical loop is synchronous. No downloads or installations were needed. Only one numerical worker was active at a time. `nice -n 10` was attempted once and denied by the sandbox; the command continued at its existing priority.

`restore.py` restores the exact source/book closure from step 524's allowlisted local files, verifying INPUT_PINS.json. If an ignored source mirror is absent after a fresh checkout, restore the exact named public/source file from the origin recorded in PRIOR_INPUT_PINS.json (including lane 7's exact mirror paths) or regenerate its public Gutenberg source and verify its SHA256. Never write to another clone. CORRECTION_CALIBRATION.json and DOSE_CURVE.json are ignored duplicate input tables, copied from the preserved step 524 paths; their hashes remain in the freeze. They are not new fitted tables and the historical dose curve is not used for this stop.

Original sequence, from repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_repeat_eye_vs_natural_v2_20261030/restore.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_repeat_eye_vs_natural_v2_20261030/pipeline.py detectability
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_repeat_eye_vs_natural_v2_20261030/closeout.py seal
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_repeat_eye_vs_natural_v2_20261030/closeout.py rebuild
```

The detection command uses 128 physical packets: consecutive IDs 532900000–532900031, levels 0/5/10/20, K0, no repeat erasure. The additional zero-dose packets are matched baseline controls for predicting the required natural-source pilot, not the Stage 3 reference. The Stage 1 stop forbids generating that reference or pilot. All five historical serialized fixtures are preserved; the rule for a sixth positive was frozen before these draws but was not executed.

The generation and rebuild commands require their task-owned destinations not to exist. Preserve the current frozen outputs. To audit saved rows without overwriting anything, use the following read-only-input reconstruction in a fresh task-owned ignored directory:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import sys,pathlib
p=pathlib.Path('results/forced_repeat_eye_vs_natural_v2_20261030').resolve()
sys.path.insert(0,str(p))
import pipeline as s, closeout as c
s.verify()
target=p/'generated/new_audit'
rows=s.rebuild_route(p/'generated/detectability_route',target)
d=s.get(p/'DETECTABILITY.json')
assert rows==d['rows'] and c.summary(rows)==d['summary']
assert c.exact_integer_power(rows)==s.get(p/'EXACT_POWER.json')
print('PASS: saved packets -> actual detector -> counters -> corrected rows and exact power')
PY
```

Use a new directory name for another audit. The full generation replay can similarly call `s.generate('new_seed_replay', jobs)` with the saved `generated/detectability/jobs.json`, compare the returned JSON objects against the saved packets, and then use `s.route` in a new directory. This replays the same synthetic draws and cannot release downstream stages. Runtime deadline checks are intentionally tied to the original four-hour run; a later independent replay must set its own local audit deadline without changing any estimator/source/seed setting or regrading this result.

DETECTABILITY.json contains compact per-packet counters, not plaintext. EXACT_POWER.json gives the independent integer bootstrap count and reduced rational probability. The original calculation partitions by the maximum of eight matched zero-dose values; two fourth-degree integer binomial polynomials enforce four English and four Finnish draws. BULK_MANIFEST.json records all ignored synthetic packets, exported arrays, detector outputs and copied input closure. OUTPUT_SEAL.json seals numerical and prose inputs before the empty reconstruction. REBUILD.json certifies Stage 1 only and expressly earns no Stage 2 rehearsal credit. CLOCK.jsonl records the start, Stage 1 checkpoint and closeout/rebuild checks.
