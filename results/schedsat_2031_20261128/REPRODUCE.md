# Reproduce step 2031

Use a clean checkout on macOS with Python 3.12 and the Python SAT build pinned
in `FREEZE.json`. The runner reads only the eight `price-{en,fi}{1..4}.json`
practice packets and the two receipts pinned in `STAGE0.json` from lane 3. It
exports each packet and evaluator answer separately. Search processes consume
only the packet and frozen solver files. The evaluator accesses the answer
after the corresponding search has sealed its output. This is input separation
for archived practice sheets.

Record a new UTC and `CLOCK_UPTIME_RAW` start in the reproduction checkout.
Use the recorded 12,600-second awake allowance, the 1,800-second Stage 0
allowance, and the existing 180-second closeout reserve. First run intake
and freeze in sequence.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/ss2031_run.py intake
/Users/vycdev/eyeloop/venv/bin/python -B scripts/ss2031_run.py freeze
```

Record the pilot start and then run the two commands below in separate
terminals. They run the main and ablation cases in order within each language.
Each search uses one process and writes its output and replay-clause
transcript under this step's ignored `generated/` directory.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/ss2031_run.py pilot price-en1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/ss2031_run.py pilot price-fi1
```

Once both workers exit, run `python -B scripts/ss2031_run.py pilot-gate` for
the independent plant replay, exact transcript audit and gate grade. Never
overwrite this checkout's historic freeze or reuse its clock in a new run.
CPU-capped runs may visit different numbers of models on another machine.
The exhaustive toy oracle should give the same solution sets. Binary replay
transcripts store a little-endian 32-bit clause length followed by that many
signed 32-bit literals, with gzip compression.
