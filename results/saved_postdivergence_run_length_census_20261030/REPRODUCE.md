# Reproduction

Requires the two exact authenticated paths and producer manifests named in DECLARATION.md and step 371's STAGE1.json. Use the Python 3.12 venv and repository-local storage, one worker and one numerical thread. Do not use a missing-packet replacement or regenerate source data. The sealed route is retained for audit; its pilot is expected to fail physical replay. The corrected script is an unsealed diagnostic, not authorization to run the full census.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
D=results/saved_postdivergence_run_length_census_20261030
/Users/vycdev/eyeloop/venv/bin/python "$D/census396.py" controls "$D/generated/rebuild_sealed_controls"
/Users/vycdev/eyeloop/venv/bin/python "$D/census396.py" pilot "$D/generated/rebuild_sealed_pilot" # expected assertion failure
/Users/vycdev/eyeloop/venv/bin/python "$D/repaired_replay396.py" controls "$D/generated/rebuild_repaired_controls"
/Users/vycdev/eyeloop/venv/bin/python "$D/repaired_replay396.py" pilot "$D/generated/rebuild_diagnostic_pilot"
```

Generated manifest pins the actual retained bulk output. The controls and repaired diagnostic are deterministic; exact byte comparison is possible for their serialized results. The measurement script's census mode is intentionally not authorized after the sealed pilot failure.
