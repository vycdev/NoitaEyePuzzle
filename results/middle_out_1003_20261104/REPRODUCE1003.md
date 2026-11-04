# Reproduction

Use macOS/Apple Silicon, clang++ with C++17, and the project's Python 3.12 venv.
No new package is needed. Run in a clean task checkout; scientific output names
are exclusive and are not overwritten by these commands.

The exact read-only historical dependencies are recorded in PINS1003.json and
ADDITIONAL_PINS1003.json. The named 991/993 tables and synthetic gate input live
in this lane's generated folders. The 995 anatomy inputs and original binary
live in lane 1. The 981 planted answers used by 995 live in this lane. No Eye
input, private fixture, other scratch file or job copy is a dependency. This
is a developmental replay of existing plants, not a new blinded cohort.

Set repository-local compiler temporary/cache paths before any manual build:

```sh
export TMPDIR="$PWD/results/middle_out_1003_20261104/generated/tmp"
export CLANG_MODULE_CACHE_PATH="$PWD/results/middle_out_1003_20261104/generated/cache/clang"
/Users/vycdev/eyeloop/venv/bin/python scripts/mo1003_setup.py
/Users/vycdev/eyeloop/venv/bin/python scripts/mo1003_lemma.py
clang++ -O3 -std=c++17 scripts/mo1003_engine.cpp -o results/middle_out_1003_20261104/generated/engine
clang++ -O3 -std=c++17 scripts/mo1003_reference.cpp -o results/middle_out_1003_20261104/generated/reference
/Users/vycdev/eyeloop/venv/bin/python scripts/mo1003_controls.py
/Users/vycdev/eyeloop/venv/bin/python scripts/mo1003_pilot.py
/Users/vycdev/eyeloop/venv/bin/python scripts/mo1003_diagnostic.py
/Users/vycdev/eyeloop/venv/bin/python scripts/mo1003_identity_replay.py
/Users/vycdev/eyeloop/venv/bin/python scripts/mo1003_full_replays.py
/Users/vycdev/eyeloop/venv/bin/python scripts/mo1003_recount.py
/Users/vycdev/eyeloop/venv/bin/python scripts/mo1003_finish.py
```

The control seeds are 1003020000+i; the physical full-size seeds are
1003021000+100*A+i; the lemma seeds are 1003010000+i. The two pilot packets are
exact named historical inputs, and their keyword domains already contain the
true keyword. Seed selection and the 300-second two-worker caps are frozen in
PILOT_FREEZE1003.json. Times and capped node totals vary by machine load;
exhausted answer sets and re-encryption are exact requirements.

The final commands reproduce the final implementation's controls. Historical
c1/c2 development attempts and their two failed launches are retained in the
manifest and recount, but are not recreated as failures by the corrected code.
The original conservative run start is fixed in mo1003_common.py; use an
explicitly new task-local start/destination for a future replay after this run's
deadline. Do not clear or overwrite the archived run to do that.

The binding pilot stop means no ladder, gate plant, gate/Eye freeze, Eye-parent
null or actual Eye run is executed. No extra owner-gate credit follows from
reproducing these mathematical and implementation controls.
