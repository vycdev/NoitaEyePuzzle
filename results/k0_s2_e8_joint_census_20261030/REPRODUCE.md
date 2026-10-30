# Reconstruction

From this repository, with Python 3.12, numpy, scipy and Node installed and all files in `FREEZE.json` at their pinned absolute paths and hashes, run:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_s2_e8_joint_census_20261030/rebuild.py NEWTAG
```

`NEWTAG` must be fresh and alphanumeric. This validates the scientific freeze and regenerates the development instruments, 8-group pilot and 64-group main into an empty owned `generated/rebuild_NEWTAG/`, with physical and null validation, independent counting, 2,000 resampling draws, exact bounds, tables and scientific prose. It compares each scientific output to its hash and size in `GENERATED_MANIFEST.json` and writes `REBUILD.json`; retained original generated products are not needed. Paths and clock/log/seal products are location- or time-dependent; the manifest distinguishes them. The original `census.py` run writes the freeze and checkpoints and expects empty original directories; it should not be rerun over existing results. `rebuild.py` supplies its own monotonic clock and does not alter the frozen scientific code.
