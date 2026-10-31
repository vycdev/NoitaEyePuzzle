The first pilot outer Python supervisor did not reach its marker in 96 seconds. The tool-owned session was interrupted and returned exit 130. No pilot child log or cohort file existed. An exact-command lookup confined to this task's supervisor was denied by the unavailable sysmon service; CPU use for that outer startup cannot be certified retrospectively. WATCHDOG.jsonl preserves it as STARTUP_STALL with cpu:null, rather than a zero result.

Before the first cohort, watch762.cpp was compiled with:

    TMPDIR="$PWD/results/first_bin_fence_20261031/generated/tmp" clang++ -O2 -std=c++17 results/first_bin_fence_20261031/watch762.cpp -o results/first_bin_fence_20261031/generated/watch762

Run scientific stages from non-login bash pipes with:

    results/first_bin_fence_20261031/generated/watch762 pilot
    results/first_bin_fence_20261031/generated/watch762 main
    results/first_bin_fence_20261031/generated/watch762 validate
    results/first_bin_fence_20261031/generated/watch762 report
    results/first_bin_fence_20261031/generated/watch762 budget

The native supervisor owns exactly one Python child, uses pipe stdin/stdout, starts its marker and faulthandler before the unchanged754 bootstrap, and calls proc_pid_rusage only on that child. At90seconds it terminates/relaunches a child with less than1CPU second, at most twice, recording each event. Supervision waits in select; it does no numerical work. Node key children retain the Python753-style own-child watchdog in watch762.py. No unrelated process is inspected or intervened on.

The initial pre-cohort supervisors used isolated runpy directly; Stage1's supervisor used754. The short premain checkpoint helper also ran directly through754 and completed before any main work. Those supervisor/helper launch differences are disclosed; all pilot/main/validation numerical children use the native watchdog. They changed no source, cipher, counter or decision value.

During the first main attempt the native guard recorded92.0123seconds/.770865CPU seconds for the Python parent and stopped it. Its automatic restart reached an existing complete key file and exited with EEXIST. This was repaired as no-value repair1: resume762.py authenticates all3072 cached key records against their original trial/index/alphabet jobs, preserves the interrupted8complete packets/5rows/3sources, and regenerates identical seeds. The final PREFIX_IDENTICAL_REPLAY receipt must certify equality of every preserved complete prefix object; none is pooled twice. Frozen source/machine/counter/decision files are unchanged. RESTART_CODE_PINS.sha256 authenticates the separate restart wrapper and its native supervisor.

The restart supervisor is built by replacing only the entry script path in the original C++ supervisor:

    sed 's@first_bin_fence_20261031/study762.py@first_bin_fence_20261031/resume762.py@g' results/first_bin_fence_20261031/watch762.cpp > results/first_bin_fence_20261031/resume_watch762.cpp
    TMPDIR="$PWD/results/first_bin_fence_20261031/generated/tmp" clang++ -O2 -std=c++17 results/first_bin_fence_20261031/resume_watch762.cpp -o results/first_bin_fence_20261031/generated/resume_watch762
    results/first_bin_fence_20261031/generated/resume_watch762 main

After validation, `generated/resume_watch762 audit` runs the separately marked, descriptive checkpoint helper under the same native watchdog. Original control receipts and all interrupted raw bytes remain preserved.
