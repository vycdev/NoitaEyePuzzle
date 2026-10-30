# Reproduction

Run from repository root, with Python 3 standard library, one process/thread. Input comparison uses only commit 006ebf1a's SUMMARY and WITNESSES; no producer code is imported. Rebuild destination must be empty. `generated/` is ignored task-owned bulk; the manifest pins the original run, including timings, so regenerated timestamp/timing-dependent files need not hash identically.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 results/register_rejoin_independent_replication_20261030/independent609.py domain
python3 results/register_rejoin_independent_replication_20261030/independent609.py pilot
python3 results/register_rejoin_independent_replication_20261030/controls609.py
python3 results/register_rejoin_independent_replication_20261030/independent609.py census
python3 results/register_rejoin_independent_replication_20261030/independent609.py validate
python3 results/register_rejoin_independent_replication_20261030/compare609.py
python3 results/register_rejoin_independent_replication_20261030/witness609.py
mkdir -p results/register_rejoin_independent_replication_20261030/generated/rebuild_fresh
python3 results/register_rejoin_independent_replication_20261030/rebuild609.py results/register_rejoin_independent_replication_20261030/generated/rebuild_fresh
```

The six state objects are literal permutations of three symbols, ordered identity, s, r, r∘s, r², r²∘s, with r=(012), s=(12). Mapping them to 589's 0,1,2,3,4,5 yields the same multiplication table; output conjugacy representatives are independently minimized as pairs (r,s), and yield the same representative order. No input permutation or group automorphism quotient is used. Physical output and transition tables are exported in `generated/domain.json`. Each own attained event has a literal word and machine index in `generated/witnesses.json` and is replayed by compare609.py.
