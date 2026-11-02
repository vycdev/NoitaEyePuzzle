# Step894 reproduction

Dependencies: Python3.12 with numpy/scipy, Node, Apple clang++; no package installation was needed. Use /Users/vycdev/eyeloop/venv/bin/python because the login shell does not expose a `python` alias. Thread pools are1 and Node key batches use --single-threaded --v8-pool-size=1. All writes go below this task or its named note/pending files.

For replay, copy only this task's code/protocol into a fresh results/ directory and create generated/tmp and generated/cache. Change that isolated copy's START to the real replay UTC (original start2026-11-02T10:26:00Z is an archival guard). Never overwrite the archived bulk or clock. Source seeds are SHA256 of894|tag|...; selection/confirmation have disjoint tags; native K key batches use894200000 controls,894400000 pilot,894500000 selection,894600000 study,894700000 untouched. Public books, saved REAL synthetic comparator plans, CJS dependency graph and copied baseline sources are explicitly pinned.

Native libraries source894/observe894/census894/detect894/native894/machine894 were copied read-only from891 generated storage. cycles894 was rebuilt after the mechanical filename/export rename. Build serially, not in parallel:

```sh
export TMPDIR="$PWD/results/record_window_20261102/generated/tmp"
clang++ -O3 -std=c++17 -dynamiclib results/record_window_20261102/source_native894.cpp -o results/record_window_20261102/generated/source894.dylib
clang++ -O3 -std=c++17 -dynamiclib results/record_window_20261102/detector894.cpp results/record_window_20261102/independent894.cpp -o results/record_window_20261102/generated/observe894.dylib
clang++ -O3 -std=c++17 -dynamiclib results/record_window_20261102/census_native894.cpp -o results/record_window_20261102/generated/census894.dylib
clang++ -O3 -std=c++17 -dynamiclib results/record_window_20261102/detect894.cpp -o results/record_window_20261102/generated/detect894.dylib
clang++ -O3 -std=c++17 -dynamiclib results/record_window_20261102/cycles894.cpp -o results/record_window_20261102/generated/cycles894.dylib
clang++ -O3 -std=c++17 -dynamiclib results/record_window_20261102/native894.cpp -o results/record_window_20261102/generated/native894.dylib
clang++ -O3 -std=c++17 -dynamiclib results/record_window_20261102/machine894.cpp -o results/record_window_20261102/generated/machine894.dylib
clang++ -O3 -std=c++17 -dynamiclib results/record_window_20261102/inverse_fast894.cpp -o results/record_window_20261102/generated/inverse_fast894.dylib
```

Mach-O metadata can change binary hashes without changing outputs; do not replace archived pins. The native exports used by Python retain historical numbers except cycles894; matching C++ and Python copies are committed. Modified machine proposals are copied for preservation but are unused by this source-only study.

Run serially, from repository root, with Python -B and the boot wrapper:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/record_window_20261102/boot894.py results/record_window_20261102/forecast894.py
/Users/vycdev/eyeloop/venv/bin/python -B results/record_window_20261102/boot894.py results/record_window_20261102/controls894.py
/Users/vycdev/eyeloop/venv/bin/python -B results/record_window_20261102/boot894.py results/record_window_20261102/run894.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/record_window_20261102/boot894.py results/record_window_20261102/selection894.py
/Users/vycdev/eyeloop/venv/bin/python -B results/record_window_20261102/boot894.py results/record_window_20261102/run894.py study
/Users/vycdev/eyeloop/venv/bin/python -B results/record_window_20261102/boot894.py results/record_window_20261102/check_fast894.py
/Users/vycdev/eyeloop/venv/bin/python -B results/record_window_20261102/boot894.py results/record_window_20261102/repair894.py
/Users/vycdev/eyeloop/venv/bin/python -B results/record_window_20261102/boot894.py results/record_window_20261102/recheck894.py
/Users/vycdev/eyeloop/venv/bin/python -B results/record_window_20261102/boot894.py results/record_window_20261102/close894.py
/Users/vycdev/eyeloop/venv/bin/python -B results/record_window_20261102/boot894.py results/record_window_20261102/receipt894.py
```

One build repair was required before any Newton comparison summary: the inherited reader alternated FI indices despite the declared all-English book. REPAIRS.md documents the corrected reader, preserved incomplete attempt and fresh repair1 seeds/keys; no source parameter was tuned from a comparison. The spare is not run because each primary law passes the pre-encryption forecast gate. The protocol's NOT_REACHABLE branch, if reached by a genuinely new declared run, permits controls and128 report-only pilot but no selection/confirmation. Full accepted source/null pairs and row-level outputs are ignored, not committed. source894 and counters are copied891 algorithms, changing only common-record placement, recording hard-bound provenance and requiring actual common-field alteration in the null. Runtime source-card caching is keyed by full plaintext SHA256; it changes no source or counter value. A small profile replays four existing pilot sources/keys; it is not a comparison cohort.

close894 rebuilds labels, paired comparisons and note/pending handoff from saved outputs. receipt894 writes generated SHA256/size manifest. Machine time is the sum of foreground numerical stage durations (null preflight included in controls), with profile/preparation overhead stated in CLOSE.json; all wall elapsed is charged to the three-hour awake cap. No research-map build is run by this side lane.

See ENGINEERING.md for the prospective equivalent-inverse adapter and selection runner. Scientific FREEZE.json files are unchanged; the new adapter has separate pins.

For an exact archival replay including the failed build0 attempt, invoke untouched894.py once before repair894.py; its expected index1 reader failure is preserved by repair894.py. For the corrected experiment alone, invoke repair894.py directly in a fresh replay directory. The successful Newton key range is894800000..894801023 and source tags are894|repair1|untouched|... .
