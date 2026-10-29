From this repository root, with exact source paths and lane 7 receipts named in INPUT_PATHS.json present:

    export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    /Users/vycdev/eyeloop/venv/bin/python results/tc_reader_action_decomposition_20261029/step203.py pilot
    /Users/vycdev/eyeloop/venv/bin/python results/tc_reader_action_decomposition_20261029/step203.py full

The pilot precedes the seal; full execution follows it. Output timing varies. Compare numeric tables and packet receipts, not elapsed times. No new data are generated; path calculations use the authenticated synthetic packet contents.
