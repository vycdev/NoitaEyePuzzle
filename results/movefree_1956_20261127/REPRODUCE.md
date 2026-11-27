# Reproduce run 1956

Use the repository's macOS Python 3.12 environment with `python-sat` and Apple Clang. The intake uses the names and pins in the step 1941 practice freeze and draw receipt, the framing metadata in the step 1761 protocol, and the step 1950 intake control pins. Its only cross-clone reads are the four named public Gutenberg editions in lane 2's step 1950 output, the rank table, four opened answers, and eight plant/shuffle packets in lane 2's step 1941 output. The original corpus, seed, answer, packet and native-wire digests are in the intake receipts. No downloads were needed for this run.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -B scripts/mf1956_intake.py "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
python -B scripts/mf1956_run.py validate
python -B scripts/mf1956_run.py pilot
```

Use a disposable clone or move aside the prior task-owned run directory before regenerating receipts. The controller starts at most two single-threaded solver children, checks disk and the awake deadline, and reaps each child. The launcher uses the macOS kernel address-space limit with a conservative adjustment for reserved address ranges and shared read-only maps. Its probe establishes that a 4 GiB private mapping succeeds and a simultaneous 1 GiB mapping fails. The solve timer charges process CPU from the end of construction and includes clause generation, periodic domain checks, and witness selection. Solver statistics on CPU caps come from the last completed checkpoint.

The clause archive for a witnessed input consists of `clauses.gz` and its `model.json` header and pin under the corresponding ignored case directory. To reconstruct DIMACS, output the recorded header as the first line, followed by the decompressed clause body. Keep the pinned input, witness, generated clauses and any recorded move constraints together. The model constructs root and move permutations plus a single state update per distinct ciphertext-prefix cell, using the named sites with zero supplied letters. For fixed motion it uses exact guarded one-hot deck transitions with feasible-position preprocessing. For a partial move it encodes the shared move and each space decision exactly and generates optional guarded deck equalities lazily. A returned key must satisfy every equality and independently reproduce all nine messages.

The matched nulls receive the same disclosed arcs as their paired plant. Those arcs are a seeded nested sample of the planted move without revealing the sample's unchosen sites. A capped null yields zero returned keys and unresolved feasibility. Unit-propagation domains in the cap anatomy are supersets. The sampled physical prefixes belong to rejected intermediate assignments and carry no plaintext or key credit.

If both M0 pilots pass, run `python -B scripts/mf1956_run.py freeze-replication`. Commit and push the resulting freeze and pinned sources before running `python -B scripts/mf1956_run.py replicate`. This is an opened practice replication and earns no sealed-gate credit.
