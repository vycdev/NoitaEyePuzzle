# Reproduction and input provenance

Use /Users/vycdev/eyeloop/venv/bin/python (Python3.12 with numpy) and Apple clang++. Every compute process sets numeric-library threads to1. No package installation is needed. Run from the repository root. Do not overwrite the committed receipts to stage another study; use a repository-local ignored replay directory for new runs and reset only that replay copy's clock/machine ledger.

The authoritative compact receipts are ENCODER_CHECK.json, EQUIVALENCE.json, R0.json, SCORE.md, NULL_CALIBRATION.json, BENCHMARK.json, PILOT.json/PILOT_RANKS.json/LANDSCAPE.json, COST.json, GATE_PROTOCOL.md/GATE_FREEZE.json, GATE.json and RECHECK.json. GENERATED_MANIFEST.json commits every task-local bulk file's path/size/SHA-256. CLOCK.jsonl and MACHINE.jsonl record budget accounting. EXPOSED_GATE_* and EXPOSURE.json preserve the disqualified cohort; it is not a second credited gate.

Compile the current single-thread kernels:

```sh
clang++ -O3 -std=c++17 -dynamiclib results/small_key_solver_20261102/search898.cpp -o results/small_key_solver_20261102/generated/search_capped898.dylib
clang++ -O3 -std=c++17 -dynamiclib results/small_key_solver_20261102/source759_898.cpp -o results/small_key_solver_20261102/generated/source759.dylib
clang++ -O3 -std=c++17 -dynamiclib results/small_key_solver_20261102/detect759_898.cpp -o results/small_key_solver_20261102/generated/detect759.dylib
```

Full physical recheck and row/table rebuild, without running new searches:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/small_key_solver_20261102/checker898.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/small_key_solver_20261102/closeout898.py
```

Generation order in a fresh isolated replay copy: prepare898.py prepare; equivalence898.py; prepare898.py r0; score898.py benchmark; score898.py calibrate; cohort898.py generate pilot; solve898.py pilot; cohort898.py evaluate pilot; cost898.py; cohort898.py generate gate; solve898.py gate; cohort898.py evaluate gate; checker898.py. The saved REPLACEMENT_SETTINGS.json makes the accepted gate use seeds89807000..3 and cap110. The archived first gate uses89806000..3/cap120 and is diagnostic only. The archived frozen sources provide that exact earlier solver/generator/protocol state. runtime898.py locates files relative to itself, so a replay must copy its generated model arrays, normalized source sequences, SOURCES.json, training_books.json and NONE_0.json, and use those copied public inputs. For replay without the original lane2 clone, change only the replay copy's PLANPATH to its identical saved NONE_0.json; verify its recorded hash. The live frozen source is not edited.

Source provenance: [The Adventures of Sherlock Holmes, Gutenberg1661](https://www.gutenberg.org/ebooks/1661) and [Rautatie, Gutenberg10481](https://www.gutenberg.org/ebooks/10481). Raw downloaded hashes and normalized int32-array hashes are in generated/SOURCES.json. Gutenberg header/footer removal and alphabet normalization are in prepare898.py. Public training books1400/1342/11940/13920 were loaded from the exact public normalized books.json in lane1, copied as generated/training_books.json for self-contained replay. If these historical public inputs are unavailable, fetch the same Gutenberg editions and verify/normalize against the recorded hashes before treating a replay as exact. Different public editions are new source draws, not identical regeneration.

Seeds:

- Initial independent self-controls89801001; caught reference mismatch89801101; corrected fresh64 reference packets89801102.
- Equivalence slices89801200+A; native decoder/score controls89802000+A.
- R0:89802100+A*100+i, i0..7, each alphabet.
- Score calibration89803000+A (256 offsets); held-out89803100+A (512); width-five benchmarks89803200+A*100+i, i0..7.
- Accepted null calibration898043000+A*10000+family*1000+i, i0..255; family0/1/2=NONE/759/UNIFORM. Positions0–3 supplied. The interrupted width-five attempt used898033000... and is excluded from fresh row counts.
- Pilot plants89805000..7; accepted gate89807000..3. Within each cohort: first halfA27/English, second halfA30/Finnish. NONE seed=plantseed+1000,759 seed=+2000,uniform seed=+3000. Generating keys use Python Random.randrange on every explicit field; no PRNG expands a key.

The score training pools do not cross book boundaries when counting grams. Natural source intervals: plants/R0/bench0–20%, threshold calibration20–45%, held-out45–85%, gate85–100%. Passage sampling can overlap within an interval. Context resets at each body; there are1,000 scored four-grams in1,027 characters. Thresholds come from the lowest whole-packet calibration score and never move. Pilot rank-without-floor is a post-seal diagnostic, not a regrade.

The original uncapped dylib remains ignored only to preserve the interrupted-run manifest. Current capped code has identical search semantics before its cap; its cooperative cap is checked every4,096 words. Compiled Mach-O UUIDs and timings can differ by compiler/platform; input/model/selected-key/plaintext numerical hashes are the scientific replay targets. Restore the prose-first initial composition T[p+1] only in an isolated replay copy to reproduce ENCODER_INITIAL.json; the production correction is T[p]+1.
