# Step381 reproduction

Use the exact owner venv, one serial worker and the thread limits below. The
nine public books must match BOOK_PINS.json and the shared read-only source
files must match INPUT_CLOSURE.json. The tag must be new and alphanumeric.

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_core_strength_dose_curve_20261030/rebuild_later.py NEWTAG
```

The wrapper resets only replay timing. It uses the sealed driver and checks
all development, pilot and main packet, score, table, bootstrap and scientific
report bytes. The owner books are accessed read-only. It requires the original
ignored generated science streams as byte-comparison targets; GENERATED_MANIFEST
records their hashes and sizes. To regenerate the human-readable note from
those closed products, run the same environment with `delivery.py`. No Eye
input is used. During this run both the original full replay and the wrapper
were executed successfully, each into a new empty owned destination.
