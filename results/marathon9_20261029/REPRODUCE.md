# Reproduce marathon9 (step95/lane3)

Use a separate checkout of the delivered commit and Python3.12 with SciPy plus Node and clang++. No install or Eye array is needed. Keep all historical modules unchanged; their transitive code hashes, book hashes, four step92 reference bulk hashes and exact absolute paths are in PROTOCOL.json. The lane1 clone supplies read-only public books; lane2 supplies read-only step92 packets/scores. If an exact historical input is absent, document a blocker rather than replacing it. Do not write another clone.

Delivered protocols are immutable. For a clean replay, preserve them and their SHA files; empty only the task-owned generated directory and replace CLOCK_BASE/CLOCK with a new UTC/monotonic anchor under a fresh 10800-second cap. The run.py freeze command describes the historical freeze/oracles but MUST NOT overwrite delivered protocols. The bootstrap command below re-executes the oracle specification against the same saved step92 main files, compares all four complete lines and saved scores, and compiles unchanged scripts/repetition_counter_20261029.cpp into generated/marathon9_counter. Preserve the existing calibration 26.62280701754386. No new m16/full reference is drawn.

From repository root, with NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle, one numerical/UV thread and task-local TMPDIR/XDG_CACHE_HOME/Python caches:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_bootstrap.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_resume.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_resume.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_solvers.py run
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_bootstrap.py finish
node --single-threaded --v8-pool-size=1 results/marathon9_20261029/marathon9_validate.cjs
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_validate.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_deliver.py receipts
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_run.py manifest
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon9_20261029/marathon9_deliver.py report
```

run.py is preserved byte-for-byte at its original protocol pin. resume.py fixes an operational native-audit issue: native `above` can terminate while counting relations before closure DFS. That early-stop case gets a second unchanged native call with all relation-exclusion flags1; those flags do not affect closure counts. Both card thresholds must agree independently. The initial partial score output is preserved in generated/pilot_scores.jsonl and not used in any aggregate. Resume writes completed score files; it reuses existing packets only for an interrupted scoring replay, never replaces a packet. The original failed invocation precedes this adapter in CLOCK. OPERATIONS_ADDENDUM pins the adapter before completed rescoring.

Fresh pilot namespace95010000 is32balanced EN/FI per12laws; main95100000 is128per selectedC3,BR,AT,LC,CH8,RG. Always use frozen priority and pilots; no survivor reranking. Main and pilot are separate. Five survivors remain CUT; no main score is imputed. Full card and S2 use identical packets. Scope8 closure counter is unchanged; native ABOVE gives a lower bound, not an exact count above its cutoff.

StageC uses a separate pre-plant solver protocol/hash. The two selected methods use a STRONG CHOSEN RESET-CRIB oracle and uniform tiny letters, N11/13/17,A5/6/7,m2/3/3. Only terminal ciphertext is visible to learners. All learned functions are sealed before planted-key validation. The trueS is used only by the evaluator for model-membership certification in learned coordinates. Do not mistake this for common-S inference or a comparable step84 speedup. The fixed Hankel budget retains rank failures.

StageD is SKIPPED with zero Eye reads. No target CLI, cached Eye array, scratch/private fixture, or other pending file is needed. No shared ledger/map build is permitted for this lane. Required artifact-budget command after staging owned files: `/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py`.

Compare deterministic packet and learned-key hashes in GENERATED_MANIFEST; timing logs/native binary hashes can differ across builds. Full native audit rows live in ignored generated, with compact committed summaries. All outputs/cache/temp/bulk stay task-local. At most one controller and one awaited single-thread worker, never a detached helper.
