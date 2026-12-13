#!/bin/sh
# Run from the repository root.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/generated/work_W595"
"${PYTHON:-python3}" -B scripts/work/W595/core.py
sh scripts/work/W595/build.sh
"${PYTHON:-python3}" -B -u scripts/work/W595/recheck.py
"${PYTHON:-python3}" -B -u scripts/work/W595/recheck.py additional
W595_CHECK=1 "${PYTHON:-python3}" -B scripts/work/W595/catalog_cover.py
W595_CHECK=1 "${PYTHON:-python3}" -B scripts/work/W595/receipt.py
