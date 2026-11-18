# Replay MOVE83

Run from the lane 3 root using macOS arm64, clang++, and the Python 3.12 venv. The commands validate the required 1397, 1399 and 1395 generated inputs and read the 1393 source in the lane 1 clone. Choose a new replay tag to keep the original outputs.

```sh
export MV1401_REPLAY=replay1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mv1401_launch.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mv1401_round.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mv1401_check.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mv1401_ladder.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mv1401_close.py
```

Replays use `generated/mv1401/replays/<tag>/` for bulk files and receipts. [BUILD.json](BUILD.json) records the final binary and sources. [FREEZE.json](FREEZE.json) pins the two exposed DECK83 plants, the frame, the supplied readers, the score tables and the ladder. The English and Finnish DECK83 seeds were 1366001 and 1366002. The frozen English null shuffles the pooled unknown ciphertext suffix with seed 1366099. Each ladder rung keeps the historical frequency branching and frontier settings. It supplies the most frequent planted moves by language, with letter index as the tie-breaker. All 600-second rungs start at the root. The first rung with zero certificates is repeated from the root for 1,800 seconds, then descent stops for that language.

Each `SEAL_` receipt pins the input and emitted output before grading. The grader checks the move types, readers, supplied names and moves, then independently decrypts and re-encrypts all nine messages. Rates include root setup, vary with load, and are paired on the same 300 English branch records. The 29-card comparison uses the first 2,000 sealed step 1397 records. The seven-card oracle checks all 5,040 permutations and the separate domain audit uses seed 1401007. [BULK_MANIFEST.json](BULK_MANIFEST.json) pins generated files.
