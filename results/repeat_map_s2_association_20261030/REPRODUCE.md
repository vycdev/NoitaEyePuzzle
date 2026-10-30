# Step 688 reproduction and stopping point

From the repository root, use `/Users/vycdev/eyeloop/venv/bin/python` with
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PYTHONDONTWRITEBYTECODE=1`. `auth688.py` reads only the three named 661 main
files in the unsuffixed clone, verifies their committed 661 manifest digests,
and authenticates identities and source pairing. It writes INPUTS.json; do not
overwrite the saved receipt when reproducing. `controls688.py` is the actual
stopped harness: it fails the same literal lag expectation on its allowed
rerun. Run it only in a disposable copy if preserving the stopped evidence.
The later diagnostic in FAILED_CONTROL.json can be reproduced by calling both
lag functions on the literal sequences in controls688.py. The uncorrected
fixture is deliberately retained; this is not a successful control suite.

No pilot or main outputs exist. FREEZE.json specifies intended consumers and
rules, not evidence that every requested consumer or control was completed.
The present code is unfinished and must not be used to make a census claim.
