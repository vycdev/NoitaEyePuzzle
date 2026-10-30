# Reproduction

Run from repository root, using a fresh checkout or after moving this task's ignored `generated/pilot`, `generated/main` and `generated/rebuild` directories aside within this checkout. `restore.py` reads only paths enumerated by the exact 532 sibling manifest and verifies size/SHA-256. Historical writers are not executed. Public-book roots and all temporary outputs are task-local. Node runs one numerical worker; no numerical libraries are threaded.

```sh
python3 results/fresh_repeat_source_ancestry_20261030/restore.py
export NOITA_DATA_ROOT="$PWD/results/fresh_repeat_source_ancestry_20261030/generated/closure"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
node --single-threaded --v8-pool-size=1 results/fresh_repeat_source_ancestry_20261030/controls.cjs
node --single-threaded --v8-pool-size=1 results/fresh_repeat_source_ancestry_20261030/run.cjs pilot
node --single-threaded --v8-pool-size=1 results/fresh_repeat_source_ancestry_20261030/validate.cjs pilot
node --single-threaded --v8-pool-size=1 results/fresh_repeat_source_ancestry_20261030/run.cjs main
node --single-threaded --v8-pool-size=1 results/fresh_repeat_source_ancestry_20261030/validate.cjs main
node --single-threaded --v8-pool-size=1 results/fresh_repeat_source_ancestry_20261030/run.cjs rebuild
node --single-threaded --v8-pool-size=1 results/fresh_repeat_source_ancestry_20261030/controls_plus.cjs
python3 results/fresh_repeat_source_ancestry_20261030/tables.py
```

`controls_plus.cjs` is the later fixture-by-fixture detector and partition exercise; it did not precede the original main. The pilot's all-domain transition presentation was rebuilt from its serialized packets after its initial generation. `BULK_MANIFEST.json` pins ignored closure, packets, logs and rebuild products; no Eye input is included. Regeneration and verification are synchronous and produce the same summaries; destination-exists checks protect prior bulk results.
