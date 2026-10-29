# Continuation reproduction

The original protocol, source/key inputs, detector, graph algorithms, caps and selected identities remain unchanged. These commands replay previously exposed saved packets, so they do not create an independent cohort or blinded test. Run from the repository root with Python 3.12 and one worker. Preserve the original receipts before rerunning; generated output is confined to the task's ignored `generated/continuation/`.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/continuation_282.py controls
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/continuation_282.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B -c 'import sys;sys.path.insert(0,"results/structure_floor_corruption_sensitivity_20261029");import continuation_282 as C;import audit;C.clock("pilot independent audit start");audit.audit("pilot");C.clock("pilot independent audit checkpoint")'
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/continuation_282.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B -c 'import sys;sys.path.insert(0,"results/structure_floor_corruption_sensitivity_20261029");import continuation_282 as C;import audit;C.clock("additional independent audit start");audit.audit("main",True);C.clock("additional independent audit checkpoint")'
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/continuation_verify_282.py
```

The clock guard enforces the original run's 10,800-second awake cap and is specific to this run; later reproduction requires preserving the receipt and explicitly replacing the clock function in a separate copy. The continuation output seal precedes its comparison, but the 234 scores and first measurement had already been exposed before this replay. Controls and protocol were frozen before the replay pilot; the original preparation-order defect remains historical.
