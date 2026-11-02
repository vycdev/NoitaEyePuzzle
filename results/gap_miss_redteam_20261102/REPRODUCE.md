# Step873 reproduction

All writes are task-local. Python3.12, NumPy/SciPy and Apple clang++ suffice;
no installation or network data retrieval is required. Public SB3L text is reused
from source868 and its unchanged native759 sampler, with task873 trial IDs.
The public book cache is read-only at the exact path named in source868.
No raw Eye input is needed: only the four receipt paths in PROTOCOL.json.

Run with numerical thread pools1 (boot754 sets these) and at most two processes:

```
env TMPDIR="$PWD/results/gap_miss_redteam_20261102/generated/tmp" clang++ -O2 -std=c++17 -dynamiclib results/gap_miss_redteam_20261102/native873.cpp -o results/gap_miss_redteam_20261102/generated/native873.dylib
env TMPDIR="$PWD/results/gap_miss_redteam_20261102/generated/tmp" clang++ -O2 -std=c++17 -dynamiclib results/gap_miss_redteam_20261102/bound873.cpp -o results/gap_miss_redteam_20261102/generated/bound873.dylib
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/gap_miss_redteam_20261102/study873.py cohort rebuild 1024 0
```

Run the same cohort command with part1 as the second worker. Each part retains
one language, and source books rotate independently within language as759.
All timestamps charge elapsed UTC against the original execution start; a later
rerun needs a documented new START constant and a separate output directory.
Do not overwrite or pool the historical generated cohorts.

Execution order: first873 (historical first clean-room development only);
handchecks; rebuild1024; study compare; replay873; bound873 all; resolve873;
controls873 (writes protocol, then exercises seven real consumer faults);
pilot1024; pilot873 analysis. Only if PILOT_POWER.proceed_to_main is true,
write MAIN_ALLOCATION and run main4096 (2048 only on the stated forecast).
Run recount873 for every fresh cohort actually generated, then finish873 twice
from serialized rows. finish873 itself checks canonical table equality.

The closure resolution streams866 synthetic packets read-only and authenticates
their saved raw closure count as min(exact,69); historical files are untouched.
The initial four clean-room rows are retired, because their reader ordering and
provisional metric definitions were corrected before the fresh rebuild.
The exact tiny oracle caught and corrected startup matrix composition order
before any full-size bound draws. All attempts remain charged to the same clock.

PROTOCOL pins the scientific implementation and rules before pilot and before
any Eye placement. Reporter/recount files written later do not alter those pins.
Generated JSONL, packets, dynamic libraries, caches and original first-row data
remain ignored; GENERATED_MANIFEST records their sizes and SHA256 values.
