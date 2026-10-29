# Verification and regeneration

Python 3.12, NumPy and SciPy; Node runs with `--single-threaded --v8-pool-size=1`. Numerical thread pools are fixed at one in the scripts. The source paths and SHA256/size pins are in INPUT_AUTH.json, MAP_SEAL.json and the 234 INPUT_CLOSURE.json; all runtime reads were audited. These exact paths, including the nine public books, are needed. Generated files are ignored and indexed in GENERATED_MANIFEST.json. Execute from the repository root; preserve the sealed originals.

Verify all source/prediction/output pins, recheck source records and reproduce every probability by a separate conditional-binomial sum:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/s2_containment_power_map_20261029/audit254.py
```

Regenerate the full table to new task-local names and compare with sealed tables:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B -c 'import sys,json; sys.path.insert(0,"results/s2_containment_power_map_20261029"); import engine254 as e; t,b,g=e.make_tables(prefix="REGEN_"); assert t==json.load(open(e.O/"MAP.json")); assert b==json.load(open(e.O/"CATEGORY_BOUNDS.json"))'
```

Regenerate the full 64 packets to a new ignored task-local name and compare every decoded JSON record. Choose a new output name on each repetition; the runner refuses to overwrite packet files. This command never writes into a historical clone.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B -c 'import sys,json,time; sys.path.insert(0,"results/s2_containment_power_map_20261029"); import run254 as r; j=json.load(open(r.G/"sealed_main_jobs.json")); q=r.produce(j,"independent_regen",time.time()+2400); assert q==r.rows(r.G/"main_packets.jsonl"); assert r.finalizer(j,q,r.G/"independent_regen_final.json")=="PASS"'
```

The original run's awake-time clock guard applies to the audit script. For later verification, import `stage254` and replace `stage254.clock` with a no-op before importing `audit254`; this changes only clock writes/guard, not data or checks. Do not rerun the historical 234 or 229 drivers.
