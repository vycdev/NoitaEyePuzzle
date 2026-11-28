# Reproducing the practice run

The freeze pins the copied practice ciphertexts, crib patterns, detector source, calibration packets and four unused seeds from step 1969. It also pins the public books and synthetic control inputs used by the subsequent stages. The two archived intake replays are identified by SHA-256 in `STAGE0_REPLAY.json`. The 36-character replay uses the archived English witness with an independent forward and reverse check. The two-window core was replayed under the frozen v3 formula.

The controller used Python 3.12 in the research virtual environment on Apple Silicon. The invocation order was `initialize <start UTC>`, `intake`, `oracle`, `validate`, `freeze`, then `experiment` after pushing the freeze commit. The named actions are in `scripts/jw1972_run.py`. Preserve the committed receipts when reproducing a stage and use a fresh `generated/` subdirectory for the replay.

A pilot input is synthesized from `PILOT_CIPHERTEXT.json` and the requested row of `PILOT_PATTERNS.json` under `results/windowjoin_1969_20261128/`. The packet contains `n=83`, `width=16`, `reader_count=27`, `ciphertext`, `pattern` and `windows`. For the oracle use `planted_windows`. For detected pilots use the matching `detected` list in that run's `STAGE1.json`, which the controller independently recovers using the pinned detector. The worker output contains the first independently replayed key and a journal of distinct plaintext-class hashes when a key is found.

To replay a saved packet in isolation, put its `input.json` in a new directory under this step's ignored `generated/`. Copy the pinned guard executable and VM library into that directory, or rebuild them from the frozen source paths below. Run from the repository root.

```sh
job=results/softwindow_1972_20261128/generated/replay-one
python_bin=/Users/vycdev/eyeloop/venv/bin/python
export TMPDIR="$PWD/$job"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
clang -O2 scripts/jl1966_limit.c -o "$job/limit"
clang -O2 -dynamiclib -DSH1723_LIBRARY scripts/sh1723_limit.c -o "$job/mf1956_vm.dylib"
"$job/limit" 5368709120 900 "$python_bin" -B scripts/jw1972_worker.py "$job" solve "$job/input.json" enumerate
```

For the hard oracle use the same guard and replace the worker and trailing arguments with `scripts/wj1969_worker.py "$job" solve "$job/input.json" first`. The capped runs can differ in their last sampled conflict count and accounted CPU time.
