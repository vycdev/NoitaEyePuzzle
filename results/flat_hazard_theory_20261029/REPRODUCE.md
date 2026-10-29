# Reproduce step122

Python3.12, NumPy2.5.4, SciPy1.18.1 were already available in `/Users/vycdev/eyeloop/venv`. The exact runtime versions are also in `ENVIRONMENT.json`; no install or download was used. All research computation is synthetic and one numerical worker/thread at a time. Code and relevant historical input pins are in `PROVENANCE.json`. This run changes no gate or game data.

From the repository root, use the existing venv Python. Create task-local `generated/tmp` and `generated/cache`, and set:

```sh
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/results/flat_hazard_theory_20261029/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/flat_hazard_theory_20261029/generated/cache"
```

Execute sequentially, not concurrently:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/flat_hazard_theory_20261029/validate.py
/Users/vycdev/eyeloop/venv/bin/python results/flat_hazard_theory_20261029/counterexamples.py
/Users/vycdev/eyeloop/venv/bin/python results/flat_hazard_theory_20261029/annealed.py
/Users/vycdev/eyeloop/venv/bin/python results/flat_hazard_theory_20261029/analytic.py
/Users/vycdev/eyeloop/venv/bin/python results/flat_hazard_theory_20261029/packets.py
/Users/vycdev/eyeloop/venv/bin/python results/flat_hazard_theory_20261029/tc_support.py
/Users/vycdev/eyeloop/venv/bin/python results/flat_hazard_theory_20261029/exact_audit.py
/Users/vycdev/eyeloop/venv/bin/python results/flat_hazard_theory_20261029/finalize.py
```

The embedded owner deadline deliberately stops late execution. For a new authorised reproduction, use a new output location and explicitly update only `validate.START`; preserve the historical clock/design/results and record the new start. A reproduction must not overwrite the historical receipt set. The original failed geometry starts cannot be recreated by final code; their initial source hash/design and stopped logs are preserved. The final geometry has36 prefixes and derives source partitions from them.

Seed allocations, MT19937 via NumPy:

- Fixed keys: `122000000 + kind_index*100000 + m`; fixed-key pair paths `122010000+cell_index`.
- Supplied stationary supports/paths: `122020000/122030000+cell_index`; TC c0 keys `122040000+m`, supports/paths `122050000/122060000+cell_index`.
- Witness keys `122100000+m+kind_offset+large_offset`, paths `122110000+cell_index`.
- Fresh-action pairs `122200000+cell_index`; coupled packets `122300000+cell_index`; TC fresh support pairs `122400000+cell_index`.

Every Monte Carlo cell has4,000 independent pair or packet units. Supplied support controls use k-cycles, not sampled legal forks; some relative permutations are odd. Their shared-return observations depend only on support, so an even completion with the same support gives identical bits. No gate or legal-fork-prior credit is claimed for those controls. `packets.py` emits only89-character prefixes per body, sufficient for every post-fork64 window at the published lengths. Its primary score uses32 positions; no full-body corpus/card claim follows. Large key snapshots and intermediate checkpoint are moved by `finalize.py` to ignored generated storage, with SHA256/size manifest. The compact receipts retain all cell/bin failures; no seed replacement or statistical rerun occurred.

The finite audit directly enumerates870 unequal letter pairs per eight fixed keys,5,040 seven-site permutations and144 class-preserving3/4-site permutations. Its deterministic checks do not depend on Monte Carlo z-scores.

The `fold*.py` and `update_ledger.py` files document already completed ledger mutations. **Do not rerun them as research reproduction**: their original inputs were explicitly deleted after folding, as requested. Fold receipts preserve the original handoff hashes and counts; Git retains their original content.
