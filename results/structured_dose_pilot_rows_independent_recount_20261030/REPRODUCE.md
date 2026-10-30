# Step 429 stopped checkpoint

Python 3.12.15, standard library only, one process. Run from this directory:

```
/Users/vycdev/eyeloop/venv/bin/python development429.py
/Users/vycdev/eyeloop/venv/bin/python run429.py export generated/export
/Users/vycdev/eyeloop/venv/bin/python run429.py pilot generated/pilot
```

The export requires the authenticated lane 2 step 419 packet stream at the path in `run429.py`; it retains only the fields identified in the protocol. The commands replay the stopped checkpoint, not permission to proceed past the failed gate. Do not run `full` or `rebuild` for this frozen attempt. A fresh task must correct and independently validate the full serialized route before any new pilot. Generated artifacts are ignored and described by MANIFEST.json. The development output labelled PASS applies only to the implemented tests; it is not the overall pre-pilot gate verdict.
