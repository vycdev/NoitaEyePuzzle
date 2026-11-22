# Open replay and retention

The Stage 0 receipt records the exact prior worker, generator, open input and generated output hashes. The open step 1581 development files and the step 1577 Python and native package pins are required. The old master and the sealed gate files are outside the inputs.

Run from the repository root in a fresh `generated/ws1582` output directory. The timestamp argument reserves a new local check window. Solver timing and snapshot hashes may change with load.

```sh
mkdir -p generated/ws1582/tmp generated/ws1582/cache
printf '*\n' > generated/ws1582/.gitignore
export TMPDIR="$PWD/generated/ws1582/tmp" TMP="$PWD/generated/ws1582/tmp" TEMP="$PWD/generated/ws1582/tmp"
export XDG_CACHE_HOME="$PWD/generated/ws1582/cache" CLANG_MODULE_CACHE_PATH="$PWD/generated/ws1582/cache"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
ws1582_start="$(~/eyeloop/venv/bin/python -B -c 'from time import CLOCK_UPTIME_RAW, clock_gettime; print(clock_gettime(CLOCK_UPTIME_RAW))')"
~/eyeloop/venv/bin/python -B scripts/ws1582_pins.py "$ws1582_start"
```

The preserved outputs are the 14,112-byte open packet, 23,588-byte worker snapshot and empty log under `generated/ws1582`. No large scratch, new plants or job inputs were produced. [Output manifests](STAGE0.json)
