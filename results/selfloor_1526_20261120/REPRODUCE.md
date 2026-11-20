# Reproduce the readability audit

Use lane 1 on macOS and the Python 3.12 environment at `~/eyeloop/venv`.
Retain the previously opened synthetic pool snapshots, source bodies and
frozen C1 language tables. The stage 1514, 1516, 1521 and 1523 artifacts
come from lane 1. The 1498, 1512 and 1520 pool snapshots and the earlier
arms cited by 1514 are read from lane 2. The 1514 development seal also
points to opened practice witnesses in lane 3. All archive pins are
resolved read-only.

Start in a reproduction checkout with the committed source reservation.
Set a new UTC and `time.clock_gettime(time.CLOCK_UPTIME_RAW)` in
`START.json` using the original receipt's schema. The Stage 0 command
writes a new archive census and recreates the compact calibration inputs.
Stage 1 uses the recorded source bodies and fixed seed. The plan records
the candidate scores, cutoff rule and stop criterion before scoring.

```sh
mkdir -p generated/sf1526/{tmp,cache}
printf '*\n' > generated/sf1526/.gitignore
export TMPDIR="$PWD/generated/sf1526/tmp"
export XDG_CACHE_HOME="$PWD/generated/sf1526/cache"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
~/eyeloop/venv/bin/python -B scripts/sf1526_run.py stage0
~/eyeloop/venv/bin/python -B scripts/sf1526_run.py watchdogs
~/eyeloop/venv/bin/python -B scripts/sf1526_run.py stage1
```

The source receipt identifies each Gutenberg edition, its raw and
normalized hashes, and the compared source registry revision. Recreate
missing local books from the pinned edition URLs or use the retained
files. Stage 1 checks the body hashes before using them.

The replay checks complete selector decision JSON and chosen-witness
bytes using the recorded schema. Step 1523's locked seed stays untouched.
For its two nonempty pools, the public source bodies, published crib
letters, independently graded pins and published best-accuracy counts
determine a unique reference in the frozen source generator's support.
The empty pools require no hidden reference.
