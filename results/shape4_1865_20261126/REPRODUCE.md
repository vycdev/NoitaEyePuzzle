# Reproduce step 1865

The [freeze](FREEZE.json) pins the fixed rules, matcher, inputs and protocol.
Shape IDs index seven destination offsets in source order −3 to +3. The
[four source receipts](PILOT.json) identify the pinned public prose downloads
and slices. The main control draws and their seeds are in [Stage 2](STAGE2.json).

The native matcher builds with Apple clang. The driver uses the Mac's Python
3.12 environment and writes checkpoints exclusively. To replay the short
filter in an isolated checkout, copy the archived stage-zero pins, update
the start UTC and Mac uptime in the copy of `STAGE0.json`, and run `stage1`
with fresh output paths for the stage-one receipts. Compare the catalogue
and decision counts with the archive.

```sh
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/results/shape4_1865_20261126/generated"
export XDG_CACHE_HOME="$TMPDIR" CLANG_MODULE_CACHE_PATH="$TMPDIR"
mkdir -p "$TMPDIR"
~/eyeloop/venv/bin/python scripts/s41865_run.py stage1
```

The main archived power run used the shipped freeze. The `stage2` entry
point checks the frozen receipts against origin before drawing controls.
Seeds derive from `SHAPE4-1865-v1` with disjoint pilot and main labels. The
three power JSONL files contain one line per tested shape. In each cell the
three entries are proven rejections, proven accepts and caps. A cell ends
as soon as the frozen result is decided, so its counts may sum to fewer than
ten. The true-plant hash chains twenty ciphertext digests in English-then-Finnish
case order. The final Eye checkpoint records an empty eligibility set.
