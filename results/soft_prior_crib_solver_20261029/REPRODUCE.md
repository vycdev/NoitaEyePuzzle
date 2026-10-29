# Reproduction and compact receipts

Working directory is the repository root. Python is `/Users/vycdev/eyeloop/venv/bin/python` (3.12); no package installation or network access was needed. Set `PYTHONDONTWRITEBYTECODE=1`. All numeric thread counts are set to one by common.py. Use only one scientific process at a time.

The scientific generator is imported byte-for-byte from `results/differential_crib_solver_20261029/model.py`; precheck.py checks the exact historical packet and answer hashes without writing the older result directory. Module paths/hashes are pinned in MODULE_PINS.json. No books, step123, step147 or Eye input is required.

The original recorded sequence was:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/soft_prior_crib_solver_20261029/precheck.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/soft_prior_crib_solver_20261029/validate.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/soft_prior_crib_solver_20261029/freeze.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -u results/soft_prior_crib_solver_20261029/calibrate.py
```

The last command exhausted control construction on excluded development case157000000, before completing any calibration case. Its log, generated packet/key and compact construction-failure receipt are retained. A deterministic replay of that prefix sampler produced CALIBRATION_CONSTRUCTION_FAILURE.json. It loops t=1,2,4,6, four corruption counts1,2,3,4 at each t, starting `control_rng(157000000)`; it stops after the first20000-draw exhaustion. This replay does not compute a new source score or enter the eight-case calibration count.

The construction-only repair is reproduced by amend_freeze.py, retaining all original frozen bytes. It changes t=1,2,4,6 to t=1,1,2,2 (eight controls at each distinct t) and fresh tags to157000100–107. The script was transcribed from the exact executed repair command after sealing; it is not itself part of the frozen scientific implementation. The generated calibrate_v2.py is pinned in PROTOCOL_V2_SEAL.json.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/soft_prior_crib_solver_20261029/amend_freeze.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -u results/soft_prior_crib_solver_20261029/calibrate_v2.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/soft_prior_crib_solver_20261029/audit.py
node results/soft_prior_crib_solver_20261029/verify.cjs
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/soft_prior_crib_solver_20261029/finalize.py
```

Those commands document regeneration; do **not** rerun against the preserved receipt directory. Use a fresh disposable copy of the exact task files and unchanged step142 dependency paths, with a new start-clock baseline, to avoid overwriting historical clocks/seals. Source/data hashes and scientific scores are deterministic; clocks and seal timestamps are not expected to reproduce. Regeneration is a replay, not fresh validation.

calibrate_v2.py receives known keys for deliberate wrong-key calibration. It does not receive the true source latents in its score. Calibration is oracle-initialized and makes no blind ciphertext-only recovery claim. All 512 starting physical alternatives are distinct within their own case; 467 terminal physical alternatives remain after hill climbing. Local-optimum scans exclude the exact planted physical tuple and include every legal single transposition-factor replacement in that domain.

The score sums source latents exactly, omitting only the common final-tree rejection normalizer. It uses a uniform prior over legal factorized keys. `-inf` denotes failed full decode or zero source support; the JSON representation is a string. Table gap medians retain extended-real infinity as frozen. Finite-gap medians are a separate post-calibration diagnostic, not a revised pass rule.

search.py and recover.py contain the frozen, **unexecuted** conditional recovery pipeline. Both refuse Stage2 when CALIBRATION.json has `pass:false`; no recovery generated directory exists. The source-independent physical CP code is imported unchanged from the pinned historical solver, with a task-local IO/clock shim so no old receipt can be written. A 900-second one-thread CP enumeration would populate a posterior beam of width8, then outputs would be sealed before grading. This implementation is supplied for review, not claimed as validated recovery behavior.

GENERATED_MANIFEST.json includes every retained ignored packet/key/log and per-case audit row, excluding only transient task-local cache/tmp. No generated blob is committed. Scientific validation is in VALIDATION.json, AUDIT.json and INDEPENDENT_REPLAY.json. Historical pins and both implementation seals are rechecked at closeout.

Only the new result directory, the report and notes/pending/step157_IDEAS_ROWS.md are staged. Run `python scripts/check_artifact_budget.py` with the explicit venv executable on those staged changes. Shared ledger/map build is owned by lane1 and is not run here.
