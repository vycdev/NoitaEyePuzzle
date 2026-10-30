# Reproduction

Run from repository root, with the named lane4 protocol and committed 506 artifacts available. Set one numerical thread throughout. `run_continuation.py rebuild` builds its output in a separate owned directory; remove only that task-owned directory first to reproduce the empty-storage check.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 results/protected_image_quotient_independent_audit_20261030/producer_consumer.py
python3 results/protected_image_quotient_independent_audit_20261030/run_continuation.py rebuild
export AUDIT_CENSUS_DIR=results/protected_image_quotient_independent_audit_20261030/generated/continuation_rebuild
export AUDIT_OUTPUT_DIR=results/protected_image_quotient_independent_audit_20261030/generated/rebuild_reports
mkdir -p "$AUDIT_OUTPUT_DIR"
python3 results/protected_image_quotient_independent_audit_20261030/semantic_controls.py
python3 results/protected_image_quotient_independent_audit_20261030/compare.py
python3 results/protected_image_quotient_independent_audit_20261030/render.py
```

Compare `CENSUS.json` and `PROJECTIONS.json` with `generated/continuation_census/`, and the three report files with the task result directory. Reproduction appends clock entries and may overwrite the task-owned reconstruction receipt. It cannot reverse the original pilot exposure.
