# Reproduction

The owned encoder requires Python 3.12, PySAT 1.9.dev17 (CaDiCaL195) and SciPy. Set numerical pools to one; the runner sets them before imports. The following repeats the entire preflight, pilots and sweep, creates new timing receipts and overwrites local generated data. For a new timed run, change the UTC `START` constant to the new run start first; this creates a new wrapper hash and new experiment. A search can take up to 600 native seconds and 660 seconds per worker. CNFs are reconstructed in memory, never stored.

```sh
/Users/vycdev/eyeloop/venv/bin/python results/cycle3_cnf_scaling_edge_20261029/run.py
/Users/vycdev/eyeloop/venv/bin/python results/cycle3_cnf_scaling_edge_20261029/comparator.py results/cycle3_cnf_scaling_edge_20261029/AUDIT.json notes/CYCLE3_CNF_SCALING_EDGE_20261029.md
```

The generated manifest lists retained local synthetic packets, evaluator key exports, outputs and fixtures by size and SHA-256. Hashes authenticate local bytes, not timings across machines. Key export is dataflow separation, not access control or technical blinding. See `SOURCE_DIFF.md` and `PROTOCOL.json` for the frozen source and exact case seeds.

A separate post-seal implementation regenerates all twelve keys and ciphertexts and checks the scatter replay:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/cycle3_cnf_scaling_edge_20261029/independent_replay.py
```

The clean report reruns the frozen report renderer; the separate comparator reconstructs the cells and verifies their printed rows, but does not independently render all prose. Post-seal details were appended to the delivered report; the exact original sealed report is retained under `generated/clean_rebuild/report.md`.

The independently written post-seal report reconstruction is `/Users/vycdev/eyeloop/venv/bin/python results/cycle3_cnf_scaling_edge_20261029/independent_report.py`; it checks the byte hash of the originally sealed report.
