# Reproduction and scope

Run from the lane repository with `/Users/vycdev/eyeloop/venv/bin/python`, with `PYTHONDONTWRITEBYTECODE=1` and all numerical thread counts set to 1. The exact read-only inputs and hashes are in INPUTS.json. No Eye array is needed. Commands, in order:

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/authenticate686.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/controls686.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/pilot686.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/timing686.py
```

For timing686.py, use an initially empty `generated/factory_replay` in an owned copy: the script copies the pinned shared factory and corpora there, then regenerates 40 packets and compares complete objects. Its original run used a deadline based on this task's start and the script's time gate uses the original UTC start, so a later rerun must set new timing/deadline constants and cannot reproduce the historical timing decision. Pilot writer output is regenerated under `generated/pilot_writer`; temporary control outputs are confined to generated. The first interrupted pilot's original reducer is preserved there. The manifest hashes the closed original bulk files. Never run historical `deliver661.py` or the raw Eye recount.
