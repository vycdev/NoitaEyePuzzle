# Reproduce the permitted842 scope

Use a fresh checkout with this task's ignored generated storage absent. Preserve
the original receipts; do not delete/reuse its sealed output directories.
No packages, corpus, private fixture, Eye inputs or historical executable needed.
Python3.12standard library, unchanged boot754; one serial worker plus supervisor.
All commands use nonlogin pipes from repository root; one at a time:

```sh
mkdir -p results/no_double_correction_redteam_20261101/generated/tmp results/no_double_correction_redteam_20261101/generated/cache
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/no_double_correction_redteam_20261101/prepare.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/no_double_correction_redteam_20261101/supervise.py probe
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/no_double_correction_redteam_20261101/supervise.py controls
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/no_double_correction_redteam_20261101/supervise.py pilot_A
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/no_double_correction_redteam_20261101/supervise.py pilot_B
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/no_double_correction_redteam_20261101/supervise.py mutant_edit
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/no_double_correction_redteam_20261101/supervise.py mutant_decode
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/no_double_correction_redteam_20261101/receipts.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/no_double_correction_redteam_20261101/history_check.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/no_double_correction_redteam_20261101/finish.py
```

No main commands: the literal pre-main rule blocks them. Four cold/mutant full
catalogues plus386controls produce64614physical observations, not a completed
six-catalogue replication. Runtime UTC/CPU/hash values change on regeneration;
mathematical invariants and fault row counts must agree. No random seed.
Original freeze e2c52f53 at17:35:54Z and source blobs are pinned. The four
historical committed inputs are read only after own seals; no ignored data or
other clone is needed. receipts/finish are post-seal bookkeeping, not replacements
for the frozen constructor/observer/parser/consumer. Scientific files must remain
identical to the original frozen blobs, including through rebases.
