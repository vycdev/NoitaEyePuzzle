# Reproduction

Requires the six exact original synthetic main files and manifests in AUTH.json, repository-pinned source/key dependencies and the public books specified by the original producer INPUTS; the pinned 598 input closure is copied here. The paths are read-only in the other lanes. From the repository root, use an empty task-owned `generated/` directory and one process and numerical thread. The 597 generator uses `EDIT_NAMESPACE=597000000`, and the 598 generator uses `582000000`; the driver sets these per study. `worker582.cjs` and `machines582.cjs` are copies of the original 598 producer files, not step 637's scientific implementations. They are used only to regenerate original packets. The separately written scanners, direct/inverse state engines, tracer and consumer are in this directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/long_run_state_anatomy_redteam_20261030/run657.py
/Users/vycdev/eyeloop/venv/bin/python results/long_run_state_anatomy_redteam_20261030/finalchecks657.py
```

Compare canonical JSON, interval lists, 504 cells and complete traces; elapsed times and clock records vary. `GENERATED_MANIFEST.json` records ignored bulk and retained failed attempts. The final run repeated the fixed census after the later control additions; the first census and earlier exposed targets are disclosed in the report. The historical checks do not validate a new source law.
