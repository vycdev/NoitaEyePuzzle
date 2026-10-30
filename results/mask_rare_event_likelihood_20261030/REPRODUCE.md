# Regeneration — step600

Run from repository root. Nine original public-book files must match BOOKS.json under `/Users/vycdev/code/NoitaEyePuzzle`. Only task-owned generated storage is written. All runs are serial; no packages are needed.

```sh
export PYTHONPYCACHEPREFIX="$PWD/results/mask_rare_event_likelihood_20261030/generated/pycache"
export TMPDIR="$PWD/results/mask_rare_event_likelihood_20261030/generated/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py finite
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py analytic
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py finalizer
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py encoders
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py direct
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py physical
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/validate600.py
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/deliver600.py
```

For a later replay, copy the committed task tree to a fresh ignored task-local directory, or use a new empty generated/replay destination and a fresh replay-time anchor. The original START.json/CLOCK are historical receipts; the clock guard intentionally rejects execution beyond its original four-hour window. In a copied task tree, replace only START.json with the current UTC/epoch before running; preserve PROTOCOL.json and original records. A nonempty replay directory is deliberately rejected; preserve it rather than silently overwriting it. Scientific canonical comparisons omit clocks and measured runtimes. The report generator's historical clock prose records the original run.

`protocol600.py` is the original before-generation protocol writer; do not rerun it over the frozen protocol. `study600.py pilot` and `study600.py main` are implemented but refuse the present FAILED_CONTROL receipts; neither was run. Continuing requires new owner/orchestrator direction and a newly frozen instrument, not bypassing that guard.

Dependencies: Python 3.12, numpy, scipy; serial Node for copied-reference comparisons. CODE_SEAL.json authenticates code; INPUTS.json authenticates the read-only copied references. GENERATED_MANIFEST.json lists scientific bulk/log files individually and authenticates the disposable bytecode cache by aggregate size/count/Merkle-style path-size-hash digest. No ignored predecessor data is required beyond the nine pinned books.
