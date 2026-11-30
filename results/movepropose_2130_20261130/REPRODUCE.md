# Reproduce the synthetic move proposal experiment

Use the repository's Apple Silicon Python 3.12 environment with `python-sat`, NumPy and SciPy. The three native links and model tables are the read-only cc2123-v1 copies pinned in `STAGE0.json`. `CC2130_FREEZE.json` records the new source and settings once development starts. `RETAINED.json` identifies the ignored packets, answers and witnesses kept for replay.

For a single rerun, use a new ignored output directory. The command below reads one archived synthetic packet identified by its frozen manifest and gives preparation and judging a common awake deadline. It leaves the archived results intact.

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export PYTHONPATH=scripts
export PYTHONDONTWRITEBYTECODE=1
python -B - <<'PY'
from mp2130_run import OLD, OUT, ROOT, WORK, awake, environment, read, verify
from mp2130_engine import search

folder = WORK / 'reproduce' / 'opened-FI2'
folder.mkdir(parents=True, exist_ok=True)
environment(folder / 'tmp')
job = read(OLD / 'STAGE2_PACKETS.json')['jobs']['FI2']
packet = read(ROOT / verify(job['packet'])['path'])
branch = read(OUT / 'STAGE1.json')['branch']
search(packet, folder, awake() + 2700, branch)
PY
```

To check a returned key, compare its named bodies with the allowed synthetic evaluator sheet and call `dr2012_model.replay`. The move gauge sets the space reader to slot zero. The candidate count projects away reset-deck and reader-site completions. A capped count gives a lower bound. The toy enumeration tests complete projected sets at each size. The planted assignment checks run on separate solvers, with no state carried into the withheld-size panel.
