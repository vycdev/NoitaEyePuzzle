# Reproduce the partial preparation

This is not a frozen scientific replication protocol and does not generate fresh study packets. On the specified Mac, with the exact lane-2 pinned synthetic inputs still available, run from repository root:

```
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/sr_fresh_pilot_redteam_20261029/precheck.py > results/sr_fresh_pilot_redteam_20261029/generated/precheck.json
```

The output has 394 bytes and SHA-256 `e0de59a9bf259ba1c1812152693062364c8c5ef33508d41e265ff9b0e14dae4f`. The power simulation and throwaway key use namespace 218000000. Input paths are recorded in ACCESS_AND_SEAL.md; pinned input hashes are in the producer's MODULE_PINS.json. Output is ignored and must remain under generated/.
