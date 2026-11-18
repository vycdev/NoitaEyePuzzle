# Reproduce NODECOST2

Use the pinned 1386 branch-order reference, frozen binary and table files, and the revealed 1389 inputs and witnesses. The input paths and hashes are in the Stage 0 and trace receipts. The only other lane input is the read-only S scoring tables pinned in the freeze. Use Python 3.12 with NumPy and Apple Clang on macOS. Keep the original receipts intact by setting a new replay directory.

```sh
export NC1393_REPLAY_ROOT="$PWD/generated/nc1393/replays/run1"
python -B scripts/nc1393_run.py stage0
python -B scripts/nc1393_run.py build_trace
python -B scripts/nc1393_run.py trace_prefix
python -B scripts/nc1393_run.py traces
python -B scripts/nc1393_run.py oracles
python -B scripts/nc1393_run.py stage2
python -B scripts/nc1393_run.py stage3
python -B scripts/nc1393_run.py decode_audit
```

An error in Stage 0 or the logging prefix stops the replay. Search runs use single-threaded native children and up to two simultaneous children. The hard budget starts with the first command. Each trace receipt records the last path, the most recent departure, minute samples, frontier ranks, and exclusive elapsed time by routine. Row compatibility checks forward and inverse move-row masks. Exact-key compatibility additionally checks the blank names and all linked states. The branch with the highest frozen priority ranks first. Depth starts at zero and expansions start at one. Subtree counts include the departure node and revisits by the queue to its descendants. Scoring includes prefix evaluation and certificate computation. I/O includes branch and trace logs and periodic snapshots. Initialization outside the timed routines is accounted as bookkeeping.

Wall-clock caps can change expansion counts, so compare complete branch records at equal expansion indices. The speed gate compares fixed work, with separate baseline and candidate runs launched together. Oracle calls use the planted branch for the first 2, 8, 1, and 4 binary decisions, then resume the frozen order. They stop at the first certificate. The decode calls omit the truth tracker and use the unmodified R2 implementation with independent re-encryption.
