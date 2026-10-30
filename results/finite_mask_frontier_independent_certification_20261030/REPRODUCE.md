# Regeneration

Run from the repository root, with Python 3 and no third-party packages. The rebuild directory must not already exist. All process, cache, and generated paths remain task-local; set one numerical thread. The `controls` command has its own empty-reconstruction assertion and therefore also needs a fresh directory. The controls precede the pilot; the census and rebuild each consume the stored frontier, independently recount, and test final table validation. Existing sealed outputs are not overwritten by these commands.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPYCACHEPREFIX="$PWD/results/finite_mask_frontier_independent_certification_20261030/generated/regen_cache"
export AUDIT455_DIR="$PWD/results/finite_mask_frontier_independent_certification_20261030/generated/regen_controls"
python3 results/finite_mask_frontier_independent_certification_20261030/audit455.py controls
export AUDIT455_DIR="$PWD/results/finite_mask_frontier_independent_certification_20261030/generated/regen_pilot"
python3 results/finite_mask_frontier_independent_certification_20261030/audit455.py pilot
export AUDIT455_DIR="$PWD/results/finite_mask_frontier_independent_certification_20261030/generated/regen_census"
python3 results/finite_mask_frontier_independent_certification_20261030/audit455.py census
export AUDIT455_DIR="$PWD/results/finite_mask_frontier_independent_certification_20261030/generated/regen_rebuild"
python3 results/finite_mask_frontier_independent_certification_20261030/audit455.py rebuild
cmp results/finite_mask_frontier_independent_certification_20261030/generated/regen_census/cells.json results/finite_mask_frontier_independent_certification_20261030/generated/regen_rebuild/cells.json
cmp results/finite_mask_frontier_independent_certification_20261030/generated/regen_census/RATE_TABLE.md results/finite_mask_frontier_independent_certification_20261030/RATE_TABLE.md
```

The census and rebuild products exclude timing, while summary timing fields are intentionally nondeterministic. The prior generated manifest describes the delivery snapshot, not newly regenerated paths. Both compact cells and table include the complete 26 coefficients; the denominator is A^25 in CELLS.json. The full layers and witnesses are also in the sealed generated `run/cells.json` and individual cell files.
