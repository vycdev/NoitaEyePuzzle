# Reproduce the completed framing control

Only Stage0 ran. Its required full-grid positive control is impossible; the
explicit stop rule prevented every later research stage. No package install,
network source, Eye-symbol input or historical generated data is needed.

Run from the repository root, choosing a new output directory under this
task's ignored generated directory:

```sh
env TMPDIR="$PWD/results/k0_unicity_v2_a3_20261030/generated/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_unicity_v2_a3_20261030/stage0.py results/k0_unicity_v2_a3_20261030/generated/NEW_TAG
```

The script exclusively creates its output directory and runs one process,
with no helper workers. It reads just the exact step388 framing/scalar receipt
and the N5 curve for unchanged reuse. Python standard-library random.Random
uses seeds 402000004 and 402000005 for 32 plants each. The exhaustive census
and action witnesses use no randomness. Plant payloads are generated and
hashed locally; only the generated manifest is committed, not bulk texts.
Independent forward and inverse representations are compared for every
plant and every legal fork assignment. There is no blinding or unknown-key
recovery claim.

The recorded replay is generated/replay. closeout.py compares it with
generated/original and exports exclusive-create compact receipts. It is a
one-time receipt builder and must not be rerun over existing compact files.

The anchored UTC start is for this run only. A future reproduction after
its original deadline must replace START in a task-local copy to its own UTC
start; the exact scientific census, seed hashes and reused curve must agree.
Clock fields and compute time are the only framing-receipt fields excluded
from the recorded original/replay equality check.
