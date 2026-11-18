# Replay NAMES83

Use the macOS arm64 Python 3.12 venv and Apple clang 21. Run from this repository root with the pinned inputs available in this clone.

```sh
export NM1399_REPLAY=replay1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/nm1399_run.py &&
/Users/vycdev/eyeloop/venv/bin/python -B scripts/nm1399_receipts.py
```

Choose a fresh replay tag. Output goes to `generated/nm1399/replays/replay1/` with compact receipts in its `receipts/` subdirectory. The driver uses one native worker at a time, the Mac awake clock, a 4 GiB child RSS cap, and repository-local temporary files and caches. A failed Stage 0 check stops the task. The solver retains the 1397 frequency order, catalogues, support index, branch choices and frontier rules. The measured rate and branch count after the fixed regression prefix can vary with machine load.

[FREEZE.json](FREEZE.json) identifies the exact DECK83 synthetic input/answer hashes, the step 1397 serialized packets and table hashes, and the seeds and caps for this replay. The sealed English reference log contributes just its first 64 branch records. The historical DECK83 plant seeds were 1366001 and 1366002. The seven-card oracle enumerates every permutation for the single free move, with the first move fixed to identity by L1249. The ranking for the optional name ordering uses ciphertext glyph frequency and breaks ties by starting card index. The move ordering uses full-text letter frequency and breaks ties by letter index.

[NAMES.diff](NAMES.diff) and [BUILD.json](BUILD.json) give the complete source change and hashes. After the final existing input field, the decoder accepts an optional `names COUNT` and `COUNT` pairs of zero-based starting card and glyph IDs. The runner keeps the legacy initial-name vector unset when testing the new option. A contradictory opening can stop the decoder before row indexing. Its seal then has empty pass and local row arrays. The per-letter table labels these cells `UNSAT before index`, with zero globally feasible rows.

[SEAL files](.) record input and output hashes and native per-pass row counts. Witnesses are graded only after sealing the outputs. A witness must obey supplied names and moves, pass the L1249 legality checks, and reproduce every ciphertext and plaintext under independent pull and push simulations. [BULK_MANIFEST.json](BULK_MANIFEST.json) lists local generated artifacts and SHA-256 values. The experiment uses exposed synthetic practice cases.
