# Step 142 reproduction

Python 3.12.15, OR-Tools 9.15.6755, Node.js; no added package or download. Use the owner's existing venv explicitly: the login shell did not resolve `python`. One single-thread research worker at a time. No script here reads Eye input, step 123 artifacts, scratch, or private answers.

From the repository root:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/differential_crib_solver_20261029/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/differential_crib_solver_20261029/generated/cache"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
/Users/vycdev/eyeloop/venv/bin/python results/differential_crib_solver_20261029/replay_inputs.py
```

This regenerates all four plants and eight matched null inputs in `generated/input_replay/`, checks their exact serialized SHA-256 values against `N11_INPUT_SEALS.json`, and reads no saved planted answers. Seeds are SHA-256-derived Python `random.Random` seeds from namespace 142000000 and the literal stream tags in `model.py`/`run.py`. Plant IDs are 142100000–142100003. Count-only full-size trials are 142000000–142000003; controls use 142010000/142010001 and separate named streams. Preserve historical output/seal files.

To regenerate the count-only full-size synthetic packets, the exact public books/dependencies in `COUNT_INPUT_PINS.json` must be present at their pinned paths, including read-only source paths in lane 1. Then run:

```sh
node --v8-pool-size=1 results/differential_crib_solver_20261029/count_packet.cjs
/Users/vycdev/eyeloop/venv/bin/python results/differential_crib_solver_20261029/counts.py
```

`count_packet.cjs` calls the unchanged step 121 TB3 packet function with TC level 3, m16, c=.015673386. It never opens an Eye mode. It writes the four count packets only under this task's ignored generated directory and records every file read with SHA-256/size. `counts.py` rebuilds all pair counts, independent guaranteed equality edges, Stirling support counts, and Bell partition capacities. Dated stage functions check the original hard deadline; a future run must use a newly authorized clock origin in a copied task, rather than extending this completed run silently.

The original fresh-window sequence was:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/differential_crib_solver_20261029/freeze_controls.py
/Users/vycdev/eyeloop/venv/bin/python results/differential_crib_solver_20261029/run.py controls
/Users/vycdev/eyeloop/venv/bin/python results/differential_crib_solver_20261029/source_controls.py
# Seal source/protocol/control bytes in SOLVER_COMMITMENT.json before generating plants.
/Users/vycdev/eyeloop/venv/bin/python results/differential_crib_solver_20261029/run.py generate --n 11
/Users/vycdev/eyeloop/venv/bin/python results/differential_crib_solver_20261029/run.py run --n 11
/Users/vycdev/eyeloop/venv/bin/python results/differential_crib_solver_20261029/audit.py
node --v8-pool-size=1 results/differential_crib_solver_20261029/verify.cjs
```

The controller refuses to overwrite pilot outputs. It seals every output before loading pilot answers, never passes an answer path to the solver child, and stops after the first failing rung. All first-solution calls have 120 seconds, with 60 seconds for a second projected physical structure only after a solution; the development fully-known check has 30/30 seconds. Branch counts and wall-clock timings can vary with the machine, so deterministic input checks are separate from time-limited solver outcomes.

`audit.py` checks frozen bytes, input/output seals, physical keys, source witnesses, exact small transposition support counts, and explicit post-reveal equivalence families. Those families earn zero recovery credit. `verify.cjs` independently represents a deck as label-to-position states and uses inverse actions, checking supplied synthetic keys and any selected complete witness. `GENERATED_MANIFEST.json` pins ignored bulk outputs; compact receipts and code are committed.
