#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
p=/Users/vycdev/eyeloop/venv/bin/python
root=results/discriminator_features_independent_redteam_20261029
"$p" "$root/test_detector.py"
"$p" "$root/test_counts.py"
"$p" "$root/test_all_equal.py"
"$p" "$root/test_boundaries.py"
"$p" "$root/test_draft.py"
"$p" "$root/rehearse.py"
