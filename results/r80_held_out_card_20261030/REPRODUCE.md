# Step 673 runtime-stop reproduction

Run from the repository root with one numerical worker/thread and the absolute
`/Users/vycdev/eyeloop/venv/bin/python`; set `PYTHONDONTWRITEBYTECODE=1`,
`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`,
`VECLIB_MAXIMUM_THREADS=1`, and `NUMEXPR_NUM_THREADS=1`. Set TMPDIR and caches
under the task's ignored `generated/` directory. Use a fresh owned task directory:
these stage writers deliberately refuse to overwrite their packet files.

The original sequence was:

```
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/auth673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/jobs673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/copy_closure673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/prep673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/prep_check673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/depth_controls673.py > results/r80_held_out_card_20261030/DEPTH_CONTROLS.json
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/table_controls673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/controls673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/table_instrument673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/pipeline673.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/pipeline673.py pilot
```

The pilot command exits nonzero on its frozen runtime gate. Do not run the main
command or read/place the published vector in a reproduction of this stopped run.
An initial historical edge diagnostic imported producer modules, contrary to the
no-import rule; it is retained for audit and is **not** needed to reproduce the
owned consumers. See REPAIRS.json. The `copy_closure673.py` command reads only
the explicitly authenticated completed 644 closure and public books from the
unsuffixed lane 1 clone. `prep_check673.py` reads the authenticated completed
632 confirmation packets and saved rows. Neither needs Eye input or answers.

The frozen runtime clock in `runner673.py` and deadline in `prep673.py` are
historical. For a later isolated replay only, adjust the start/deadline values and
re-freeze before executing, recording that clock-only adaptation; do not alter
model, trial IDs, source/edit namespace, consumers or jobs. Runtime measurements
and forecast depend on machine load, and elapsed/timestamp fields will differ.
The copied source closure is pinned by FREEZE_673.json; generated source books,
packets, rows, bootstrap indices and diagnostic fixtures are pinned by the bulk
manifest. The replay selections are recorded in AUDIT_SELECTION.json. The main
sample selection was made from jobs before any main measurement and never used.

After delivery, restore the exact pilot-frozen slow audit before the `freeze`/pilot replay: copy `generated/frozen_snapshot/slow673.py` over `slow673.py`. The only delivered-code difference is an extra blank line removed after the pilot; see DELIVERY_FORMATTING.json.
