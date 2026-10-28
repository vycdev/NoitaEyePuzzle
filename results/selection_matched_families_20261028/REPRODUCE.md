# Reproduce the selection-matched comparison

Dependencies: Node, Python 3.12, NumPy and SciPy. Existing local packages suffice; no download, private fixture, historical answer, game or raw Eye input is needed. Exactly nine public book paths and byte hashes appear in PROTOCOL.json. The saved iteration59 packet/windows/statistics are explicitly pinned there. Do not run a broad input search.

Historical output receipts are append-only. Reproduce in a separate checkout with an empty task result directory, preserving this checkout and its committed receipts. On a later date, update only the start/clock anchors in the new checkout's `selection_matched_families_20261028.py` and `selection_matched_families_null_20261028.cjs` before freezing; keep laws, sources, counts, seeds, statistics and decisions unchanged. Record the new protocol/source hashes and timestamps; do not claim byte-identical timing receipts. The original source-capacity obstruction and source-allocation clarification must remain disclosed. Raw distribution rows are deterministic under the recorded source code and seeds, independent of timestamps.

From that checkout, keep all caches and workers local:

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export UV_THREADPOOL_SIZE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR=$PWD/results/selection_matched_families_20261028/generated/tmp
export TMP=$TMPDIR TEMP=$TMPDIR
export PYTHONPYCACHEPREFIX=$PWD/results/selection_matched_families_20261028/generated/pycache
export XDG_CACHE_HOME=$PWD/results/selection_matched_families_20261028/generated/cache
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
python scripts/selection_matched_families_20261028.py freeze
python scripts/selection_matched_families_prepare_20261028.py starts
python scripts/selection_matched_families_prepare_20261028.py sources
python scripts/selection_matched_families_prepare_20261028.py allocation
node --v8-pool-size=1 scripts/selection_matched_families_null_20261028.cjs
python scripts/selection_matched_families_diagnostics_20261028.py
node --v8-pool-size=1 scripts/selection_matched_families_null_audit_20261028.cjs
node --v8-pool-size=1 scripts/selection_matched_families_plants_20261028.cjs 0
python scripts/selection_matched_families_run_20261028.py
python scripts/selection_matched_families_audit_20261028.py
python scripts/selection_matched_families_scores_20261028.py seal
python scripts/selection_matched_families_scores_20261028.py validate
python scripts/selection_matched_families_scores_20261028.py score
node --v8-pool-size=1 scripts/selection_matched_families_stage5_20261028.cjs
python scripts/selection_matched_families_report_20261028.py outlier
python scripts/selection_matched_families_report_20261028.py report
python scripts/selection_matched_families_report_20261028.py inventory
python scripts/build_research_map.py
node --v8-pool-size=1 tests/test_research_map.cjs
```

The original execution initially overlapped the independent null worker with a sequential plant worker. Reproduction may run them serially as above. Both schedules use the same independent streams. The first plant law was launched directly, then the owned-child Python controller attempted the remaining ten laws sequentially. The controller waits for its child, reserves20minutes for closeout and terminates only that child if its own timeout is reached. A transient model/network interruption left nine laws complete and1,281nonabelian rows saved; the final two cohorts were then run directly in parallel. The interrupted prefix/log are preserved, and the same nonabelian case IDs/seeds were replayed and byte-compared against that prefix. No distribution count, source, seed or statistic changed; all interruption time was charged to the original cap. No other process is queried or changed. No subagents.

Null seeds: `202610281942+100000000+chain*1000003`, eight chains. Starts: identity and seven maximum-weight assignments using NumPy default_rng seed `202610281942+110000000+chain*1009`. Every chain burns65,536proposals, then retains2,048draws thinned by256proposals. Fifteen of16proposal choices are transpositions; one of16chooses a source cycle length2..83. Conditional residual shuffles continue each chain's RNG stream. Rank-normalized and folded split R-hat must both be<1.05; bulk and tail ESS must each be≥400 for changed-position and extra-count traces. All16,384draws are retained. The p-value endpoints are extras≥13, strength5extras≥3 and global maximum distinct pair offsets≥4, with inclusive add-one tails and Bonferroni3. Uniform stationary law is for feasible P, followed by conditional residuals, not uniform final packets. Empirical diagnostics do not prove finite-time stationarity.

P1 uses the unchanged natural-tree constructor and round2source function. Its entire nine-book support has only38potential disjoint cases under an upper bound that ignores further overlap. No P1 main, power or control draws exist. Do not silently fill this missing arm by reusing roots, manufacturing forks or downloading books. `SOURCE_CAPACITY.json` also records the initially overrestrictive hypothetical-P1 reservation; `P2_ALLOCATION_CLARIFICATION.json` is preserved beside the initial protocol.

P2 source slots: all complete200-character intervals starting0,200,... per book, shuffled with `202610281942+310000000+bookIndex*1009`. Trial uses book `trial mod9` and slot `floor(trial/9)`. Source RNG seed is `202610281942+300000000+trial*107`. Main trials0..4095, power4096..4113, control4114..4153; natural source excerpts are disjoint across all4,154cases, reused only to pair different laws. Key seed is `202610281942+400000000+lawIndex*900001+70000000+trial*109`. Laws are ordered in PROTOCOL.json. The nine-variant source, exact opening tree and12%post-opening substitution algorithm are unchanged from iteration59. Every packet checks exact supplied-key decryption, the36-pair opening tree, all lengths and no doubles. Empty detector outputs remain zeros.

Per-law ignored JSONL rows store all eight endpoint families, source case/book/start and richest-pair offsets. First18packets/law are retained solely for independent card-to-slot and modular-linear controls, with known public planted text/keys. The full F3 calculation uses detector-selected maps in both targets and plants; its implementation is checked by a separate full83+mvariable modular elimination. No raw Eye detection is rerun. `score` uses only saved Eye statistics/arrows after simulation sealing and validation; the output refuses a second scoring pass.

Primary calibration uses first512plants for marginal reference tails and remaining3,584for joint calibration. Two-sided inclusive reference tails on passage/closure counts yield maximum negative-log nonconformity; calibration p has denominator3,585. Correction stays22even with missing P1. Available P2power/control cases are18/40; the full36/80validation cannot pass because P1 is missing. All family labels are descriptive. Secondary endpoint quantiles/ranks do not supply new rejection claims.

Stage5runs only with at least40minutes left. It describes the frozen typical-model subset (own-law corrected primary p≥.05), exact source repetition and richest-pair offsets. It does not recover text or infer necessary Eye repetition. All per-draw files and public normalized corpora remain ignored; GENERATED_MANIFEST.json records direct owned file sizes and hashes without traversing historical directories or the publication checkout.

After staging only owned compact scripts/receipts plus the ledger, map and generated map HTML, run:

```sh
python scripts/check_artifact_budget.py
```

If the original index rejects writes, use the repository-local isolated publication checkout and run these checks against its actual staged index. Commit and push the reviewed changes to origin main; rebase if rejected. Git publication is owner-authorized; no external research post is made.
