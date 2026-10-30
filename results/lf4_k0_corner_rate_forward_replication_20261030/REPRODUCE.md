# Reproduction

Run from the repository root with Python 3.12, NumPy and SciPy installed:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_k0_corner_rate_forward_replication_20261030/power608.py
```

This overwrites POWER.json with a fresh UTC timestamp; preserve the committed receipt if byte identity matters. The simulation uses seed 608. The archive authentication receipt compares files in the lane 1 582 archive against the committed lane 12 582 FREEZE.json and MAIN_CHECKPOINT.json, by size and SHA-256. No fresh carriers or bulk outputs were generated. CHECKLIST.json records outputs and their digests at the checkpoint, before delivery.
