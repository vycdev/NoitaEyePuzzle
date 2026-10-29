# Step239 reproduction

Python3.12 with NumPy/SciPy, Node and Git already installed; no package install
or network data fetch is needed. Run one process, numerical pools1. All inputs
are supplied synthetic plaintext/key/ciphertext packets, never Eye data.

Exact inputs: Step229 `generated/pilot_packets.jsonl` and
`generated/pilot_scores.jsonl`; sizes/hashes are in `PROTOCOL.json` and the
producer manifest. Their original sampler/regeneration is documented in
`results/joint_corner_encoder_20261029/REPRODUCE.md`. This task performs no new
source/key draw and reads no Marathon17 result.

From repository root, recompute into a new ignored output directory without
overwriting any committed protocol, prediction or measurement:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/s2_provenance_attribution_20261029/reproduce.py results/s2_provenance_attribution_20261029/generated/reproduction
```

The replay verifies all384 physical packets, creates the same forecasts and
decompositions, and compares their bytes/structured results with the original.
Use a different nonexistent subdirectory under this task's `generated/` for
another replay. This repeats the same exposed saved data, with no new evidence
or gate credit. Elapsed time metadata differs by design.

Original order: fixture development and TB3-S0-only rehearsal; hashed direction
protocol; full Stage1 gate; zero-parameter S0-only law freeze; forecast seal;
full class table export and held-out evaluation; binding Stage4 stop. The full
Stage2 S1/null export was intentionally delayed until the prediction seal.
`MANIFEST_RESOLVER_CORRECTION.json` preserves the pre-classification full-path
lookup correction to the original code pin. The primary law and its diagnostic
extension were not reclassified or refitted after evaluation.

`DECOMPOSITION.csv` contains every relation × copy class × measure for all12
cells. `generated/attributions.jsonl` holds every eligible opportunity, positive
return, BE3 endpoint flag and copied-span support trajectory. Bulk files and
their deterministic replay copies remain ignored, with SHA/size manifests.
The unit fixtures, laws, input pins, compact tables and stage receipts are
committed. The report and ledger are editorial exports; do not rerun the ledger
writer on a published ledger.
