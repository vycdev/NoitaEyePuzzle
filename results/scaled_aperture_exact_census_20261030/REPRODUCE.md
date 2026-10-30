# Reproduction

Run from the repository root, with one worker and numerical thread pools restricted:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python3 results/scaled_aperture_exact_census_20261030/census.py fixtures results/scaled_aperture_exact_census_20261030/generated/fixture
python3 results/scaled_aperture_exact_census_20261030/census.py pilot results/scaled_aperture_exact_census_20261030/generated/pilot
python3 results/scaled_aperture_exact_census_20261030/census.py build results/scaled_aperture_exact_census_20261030/generated/run
python3 results/scaled_aperture_exact_census_20261030/census.py verify results/scaled_aperture_exact_census_20261030/generated/run
python3 results/scaled_aperture_exact_census_20261030/audit.py > results/scaled_aperture_exact_census_20261030/generated/audit.json
```

`verify` generates every cell and the bank sequence afresh, compares all serialized data against the first run, then creates the fresh `generated/rebuild/` directory and compares counts and numerical prose byte-for-byte. Its destination must be empty before use for a fresh-directory test. `generated/run/counts.json` includes all 256 K0 tapes, per-bank word summaries, per-draw rejection counts, all structured cells and first physical early witnesses. `RECEIPTS.json` pins generated artifact hashes and sizes; pilot timing fields are inherently machine-dependent. `SUMMARY.txt` is the deterministic generated numerical prose. The development failures are preserved separately in `DEVELOPMENT.json`.
