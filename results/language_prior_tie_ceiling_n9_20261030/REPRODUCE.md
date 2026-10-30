# Step 716 replay

Run from `/Users/vycdev/code/NoitaEyePuzzle-lane2`. Use exactly one worker and the absolute Python path below. No command generates a packet, a tie, a SAT candidate, an N11 case or a rung.

Inputs are only the saved synthetic POS ties in the three task-authorized roots. `AUTHENTICATION.json` lists all 100 stems and 503 distinct manifest-authenticated files. The original manifests, files and copied source code remain read-only. `PROTOCOL.json`, `SCORER_FREEZE.json` and `EXECUTION_FREEZE.json` record the pre-score settings, exposed readings and code pins. `NOMINAL_B2_FREEZE.json` records the later unchanged-model numerical-polynomial audit.

For a numeric replay at a new time, choose a fresh ignored output directory:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/language_prior_tie_ceiling_n9_20261030/reproduce716.py generated/replay716000001
```

This verifies the original input hashes, recomputes all exact source/key weights and posteriors, compares every non-timing census field and exact fraction, and rebuilds every table. It never resets the original START/CLOCK/freeze files. Existing replay output is preserved; choose a different new directory for another replay. `NUMERIC_REPLAY.json` records the performed 100-tie replay into the initially empty `generated/numeric_replay_empty` directory, completed in 8.1684 seconds. The optional destination argument affects only the output path.

To regenerate every presentation table solely from saved rows, without scoring a tie:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/language_prior_tie_ceiling_n9_20261030/tables716.py --output generated/new_table_replay716000002
```

Compare `TABLES.json` by canonical JSON and `TABLES.md` byte for byte with the committed originals. The performed empty-directory rebuild is recorded in `TABLE_REBUILD.json`; a second table rebuild is included in the numeric replay. Data-bearing columns are reconstructed from saved rows and exact fraction receipts, with no grading decisions changed.

The original stage commands, in order, were `authenticate716.py`, `derive716.py`, `controls716.py`, `validate716.py scorers`, `census716.py timing`, `census716.py census`, `anatomy716.py`, `validate716.py catalogues`, `projection716.py prepare`, `projection716.py score`, `numerical716.py`, `tables716.py` twice, `audit716.py`, `cap_proof716.py`, `write716.py`, and `reproduce716.py`. Each Python command uses the absolute interpreter shown above and `-B`. START/CLOCK impose the historical 3-hour run limit; do not overwrite those historical receipts to rerun the staged driver. Use the isolated numeric replay above instead.

`validate716.py catalogues` compiles the copied `enumerate_fast613.cpp` using `clang++ -O3 -std=c++17` and invokes it sequentially on the eight frozen saved native inputs, writing only under this task's `generated/rebuild/`. Canonical catalogue comparison includes every plaintext class, integer coefficient and exact nominal class mass, excluding non-unique witness identities and runtime statistics. The original native inputs and historical catalogues are never changed.

The exact scorer uses integer forward elimination. The independent scorer uses integer backward elimination and explicitly enumerated BE recipes. `formal_b2716.py` evaluates the nominal B2 polynomial using exact binary-rational table entries. `CAPS_AND_SELECTION_PROOF.json` certifies that finite key retry caps cancel on every conditional tie; the full-catalogue diagnostic uses the unbounded-rejection convention with the stated negligible cap bound.

Seeds: tiny controls 716000001; whole-tie bootstrap 716300000 (2,000 draws); prose windows 716400000+book ID; projection shifts and subset orders use SHA-256 in the 716400000 domain. All data-generating seeds here concern tiny controls or prose point-corruption transplants, never a new N9 packet or tie. The 36 leave-one-book-out maps, 512 windows per held-out book, k=3/add-half model, legal alphabets and replacement rule are fixed in PROTOCOL/PROJECTION_FREEZE before projection scoring. The nine original public book paths and hashes are recorded there; no download was needed.

Dependencies used: Python 3.12, numpy and scipy in `/Users/vycdev/eyeloop/venv`, plus system clang++. The optional `threadpoolctl` inspection package was absent; the environment receipt records explicit one-thread settings and numpy's build configuration instead. No package installation occurred. All temporary/cache paths are inside this task's ignored `generated/` area. `GENERATED_MANIFEST.json` gives hashes and byte sizes of the exact fractions, ignored replays, native outputs, executable and normalized public-text caches. No binary, archive or bulk plaintext is committed.

Only `notes/LANGUAGE_PRIOR_TIE_CEILING_N9_20261030.md`, `notes/pending/step716_IDEAS_ROWS.md` and this task's new results files are staged. The artifact check is:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py
```
