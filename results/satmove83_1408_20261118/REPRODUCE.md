# Reproduce SATMOVE83

Run from the lane 3 checkout on macOS arm64 with clang++, Python 3.12 and python-sat 1.9.dev17. The runner writes a new set of inputs, logs and receipts under `generated/sm1408/replays/replay1/`. Pick a fresh tag for each replay.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sm1408_replay.py replay1
```

The replay verifies the historical move decoder binaries, synthetic packets, answer bindings, language tables and sealed logs in [PINS.json](PINS.json). The seven-card toy is the saved 1405 fixture. The shortened toy ends immediately after the first use of its open move. The 29-card control uses the ciphertext from the 1401 prefix and the certified English text from 1378, with the most frequent nonidentity move hidden. For the 83-card tests the runner uses the original English and Finnish full-text packets. Supplied moves are selected in descending plaintext frequency, breaking ties by letter index.

[ENCODING_FREEZE.json](ENCODING_FREEZE.json) pins the formula builders and settings. The supervisor reaps each child before starting the next and checks awake time, free space and resident memory. Time-limited counts can vary with shared CPU load. For a SAT answer, the independent MOVE83 Python replay checks every row, the supplied oracles and exact physical re-encryption. The runner seals the files before grading. The proof count includes CaDiCaL simplification and preprocessing additions. The separate theory-clause count records the clauses from failed trajectories.

[BULK_MANIFEST.json](BULK_MANIFEST.json) records file sizes and SHA-256 digests for the generated binary, inputs and outputs. The old Stage 2 control attempts remain in the manifest. The replay uses the repaired solver import and decision-slice configuration.
