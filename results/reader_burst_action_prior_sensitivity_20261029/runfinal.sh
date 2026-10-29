#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
exec /Users/vycdev/eyeloop/venv/bin/python results/reader_burst_action_prior_sensitivity_20261029/finalize.py "$@"
