# Exact regeneration

Use Python 3.12 from `/Users/vycdev/eyeloop/venv/bin/python`, numpy, ortools and Apple clang++ with C++17. All library thread environment variables are set to 1 by kb1185_common. Work only in this clone; generated/kb1185 is ignored. The task's original UTC clock is a historical receipt; a future reproduction must use a new task clock and must not overwrite historical outputs or reopen Eye input without authorization.

In a new owned output directory, regenerate stages with the task-local scripts:

1. `kb1185_stage0.py`: pins, explicit book candidate order, downloads, unary positive witnesses and paid-bit calculation.
2. Compile `kb1185_engine.cpp` with `clang++ -O3 -std=c++17`; use `kb1185_limit.py --mode libproc` on the direct owned command. Run `kb1185_lm.py` for all float32 log tables. Run `kb1185_source.py` for seeds 1185100000–3. PREPILOT_AMENDMENT1185 fixes the unconditioned 1065 source, not the unsuccessful 1086 bridge source.
3. `kb1185_controls.py`, `kb1185_stage1.py`, `kb1185_fallback.py`: reduced exact controls, full supplied-key/mutant controls, 48 exposed full beams, depth bisection, and 12 exposed limited-discrepancy calls.
4. `kb1185_cpcontrols.py`: exact sparse-circuit prechecks, including four full supplied-key cases. Compile the pinned `scripts/rt1065_native.cpp` to task-local `independent.dylib` using `-O2 -std=c++17 -dynamiclib` for the null detector.
5. `kb1185_stage3.py`: writes and pushes FREEZE1185 before authenticated raw access, then generates six iid, six opening-conditioned and four strict parent controls. Uses two serial-library workers for exact language-free horizon bisection, 60-second calls with 120-second reruns for UNKNOWN. No language decoder is released by the failed pilot.
6. `kb1185_replay.py` and `kb1185_close.py`: independent physical-card/key replay, exact source/null seed regeneration, manifests, own-child resource audit and final report/pending rows.

The original calls have concrete input/output hashes, direct-child supervision receipts and UTC stage checks. Owner-gate cases were reserved but not generated because POWERED failed. There is no fresh-ladder or owner-gate credit, and no original-key identifiability claim. Naming completion and unused map entries are physical witnesses, not recovered original secrets. These are locally generated puzzle controls only.

The delivered closeout order after the frozen primary comparison is `kb1185_budget60.py`, `kb1185_direct_replay.py`, `kb1185_replay.py`, then `kb1185_close.py`. BUDGET_PRECISION1185 preserves the native adapter's original one-second reserve and reruns all eight capped exposed fallback cases at 61 nominal seconds, giving 60 full native search seconds. All original full-beam calls finished before the original nonbinding limit. REPLAY_FREEZE1185 is pushed before the independently encoded Eye-boundary checks; those use only the existing authenticated task-local packet, without reopening the raw source or running a language decoder.
