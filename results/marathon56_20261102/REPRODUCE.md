# Reproduce step 913

Run from the repository root on macOS, with clang++ and the supplied Python 3.12
environment (scipy is required for exact intervals). No package installation,
network fetch, login, Node key batch or other clone's ignored input is needed.

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
mkdir -p results/marathon56_20261102/generated/tmp
mkdir -p results/marathon56_20261102/generated/cache
python -B results/marathon56_20261102/runtime913.py
python -B results/marathon56_20261102/control913.py
python -B results/marathon56_20261102/recount913.py
python -B results/marathon56_20261102/close913.py
```

The historical start time is intentionally fixed and the control refuses to
overwrite an existing generated/control directory. For a later reproduction,
copy this task directory into a fresh checkout at the same relative path,
retain the frozen scientific files and exact seed namespaces, change only
runtime913.START to that reproduction's actual UTC start, and regenerate its
ignored generated outputs. Preserve the committed receipts; do not overwrite
another task's outputs. The seed tags and algorithm, not the clock, define the
packets. Closeout requires the independently verified FAILED_CONTROL result and
does not start proposals, pilots or main cells.

The first shell call found no bare `python` on the inherited login PATH; no
scientific code ran in that failed call. All actual Python commands used
/Users/vycdev/eyeloop/venv/bin/python explicitly. No environment setting outside
the own process was changed. Compiled shared libraries, packet/key/plaintext
bulk, temp and cache files remain under this step's ignored generated/ area.
GENERATED_MANIFEST.json pins every generated file by size and SHA256.

The copied common901 module retains its historical empty-ledger 60-second
display fallback. The first CLOCK build-before row therefore says 60 seconds;
subsequent rows use the actual stage ledger. FINAL.json additionally charges
**all elapsed awake time** as a conservative numerical upper bound, covering
startup and any unmetered import overhead. No helper remains after the commands.

Recount rebuilds summary tables and the final label from every saved row. On
both parent/null cells it independently recounts the first 128 packet indices,
plus all CMm5 positives, using Python 24-tuple source-window indexing, union-find,
direct lag loops, sliding bijective ciphertext intervals and canonical symbol
patterns. CMm5 algebra/closures/predicate replay uses the unchanged frozen code;
its ciphertext passages are reconstructed independently. Re-encryption and the
separate frozen inverse-location decoder check every selected body's key.

Housekeeping, after staging only the three owned paths:

```sh
python scripts/check_artifact_budget.py
git diff --cached --check
git commit -m "Step 913: stop rival-machine screen at ciphertext control failure"
git push origin main
```

If origin advances, use git pull --rebase followed by git push origin main.
No research-map build is run in this side lane.
