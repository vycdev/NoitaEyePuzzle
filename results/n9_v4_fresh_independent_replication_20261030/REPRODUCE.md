# Step 418 reproduction and replay

The scientific protocol and source/binary hashes are in `PROTOCOL418.json` and `FREEZE418.json`. The native search is time-bounded: do not expect a new search under a different load to reproduce its catalogue. The original sealed input, evaluator, native and output files, certificates, access logs and rebuilds remain in ignored `generated/` and are listed with sizes and SHA-256 in `GENERATED_MANIFEST.json`.

For a replay, preserve the committed receipts and first check the generated manifest. Set `TMPDIR` and `XDG_CACHE_HOME` to directories under this task's `generated/`, set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and `NUMEXPR_NUM_THREADS` to `1`, and use `PYTHONDONTWRITEBYTECODE=1`. From the repository root, using a new alphanumeric suffix to keep the previous rebuild and access log intact:

```sh
STEP418_AUDIT_SUFFIX=Repeat1 /Users/vycdev/eyeloop/venv/bin/python -B results/n9_v4_fresh_independent_replication_20261030/audit418.py
```

That command verifies the current generated manifest, checks frozen pins and seals, creates a new empty `generated/audit_rebuildRepeat1/`, regenerates pilot and main sources from the frozen tags, replays the physical witnesses and certificates, reconstructs each class from the sealed native TSVs, pools the sealed seed outputs, and compares the finalizer and serialized prose. It does not rerun timed searches. It refreshes `AUDIT418.json` and the generated manifest to include its own new audit files; perform it on an owned copy if the committed receipt must stay byte-for-byte unchanged.

`preflight418.py` is the recorded pre-freeze control sequence and `campaign418.py` is the recorded pilot/main controller. They are retained for method inspection; rerunning them in the archived task directory would overwrite scientific artifacts and is not a replay. Compiler binary digests are platform-dependent, and the recorded binary is preserved in ignored storage. The fixed-seed synthetic generator used `make_case(9,4,tag)` from the pinned source; pilot/main tags, solver seeds, null law, per-seed budgets, stopping, grading and reporting rules are listed in the frozen protocol.
