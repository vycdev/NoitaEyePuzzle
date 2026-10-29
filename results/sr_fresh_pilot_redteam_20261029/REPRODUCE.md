# Reproduce the frozen synthetic study

In a clean checkout with this task's `generated/` outputs absent, on the specified Mac with the exact public source books and lane-2 factories in the protocol pins, run from repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 /Users/vycdev/eyeloop/venv/bin/python results/sr_fresh_pilot_redteam_20261029/regenerate.py
```

The wrapper uses the frozen trial IDs and frozen scientific code and resets only the expired wall-clock deadline for replay. It refuses to overwrite any existing pilot, rest or score-row output. Compare packet and score file sizes and SHA-256 hashes with GENERATED_MANIFEST.json. Timing receipts necessarily differ. The producer factory computes baseline score fields internally; the controller discards those fields before saving packets. This replay is not a new cohort or added statistical evidence.

The exposed preparation may be repeated with:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 /Users/vycdev/eyeloop/venv/bin/python results/sr_fresh_pilot_redteam_20261029/barrier.py
```

Fresh IDs and SR/shuffle namespace are frozen in PROTOCOL.json; retained source salt 121000000 and TC-key salt 109 are unchanged. The post-output validator `validate_sealed.py` reconstructs the paired test and checks packet seals and pinned dependencies; its code was written after scores were revealed and is a separate validation, not part of the pre-frozen decision.
