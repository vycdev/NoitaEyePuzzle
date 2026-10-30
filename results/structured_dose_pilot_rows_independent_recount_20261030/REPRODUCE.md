# Step 429 stopped checkpoint

Python 3.12.15, standard library only, one process. Run from this directory:

```
/Users/vycdev/eyeloop/venv/bin/python development429.py
/Users/vycdev/eyeloop/venv/bin/python run429.py export generated/export
/Users/vycdev/eyeloop/venv/bin/python run429.py pilot generated/pilot
```

The export requires the authenticated lane 2 step 419 packet stream at the path in `run429.py`; it retains only the fields identified in the protocol. The commands replay the stopped checkpoint, not permission to proceed past the failed gate. Do not run `full` or `rebuild` for this frozen attempt. A fresh task must correct and independently validate the full serialized route before any new pilot. Generated artifacts are ignored and described by MANIFEST.json. The development output labelled PASS applies only to the implemented tests; it is not the overall pre-pilot gate verdict.

## Owner-directed continuation

The continuation preserved the original stop and used new v2 code, frozen in `FREEZE_V2.sha256`, with the same measurement definitions and input selector. The new rehearsal uses a task-owned empty directory. Commands below run serially from this directory with Python 3.12.15 and standard library only:

```
/Users/vycdev/eyeloop/venv/bin/python validate429_v2.py
/Users/vycdev/eyeloop/venv/bin/python run429_v2.py export generated/v2/export
/Users/vycdev/eyeloop/venv/bin/python run429_v2.py pilot generated/v2/pilot
/Users/vycdev/eyeloop/venv/bin/python run429_v2.py full generated/v2/full
shasum -a 256 generated/v2/full/measurements.jsonl generated/v2/full/rows.json generated/v2/full/language_rows.json generated/v2/full/report.txt
/Users/vycdev/eyeloop/venv/bin/python run429_v2.py rebuild generated/v2/rebuild
/Users/vycdev/eyeloop/venv/bin/python compare429_v2.py
RECOUNT429_INPUT=rebuild /Users/vycdev/eyeloop/venv/bin/python compare429_v2.py
/Users/vycdev/eyeloop/venv/bin/python selection429_v2.py
cmp generated/v2/comparison/comparison.json generated/v2/comparison_rebuild/comparison.json
```

Before opening producer outcomes, compare the four measurement hashes to `FULL_SEAL_V2.sha256`. Producer score stream SHA-256 is `21996d45edca0ace61d8974d527abe9751eb6804e350dcf903ce779e2abce342` (3,724,935 bytes is the packet stream, scores are 278,653 bytes). Authenticate the four committed outcome products against the lane 2 Git objects; their hashes are in `AUTH_V2.json`. The historical comparison adapter and eligibility script only consume already-sealed measurements and authenticated products; paired confidence interval endpoints are historical, with no new bootstrap. The development validation's report crossing is artificial. `MANIFEST_V2.json` lists ignored output hashes and sizes. The two triangle-geometry columns noted in the report were not included in the frozen reducer and are not compared.
