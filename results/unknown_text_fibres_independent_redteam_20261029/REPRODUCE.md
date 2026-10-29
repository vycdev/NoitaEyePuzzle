# Reproduction

Run from the repository root with Python 3.12 and python-sat installed; numerical pools are set to one in `oracle.py`. The task-local definition-only adapter reads only `cribmap`/`make` from `results/equality_crib_sat_rung_20261029/experiment.py` and `actions` from its `encoding308.py` dependency; it does not import or execute the predecessor solver. The original fixture files must remain at those paths. Do not run against Eye data.

The existing first-pass seals are evidence and should be preserved before reproduction. The commands below overwrite the task's current outputs and report: back up their first-pass seals and report within ignored repository storage first. With the sibling predecessor definitions present, run in order:

```
/Users/vycdev/eyeloop/venv/bin/python results/unknown_text_fibres_independent_redteam_20261029/study.py
/Users/vycdev/eyeloop/venv/bin/python results/unknown_text_fibres_independent_redteam_20261029/gate.py
/Users/vycdev/eyeloop/venv/bin/python results/unknown_text_fibres_independent_redteam_20261029/run.py
/Users/vycdev/eyeloop/venv/bin/python results/unknown_text_fibres_independent_redteam_20261029/rebuild.py
/Users/vycdev/eyeloop/venv/bin/python results/unknown_text_fibres_independent_redteam_20261029/postfreeze_rehearsal.py
```

The rebuild script regenerates and compares every packet, all physical projected sets, all CNF sets and every non-timing comparison field, plus the historical definition fields/counts after the new seal. Timing and UTC stamps naturally vary. A timeout or class cap is incomplete rather than exhaustive. `GENERATED_MANIFEST.json` pins ignored first-pass, preserved interrupted, and clean-rebuild artifacts; generated files are local, not committed.
