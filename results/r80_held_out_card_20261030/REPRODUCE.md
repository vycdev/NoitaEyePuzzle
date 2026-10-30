# Step 673 partial preflight reproduction

From the repository root, with `/Users/vycdev/eyeloop/venv/bin/python`, one
numerical thread, and `PYTHONDONTWRITEBYTECODE=1`, run in order:

```
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/auth673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/jobs673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/historical_edges673.py
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/depth_controls673.py > results/r80_held_out_card_20261030/DEPTH_CONTROLS.json
/Users/vycdev/eyeloop/venv/bin/python results/r80_held_out_card_20261030/table_controls673.py
```

`auth673.py` reads the explicitly named completed 632 inputs from the lane 1
clone and committed code from this clone. These scripts create no cipher cohort;
the jobs are proposed inputs and do not establish source/key sharing. The JSON
receipts include runtime-dependent timestamps or elapsed values. Table fixtures
are schema-only and should not be interpreted as physical plants.
