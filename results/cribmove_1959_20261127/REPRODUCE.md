# Step 1959 reproduction

Use the macOS Python 3.12 environment in `~/eyeloop/venv`, the `python-sat` version recorded in the protocol, and Apple Clang. The controller keeps two single-threaded solver workers at most. Its launcher sets hard private address-space and CPU limits before exec. The worker CPU cap includes construction and search. The wall deadline uses macOS `CLOCK_UPTIME_RAW`.

The intake verifies the four synthetic answers and all 16 plant/control packets against the immutable step-1956 manifest. It rebuilds the native guard and replays the archived Python model from `2dbc73090` on EN1 and FI1. Use the exact named generated files in that manifest. The predecessor's reproduction instructions regenerate those files if needed. The fresh generator uses the four pinned Gutenberg editions, the lengths and opening tree from the framing metadata, and the `FRESH_SEEDS.json` draw. The solver receives each packet's glyphs, labelled sites and opening prefix. The rest of the planted answer stays in evaluator storage, and fresh witness hashes are recorded before character scoring.

The original execution sequence was

```sh
~/eyeloop/venv/bin/python -B scripts/cm1959_intake.py
~/eyeloop/venv/bin/python -B scripts/cm1959_run.py validate
~/eyeloop/venv/bin/python -B scripts/cm1959_run.py freeze
# Commit and push the protocol and validated source.
~/eyeloop/venv/bin/python -B scripts/cm1959_run.py draw
# Commit and push the single post-freeze seed draw.
~/eyeloop/venv/bin/python -B scripts/cm1959_run.py experiment
```

To replay the selected English case in a new ignored directory, regenerate its solver input directly and verify the historical digest before running it. This bypasses the original run's expired awake clock and preserves its receipts.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PYCODE'
from cm1959_intake import OUT, WORK, paths
from cm1959_run import FREEZE, make_case, run_batch, spec
from ft1578_runtime import ROOT, awake, environment, read, verify
import mf1956_run

environment(WORK)
paths()
if not mf1956_run.LAUNCHER.exists() or not (WORK / "mf1956_vm.dylib").exists():
    mf1956_run.compile_guard()
k = read(OUT / "LADDER_DECISION.json")["k"]
packet = make_case(WORK / "rerun" / "EN1", "EN1", "plant", k)
original = str((WORK / f"K{k:02}" / "EN1-plant" / "input.json").relative_to(ROOT))
verify(read(FREEZE)["practice_inputs"][original], packet)
print(run_batch([spec("EN1", packet, "first")], awake() + 900))
PYCODE
```

For the fresh cohort, call `cm1959_fresh.generate(read(FREEZE), read(SEEDS)["seeds"], WORK / "rerun-fresh", k)` and compare each input with `FRESH_DRAWS.json` before replay. The tracked receipts contain the input and witness hashes. The replay-class search blocks the named plaintext of the first witness. Its exhaustion proves there is one named replay class.
