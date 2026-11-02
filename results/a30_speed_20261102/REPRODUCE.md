# Step942 reproduction and frozen handoff

Python3.12 standard library, Apple clang++ with C++17, and Node are sufficient.
No extra package was installed. Every numerical command used one worker/thread.
START.json and CLOCK.jsonl identify the original budget window; numerical wall
seconds are in MACHINE.jsonl, including both engine versions and all diagnostics.
Do not overwrite this historical receipt set during a later reproduction.

The final production source is `scripts/a30_speed942_engine.cpp`. Its compiler
command, also used by the future program, is:

```sh
clang++ -O3 -std=c++17 -dynamiclib scripts/a30_speed942_engine.cpp -o results/a30_speed_20261102/generated/engine.dylib
```

The same command with owned `baseline936.cpp`, `baseline939.cpp`, `counter.cpp`
regenerates their respective dylibs. Build `null759.cpp` and `detect759.cpp`
together for `null759.dylib`. No executable/binary is committed.

These were the final original-run control commands, in order:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/a30_speed942_dynamic.py prototype
/Users/vycdev/eyeloop/venv/bin/python -B scripts/a30_speed942_equivalence.py finite
/Users/vycdev/eyeloop/venv/bin/python -B scripts/a30_speed942_equivalence.py pilots
/Users/vycdev/eyeloop/venv/bin/python -B scripts/a30_speed942_rankcheck.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/a30_speed942_timing.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/a30_speed942_resume_test.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/a30_speed942_runtime_checks.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/a30_speed942_package.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/a30_speed942_audit.py
```

The fixed engineering seeds are942000000+rule_index for finite catalogues,
942001000+100*rule_index+i for expansions,942020000+100*rule_index+i for rank
windows,942990000+rule_index for resume controls; rule order isT1,H2,B3,L1,B2,H3.
Every random draw is within942000000..942999999. Old already-graded packets and
outputs come only from exact files listed in936/939PILOT_INPUTS/PILOT_SEAL and
SHARD_PLAN. Input hashes are checked before replay; no raw Eye input adapter
exists in this controller. An isolated future reproduction needs those pinned
synthetic ignored files and a NEW receipt destination/start clock; the historical
run clock intentionally does not silently reset itself. Historical prototypes
are in build.py/prototype.py/refine.py/profile_more.py and V1 sources/receipts;
those construction scripts must not be run over the frozen production source.

The six future R2 drafts use `a30_speed942_longjob.py --rule RULE --mode all
--resume`. They are NOT submitted here. That program verifies its package,
rebuilds source-pinned binaries if ignored storage is absent, obtains only the
already-frozen public books if necessary, and then constructs the frozen cases.
It does not import or open Eye input. The independent collector is
`a30_speed942_jobcollect.py`. No future gate case was generated/graded in942.
The separate explicit-input Eye program verifies a completed passing gate
before any parent read and runs all four certified nulls before releasing the
parent to search. Do not invoke that conditional program without the gate pass.

GENERATED_MANIFEST.json indexes per-file SHA256/byte manifests for owned bulk,
including all interrupted/resumed chunks and the preserved V1 experiment.
Cache/tmp files are excluded. Every tracked old936/939/932source/result pin in
PINS.json must remain unchanged; audit.py verifies all157.
