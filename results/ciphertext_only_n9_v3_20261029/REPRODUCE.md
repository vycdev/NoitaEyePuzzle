# Step316 reproduction / failure preservation

The committed v3 is a failed experimental implementation. `DO_NOT_USE.json` and
`CONDITIONAL_ACTION_CHECK.json` are binding. Do not run a gate with it. Current
task stopped at that failure; the following commands describe reproduction in
a new authorized task/fresh task directory, not continuation of this run.

Use `/Users/vycdev/eyeloop/venv/bin/python` (3.12), NumPy, and clang++ C++17.
No installation/network/corpus is required. All numerical thread variables are
set to1 by `common.py`; one computational child is used. Create generated/tmp,
generated/solver, generated/evaluator and a fresh START.json with current UTC,
monotonic and14400s cap. Historical imports are exact paths under
full_partition_scaling_20261029 plus its read-only model dependencies. Only the
eight N7 development posteriors197450000..007 are allowed; other56 are excluded.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v3_20261029/experiment316.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v3_20261029/verify316.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v3_20261029/exact_control316.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v3_20261029/analyze316.py
```

The protocol fixes the priority schedule and every seed before generation.
Timed counts vary with load. Stage1 requires144 native minutes for all72 N9
runs, so its75-minute stage cap produced30 N9 runs plus4 N7 controls. Native
per-run120s and whole-case210s remain unchanged. Saved seals/manifests identify
the actual run. This is partial requested replication, never72-run completion.

V3 construction: run build316.py, then compile search316.cpp with
`TMPDIR=<task>/generated/tmp clang++ -O3 -std=c++17 <task>/search316.cpp -o <task>/generated/search316`.
The builder preserves the v2 action-domain function byte-for-byte. The exact
frozen V3_PROTOCOL.json has four independent60s seeds,330s whole-case cap,
raw draw-weighted pooling, same exact source/ball/null rules and0.8 bootstrap
stability target. No adaptive extension beyond four seeds was allowed.

`controls316.py` reconstructs the fixed native reference harness and32 full-size
supplied/perturbed bases in natural/constrained/reversed orders. It is expected
to fail at316100002, perturbed S[0]/S[1], mode1 (generated/fixed10_1.*).
Do not execute validate316.py/campaign316.py after that failure. The gate
drivers were prepared but never executed; they check failed prerequisites.

Closeout alone uses audit316.py then finalize316.py. audit316 replays existing
seeds, physical outputs, pins and seals; it never searches. finalize316 writes
the note, own pending handoff and summaries, never any shared ledger/map.
GENERATED_MANIFEST.json lists ignored bulk with bytes/SHA256. A pre-grading
analysis correction retains generated/frozen_analysis316_v1.py and original
ANALYSIS_FREEZE.json alongside ANALYSIS_CORRECTION.json; no v2 code changed.

Stage only this result directory (excluding ignored generated), the exact note,
and notes/pending/step316_IDEAS_ROWS.md. Run the venv Python on
scripts/check_artifact_budget.py before committing. No research-map build.
