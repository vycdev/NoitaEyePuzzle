# Reproduce the completed901 gate and stopped status

This reproduces CMm5 saved-count agreement and two fresh study agreement cohorts. It does not reproduce a completed untouched experiment: that experiment is NOT_RUN because REBUILD_DISAGREES requires a stop. No source/threshold repair is permitted from these results.

Dependencies: Python3.12 at `/Users/vycdev/eyeloop/venv/bin/python`, numpy/scipy, Node, Apple clang++. No package was installed. Libraries have one thread; Node uses `--single-threaded --v8-pool-size=1`. Keep TMPDIR and caches inside this task's ignored generated directory. At most two workers were active; only cross901 and the Python-only I agreement overlapped. K agreement and its awaited Node child ran after both finished. Machine accounting adds the overlapping durations without discount.

Copy the task code into a new replay directory, preserve the archived receipts, and change only that copy's common901 START to the replay clock. Start with an empty generated directory and create generated/tmp and generated/cache. Copy the two pinned899 public books into generated; U1 remains the pinned public reference file. Pin/check the read-only9-book JSON at the INPUT_PINS path. No private fixture or raw Eye dependency is used.

From the copied task directory, set `TMPDIR="$PWD/generated/tmp"` and use it on every build:

```
clang++ -O3 -std=c++17 -dynamiclib observer899.cpp -o generated/observer.dylib
clang++ -O3 -std=c++17 -dynamiclib source901.cpp -o generated/source.dylib
clang++ -O3 -std=c++17 -dynamiclib vendor/core751.cpp vendor/walk770.cpp vendor/core759.cpp -o generated/vendor.dylib
clang++ -O3 -std=c++17 -dynamiclib vendor/native879.cpp -o generated/native879.dylib
clang++ -O3 -std=c++17 -dynamiclib inverse901.cpp -o generated/inverse901.dylib
```

These source/output paths are relative to the task directory; commands may be prefixed with that full path when running from repository root. Do not use an old scientific producer. The copies under vendor are byte-identical. AST loading retains selected inherited function bodies without running module imports or historical source samplers. VENDOR_PINS identifies original paths/hashes and the earliest counter commits. From repository root, `git log --reverse --format='%h %ad %s' --date=iso -- results/flat_arm_redteam_20261030/core751.cpp results/floor_multiplicity_20261031/common770.py` establishes the counter chronology.

Run Python with `-B`:

```
/Users/vycdev/eyeloop/venv/bin/python -B cross901.py
/Users/vycdev/eyeloop/venv/bin/python -B cohort901.py agreement study HDR_I 2048
/Users/vycdev/eyeloop/venv/bin/python -B cohort901.py agreement study HDR_K 2048
/Users/vycdev/eyeloop/venv/bin/python -B cohort901.py agreement_repair1 study HDR_I 2048
/Users/vycdev/eyeloop/venv/bin/python -B cohort901.py agreement_repair1 study HDR_K 2048
/Users/vycdev/eyeloop/venv/bin/python -B agreement901.py
```

The final command intentionally returns2 for REBUILD_DISAGREES. Run close901.py to write the stopped-stage receipts and report. Do not run controls901.py, forecast901.py or any untouched cohort after that failure. Those drivers were prepared but not executed. Fresh source/key/null seeds are the explicit901| strings in cohort901.py; one mechanical language-receipt reader repair used entirely fresh agreement_repair1 seeds; no scientific source/key/null/card setting changed. The original two cohorts remain uncredited and preserved; REPAIRS.md gives the exact cause/fix. Each serialized source retains complete provenance masks, appendix, private draw, seed, attempts and null; each packet retains plaintext, key, ciphertext and complete observer row. New integrated inverse/window checks run on every parent/null packet. The saved CMm5 audit reads only894's named synthetic study/untouched packet files and CONFIRM.json. Step899's existing graded-field recount stands; it is not rerun.

Bulk is ignored. GENERATED_MANIFEST.json records SHA256/size for every new generated file. CHECKS.json verifies frozen file hashes and records exact source-null/inverse counts. CLOCK.jsonl checks before stages and checkpoints after them. Only the task note and pending/step901_IDEAS_ROWS.md are written outside the task result directory. Shared ledgers, README, AGENTS and map are read-only. No research-map build is run.
