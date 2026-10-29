# Scope and reproduction

`encoder.py` is byte-identical to the pinned 291 and 330 encoder (SHA-256 `2fd1ec4a91413b1c394c8ee545f44337027a7da06be790149d2fa0bcd2a4a23e`). `encoding_274_reference.py` matches the 274 reference (SHA-256 `8ee8944ec4d97b2810adc6c0ff583595b5ec52edaf11a71ee86599c58e4d6d8e`). The 330 protocol, preparation, reproduction and source-diff definitions and the 291/274 definitions were read; no old generated packets or outputs were used. `independent.py` is the new physical sampler and scatter implementation. The copied solver and action enumeration remain shared; this is not an independent solver implementation.

The copied and adapted `run.py` executes the tiny oracle, controls, rehearsal and pilots then stops on the source-framing conflict. Its start is a fixed historical timestamp: to reproduce later, change only its START to the new UTC start and account for the changed wrapper hash. It retains unreachable historical main/rebuild code after the unconditional framing stop; do not remove the stop without new direction and a fully reviewed protocol. It writes all generated fixtures in this directory. The tiny additional supplied-key projection check is separate. With Python 3.12, PySAT/CaDiCaL195 and SciPy:

```sh
export PYTHONPYCACHEPREFIX="$PWD/results/cycle3_scaling_independent_replication_20261030/generated/pycache"
export TMPDIR="$PWD/results/cycle3_scaling_independent_replication_20261030/generated"
/Users/vycdev/eyeloop/venv/bin/python results/cycle3_scaling_independent_replication_20261030/run.py
/Users/vycdev/eyeloop/venv/bin/python results/cycle3_scaling_independent_replication_20261030/key_projection_check.py
```

Timing and output hashes are observations of this run and change on replay. `GENERATED_MANIFEST.json` describes local retained generated fixtures; these are ignored and not committed. The 12-row rehearsal serializes repeated real small fixture outputs and is not twelve real scaling searches. No fresh scaling packet, CNF, output or generating key exists to regenerate. No answer isolation is claimed.
