# Reproduction and receipt notes

Use Python 3.12 in `/Users/vycdev/eyeloop/venv`; numerical pools are set to one by `rebuild.py`. Only run against the explicitly named step-248 pilot input, not mechanical or main packets. `FREEZE.json` and `SEAL.json` are historical receipts and should not be overwritten. The controlling freeze was incomplete; later checks do not change that fact.

From this directory, for a fresh independent recount of the same saved packet input (the destination must not already exist):

```
/Users/vycdev/eyeloop/venv/bin/python -B rebuild.py /Users/vycdev/code/NoitaEyePuzzle-lane2/results/sg4_context_gate_test_20261029/generated/pilot_packets.jsonl generated/replay.jsonl 96
/Users/vycdev/eyeloop/venv/bin/python -B verify.py /Users/vycdev/code/NoitaEyePuzzle-lane2/results/sg4_context_gate_test_20261029/generated/pilot_packets.jsonl generated/replay.jsonl
/Users/vycdev/eyeloop/venv/bin/python -B decision_audit.py
```

`seal.py` produced the sealed summary using the original named file; do not rerun it in place. `postseal_compare.py` compares the closed sealed rows and cohort to the exact step-248 historical files, and `closeout.py` gives floating-point differences and the proxy comparison. `prep_gate.py`, `tests.py`, `boundaries.py`, `detector_test.py`, `export_tests.py`, `finalizer_test.py`, and `stage_tests.py` are development checks; they are not a substitute for the missing pre-freeze end-to-end validation. `closure_followup.py` and `CLOSURE_FINAL.json` record later timeout-bounded closure checks, separate from the original 69-count production certificates. `GENERATED_MANIFEST.json` records retained ignored bulk and hashes; generated/replay is not a historical receipt.
