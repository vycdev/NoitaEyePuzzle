# Preparation reproduction

Run from repository root with one worker and `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1`.

`/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_saved_lag_census_20261029/inventory.py` authenticates original job/stream hashes and recreates the inventory. It reads only packet identity metadata from those streams; it does not run historical writers. The frozen original paths must exist. `.../python results/sparse_chart_saved_lag_census_20261029/rehearse.py` runs only synthetic counter and preliminary table/validator exercises. Replace `.../python` with the full venv path above. These are preparation artifacts, not a sealed production pipeline.
