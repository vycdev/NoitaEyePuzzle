# Reproduction

The exact inputs are the three lane-12 saved main files listed in AUTHENTICATION.json and the 65 files pinned in INPUTS.json. From the repository root, ensure the task's ignored generated directory is empty (retain prior runs elsewhere inside that directory first), set one numerical thread, and run:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/corner_return_cutoff_sensitivity_20261030/study640.py
```

For a later replay, copy the driver to the same owned directory, replace its fixed START with the new UTC start, and preserve the existing clock and generated attempts. The driver authenticates the archive, runs controls, physical/timing pilot, raw census, 2,000 seed-640 stratified paired bootstrap replicates, independent graph recount, seed regeneration, physical replay and empty-directory rebuild. The worker is a copied historical producer using the pinned shared discovery; it is never imported as a measurement reducer. Its regenerated jobs, packets, logs, input access receipts and raw rows are in generated/. GENERATED_MANIFEST.json records sizes and hashes, including preserved attempts. Compare canonical parsed JSON and actual Markdown; runtime and clock receipts naturally differ. All generated caches and temporary paths stay inside the owned generated directory.
