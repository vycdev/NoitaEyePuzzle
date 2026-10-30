# Step490 reproduction

Work from `/Users/vycdev/code/NoitaEyePuzzle-lane2`. Interpreter:
`/Users/vycdev/eyeloop/venv/bin/python`. Dependencies: Python3.12, NumPy,
SciPy, clang++ with C++17, and Node. No install or network is needed. All
numerical pools are1 in `common490.py`; C++ is serial and Node uses one V8 pool.
The parent Python waits while its single serial C++ child works. An own-process
priority reduction was denied; do not change other processes or settings.

The original sequence was:

```sh
clang++ -O3 -std=c++17 results/rising_hazard_theory_20261030/enumerate490.cpp -o results/rising_hazard_theory_20261030/generated/enumerate490
results/rising_hazard_theory_20261030/generated/enumerate490 results/rising_hazard_theory_20261030/generated/exhaustive.csv
/Users/vycdev/eyeloop/venv/bin/python -B results/rising_hazard_theory_20261030/exact490.py
/Users/vycdev/eyeloop/venv/bin/python -B results/rising_hazard_theory_20261030/controls490.py
/Users/vycdev/eyeloop/venv/bin/python -B results/rising_hazard_theory_20261030/freeze490.py
node --v8-pool-size=1 results/rising_hazard_theory_20261030/keys490.cjs results/rising_hazard_theory_20261030/KEYS.json
clang++ -O3 -std=c++17 results/rising_hazard_theory_20261030/natural490.cpp -o results/rising_hazard_theory_20261030/generated/natural490
/Users/vycdev/eyeloop/venv/bin/python -B results/rising_hazard_theory_20261030/natural490.py
/Users/vycdev/eyeloop/venv/bin/python -B results/rising_hazard_theory_20261030/pilot490.py
/Users/vycdev/eyeloop/venv/bin/python -B results/rising_hazard_theory_20261030/audit490.py
/Users/vycdev/eyeloop/venv/bin/python -B results/rising_hazard_theory_20261030/closeout490.py
```

Do **not** rerun that original sequence into retained receipts. For isolated
same-seed regeneration use a new destination inside this task’s ignored tree:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/rising_hazard_theory_20261030/replay490.py --output results/rising_hazard_theory_20261030/generated/reproduction01
```

The wrapper changes only its clock anchor and output bindings in memory,
preserves original code/receipts, and compares the new numeric aggregate and
verdict exactly. Reused seeds are deterministic replay, not independent evidence.
It does not regenerate the note or pending handoff. The original historic run
has a fixed UTC cap; the wrapper supplies a separately identified replay cap.

The natural books must exist at the nine exact main-checkout paths in
`NATURAL_K.json`. Every size/SHA must match. No broad source discovery, Eye
arrays, private fixture or historical-answer access is performed. `KEYS.json`
pins five exact read-only producer dependencies. Fresh draw IDs are
490100000/1 for the fixed keys; 490200000+g for K1 and490200100+g for natural
duration plans; letter source seeds add10000; bootstrap seed490400000.
The unchanged historical key samplers retain their internal fixed salt constants.

The complete exhaustive table, normalized book bytes, every duration plan,
conditional forecast and physical carrier are under ignored `generated/` and
covered by `GENERATED_MANIFEST.json`. Table counts are class-labelled, including
overlap between support4 and TC8. The128 duration bin is right-censored.
`DIAGNOSTIC_CORRECTIONS.json` preserves the corrected geometric MLE and proves
the harmless WF11 label-deck convention discrepancy; frozen scientific files
and the binding UNPOWERED result are unchanged.

`audit490.py` can independently recount/decode saved carriers and compare every
bootstrap aggregate without new group generation. Closeout’s compact checkpoint
files link their complete archived checkpoint bodies in generated storage.
