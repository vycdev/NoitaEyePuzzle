# Reproduction and scope

Use an owned copy of this result directory with initially empty ignored `generated/`, a single worker/thread, `/Users/vycdev/eyeloop/venv/bin/python` and `PYTHONDONTWRITEBYTECODE=1`. The read-only 661 inputs, source books and 644/632 closure are explicitly pinned in INPUTS.json and CLOSURE_AUTHENTICATION.json. No Eye array is used. The historical clocks are deliberately tied to the original 2026-10-30 11:39:12 UTC start: a later independent replay must establish a new clock and deadline in the owned copies of the pilot, timing, gate, census and finish scripts without changing scientific definitions. This is a replay, not a reproduction of the original elapsed-time decision.

From the lane repository root, execute sequentially:

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/authenticate686.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/authenticate_closure686.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/controls686.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/prepare686.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/pilot686_continued.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/timing686.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/gate686.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/census686.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/repeat_map_event_anatomy_20261030/finish686.py
```

The timing script copies the authenticated shared factory and corpora to initially empty `generated/factory_replay`, regenerates 40 packet objects and compares them with saved originals. `finish686.py` repeats independent passage discovery and physical replays, compares own summaries for those objects, and checks a separately expressed consumer. `census686.py` writes its own row file before comparing saved memberships. The first pilot's poor-traversal reducer and failed triangle-margin pilot log remain preserved in generated and the manifest. The original 644/632 closure verification occurred after the census in this run; a new replay should perform it before the pilot. Do not run the historical raw Eye recount or shared-ledger writer. Generated file timing logs and timestamps naturally differ on replay; frozen scientific outputs should agree.
