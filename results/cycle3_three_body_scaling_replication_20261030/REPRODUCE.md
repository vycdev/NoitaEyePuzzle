# Reproduction and dependency closure

Owned files in this directory and the task note and pending row are the only task outputs. `encoder.py` is the unchanged 291 encoder, SHA-256 `2fd1ec4a91413b1c394c8ee545f44337027a7da06be790149d2fa0bcd2a4a23e`; it depends on Python 3.12, PySAT (CaDiCaL195, `IDPool`, `CardEnc`) and its standard library. `encoding_274_reference.py`, SHA-256 `8ee8944ec4d97b2810adc6c0ff583595b5ec52edaf11a71ee86599c58e4d6d8e`, is a provenance reference, not an imported solver dependency. The runner imports its own `encoder.py`, `independent.py`, SciPy, PySAT and the standard library. Its own child helpers are `key_projection_check.py`, `projected_oracle.py`, `comparator_330_reference.py` and `independent_report.py`; their hashes are recorded in `PROTOCOL.json`. No other repository code is imported. Numerical pools are fixed to one. The copied CNF clauses, search invocation and source law are shared with 330; the generator and physical replay are separately implemented. The toy projected-set test uses a test-only in-memory instrumentation of the copied encoder, blocking only physical key variables, without changing the production encoder.

To reproduce, change the `START` constant to the new UTC start (this changes the runner hash), and run from the repository root. This overwrites task-generated output and creates new timings. Allow the full three-hour budget. The historical sealed report and timing receipts are observations, not reproducible timings.

```sh
mkdir -p results/cycle3_three_body_scaling_replication_20261030/generated/tmp
export TMPDIR="$PWD/results/cycle3_three_body_scaling_replication_20261030/generated/tmp"
export PYTHONPYCACHEPREFIX="$PWD/results/cycle3_three_body_scaling_replication_20261030/generated/pycache"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/cycle3_three_body_scaling_replication_20261030/run.py
```

The runner separately regenerates CNFs and hashes canonical ordered lines of signed decimal literals terminated by `0\n`; this is a byte digest of the generated clauses, not a solver proof. Packets and evaluator-side generating keys are separate files, but this is dataflow separation and not isolation. The frozen report is reconstructed byte-for-byte by the independent reducer from the closed audit. `GENERATED_MANIFEST.json` inventories retained generated synthetic data; caches and logs are excluded. CNFs are built in memory, not stored. The 12-row rehearsal repeats real small-worker results and is not a second scaling cohort.

The delivered note includes a post-seal supplement. After a successful run and supplement creation, reconstruct the complete delivered note with `python results/cycle3_three_body_scaling_replication_20261030/reconstruct_delivery.py`; it uses `SUPPLEMENT_TEMPLATE.md` as fixed prose and independently renders the audited rows and pilot times. This supplemental reconstruction script was written after the main seal. Runtime versions observed here: Python 3.12.15, SciPy 1.18.1 and PySAT 1.9.dev17.

Whitespace check: the required byte-identical encoder has one pre-existing blank line at EOF, reported by `git diff --cached --check`; it is deliberately preserved to retain the specified SHA-256. All other staged files pass the same check with that path excluded.
