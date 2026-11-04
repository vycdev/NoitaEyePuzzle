# Step1006 artifact guide

The report is `notes/TOLERANT_BOUND_20261104.md`. `SOUNDNESS1006.md` states the complete-set proof and its assumptions. `PINS1006.json`, `DEPENDENCY_PINS1006.json`, `CONTROLS1006.json`, `PILOT1006.json`, `LADDER1006.json`, eventual gate/Eye dispositions, `ANATOMY1006.json` and `RECOUNT1006.json` are compact receipts. Native inputs, full output streams, exact keys/texts/corrections, public books, compiled executables, action tables and logs stay in ignored `generated/`, covered at close by `GENERATED_MANIFEST1006.json` and its complete ignored inventory.

Dependencies: Python3.12 standard library plus the existing NumPy; clang++ with C++17. Every numerical call is serial. Each script sets thread-library limits to1 and uses task-local temporary/cache directories. The initial three task-owned Python byte caches were moved intact from `scripts/__pycache__` to `generated/cache/initial_bytecode`; entry scripts now disable bytecode before local imports. Nothing in the game, other processes or other clones is changed.

For exact synthetic reproduction, use the committed sources and frozen book identities, not a new freshness draw. In an empty task-generated directory, run:

```
PYTHONDONTWRITEBYTECODE=1 python scripts/tc1006_stage0.py
PYTHONDONTWRITEBYTECODE=1 python scripts/tc1006_build.py
PYTHONDONTWRITEBYTECODE=1 python scripts/tc1006_restore.py
PYTHONDONTWRITEBYTECODE=1 python scripts/tc1006_controls.py
PYTHONDONTWRITEBYTECODE=1 python scripts/tc1006_campaign.py
PYTHONDONTWRITEBYTECODE=1 python scripts/tc1006_ladder.py
```

The Stage0 historical inputs are the exact paths pinned in PINS1006; the frozen English menu is read-only in lane3, and Finnish menu paths are in MENU_INDEX980. Restore downloads only the16specified public URLs and checks raw and normalized hashes. A fresh call to `tc1006_source.py` is a new reservation, not exact reproduction of SOURCES1006. Seeds, source windows, error positions and physical keys are preserved in the ignored answer seals. Call names are append-only, so the commands require empty generated call storage; this does not authorize deleting historical artifacts.

Fresh gate plants must only be generated after the gate and Eye protocol are frozen and pushed; `tc1006_gate.py gate` checks the pushed-freeze receipt. A failed gate is never retried. `tc1006_eye.py` checks that gate and allows exactly one recorded published-packet read and one menu sweep per admitted alphabet. The reproduction list intentionally ends before any gate or Eye run: it gives no authorization for another actual-input campaign.

At close, `tc1006_anatomy.py` is diagnostic only and changes no solver or grade; `tc1006_recount.py` independently parses every native packet and physically rebuilds every witness, including separately rejected development/fault outputs. The source, call, seal, witness and bulk manifests distinguish complete emptiness from caps. A finite menu result or a cap does not exclude the puzzle family.

Later synthetic replay must reset only the task-clock origin in a separate checkout with empty generated call storage. For example: `PYTHONDONTWRITEBYTECODE=1 python -c "import sys,runpy,datetime;sys.path.insert(0,'scripts');import tc1006_common as c;c.START=datetime.datetime.now(datetime.timezone.utc);runpy.run_path('scripts/tc1006_controls.py',run_name='__main__')"`. This changes no model, seed, per-call cap or success rule, and authorizes no gate or Eye repeat. Development-failure streams are preserved history; the repaired engine does not recreate its former binding bug.
