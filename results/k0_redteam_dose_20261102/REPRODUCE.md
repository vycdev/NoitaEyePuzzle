# Step881 reproduction

All commands run from this clone with two numerical slots total, one-thread
libraries, and `TMPDIR`/caches in this task's ignored `generated/` directory.
No raw Eye loader is used. Shared870/878 code and lane1 source/key data are
read-only. The four receipt inputs and exact public/synthetic paths are in
INPUTS.json. Do not run879 or inspect its naming-window files.

The Python prefix is:

```
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/k0_redteam_dose_20261102/entry881.py
```

Build with clang++ `-O3 -std=c++17 -dynamiclib`, task-local TMPDIR:

- detect881.cpp -> generated/detect881.dylib
- encoder881.cpp -> generated/encoder881.dylib
- cycles881.cpp -> generated/cycles881.dylib
- search881.cpp plus read-only ../aligned_ancestry_20261102/plan_native878.cpp
  -> generated/search881.dylib
- read-only ../k0_arc_bridge_20261102/codec870.cpp -> generated/oldcodec870.dylib

Reuse881 links only named878 source/plan/observer dylibs from this clone.
If those ignored binaries are missing, compile the corresponding878
source_native878.cpp; plan_native878.cpp; and detector878.cpp plus
independent878.cpp into the task's generated paths. Do not write into878.
Public normalized books and128 saved law keys are read from lane1's named
paths; no private fixture or historical Eye answer is needed.

Fresh final reproduction in an empty owned generated destination:

1. `conditional881.py`, `checkA881.py`, `sampler881.py`.
2. For fresh plan banks: `plans881.py`, `refine881.py`, `mainplans881.py` before any Part B text. For exact replay of this run, use `replay_plans881.py check`: PLAN_REPLAY.json records literal chunk counts, eliminating the original wall-clock stopping dependence. Its `replay(bank, cell, index, spec)` function reconstructs any archived physical plan and complete metadata hash.
   Refinement preserves the first bank. Main plans have independent seeds.
3. The historical weak/capped controls are recorded in REPAIRS.json and are
   not necessary to claim fresh successful controls: `guardpower881.py` then
   `controls881.py A` run the corrected full-rule instrument and all faults.
4. `studyA881.py pilot 128`, `power881.py A`, `validate881.py A pilot`,
   `validate881.py reset`, then (only passing gates) `studyA881.py main 1024`
   and `validate881.py A main`.
5. `controls881.py B`, `studyB881.py pilot`, `power881.py B`,
   `validate881.py B pilot`; only if power passes, `studyB881.py main` and
   `validate881.py B main`. REAL agrees with878 before the other main cells.
6. `receipts881.py budgets`, `receipts881.py inputs`, `finish881.py`,
   `receipts881.py manifest`.

The actual run's partial pre-performance A main is preserved. ResumeA881
replays58 original packets with both uncapped cycle counters, retains all
301 complete trial indices, and resumes the same frozen draws on the
original25-minute clock. This is a performance-only change: no sample,
source, key, measurement definition or label changes. A clean reproduction
uses the final native counter from the beginning, without this interruption.

FIRST_OUTPUT/FIRST_Q_OUTPUT and PRECOMPARISON preserve the genuine order of
first outputs and producer inspection. The final source is a repaired
implementation; running it does not recreate the earlier knowledge state or
make a blind-author claim. Patch881 is a historical preparation record,
not an idempotent regeneration command.

No main cohort is pooled with a pilot or a weak mutant. All seeds are literal
in the task scripts. Full plan, packet and row inventories are hash-bound by
GENERATED_MANIFEST.json; bulk stays ignored. After review, stage only this
task's files, its report and step881 pending handoff; run the repository
artifact-budget check, commit, and push main. Do not build the shared map.

The first B runtime source-read control failed through a retained-function bypass; B_CONTROLS_INITIAL.json preserves that result. The native sampler capability was then fenced, with fresh source/key control draws before pilot or main. The wider A control window is21.4 seconds over20 minutes; active pieces are under20. See STAGE_BUDGET.json for both measures; no claim hides that timing exception.

For full archived-plan restoration into an empty generated destination, run `replay_plans881.py restore` after compiling the named libraries; it refuses to overwrite existing banks. For a later owner-authorized reproduction, relocate this task into its new owned directory and set a fresh runtime start there, preserving the historical source and scientific seeds.
