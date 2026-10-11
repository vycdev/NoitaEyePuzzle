Run from a fresh checkout containing this script. Python3.11+; standard library only; no PRNG.

```powershell
python scripts/tier1_crib_gromark83.py prepare --input-root <EXACT_INPUT_REPOSITORY>
python scripts/tier1_crib_gromark83.py run --input-root <EXACT_INPUT_REPOSITORY>
```

Prepare verifies pinned registry/crib bytes, snapshots only named inputs, runs the original26 vector and four fresh83 controls, and pins the source. Notify controls/source readiness before run. Run asserts source/control/context byte identity, then accesses only canonical message values once. It does not execute or import the historical script. New output lives in ignored generated/. Complete plaintext outputs, if any, start unread; an actual reading receipt is separate. Historical all-nine exposure means no blindness claim. The original26 decimal mask is a control only; the actual model uses F83 masks.
