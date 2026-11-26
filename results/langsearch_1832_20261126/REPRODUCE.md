# Reproduce the step 1832 power check

Use Apple Silicon and the puzzle Python 3.12 environment with NumPy and
PySAT. The public corpus paths and hashes are in [MODELS.json](MODELS.json).
[PINS.json](PINS.json) lists the archived synthetic packets, traces and native
assets required from steps 1817, 1822 and 1830. The runner compares the frozen
reader code and rule to `c97c7f58c` and copies only pinned native assets into
its own workspace.

In a replay checkout with the pinned inputs available and no previous
step 1832 output, run the stages in order.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
export LM1832_START_UTC="$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
python -B scripts/lm1832_run.py 0
python -B scripts/lm1832_run.py 1
```

The model tables are rebuilt from fixed public books. The oracle additions
are reconstructed from the matching public corpus windows for each 1822
packet. The archived 720-letter fit supplies the move and site proposals.
The unchanged reader chooses releases using the extended prefixes. Candidate
ranks use the archived partial state as a phase hint and the reader's exact
card-path constraints with all proposed holds open. Probe timeouts remain in
the candidate list. CPU-limited verdicts may vary across replays.
