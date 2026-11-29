# Reproduce step 2095

The run used macOS arm64, Apple clang 21.0.0 and Python 3.12 with the repository's practice dependencies. It used one native worker. [Input manifest](INPUTS.json) pins the exact files copied read-only from lane 1. The twenty inputs for the opened pilot come from the sixteen step 2084 ceiling packets and four controls constructed by `rf2095_pilot.py`. The solver gets the physical deck, advance, supplied mover sites and nine synthetic glyph bodies. The evaluator checks named text and exact re-encryption after recording the outputs.

Use a separate copy with an empty step 2095 result directory, and keep the step 2084 and 2077 assets in the sibling `NoitaEyePuzzle` clone. Keep the original receipts. Set the fresh clock in the repeat copy before invoking the controllers.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
PYTHONPATH=scripts python -B - <<'PY'
from rf2095_run import HARD_CAP, OUT, awake, free_disk, utc, write

now = utc()
write(OUT / "START.json", {
    "utc": now,
    "clock_anchor_utc": now,
    "start_awake_s": awake(),
    "limit_awake_s": HARD_CAP,
    "closeout_reserve_s": 150,
    "workers": 1,
    "initial_free_bytes": free_disk(),
})
PY
python -B scripts/rf2095_run.py intake
python -B scripts/rf2095_diagnose.py
python -B scripts/rf2095_build.py
```

Continue through each passing stage only. A passing opened pilot permits `python -B scripts/rf2095_pilot.py fresh`. The fresh controller draws from the frozen seed namespace and checks the fresh bar and awake time before launching the optional race. It draws no owner-gate cases.

The known-key and truth-only audits are packet modes 3 and 4. Mode 5 runs the supplied-site ceiling or pilot. Mode 6 uses the unchanged step 2084 race with the space site supplied to the reader. The opening screen and CPU-clocked epochs can change execution order across timed runs. Replace an expired absolute awake deadline in a copied retained packet header before replay.
