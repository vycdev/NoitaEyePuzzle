# Step679 exact reproduction

Do not overwrite this run. Copy this task's committed Python/CJS files into a
fresh owned result directory in this repository; change only START in the copied
run679.py to a current UTC start. Keep the3hcap,25minreserve, all laws, seeds,
quotas, floors, missingness and bootstrap rules. No Eye or private input is needed.
All script D/ROOT/F paths derive from the new location. Own generated/ must start
empty. Public input bytes are authenticated against669and completed632/644;
ORIGIN may point only to the corresponding completed clone or an exact byte
mirror of the paths in AUTHENTICATION.json. Python3.12+NumPy, Node, Git suffice.

One worker/thread, nice>=10, absolute Python, PYTHONDONTWRITEBYTECODE=1. Numerical
thread variables are set to1by run679; Node uses --single-threaded --v8-pool-size=1.
Use the fresh directory prefix in place of OWNED and run sequentially:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/run679.py prepare
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/controls679.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/study679.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/study679.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/study679.py validate
```

Expected controls PASS, pilot runtime PASS conditional on machine speed. If
runtime fails, do not run main; preserve its RUNTIME_STOP output. No effect-size
gate exists. Main has8sources/64cores/128arm keys/256paired cells/512packets.
Compare all main sources.json, keys.json, cells.json, packets.jsonl and rows.jsonl
objects, including rejection/attempt histories, against the generated manifest.
Final SUMMARY/TABLES/BOOTSTRAP/indices reproduce byte-for-byte. Clock/environment
paths and timing receipts differ naturally; scientific values do not.

The original first formatting pass is preserved under generated/precompact/;
PREMAIN_FORMAT_AND_AUDIT.patch records its sole serialization change and added
independent consumer coverage. A fresh reproduction uses final compact scripts
directly; it need not recreate the historical oversized formatting pass.
CONSTANT_NUMERICAL_FIX.patch and CONSTANT_NUMERICAL_REPAIR.json preserve the
post-main nonzero-constant floating fix and complete same-draw rerun. Final code
has the constant-array identity built in; no model/data settings changed.
deliver679.py is an original-run delivery helper that checks that preserved pass
and writes the original report/pending intake. For fresh runs, use report() from
matrix679.py for numerical output and do not run the original administrative
delivery helper. No shared ledger/map build or updates are authorized here.
