# Step 115 reproduction and boundaries

The delivered receipts are write-once. Verify protocol/code/input hashes from PROTOCOL.json and PROTOCOL.sha256, packet authentication from lane2's named manifest, and generated files against GENERATED_MANIFEST.json. The code requires the exact lane2/lane3 and lane1 paths named in the protocol and worker, Python 3.12 with scipy, and Node; it sets numerical and Node thread pools to one. It reads synthetic packet and saved-score files only. Do not execute the worker's historical `eye` mode.

The executed sequence, from the repository root, was:

```
/Users/vycdev/eyeloop/venv/bin/python results/localisation_calibration_20261029/step115_run.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/localisation_calibration_20261029/step115_run.py allocation
/Users/vycdev/eyeloop/venv/bin/python results/localisation_calibration_20261029/step115_run.py pilot
```

The code retains calibration and validation stages, but they assert that the pilot passed and were not executed. Do not overwrite the sealed receipts to replay. A later authorized run needs its own directory, input allocations, freeze, clock and pre-outcome ranking definition. The pilot used the proposed within-law Z ranking, not step 102's cross-cohort maximum with its secondary tie-break; see the report. The report's negative outcome is conditional on that frozen implementation.
