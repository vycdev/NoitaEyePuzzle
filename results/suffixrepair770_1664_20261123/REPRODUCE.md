# Reproduce step 1664

Run from the repository root on macOS with Xcode Clang and the step 1652 Python environment. The protocol records the source and compiled-library pins. The reading stream contains one row witness and its reading per record. On overflow it retains the first 200,000 records. The extra verified reading appears only in the count.

The following commands rerun the tiny comparisons and regenerate the two pilot streams at separate output paths from the retained input-only requests. The frozen command builds the library at its standard location if it is missing. No answer is involved.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
work="$PWD/generated/suffixrepair770_1664"
mkdir -p "$work/tmp" "$work/cache"
export TMPDIR="$work/tmp" XDG_CACHE_HOME="$work/cache"
if [ ! -f "$work/tmp/search.dylib" ]; then
  xcrun clang++ -std=c++17 -O3 -Wall -Wextra -Werror -dynamiclib \
    scripts/sr1664_search.cpp -o "$work/tmp/search.dylib"
fi
"$HOME/eyeloop/venv/bin/python" -B scripts/sr1664_toys.py
for role in query null0; do
  deadline=$("$HOME/eyeloop/venv/bin/python" -B -c \
    'from time import CLOCK_UPTIME_RAW, clock_gettime; print(clock_gettime(CLOCK_UPTIME_RAW) + 900)')
  "$HOME/eyeloop/venv/bin/python" -B scripts/sr1664_pool.py \
    "$work/tmp/trial-en0-$role.request.json" "$work/tmp/replay-$role.pool.json" "$deadline"
done
```

If an input-only request is missing, regenerate it with `panel_inputs("trial-en0")` in `scripts/sr1664_run.py`. Write the returned target for the relevant role and stock key as `{"packet": target, "key": key, "language": "en"}` using `fm1577_common.write`. The original request and stream pins are in [PILOT_SEAL.json](PILOT_SEAL.json).
