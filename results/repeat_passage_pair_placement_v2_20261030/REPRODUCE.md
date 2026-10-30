# Step 715 reproduction

Use `/Users/vycdev/eyeloop/venv/bin/python`, `PYTHONDONTWRITEBYTECODE=1`, one worker and one numerical thread. The source archive is read only at the exact paths in `INPUTS.json`; all generated output is under this task's ignored `generated/`. No raw Eye input is needed.

The final instrument and inputs are pinned in `FREEZE.json`; the three earlier seals and pilot receipts document three pre-census control-coverage repairs. All three partial census attempts were interrupted before their results were written. Reproduction should use fresh owned generated storage, retain the public-source and historical-closure layout documented in `DEPENDENCIES.json`, and run `instrument715.py authenticate`, `controls`, `setup`, `pilot`, then, only on a passing runtime gate, `census`. The pilot creates a fresh `seed_replay` directory and does not overwrite one. The separate `consumer715.py` rebuilds the serialized tables, 2,000 draws and Markdown from the compact group vectors; the instrument compares its complete outputs.

Pair order is all lexicographic combinations of the explicitly pinned nine names in `INPUTS.json`. The selected corner is rebuilt from saved floor primitives and lag opportunities, and concentration ties use integer cross-products. Resamples are whole blocks within language, book and role-membership pattern, seed 7152026; the output is conditional on the fixed source books and the selected corners. The full census inherits saved passage discovery. Independent discovery and slow floor/lag checks are confined to the pilot sample.

The recorded command sequence, from the repository root, was:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_pair_placement_v2_20261030/instrument715.py authenticate
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_pair_placement_v2_20261030/instrument715.py setup
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_pair_placement_v2_20261030/instrument715.py controls
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_pair_placement_v2_20261030/instrument715.py pilot
```

The final pilot returned `RUNTIME_GATE_FAILED`; the authorized full census was not released. The recorded instrument's start timestamp and deadline are specific to this run, so a future directed rerun needs a new start, fresh owned replay directory, a new seal, a complete control/pilot rerun and a new runtime decision. Do not bypass the gate in the recorded run.
