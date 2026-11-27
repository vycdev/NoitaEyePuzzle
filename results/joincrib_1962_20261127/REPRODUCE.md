# Reproducing step 1962

Run from the repository root on macOS with the recorded Python, SciPy and
python-sat versions in `~/eyeloop/venv` and Apple Clang. The native launcher sets
the CPU timer and at most 5 GiB private address space before starting each
single-threaded worker. The controller uses macOS `CLOCK_UPTIME_RAW`, supervises
at most two workers and records each worker's CPU use with `wait4`.

The original controller sequence was

```sh
~/eyeloop/venv/bin/python -B scripts/jc1962_intake.py
~/eyeloop/venv/bin/python -B scripts/jc1962_run.py validate-full
~/eyeloop/venv/bin/python -B scripts/jc1962_run.py validate-rest
~/eyeloop/venv/bin/python -B scripts/jc1962_run.py freeze
# Commit and push the frozen build.
~/eyeloop/venv/bin/python -B scripts/jc1962_run.py draw
# Commit and push the one-time seed draw.
~/eyeloop/venv/bin/python -B scripts/jc1962_run.py experiment
```

The clock receipts describe the original time window. For later replays,
regenerate only the desired packets into a new ignored folder. The practice
generator reads the exact named step-1956 packets listed in
[its intake](../movefree_1956_20261127/STAGE0.json). Use that step's documented
recipe to recover copies if needed. Verify regenerated packets against the
matching entries in [the freeze](FREEZE.json). The fresh generator needs the
four pinned public editions, the frozen framing metadata and the one-time seeds.
Generate the four fresh packets only at the selected rung, if there is one.

```python
# Run with PYTHONPATH=scripts and ~/eyeloop/venv/bin/python -B.
import mf1956_run
from ft1578_runtime import awake, read, verify
from jc1962_cases import packet
from jc1962_intake import OUT, WORK, setup
from jc1962_run import batch

setup()
mf1956_run.compile_guard()
plan = read(OUT / "FREEZE.json")
path = packet(WORK / "rerun-48-EN1", "EN1", "plant", 48)
verify(plan["practice_inputs"]["48/EN1/plant"], path)
rows, _ = batch({"EN1": path}, awake() + 1800)
print(rows)
```

For a fresh replay, call `jc1962_fresh.generate` with the frozen plan, the
`seeds` field, a new output folder and the selected rung. Use the packet hashes
in the draw and seal receipts before grading. The solver packets contain
ciphertext, the crib, dimensions and the space site. The evaluator directory
holds the synthetic truth separately. The solver receives only the packet path.
The controller checks each witness with a separate encoder and decoder.
