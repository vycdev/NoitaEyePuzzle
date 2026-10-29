# Reproduction

Use Python 3.12 and python-sat (`pysat` 1.9.dev17 in this environment), with one worker. No additional installation or downloaded input is required. The copied step308 module supplies only deterministic model/generation/physical helpers; do not run its old main entry point. All newly drawn seeds begin with 318, and the 12 proposed main seeds remain undrawn.

From the repository root, with an already below-normal process priority (nice >=10):

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf_reader_known_text_rung_20261029/experiment.py prepare
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf_reader_known_text_rung_20261029/experiment.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf_reader_known_text_rung_20261029/finish.py
```

These commands regenerate deterministic packets, counts and semantic checks. Solver wall times vary with machine load. The committed clock has a historical four-hour deadline; for a later reproduction copy the module into a fresh repository-local generated folder, change only its run-start timestamp, and retain the declared seeds/model/settings. Do not overwrite historical receipts to claim a new blind cohort. Generated file hashes include measured times and therefore differ on rerun.

The run stops after the pilot because every arm has one class, and its main entry point asserts that the pilot passed. Do not invoke main for this stopped run. Its unexecuted prospective seeds were 318000000–318000011; half/full body lengths were 20/24/28 and 40/48/56; shapes would have been four pairs each at N12/A4, N16/A5 and N20/A6. There is no main freeze, output seal or main verdict.

`finish.py` audits the already-closed rehearsal and pilot files again, writes the correct stopped-pilot assessment/table, and records the ignored generated-file manifest. The generic four-pair summary nested in `PILOT.json` contains a mechanical NEUTRAL label from applying the 9/12 helper to only four pairs; it is not a main verdict. The governing pilot `decision` and final `ASSESSMENT.json` are TOO_WEAK_TO_TELL. No numerical result is changed by that reporting distinction.

Stage0 is a separate one-time administrative fold (`fold_stage0.py`); do not rerun it after its handoffs have been deleted. It checks only its four explicit final-note/handoff pairs. New or explicitly excluded running-step handoffs are outside that script's allowlist.
