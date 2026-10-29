# Reproduction

The committed protocol pins the original 121/109 code, nine public books, trial IDs, input manifests, local pre-draw code and frozen rules. The original ignored pilot packets and scores must be available read-only at the pinned lane-2 paths. The original books must exist at the lane-1 paths with the exact hashes. The local card Python and card JSON match the corresponding pinned lane-2 files. No raw Eye arrays are read.

With Python 3.12, NumPy, SciPy and Node, from repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/be_tree_conditioning_20261029/step137_reproduce.py
```

This checks historical pins, generates the same pilot and main jobs and packets and main scores into a new ignored `generated/reproduce_*` directory, and compares SHA-256 and size with `GENERATED_MANIFEST.json`. It uses one Node process or Python worker at a time and sets numerical and V8 pools to one. The original run's precheck and pilot are documented in their receipts; rerunning the historical 121 clocked controllers is neither needed nor permitted.

The first pilot controller completed its mechanics and fixed-seed power calculation but could not serialize a NumPy integer into JSON. `step137_pilot_receipt.py` reran those checks against the already generated packets and the identical simulation seed using the equivalent symmetric binomial CDF; no plants were regenerated. Its conservative forecast includes that delay. Post-seal `step137_post_audit.py` adds the explicit seed-sorted reconstruction and copy-event accounting. The initial run's clock and forecast are recorded evidence, not reproducible timestamps.
