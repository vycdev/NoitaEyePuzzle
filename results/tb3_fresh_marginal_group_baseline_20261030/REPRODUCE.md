# Reproduction

Run from the repository root on the named Mac, with the pinned lane-2 factory inputs and the nine public book paths listed in INPUT_CLOSURE.json available unchanged. Use a new destination under this task's ignored `generated/` directory; it must not exist. This command regenerates both cohorts, nulls, independent counts, whole-group bootstrap draws, status and numerical reports, then compares every substantive output byte for byte with the sealed run. It does not alter the scientific seal or rewrite the original files. Clock override in this later-reproduction helper removes the original-run deadline, not the frozen jobs or scientific settings.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/tb3_fresh_marginal_group_baseline_20261030/reproduce_366.py results/tb3_fresh_marginal_group_baseline_20261030/generated/NEW_REPRODUCTION
```

The original run used `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/tb3_fresh_marginal_group_baseline_20261030/run_366.py` after the fixture and 16-record V2 preparation replay; it is not safe to rerun into existing names. Extra checks are `.../audit_366.py`, `.../extra_fixture_366.py`, and `.../rehash_audit_366.py`; the latter two require their own nonexistent generated destinations. Historical named replay used `worker_historical_366.cjs`, EDIT_NAMESPACE=121000000 and the exact lane-8 `generated/replay_jobs.json` and `generated/replay_packets.jsonl`.

The continuation accepts an empty destination under this task’s `generated/` directory. For example, from the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/tb3_fresh_marginal_group_baseline_20261030/continuation_366.py results/tb3_fresh_marginal_group_baseline_20261030/generated/NEW_CONTINUATION
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/tb3_fresh_marginal_group_baseline_20261030/render_366.py results/tb3_fresh_marginal_group_baseline_20261030/generated/NEW_CONTINUATION/main results/tb3_fresh_marginal_group_baseline_20261030/generated/NEW_CONTINUATION/report.md
```

The continuation reconstructs the original frozen jobs, not fresh draws. Its regenerated report and status seal cannot retroactively precede exposure of the original results.
