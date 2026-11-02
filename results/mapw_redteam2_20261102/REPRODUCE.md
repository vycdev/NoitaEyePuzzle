# Step 892 reproduction

Use a new checkout/output copy of this task rather than overwrite delivered bulk.
Python3.12 standard library plus numpy/scipy; clang++17. No game, Eye input,
network fetch or private fixture is required. There are no parallel study workers.

From repository root, set task-local compiler/cache paths and one numerical thread:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/results/mapw_redteam2_20261102/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/mapw_redteam2_20261102/generated/cache"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
export MAPW892_START_UTC="$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
clang++ -O3 -std=c++17 -shared -fPIC results/mapw_redteam2_20261102/ref_census892.cpp -o results/mapw_redteam2_20261102/generated/ref_census892.dylib
clang++ -O3 -std=c++17 -shared -fPIC results/mapw_redteam2_20261102/independent892.cpp -o results/mapw_redteam2_20261102/generated/independent892.dylib
/Users/vycdev/eyeloop/venv/bin/python -B results/mapw_redteam2_20261102/controls892.py
/Users/vycdev/eyeloop/venv/bin/python -B results/mapw_redteam2_20261102/reconcile892.py
/Users/vycdev/eyeloop/venv/bin/python -B results/mapw_redteam2_20261102/study892.py pilot 256
/Users/vycdev/eyeloop/venv/bin/python -B results/mapw_redteam2_20261102/study892.py main 2048
/Users/vycdev/eyeloop/venv/bin/python -B results/mapw_redteam2_20261102/extra892.py reference 2048
/Users/vycdev/eyeloop/venv/bin/python -B results/mapw_redteam2_20261102/extra892.py recount
/Users/vycdev/eyeloop/venv/bin/python -B results/mapw_redteam2_20261102/extra892.py sensitivity
/Users/vycdev/eyeloop/venv/bin/python -B results/mapw_redteam2_20261102/finalize892.py
```

The shown command sequence reproduces the delivered outcome after checking
CONTROLS.pass and PILOT.label=CONTINUE/main_n=2048. A general rerun must stop on a
control failure or both pilot counts<=10, and honor the pilot cell forecast.
Clocks/timings will differ. Regeneration of the historical saved rows uses875's
accepted trial fields; all new source/null seeds begin892. Direct saved parent
byte equality and null saved-window replay are distinct evidence.

Public study book bundle is the exact lane1 path in INPUTS.json. Saved source and
row JSONL files are the two lane2 paths authenticated by SAVED_SEED_COMPARE.json.
No other clone is written. If these historical files are absent, regenerate them
using875's stage1 seed schedule in a task-owned copy; do not write into875 output.
Newton's exact local reference input is authenticated, not redistributed. No new
outside-study Finnish reference exists in data/reference_texts (pg7000 is a study
book). All generated data/native libraries/logs are ignored and authenticated.

finalize892.py independently rebuilds table fields, balances, histograms and
labels and checks stage1 pins. It also creates report/manifest. Its fixed report
phrasing describes this delivered run; new scientific counts require reviewing
that phrasing. Supplementary language comparisons in MAIN_TABLES.json were a
post-main descriptive recount of875's authenticated row file, not a changed label.
