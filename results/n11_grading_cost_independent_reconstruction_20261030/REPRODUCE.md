# Partial pilot reproduction

Read-only source paths are the two clones and manifest-selected files embedded in `reconstruct464.py`. Generated outputs stay in this task's ignored `generated/` directory. SHA-256 and byte size for retained pilot/control outputs are in `GENERATED_MANIFEST.json`. The saved controls are incomplete, so these commands reproduce only the partial audit and must not be represented as a valid complete pre-pilot freeze.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python -B results/n11_grading_cost_independent_reconstruction_20261030/reconstruct464.py controls results/n11_grading_cost_independent_reconstruction_20261030/generated/control
/Users/vycdev/eyeloop/venv/bin/python -B results/n11_grading_cost_independent_reconstruction_20261030/reconstruct464.py pilot results/n11_grading_cost_independent_reconstruction_20261030/generated/pilot
```

The `run` mode was not run successfully and is not authorized as a substitute for the complete control/freeze/pilot sequence. It is retained to make the partial consumer reviewable. No historical evaluator answers, solver, observer or controller are used.
