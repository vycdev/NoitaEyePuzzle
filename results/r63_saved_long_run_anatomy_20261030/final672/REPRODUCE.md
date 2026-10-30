# Completed controlled repeat

First reproduce or retain the initial run's `generated/` files as described in the parent REPRODUCE.md. They are the disclosed saved witness used for the runtime pilot and the byte-comparison baseline. Preserve the completed `final672/generated/` and start a fresh empty owned directory for a new repeat. All seeds and inputs remain those of the initial run.

From the repository root, using one worker and thread:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/final672/controls672v2.py
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/final672/run672v2.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/final672/run672v2.py main
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/final672/run672v2.py validation
/Users/vycdev/eyeloop/venv/bin/python results/r63_saved_long_run_anatomy_20261030/final672/compare672v2.py
```

The pilot copies the authenticated factory and books into task-owned storage and uses the exact eight trial IDs in the parent `PILOT_FREEZE.json`. The validation constructs event-block jobs from the frozen saved jobs and the repeated sealed inventory. The factory executes the original 644 trial seeds, `EDIT_NAMESPACE=644000000`, `node --single-threaded --v8-pool-size=1`, and the same per-job arm and null flags. See the parent reproduction for the complete command and inputs. The files in `GENERATED_MANIFEST.json` identify this run's ignored material by size and SHA-256.

The initial main scan was exposed before this repeat. The repeat fixes the control execution order; it does not undo exposure or constitute a fresh blind sample. The inherited independent consumer's chronology string records that first-run limitation; `chronology_context` explains its later reuse.
