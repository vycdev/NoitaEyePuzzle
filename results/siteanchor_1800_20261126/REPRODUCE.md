# Step 1800 reproducibility

From the repository root, use the Python 3.12 puzzle environment with NumPy. Replay writes to the task's ignored directory and reuses the committed source audit. If a pinned public book is missing, the runner restores it under the task directory and verifies the saved hash. Step 1799 archives stay in place.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export SA1800_REPLAY=1
python -B scripts/sa1800_run.py 0
python -B scripts/sa1800_run.py 1
python -B scripts/sa1800_run.py 2
```

The clock fields and pins of replay receipts can differ. Compare the Stage 0 audit counts, Stage 1 cells and B4 replays, and Stage 2 case scores and decisions. The seed namespace, move tables, sample sizes, eligibility rules and two-tailed ranks are in the runner. The synthetic pilot exhausted the authorized path. Stage 3 and 4 receipts record the gated skips.
