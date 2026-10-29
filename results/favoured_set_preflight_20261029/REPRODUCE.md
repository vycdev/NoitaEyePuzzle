# Step 114 reproduction

Run from repository root, with Python 3.12 and NumPy. The script sets numerical thread pools to one before NumPy import. Its estimator accepts only `S`, id, trial, language and book; it discards key, plaintext, trace and other fields. Source files are read-only. Estimate output creation is exclusive: move or remove the two ignored estimate files first only in a disposable copy, preserving the committed seals. Do not rerun over the archived receipts.

```
/Users/vycdev/eyeloop/venv/bin/python results/favoured_set_preflight_20261029/step114_audit.py pilot estimate
/Users/vycdev/eyeloop/venv/bin/python results/favoured_set_preflight_20261029/step114_audit.py pilot evaluate
# Only after pilot PASS:
/Users/vycdev/eyeloop/venv/bin/python results/favoured_set_preflight_20261029/step114_audit.py confirm estimate
/Users/vycdev/eyeloop/venv/bin/python results/favoured_set_preflight_20261029/step114_audit.py confirm evaluate
/Users/vycdev/eyeloop/venv/bin/python results/favoured_set_preflight_20261029/step114_recount.py
```

`PROTOCOL.json` was sealed before pilot estimates; seed, cohorts, masks and tests are fixed there. Evaluation verifies the relevant estimate SHA256 before accessing planted favourites. Confirmation is saved, pre-existing data and fresh to this audit, not newly generated plants. The randomization test draws independent random subsets for each heldout fold within each packet, with fixed denominator and add-one correction; it is conditional on saved heldout counts and does not establish an exchangeable generative null for correlated folds. The observed uniform control failure makes this distinction material.
