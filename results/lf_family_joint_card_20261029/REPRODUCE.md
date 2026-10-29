# Reproduction

Python3.12 and scipy in `/Users/vycdev/eyeloop/venv`, Node built-ins; no install.
One serial worker; all numerical pools1 and Node `--single-threaded --v8-pool-size=1`.
All generated outputs/caches stay in this task's ignored `generated/` directory.
The nine public books and unchanged executable closure are pinned in STUDY_SEAL.json
and the historical295 INPUTS.json. No Eye arrays or private fixtures are needed.

Original sequence: theory_check.py (exact only), complete-carrier precheck,
study.py (freeze ->16 development ->32 calibration/power ->128 main), audit.py,
lf4_equivalence.cjs, intervals.py, report.py, run_scope.py, delivery.py.

Do **not** rerun study.py against the historical destinations: producers use
exclusive creation. The safe replay below creates a fresh named prefix and verifies
the original packet and score hashes. Pick a previously unused tag. It does not
change the protocol, selection, scientific streams or original aggregates:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf_family_joint_card_20261029/replay.py fresh_tag
```

The exact theory check is deterministic: all specified N<=9 permutations,
support subsets and common continuation words, plus two independent exact
full-mask dynamic-programming representations. theory_check.py overwrites only
its own receipt and appends the clock, so delivery hashes may change on a rerun;
the fixed scientific counts must not change. The hidden-action toy is separate
from the five forced-eight-input fixtures and the sampled production prior.

`CASES.csv` contains all1504 scientific packet scores, including688 nulls.
Full public-text plants, keys, ciphertexts, job lists, logs and closed score
streams are ignored bulk listed in GENERATED_MANIFEST.json. The report's
empirical ranges are prediction ranges, not confidence intervals for the Eye.
BOOK_STRATIFIED_INTERVALS.json is a post-seal conservative interval refinement;
the frozen binomial intervals and verdict remain preserved in VERDICT.json.
