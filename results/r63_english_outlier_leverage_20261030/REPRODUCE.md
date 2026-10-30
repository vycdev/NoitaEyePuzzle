# Reproduction

Run from the lane-10 repository with one worker and one numerical thread. UTC start 2026-10-30T11:01:07Z; use the original two-hour hard cap and 20-minute reserve for a new run. The generated destination must be empty before recreating it; preserve existing receipts. The input root is the completed lane-1 `results/r63_held_out_card_20261030/generated/main/`; authentication pins are in `AUTH_INVENTORY.json`. The copied generator closure and public books are in this task's ignored `generated/mirror/`, with hashes in `GENERATED_MANIFEST.json`. Only source/key generation and the 644 packet's canonical H are shared; the task's physical replay, slow discovery, coordinates, corner test, and rank/deletion consumer are independently expressed.

Set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1` for every Python command; invoke `/Users/vycdev/eyeloop/venv/bin/python` directly. Bootstrap seed is 66820261030, 2,000 whole-block draws; 644's source edit namespace is 644000000, and exact trials are in `PRESELECTION.json`. The worker invocation in `pilot.py` uses `node --single-threaded --v8-pool-size=1` and the isolated source mirror with repository-local `TMPDIR` and `XDG_CACHE_HOME`.

Commands, in the recorded order (paths relative to this result directory):

1. `python inventory.py`, `python controls.py`, `python mutant_controls.py`, `python consumer_controls.py`, `python rebuild_control.py`, `python preselect.py`. The first consumer reversal control was insufficient; the strict version in the current file was run only after census. Recorded expectation fixes and the interrupted slow bootstrap are in `CONTROL_ATTEMPTS.json`.
2. Copy 644 `reused611/`, `worker621.cjs`, and `generated/public/` into an empty `generated/mirror/` as in the original task; run `python pilot.py`. Require `PILOT.json` status RELEASED before `python main.py`. The main runner writes `generated/rows.jsonl` exclusively and stops at the reserved delivery boundary.
3. `python finalize.py`, `python full_rebuild.py`, `python pairing.py`, `python report_tables.py`, `python manifest.py`. Bootstrap is repeated canonically in finalize. Full rebuild compares independently expressed exact-fraction ranks, all book distributions, and nine-decimal canonical JSON/Markdown; the scientific JSON retains unrounded results.
4. Stage only this result directory and the two named notes, run `python scripts/check_artifact_budget.py` and `git diff --cached --check`, then commit and push.

Here `python` in the numbered commands denotes the absolute interpreter above. This run exposed a post-census control-order gap; rerunning the current tests cannot retroactively change that history.
