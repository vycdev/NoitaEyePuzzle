# Reproduction

Python3.12 in /Users/vycdev/eyeloop/venv, NumPy/SciPy, Node and Apple clang++.
No package was installed. One serial numerical worker; Node key jobs are awaited.
boot891 sets numerical thread pools to1, task-local TMPDIR/cache, and aliases
the copied historical common modules to task-local common891 (seed namespace891).

Copied native binaries were used from step885; their hashes are in FREEZE.json.
They can be rebuilt from the committed source copies with these commands, each
run serially from the repository root:

```sh
clang++ -O3 -std=c++17 -dynamiclib results/marathon52_20261102/source_native878.cpp -o results/marathon52_20261102/generated/source878.dylib
clang++ -O3 -std=c++17 -dynamiclib results/marathon52_20261102/detector878.cpp results/marathon52_20261102/independent878.cpp -o results/marathon52_20261102/generated/observe878.dylib
clang++ -O3 -std=c++17 -dynamiclib results/marathon52_20261102/census_native878.cpp -o results/marathon52_20261102/generated/census878.dylib
clang++ -O3 -std=c++17 -dynamiclib results/marathon52_20261102/detect881.cpp -o results/marathon52_20261102/generated/detect881.dylib
clang++ -O3 -std=c++17 -dynamiclib results/marathon52_20261102/cycles881.cpp -o results/marathon52_20261102/generated/cycles881.dylib
clang++ -O3 -std=c++17 -dynamiclib results/marathon52_20261102/native879.cpp -o results/marathon52_20261102/generated/native879.dylib
clang++ -O3 -std=c++17 -dynamiclib results/marathon52_20261102/machine891.cpp -o results/marathon52_20261102/generated/machine891.dylib
```

Native rebuilds may have different Mach-O metadata; do not pretend their binary
hashes are the archived binaries. Numerical outputs should be compared to the
saved row hashes. The exact CJS dependency graph, public books and saved REAL/
SUM_F synthetic plan hashes are in INPUTS.json. Some CJS vendor code and books
are read-only in lane1; plan storage is in this lane. No other clone is written.
All required ignored inputs were present; there was no missing-data skip.

For a new deterministic replay directory, copy this task's compact sources there
and give it a fresh generated/ directory. Copy only the pinned native libraries
or build them above, and create generated/tmp and generated/cache. Historical
input paths remain at the repository root; use a task copy under results/ so
ROOT resolution stays correct. Do not overwrite the original bulk or clocks.
The original replay commands, in order, use the following pattern:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon52_20261102/boot891.py results/marathon52_20261102/budget891.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon52_20261102/boot891.py results/marathon52_20261102/forecast891.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon52_20261102/boot891.py results/marathon52_20261102/nulls891.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon52_20261102/boot891.py results/marathon52_20261102/controls891.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon52_20261102/boot891.py results/marathon52_20261102/freeze891.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon52_20261102/boot891.py results/marathon52_20261102/run891.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon52_20261102/boot891.py results/marathon52_20261102/run891.py screen
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon52_20261102/boot891.py results/marathon52_20261102/recheck891.py
```

The absolute three-hour clock is an archival safety guard and must be set to the
new run's actual UTC start in the isolated replay copy. This is a new execution
record, not a byte-identical clock replay. No original draw or threshold changes.
Report/label rebuilding from serialized packets and rows does not need new source
or key draws: close891.py performs that rebuild, verifies frozen code/library
pins and writes the task note and pending handoff. Its generated/ manifest is
hash/size metadata for synthetic packets, keys, public-source fields and logs.
