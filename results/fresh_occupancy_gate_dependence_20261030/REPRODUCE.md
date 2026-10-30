# Reproduction

Use a disposable checkout and an empty owned `generated/` here; the pinned 65-file source closure and nine public books must be present. Use the same single-worker and thread limits; no Eye inputs are required. The first control failure and later preparation-order omissions are historical receipts, not erased by this replay. Node generation is deterministic, including IDs and fixed source namespace.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
D=results/fresh_occupancy_gate_dependence_20261030
mkdir -p "$D/generated"
/Users/vycdev/eyeloop/venv/bin/python "$D/run639.py" fixtures
/Users/vycdev/eyeloop/venv/bin/python "$D/run639.py" pilot
/Users/vycdev/eyeloop/venv/bin/python "$D/extra639.py" controls
/Users/vycdev/eyeloop/venv/bin/python "$D/extra639.py" repilot
/Users/vycdev/eyeloop/venv/bin/python "$D/report_extra639.py" pilot
/Users/vycdev/eyeloop/venv/bin/python "$D/run639.py" main
/Users/vycdev/eyeloop/venv/bin/python "$D/extra639.py" discovery
/Users/vycdev/eyeloop/venv/bin/python "$D/report_extra639.py" main
/Users/vycdev/eyeloop/venv/bin/python "$D/bootstrap_extra639.py" main
/Users/vycdev/eyeloop/venv/bin/python "$D/bootstrap_extra639.py" pilot
/Users/vycdev/eyeloop/venv/bin/python "$D/audit639.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/fixture_late639.py"
```

Clock assertions are bound to the original run start and must be disabled or reset in a disposable replay. Empty output directories are required; generated manifests pin packets and tables, while measured times and clock records vary. The initial failed fixture was corrected in the delivered code, so its exception is documented rather than recreated. Source and canonical detector are shared; the independent detector and graph counter are in `extra639.py` and `slow639.py`.
