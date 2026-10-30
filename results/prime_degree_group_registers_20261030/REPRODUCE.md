# Step511 reproduction

Use the owner venv executable `/Users/vycdev/eyeloop/venv/bin/python`.
Set `PYTHONDONTWRITEBYTECODE=1` and keep TMPDIR/cache within this task's
ignored generated/ directory. All numerical pools are limited to one by
common511.py, CP-SAT has one worker and Node uses --single-threaded.

Preserve this run's compact receipts and historical pins. To regenerate,
copy this task's source files into a new task-local sibling directory with
empty generated/tmp and generated/cache, retaining the same root depth.
Set START in the copied common511.py to the replay UTC start; keep every
scientific seed, key construction and book pin unchanged. Then execute:

```text
python prepare511.py
python laws511.py census
python laws511.py summarize
python monte511.py
python study511.py rehearse
python study511.py pilot
```

Only if PILOT_GATE511.json says PASS:

```text
python study511.py main
python uniform_max511.py
python audit511.py
```

Do not run report511.py in a replay: it writes the original note and the
lane1 pending path. The full public-book fork census is exact; the uniform
transfer uses Python integers/Fractions. No raw Eye input is needed or allowed.
The exact nine book paths and hashes are in BOOKS.json and the historical
475 helper dependency closure is pinned in PIPELINE_INPUT_CLOSURE.json.

EXACT_LAWS reports finite-menu maxima. UNIFORM_GLOBAL_MAXIMUM proves a
source-specific ambient-affine maximum with an all-colliding update key;
it explicitly does not certify complete-natural-path global maxima, global
rise-ratio maxima or attained noncyclic exact-update-generated maxima.
The fixed-key menu is conditional and should not be described as optimizing
over all legal83-label registers.
