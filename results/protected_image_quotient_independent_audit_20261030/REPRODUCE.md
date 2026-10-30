# Exploratory reproduction

From repository root, with one thread:

```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 results/protected_image_quotient_independent_audit_20261030/rehearse.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 results/protected_image_quotient_independent_audit_20261030/audit.py pilot
```

The named lane4 PROTOCOL.json must be present. These commands regenerate the two exploratory endpoint records in ignored task storage and append clock entries; they do not perform the missing binding rehearsal or full census. The pre-pilot FREEZE and original report are not rewritten by the pilot command.
