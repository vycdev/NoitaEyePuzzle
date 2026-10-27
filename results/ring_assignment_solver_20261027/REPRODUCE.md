# Synthetic ring-assignment reproduction

This owner-directed Tier1 run starts conservatively at2026-10-27 18:31:00UTC and has one14,400measured-awake-second cap, including closeout. First-stage results must seal/reveal before3,600seconds from that start. Do not restart its clock or overwrite exclusive-create receipts. A separately authorized reproduction needs a new owned output directory, clock and fresh seeds. No command here accesses Eye input or runs an owner gate.

All input paths, owned paths and historical hashes are in SCOPE.json. Only explicit public corpora/frozen language tables and named source definitions are read. Historical Python is parsed with AST and only named functions loaded; its top-level code never executes. Existing repository-local OR-Tools is used; no install/download. Python uses-B; controller sets TEMP/TMP/PIP_CACHE_DIR/PYTHONDONTWRITEBYTECODE to this run's generated directories before child/build work. Standalone QA must use the same repository-local temp/cache environment.

The assignment binary is built from the new source and an ignored `ring_coverage_definitions.inc`, copied byte-for-byte from the historical coverage C++ prefix before main. This avoids the nested main-macro collision caught by the first failed build, which occurred before plant generation. Naming likewise prepends historical substitution definitions unchanged. Native Wake RAII requests system-required execution and resets on exit; per-case times use QueryUnbiasedInterruptTime, not CPU time.

Actual sequence:

```powershell
python -B scripts/ring_assignment_solver_20261027.py setup
# First setup stopped on compile-only main redefinition; corrected adapter and resumed.
python -B scripts/ring_assignment_solver_20261027.py stage1
# A separate task-owned continuation waited for RESULTS_STAGE1.json, then:
python -B scripts/ring_assignment_solver_20261027.py continuation
```

`setup` freezes stage1 before eight fresh plants, builds native components and validates120paired exhaustive tiny assignment/DP controls. `stage1` runs supplied-phi/bank and supplied-phi-only cohorts:300scoverage (early full stop),30sordinary naming for complete tokens,180sjoint language/swap search, four workers. Both cohorts seal before accuracy reveal. `continuation` waits only for this run's stage1 receipt, then freezes stage2, performs the X-supplied and nothing-supplied assignment/pipeline ladders, generates8random no-double and8generic multi-cycle controls, runs identical unknown pipelines, seals both cohorts, then evaluates. Stage2 reuses already evaluated plants for component diagnosis, not fresh validation. All new truth remains under owned generated/truth, never passed to workers. Input separation under a sharedOS user is not security isolation.

Stage2 X-supplied input is sanitized to identity phi plus bank only; the exact Hungarian solution overwrites every coordinate. Unknown initialization tries pure CP horizons24/16/12/8/4/2 at10s/max60s before60sHungarian/DP alternation, including random restarts. All times/seeds/settings and score conventions are in PROTOCOL_STAGE1/2.json. Deterministic input replay is audited; elapsed-limited stochastic outputs may differ with shared load/hardware. No main-case answer changes any frozen C++ search source/binary or null settings.

Closeout:

```powershell
python -B scripts/ring_assignment_closeout_20261027.py characterize
python -B scripts/ring_assignment_closeout_20261027.py certify_x
python -B scripts/ring_assignment_closeout_20261027.py audit
python -B scripts/ring_assignment_closeout_20261027.py summary
python -B scripts/ring_assignment_closeout_20261027.py reproduce
python -B scripts/ring_assignment_closeout_20261027.py report
python -B scripts/ring_assignment_closeout_20261027.py documents
python -B scripts/ring_assignment_closeout_20261027.py manifest
python -B scripts/build_research_map.py
node tests/test_research_map.cjs
git diff --check
# Stage only owned compact sources/reports/receipts; retain ignored bulk.
python -B scripts/check_artifact_budget.py
git commit
git push
```

No original historical source/receipt is overwritten. New binaries, keys/plaintext bulk, caches and logs remain ignored with exact SHA-256/size inventory. No external posting, game/saves/login, private fixture/historical answer, process/settings/power or event-log intervention. Gate readiness requires at least3/4exact unknown plaintexts separately EN/FI plus clean matched-null behavior. Only a frozen draft would be allowed on success; this run never executes an owner gate or fits actual input.
