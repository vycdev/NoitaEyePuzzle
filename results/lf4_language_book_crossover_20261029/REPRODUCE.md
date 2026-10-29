# Reproduction

The public source and dependency pins are in INPUTS.json. The factory reads the pinned absolute paths in the main clone. The nine book paths and hashes are listed there and in the pinned fingerprint protocol. No old driver is run. The task-local factory uses the original source function with only its book lookup replaced, the inherited source/TC8 factory, and the pinned canonical detector and counters. The task-local null is the 305 frozen 304-style law, with its arm seed tag extended to `LF4_legacy`, `LF4_swapped`, `K0_legacy`, or `K0_swapped` so each original has its own null. Its seed namespace remains 305000000. See NULL_LAW.md.

In the repository root, with the pinned public inputs available:

```
/Users/vycdev/eyeloop/venv/bin/python results/lf4_language_book_crossover_20261029/crossover.py replay
/Users/vycdev/eyeloop/venv/bin/python results/lf4_language_book_crossover_20261029/rehearsal.py
/Users/vycdev/eyeloop/venv/bin/python results/lf4_language_book_crossover_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/lf4_language_book_crossover_20261029/run.py main
```

These commands overwrite task-owned receipts and ignored generated data, and the frozen UTC delivery clock is specific to this run; for a future reproduction copy this directory to a new owned path and use an independently recorded fresh start. The pre-pilot and main code seals are historical receipts and must not be overwritten in the archival copy. The generation is serial and sets numerical pools to one. Generated manifest lists sizes and hashes, including rehearsal attempts and clean reconstructions. No data download is necessary when the pins are present.
