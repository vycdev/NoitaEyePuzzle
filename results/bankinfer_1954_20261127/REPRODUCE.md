# Reproduce step 1954

Inputs are limited to the step 1950 intake and rung A receipts, their pinned synthetic EN1 and FI1 packets and keys, EN2 and FI2 for supplied-key replay, and the pinned step 1941 language rank table for those historical replays. The four plants and six ladder controls follow the step 1941 and 1950 seeds. [Step 1941 practice artifacts](../recoverafter_1941_20261127/REPRODUCE.md) · [Step 1950 input reproduction](../sitehit_1950_20261127/REPRODUCE.md)

Use a disposable macOS clone with those reconstructed generated inputs, Apple Clang, and Python 3.12 with SciPy. Initialize `START.json` with the current UTC and the corresponding Python `time.clock_gettime(time.CLOCK_UPTIME_RAW)` in `start_awake`. After intake, call `stage_deadline("STAGE1", 4200)` from `bi1954_run` with `scripts` on the Python import path. Retain the original committed timing receipts when reproducing in the research clone.

```sh
~/eyeloop/venv/bin/python -B scripts/bi1954_run.py intake
~/eyeloop/venv/bin/python -B scripts/bi1954_run.py validate
~/eyeloop/venv/bin/python -B scripts/bi1954_run.py A1
~/eyeloop/venv/bin/python -B scripts/bi1954_run.py A2
~/eyeloop/venv/bin/python -B scripts/bi1954_anatomy.py
```

Each case exhausts or reaches its full per-case process CPU cap. Capped prefixes can vary with CPU timing. The native solver uses deterministic coordinate and decision order. The evaluator gives the first legal representative one ordinary-letter bijection across all nine messages, with space fixed. Every saved key independently re-encrypts the ciphertext exactly before grading. A1 supplies the set as an extra line of `a` coordinates after the existing wire's rank table, prefixed by the count `a`. Omit the line to infer the set.

B2 requires a passing A2, a frozen per-site cap and a freeze commit already on origin main. The `freeze-B2` and `B2` commands implement that gate.
