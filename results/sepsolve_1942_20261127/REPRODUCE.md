# Separator16 practice run

SOURCES.json and STAGE0.json pin the six editions and their packets. The development draw seeds are the `master` fields in the retained D1 and D2 answers. T1–T4 have separate evaluator files with mode 000. The reader receives numeric glyph streams and two separately trained language tables. Rung a also receives the complete key. Rung b also receives the 83-entry space row.

From the repository root on the run Mac, with the retained workspace and Python 3.12 environment:

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/generated/sepsolve_1942/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python scripts/ss1942_inputs.py replay-opened
```

The replay uses the committed 1761 framing and the existing 1902 source recipe. It reconstructs six D packets from their committed public editions and retained seeds, compares the packet and answer digests, and checks 36 unshuffled messages against the native cipher audit hook. The generator is the exact `ra1941_sim.cpp` source at `3811b102d` under the task-local name. Build it with the following command.

```sh
clang++ -std=c++17 -O3 scripts/ss1942_generator.cpp -o generated/sepsolve_1942/bin/ss1942-generator
```

PILOT_SETTINGS.json pins the reader binary and source, language-model tables, compiler switches, search seed, CPU allowance and grading. Run `python scripts/ss1942_run.py pilot` for a fresh development replay in a separate checkout with a fresh copy of the retained workspace and a fresh awake clock. It rebuilds the reader, retrains using the pinned Gutenberg editions 1400 and 11940, then compares each selected output with the independent physical checker. CPU-capped work counts can vary between runs. The archived output hashes identify the decisions from this Mac run.

The held-out commands require a passing development stage, a freeze on origin main and a complete decision seal pushed before grading.
