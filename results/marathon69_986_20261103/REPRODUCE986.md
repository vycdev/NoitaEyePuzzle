# Marathon69 original run commands

Run from the repository root using `/Users/vycdev/eyeloop/venv/bin/python -B`.
Only one numerical process is active at a time. All scientific seeds and
algorithms are in PROPOSALS986, PILOT_FREEZE, FREEZE986 and SOURCES.

The original sequence was:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_setup.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_proposals.py
# Commit/push the proposal freeze before generating any plant.
TMPDIR=$PWD/results/marathon69_986_20261103/generated/tmp CLANG_MODULE_CACHE_PATH=$PWD/results/marathon69_986_20261103/generated/cache clang++ -O3 -std=c++17 -dynamiclib scripts/m69_986_sweep.cpp -o results/marathon69_986_20261103/generated/sweep.dylib
TMPDIR=$PWD/results/marathon69_986_20261103/generated/tmp CLANG_MODULE_CACHE_PATH=$PWD/results/marathon69_986_20261103/generated/cache clang++ -O3 -std=c++17 -dynamiclib scripts/m69_986_null_kernel.cpp scripts/m69_986_null_detect.cpp -o results/marathon69_986_20261103/generated/null.dylib
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_screen.py hard
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_precheck.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_sources.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_screen.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_rngverify.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_run.py freeze
# Commit/push GATE986, EYE_RUN986, FREEZE986 and final consumers;
# record the successful pushed commit in PUSHED_FREEZE.json.
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_run.py gate
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_run.py eye
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_recount.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/m69_986_close.py
```

Dependencies are Python 3.12, NumPy and Apple clang++ with C++17. No packages
were installed. Public books come from the exact Gutenberg URLs in SOURCES;
the two development books are the pinned local 969 A27 copies of PG4980/2917.
Generated binaries, books, source windows, input-only packets, answers and
chunk outputs are ignored; GENERATED_MANIFEST gives their exact SHA256/bytes.

Preserve the archived run. These commands deliberately have dated clocks,
no-retry checks and one-Eye-run guards. A replay requires a new authorized,
task-owned directory and fresh clock wrapper, while retaining scientific
seeds/parameters for reproduction. Do not rerun the Eye command here.

The aborted V1 pilot and counter-buffer source are preserved separately and
receive no recovery credit. The credited V2 uses fresh 98617/18/19/195 seed
namespaces and the corrected counter allocation plus two native canaries.
The two intermediate price screens retain the optimization history; the
proposal algorithms and acceptance predicate never changed.
