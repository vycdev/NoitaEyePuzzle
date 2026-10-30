# Reproduction

Run from the repository root on the same Mac environment with `/Users/vycdev/eyeloop/venv/bin/python` and clang++ available. The reconstruction reads only the 32 output files and the explicitly allowed protocol/seal/Stage2/seed-centre receipts in the producer lane; it does not run the producer solver. It requires a fresh destination: remove or rename only this task's `generated/reconstruction` before rerunning.

```sh
results/n9_miss_bootstrap_independent_rebuild_20261030/reconstruct423.sh
```

The script forces numerical thread pools to one, rebuilds the exporter, initial controls, 64 serialized fixtures, four exact pools, native ordered counts, bootstrap, comparison and numerical prose, and checks deterministic bytes. It does not rerun the separate `boundary423.py` check; run that script on a fresh own generated directory and compare its four files with `generated/boundaries/`. The independent two-versus-six alignment check is included. Timings and export receipt timestamps are excluded from byte comparison. `BULK_MANIFEST.json` hashes the primary generated products and gives aggregate fixture inventories: concatenate each sorted relative path, byte size and SHA-256 separated by spaces with a newline per file, then hash the resulting bytes. Generated artifacts are ignored; scripts and compact receipts are committed.

Chronology matters: the first analysis and historical comparison preceded the expanded 64-case end-to-end controls. The empty rebuild runs those controls before its analysis but does not erase prior exposure. `POOL_SEAL.json`, `MEASUREMENT_SEAL.json`, `CLOCK.json` and the report document the actual order and clock limitations.
