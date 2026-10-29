# Reproduce step 92 finite-m card and S2

Use the delivered commit in a separate checkout; preserve all historical receipts and generated data. Python 3.12 with SciPy and Node are sufficient; this run used the owner venv and required no installation/network download. Source books and production code are individually pinned in PROTOCOL.json. The lane-1 clone at `/Users/vycdev/code/NoitaEyePuzzle` supplies read-only public books and step-90 synthetic oracle packets. No Eye array is needed or permitted.

The protocol SHA is frozen before plants. Do not overwrite or re-freeze delivered receipts. For a reproducibility replay, retain that protocol and its pins unchanged; use a separate checkout at the identical absolute root or explicitly document path relocation. Start with an empty task-owned generated directory, restore the committed receipts from the delivered commit, and replace CLOCK_BASE.json with a fresh UTC start_utc/anchor_utc and monotonic anchor under a new 10,800-second cap. Empty CLOCK.jsonl. The immutable code START constant belongs to the original freeze only; later stages use CLOCK_BASE and can be replayed unchanged.

All output writes go to `results/finite_m_card_s2_20261029/`, requested report and step92 pending file. TMPDIR, XDG_CACHE_HOME and Python caches are task-local under ignored generated. The controller sets all numeric/UV pools to one and launches a single awaited `node --single-threaded --v8-pool-size=1` child. At most two processes, no detached helpers.

From repository root, run sequentially (absolute Python path on the owner Mac):

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py secondary
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py validation
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/deliver.py checks
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py manifest
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/deliver.py reproduce
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/deliver.py report
```

Only proceed to main if PILOT.pass_gate is true. A failed oracle stops the run. Secondary is nonblocking and only starts with at least 45 minutes remaining. All packet files exclusive-create; rerunning in place fails rather than replacing a prior packet. Preserve and compare GENERATED_MANIFEST size/SHA values, excluding timing metadata/logs as appropriate. Historical oracle input files must remain byte-identical to their committed manifests; absent oracle inputs are a blocker, not license to make a new fixture.

Seed allocation, balanced book/language order, same-trial source pairing, integer m24 support, card rule and S2 rule are in PROTOCOL. Pilot namespace 92000000 is disjoint from main92100000, route secondary92200000 and no-copy secondary92300000. Main n256 is fresh and does not include pilot or history. Six scalar endpoints are inclusive ranks7/250; each structure item needs26/256; doubles kill. FIT requires every card item and66 containment only. Pair-removal48 remains descriptive. No interpolation or parameter tuning is permitted.

Historical b pooling uses only exact named saved score files: step76 confirm_statistics.json and step89 default m8 pilot scores are available and pinned; step82 fresh_scored.jsonl is absent on this Mac and is skipped. No old packet is counted as fresh. Deduplicate historical identities by law/trial/key hash; tail is inclusive b>=stored exact Eye with two-sided95% Clopper–Pearson intervals. This changes no historical verdict.

Validation independently recomputes flatness, b, T_b and all S2 fields on20 seeded-random main packets. Every packet roundtrips under its supplied key, with the exact opening tree and zero doubles. Eight main packets regenerate from exact jobs; output fields match. All measured opportunities equal1152/1120. Only stored Eye scalars/counts are used. Do not invoke historical eye modes, read cached Eye arrays, search scratch, or touch the concurrent step91 red-team directory.

Before committing only owned files, run the required staged artifact check with the owner venv Python: `python -B scripts/check_artifact_budget.py` (use its absolute path if python is absent from the shell PATH). Do not build the research map or update shared ledger files in this lane. Git push/rebase time remains charged.
