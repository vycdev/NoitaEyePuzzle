# Reproduction

Use Python 3.12 with SciPy, in a disposable copy of the repository: the commands overwrite local receipts and ignored generated outputs. Run from the repository root, sequentially, with one worker. Clock and elapsed-time metadata necessarily differ. This reproduces the implemented study; it does not retroactively satisfy the missing full-shaped artificial pre-main rehearsal described in the report.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/fifo83_merger_independent_redteam_20261029/audit.py controls
/Users/vycdev/eyeloop/venv/bin/python results/fifo83_merger_independent_redteam_20261029/audit.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/fifo83_merger_independent_redteam_20261029/audit.py main
/Users/vycdev/eyeloop/venv/bin/python results/fifo83_merger_independent_redteam_20261029/audit.py replay
/Users/vycdev/eyeloop/venv/bin/python results/fifo83_merger_independent_redteam_20261029/postseal.py
```

The main mode serializes physical and null traces, reloads and regenerates them, and seals the generated records, tables and report; replay writes a clean regenerated trace and requires byte-identical compressed output. Postseal.py produces the separately identified full-state timing supplement. The seed formulas and draw order are explicit in audit.py and PROTOCOL.md. FREEZE.json records pre-main code, protocol, passing controls, pilot, fixtures, selectors and report-renderer hashes. CLOSED_SEAL.json records the main seal; GENERATED_MANIFEST.json lists byte sizes and SHA256s of ignored bulk files and logs. Exact paths of the referenced bulk are relative to this results directory.
