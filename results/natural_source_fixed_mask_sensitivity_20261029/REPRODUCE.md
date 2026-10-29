# Exact commands and replay scope

Python is `/Users/vycdev/eyeloop/venv/bin/python` (3.12 with scipy). Node is
available. No package was installed. The controller sets numerical pools and
Node's worker pool to one. Its parent is idle while a single child runs.

Original production commands, in this repository, were:

```
/Users/vycdev/eyeloop/venv/bin/python -B results/natural_source_fixed_mask_sensitivity_20261029/study.py prepare
/Users/vycdev/eyeloop/venv/bin/python -B results/natural_source_fixed_mask_sensitivity_20261029/study.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/natural_source_fixed_mask_sensitivity_20261029/study.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/natural_source_fixed_mask_sensitivity_20261029/study.py validate
/Users/vycdev/eyeloop/venv/bin/python -B results/natural_source_fixed_mask_sensitivity_20261029/closeout.py
/Users/vycdev/eyeloop/venv/bin/python -B results/natural_source_fixed_mask_sensitivity_20261029/study.py manifest
```

Preparation corrections and earlier seals are retained. The final main freeze
pins the exact scientific code and selectors. The adapter and controller have
fixed research deadlines: these commands document the authorized run, and do
not silently authorize a new research run after that deadline. Node job files
under generated/ record all exact source/encoding arguments. Public corpus
and factory paths/hashes are in PINS.json; all historical paths are read-only.

At any later date, the complete closed-record table can be rebuilt without
generating new scientific draws, changing any factory or using the clock:

```
/Users/vycdev/eyeloop/venv/bin/python -B results/natural_source_fixed_mask_sensitivity_20261029/reconstruct.py results/natural_source_fixed_mask_sensitivity_20261029/generated/main_packets.jsonl results/natural_source_fixed_mask_sensitivity_20261029/generated/main_records/pairs.jsonl results/natural_source_fixed_mask_sensitivity_20261029/generated/table_reproduction
```

The original validate command already replayed every physical character and
reconstructed all pair, witness and fixed-pair hashes in generated/clean_full,
then independently rebuilt the entire aggregate in generated/clean_table.
Seed replay used the two fixed EN/FI IDs in SELECTORS.json for all nine cells;
its 18 source rows and 54 packets are retained and pinned in the bulk manifest.
Original sources and main packet/record closure precede all aggregation.

Altered ciphertext fixtures under generated/controls are measurement
instruments. They are intentionally nonphysical and must never be counted as
legal synthetic family draws. The planned-32 effect additionally duplicates a
base instrument and selects one target pair, so it establishes report resolution,
not a population power estimate. No independent-pair or pooled-cell probability
claim is licensed by these artifacts.
