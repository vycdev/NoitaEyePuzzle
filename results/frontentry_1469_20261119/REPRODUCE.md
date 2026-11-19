# Reproduce FRONTENTRY practice

Use a separate local checkout at this revision with the named step 1467 and step 1460 inputs from lane 1. The previous step documents their provenance and build. Keep generated/fe1469 ignored. Use a clean step 1469 receipt directory and keep the archived receipts in the original checkout.

```sh
mkdir -p generated/fe1469
printf '*\n' > generated/fe1469/.gitignore
~/eyeloop/venv/bin/python -B scripts/fe1469_run.py stage0
~/eyeloop/venv/bin/python -B scripts/fe1469_stages.py stage1
~/eyeloop/venv/bin/python -B scripts/fe1469_stages.py freeze
~/eyeloop/venv/bin/python -B scripts/fe1469_stages.py stage2
```

Review each checkpoint. The frozen Step 2 path reader exits after sealing outputs because the archived evaluator writes a flat index. Resume the offline read and grading without rerunning timed searches.

```sh
~/eyeloop/venv/bin/python -B scripts/fe1469_offline.py
```

Run the following command only if Stage 2 says GO.

```sh
~/eyeloop/venv/bin/python -B scripts/fe1469_panel.py
```

The frozen panel script sealed its native outputs and C1 choices before hitting the answer-file creation error. Complete the historical replay from those seals.

```sh
~/eyeloop/venv/bin/python -B scripts/fe1469_reveal.py
```

The C++17 build uses Apple clang, CommonCrypto and the checked-in headers in `FREEZE.json`. The run uses the Python 3.12 research environment and the inherited frontier, language tables, and C1. The toy seed is 1469007. If eligible, the panel uses the public prose bodies pinned in step 1412 `FRESH_CHOICE.json` from lane 3 or a matching local copy. The eligible layouts and the source, key, search and shuffle seeds are declared in the panel plan. The native solver receives only each packet, reader sites and scoring tables. Fresh answer bytes stay in evaluator memory until native outputs and C1 decisions have been sealed.

Use `scripts/fe1469_close.py manifest` with the same Python interpreter to hash the owned simulation files. Search timings and cap-bound expansion counts can vary with shared machine load. The exhaustive toy certificate sets and expansion sequences that exhaust the beam can be reproduced independently.
