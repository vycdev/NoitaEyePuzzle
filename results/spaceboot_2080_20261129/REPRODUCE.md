# Reproduce step 2080

Use Python 3.12 in the research venv on the Mac. The build driver reads only pinned synthetic receipts and artifacts from steps 2012, 2046, 2061, 2064, 2065, 2068, 2070–2072 and 2076. It copies verified builds to the step-owned directory and can rebuild the archived 2046 scorer and the two clock tools when their retained binaries are absent. The 2070 pilot input and evaluator paths are enumerated by its archived input receipt.

Preserve the original receipts before a repeat. Create `results/spaceboot_2080_20261129/generated/{build,known,tmp}` and write a new `START.json` with the start UTC, macOS `CLOCK_UPTIME_RAW` as `uptime_s`, and `hard_awake_s` of 14400. Each run checks the 6 GiB disk floor and reserves three awake minutes for closeout. The solver runs one native child at a time.

```sh
~/eyeloop/venv/bin/python -B scripts/sb2080_build.py
~/eyeloop/venv/bin/python -B scripts/sb2080_gate.py plan
~/eyeloop/venv/bin/python -B scripts/sb2080_gate.py run_band
~/eyeloop/venv/bin/python -B scripts/sb2080_gate.py grade
```

The deterministic shuffle and random-deck seeds derive from the namespace and label in `sb2080_gate.py`. The solver receives only the listed packet fields. The grading command uses the original synthetic answers after the 24 input and output hashes are sealed. Archived EN1's answer is used separately for the supplied-key round trip and repair-path check. The separation is by command and packet fields. CPU fields and awake stamps can vary on replay.

The frozen band-one limit and comparison rules are in `B_PLAN.json`. The reported result closed the later stages. The top-ranked permutations in the per-band traces are tie diagnostics. The recorded forced rows and completed move lists are the solver's outputs.
