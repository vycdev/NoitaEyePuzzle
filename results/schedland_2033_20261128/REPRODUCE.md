# Reproduce schedule landscape step 2033

The inputs are the eight synthetic sheets `price-en1` through `price-en4` and `price-fi1` through `price-fi4`. The intake verifies each sheet against the lane 3 step 2027 receipt and verifies the 246 repaired copy pairs as a provenance check. The score uses native opening ties. All paths into other clones are read-only.

Use an Apple Silicon Mac with Clang, Python 3.12, the sibling `NoitaEyePuzzle-lane3` checkout and the eight ignored sheets under its step 2027 `generated/sheets/` directory. The fixed-deck reader and its English and Finnish tables come from lane 3 step 2000. Their exact identities are in the G1 freeze. No package installation is needed for this run.

In a separate reproduction checkout with the same relative layout, move the original step receipts out of the reproduction output directory before setting a new clock. Run the commands below in order. `-B` keeps Python bytecode out of source folders.

```sh
python -B scripts/sl2033_run.py start
python -B scripts/sl2033_run.py intake
python -B scripts/sl2033_run.py freeze
python -B scripts/sl2033_run.py landscape
python -B scripts/sl2033_search.py g1
python -B scripts/sl2033_audit.py
```

Run G1 only if the landscape receipt passes. The G1 command freezes the annealing settings, exports solver-only synthetic packets, launches at most two schedule workers and seals their outputs before grading. Pilot and oracle draws are seed-reproducible. Search budgets and cooling are CPU-timed, so exact proposal counts and the last state can vary between repetitions. Frozen settings, compiler and input hashes are in [FREEZE.json](FREEZE.json) and [G1_FREEZE.json](G1_FREEZE.json).

The binary is rebuilt by the intake. The landscape table, timing and stage dispositions are tracked. The synthetic packet exports and sealed states are small ignored files with tracked SHA-256 receipts. The original lane 3 input paths and hashes are in the intake. No per-sample schedule dumps are generated.

G1 never exercised the reader branch. Its frozen bank check requires equality with the checker’s greedy completion, which can reject a different valid bank if some readers go unused.
