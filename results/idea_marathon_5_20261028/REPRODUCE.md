# Reproduce marathon5

Use Node and Python3.12; the experiment needs only their standard libraries. No package install, game, private fixture or historical answer is used. The nine exact public book paths/hashes are in `PROTOCOL.json`; all were present. No broad input discovery is needed.

The result directory is append-only during a run. Existing committed receipts must be preserved. For a reproduction, use a separate repository checkout, copy the same pinned public books into the exact paths, and create a fresh `results/idea_marathon_5_20261028/`. The historical clock helper has a hard October28start: a later reproduction must change only its start/clock in the new checkout, freeze that change and record the new protocol hash. Keep statistics, seeds, counts and decision rule unchanged; do not claim byte-identical clock/source hashes after this clock-only change. Distribution rows are deterministic for the pinned statistics/source code and seeds; timing and checkpoint fields vary.

Set task-local caches and one worker before commands, from the repository root:

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export UV_THREADPOOL_SIZE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR=$PWD/results/idea_marathon_5_20261028/generated/tmp
export TMP=$TMPDIR TEMP=$TMPDIR
export PYTHONPYCACHEPREFIX=$PWD/results/idea_marathon_5_20261028/generated/pycache
export XDG_CACHE_HOME=$PWD/results/idea_marathon_5_20261028/generated/cache
mkdir -p "$TMPDIR"
python scripts/idea_marathon_5_20261028.py freeze
node --v8-pool-size=1 scripts/idea_marathon_5_20261028.cjs observe
node --v8-pool-size=1 scripts/idea_marathon_5_20261028.cjs stats
node --v8-pool-size=1 scripts/idea_marathon_5_20261028.cjs null i
node --v8-pool-size=1 scripts/idea_marathon_5_20261028_controls.cjs
node --v8-pool-size=1 scripts/idea_marathon_5_20261028.cjs null ii
node --v8-pool-size=1 scripts/idea_marathon_5_20261028.cjs plant cycle83_swap1_100
node --v8-pool-size=1 scripts/idea_marathon_5_20261028.cjs plant nonabelian_letter_permutations
python scripts/verify_idea_marathon_5_20261028.py
node --v8-pool-size=1 scripts/idea_marathon_5_20261028_position.cjs
node --v8-pool-size=1 scripts/idea_marathon_5_20261028_mechanisms.cjs
python scripts/idea_marathon_5_20261028_report.py report
node --v8-pool-size=1 scripts/verify_idea_marathon_5_20261028_final.cjs
python scripts/idea_marathon_5_20261028_report.py inventory
python scripts/build_research_map.py
node tests/test_research_map.cjs
```

The sequential controller `scripts/idea_marathon_5_20261028_run.py` executes controls, null(ii), both plant batches and the independent audit after null(i) completes. It uses an own-child timeout, conservative30-minute closeout reserve and30-second sleeping waits; it never queries or changes unrelated processes. All orchestration and waiting counts against the same three-hour cap.

`null_i/null_ii` generate16,384draws each with seed `202610281838 + (100000000 or200000000) + trial*113`. Each block-null draw starts its own finite4,096-proposal chain from identity; no carryover between draws. Opening and per-message multiset checks run for every draw. The unchanged detector is imported from iteration58and its SHA-256checked before each batch. The exact-window extra-accounting convention and finite-sampler limitations are frozen in the protocol and explained in the report.

Plants generate4,096draws per law, using source seed `202610281838+300000000+trial*107` and key seed `202610281838+400000000+(0or10000000)+trial*109`. Source book is `trial mod9`; each source is freshly normalized from the byte-pinned book. The plant source deliberately builds the declared prefix tree and applies12%character edits; it is not the older round2natural-root source. Every message is decoded under its supplied key for verification. First18packets per law are saved solely for independent physical controls.

Every row is retained in ignored `generated/NULL_{i,ii}.jsonl` and `generated/PLANT_<law>.jsonl`; per-family summary receipts contain their byte counts, SHA-256, histograms and quantiles. `GENERATED_MANIFEST.json` inventories exactly the owned generated inputs/distributions/control packets, excluding publication files and caches. No recursive scan of results or scratch is needed.

Stage1uses3endpoints under each of2nulls; Stage2uses3endpoints under block null and2laws; Stage3uses8endpoints under block null. Total23, fixed Bonferroni23and alpha.05. All p-values are inclusive upper add-one tails; no empty-opportunity plant is removed. The groupoid table covers every simple message path and elementary cycle under nonempty time overlap, modulo reversal; arbitrary-length walks are infinite and outside that finite scope.

After staging only compact owned files plus IDEAS/map/HTML, run `python scripts/check_artifact_budget.py`. If the main index is read-only, use the task-local sparse publication checkout, preserving the original checkout and earlier dirty work. Commit and push only the reviewed task changes to `origin main`; rebase if rejected. Git publication is expressly owner-authorized and is the only external write.

The supplemental position-graph certificate has its own pre-calculation scope/hash and no p-value. It verifies every aligned position arc and a spanning-forest cycle basis; induction covers all finite walks, including chains returning to a message at another position. The original23inferential endpoints are unchanged.

Five supplemental mechanism preflights use2,048fresh supplied-chart fixtures each, seed `202610281838+700000000+modelIndex*900001+trial*131`. Their scope is frozen separately before calculation. They reference existing R1/R3/R4/R5/R8endpoints and the same16,384block nulls, with no new Eye statistic or p-value. U5is the existing full_xgak action-table interpreter, so the preserved initial catalog10-new estimate is conservatively corrected to9. These controls demonstrate noncommuting consistent map mechanisms, not complete nine-message cipher laws.

Final multiplicity: preserve the initially frozen23-way values, and conservatively apply28-way Bonferroni to all final claims, charging the five added mechanism preflights even though they reuse primary endpoints. FINAL_MULTIPLICITY.json discloses the timing and rationale. No p-value endpoint, input, null count, source or statistic changes; the final rule only narrows the rejection threshold.
