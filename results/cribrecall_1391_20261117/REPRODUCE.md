# CRIBRECALL 1391 reproduction

Use macOS on Apple Silicon, Python 3.12 with NumPy, the system clang++, and at most two numerical workers. Work in a separate checkout. Use a new task-local start receipt and ignore both generated directories. The scripts check measured macOS uptime against the 12,600-second limit.

## PORTFOLIO archive and grading

1. Copy the disposable job's `results/portfolio_cont_1372/` to `generated/pc1372_copy/` with `rsync -a --exclude='cache/' --exclude='tmp/'`. Preserve the finished copy if the disposable checkout is no longer present.
2. Run `python -B scripts/cr1391_portfolio.py seals`. This verifies the copied raw output and seal hashes and replaces the five pinned runtime symlinks with local files. Stage and commit the resulting `PORTFOLIO_SEALS.json` before grading.
3. Run `python -B scripts/cr1391_portfolio.py verdict`. This loads the frozen assessment functions without running their historical top-level writes. It verifies the original wave commits and replays both the original and continuation endpoints. Restore missing original 1360 assets only by exact receipt paths and hashes. Stage and commit `PORTFOLIO_VERDICT.json` before opening the English answers.
4. Run `python -B scripts/cr1391_portfolio.py diagnostic` only after that commit. This compares the verified English endpoints to their answers for reporting. The archive includes the launched wrapper from revision `6b5902713`. The later startup-race repair stays in its existing location.

## Crib recall

Run the following commands in order using `/Users/vycdev/eyeloop/venv/bin/python -B`.

1. `scripts/cr1391_pilot.py correctness` uses the exact pins listed in the 1390 scope and the archived 1390 probe. It rebuilds the incremental C entry point and checks the supplied-key en1 replay and seven-card brute-force controls.
2. `scripts/cr1391_pilot.py timing` builds word counts from the exact public-work files in `WORD_SOURCES.json` and replays 45 truth-free prefixes using the earlier sealed proposals. It tests 0.5, 1 and 2 s for C and 10 s for D.
3. `scripts/cr1391_pilot.py freeze` fixes the budget and model choices in `B1_FREEZE.json`. Commit the freeze before running `scripts/cr1391_pilot.py generate`. The generation process receives development packets, prefixes and model tables. The scoring function has no answer input.
4. Commit `B1_CANDIDATE_SEAL.json` before `scripts/cr1391_pilot.py grade`. The grader verifies these pins, then opens the development answers and checks true complete words and C prefixes. Rank is within the sealed list. An absent rank can reflect a limited proposal budget or vocabulary, even when the oracle word survives propagation.
5. `scripts/cr1391_manifest.py` writes full per-file bulk manifests under the ignored directories and pins them in the compact tracked manifest. Wall timing and cap outcomes may vary with machine load.

The stage data use synthetic fixtures. The candidate order is deterministic apart from the declared shuffle seeds and resource-dependent cap outcomes.
