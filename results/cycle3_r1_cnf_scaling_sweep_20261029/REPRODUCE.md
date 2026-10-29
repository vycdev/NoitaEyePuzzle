# Regeneration

From the repository root, use Python 3.12 with PySAT 1.9.dev17 (CaDiCaL 195) and SciPy, one numerical thread. This runs the entire serial barrier, controls, pilots and, only if they pass, the frozen 32-case sweep; it takes up to the forecast budget and overwrites generated files and receipts. `START` in `run.py` is the original deadline anchor and must be changed to the new run's UTC start for a separate reproduction; that changes the wrapper hash and makes it a new run, not a replay of this run's timing receipt.

```sh
/Users/vycdev/eyeloop/venv/bin/python results/cycle3_r1_cnf_scaling_sweep_20261029/run.py run
/Users/vycdev/eyeloop/venv/bin/python results/cycle3_r1_cnf_scaling_sweep_20261029/independent_audit.py
/Users/vycdev/eyeloop/venv/bin/python results/cycle3_r1_cnf_scaling_sweep_20261029/run.py manifest
```

`generated/` contains public synthetic exports, evaluator-only generating keys, solver outputs, partial checkpoint and independently rebuilt tables. No CNFs are saved: the owned encoder reconstructs the clauses in memory for each packet. Timing and output hashes are run-specific. The SHA-256 manifest authenticates the retained local generated artifacts, not byte-identical timings across hardware. The keys are separated from solver input by dataflow, not access controls or cryptographic blinding.
