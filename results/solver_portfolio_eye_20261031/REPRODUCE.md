# Reproduction and owned input allowlist

All scientific children use `/Users/vycdev/eyeloop/venv/bin/python -I -S -B`
through the unedited `results/key_selected_return_20261031/boot754.py`, with
marker and faulthandler before it. `watch765.cpp` derives from762's native
watchdog, converts Mac absolute-time CPU counters with `mach_timebase_info`,
and records own-child CPU at reap with `wait4`. It uses pipes from non-login
shells. No `ps` or unrelated process access is used.

Compile the owned native helper, leaving the executable ignored:

    TMPDIR="$PWD/results/solver_portfolio_eye_20261031/generated/tmp" clang++ -O2 -std=c++17 results/solver_portfolio_eye_20261031/watch765.cpp -o results/solver_portfolio_eye_20261031/generated/watch765

The invocation format is:

    results/solver_portfolio_eye_20261031/generated/watch765 TAG WALL_CAP SCRIPT [SCRIPT_ARGUMENTS...]

A cap of0 is allowed only for a short delivery/read-only helper. Production
jobs always have a finite native cap and internal acceptance deadline. Every
startup-stall attempt is retained; no startup-stall event contributes a zero
class catalogue or packet-cap exposure.

The original task sequence was setup765.py, pre765.py, stage0_765.py,
proof765.py, micro765.py, controls765.py, stage1_765.py, repair765.py,
evaluate765.py LADDER, evaluate765.py DOSES, stage2_765.py,
evaluate765.py EYE, stage3_765.py (which runs count765.py after equivalence),
evaluate765.py M6_LADDER, evaluate765.py M6_EYE,
validate765.py, deliver765.py. Controllers run no more than two numerical
children, each single-threaded. Do not start an independent numerical helper
while a controller occupies both slots. The initial three false outer
startup-stall events and the repaired stage0 continuation remain in the log.

For example, one first-class packet run is regenerated with:

    results/solver_portfolio_eye_20261031/generated/watch765 replay_one 240 results/solver_portfolio_eye_20261031/worker765.py 753500000 replay_one 240 first cadical195 M1

The initial clause stream only is obtained by replacing `first` with `build`.
Use `M6` as the final argument for the mux encoding. Mapped assumptions are
accepted only by the separate oracleworker765.py entrypoint, which requires
a path under this task's generated/oracle directory. The production entrypoint
accepts exactly six arguments and has no answer, oracle or reference reads.

Only the exact pinned753 source files, generated/code files, named synthetic
packets and named synthetic reference catalogues in COPY_PINS are inherited.
The copied oracle753 mapper and run753 helper are imported unedited and checked
against their source at validation. No Eye input or historical Eye answer is
an input. No file from running steps763 or764 is an input.

New packet seeds are765330007,765330009,765330011,765330013,
765330017 and765330023. The full-size arithmetic comparator deliberately uses
753330083 to reproduce753's exact88,108,488,218-clause number. The six paired
fresh tags are753500000 through753500005. Saved EYE controls are749200000 and
749200001; D1 controls are749200100 and749200101; saved N9 ladder packets are
753100300 and753100301. Every source/key law and scale is unchanged.

Historical START and sealed outputs are immutable receipts. A later full
campaign must use a separate owned output directory and a new START clock,
while retaining these input seeds and pins. The archived setup script's
fixed start is the original conservative start, not a future replay clock.
Runtime/CNF measurements are machine-load dependent; semantic count and
clause-stream comparisons are exact.

The manifest covers immutable generated scientific artifacts, references,
copied sources and executables. The currently running delivery/budget helper's
own logs are excluded because they finish after the manifest is written.
Artifact checking invokes the shared scripts/check_artifact_budget.py through
the same bootstrap. Its Git subprocesses use the owned git wrapper, which
adds per-command pack.threads=1, index.threads=1, maintenance.auto=false and
gc.auto=0. Shared ledgers and map builds are left to lane1.

After Stage2, startup765.py audits the corrected all-startup-stalls branch
through the real row counter. An all-stalled child is NOT_RUN with null class
count and zero charged packet exposure. No actual packet entered that branch;
this is the second logged no-value repair after Stage1. The first added
post-solve/post-replay acceptance deadline checks. Both preserve existing
measurements and are included in the sealed final repair ledger.
