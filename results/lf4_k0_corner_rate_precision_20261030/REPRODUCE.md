# Reproduction

The saved manifest describes ignored bulk files, not permanent tracked inputs. Use a fresh isolated copy of this repository with an empty `results/lf4_k0_corner_rate_precision_20261030/generated/` directory, plus the authenticated 582 generated main packets and scores at the absolute original-clone path recorded in `HISTORICAL_AUTHENTICATION.json`. Public source files and existing dependencies are those pinned by `INPUTS.json`. No Eye data are needed. Set `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `PYTHONDONTWRITEBYTECODE=1`, and run one process at a time. The start time in the original driver binds this run, so for a later reconstruction override it in memory; do not edit the frozen source. From the isolated repository root:

```sh
mkdir -p results/lf4_k0_corner_rate_precision_20261030/generated/tmp
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python -c "import sys,datetime; sys.path.insert(0,'results/lf4_k0_corner_rate_precision_20261030'); import run598 as r; r.START=datetime.datetime.now(datetime.timezone.utc); r.controls(); r.power(); r.run('pilot',598000000,16); r.run('main',598100000,256)"
/Users/vycdev/eyeloop/venv/bin/python -c "import sys,datetime; sys.path.insert(0,'results/lf4_k0_corner_rate_precision_20261030'); import run598 as r; r.START=datetime.datetime.now(datetime.timezone.utc); import replay598"
```

Compare parsed packet/score JSON and tables, rather than timestamps, elapsed times, logs or absolute path IO receipts. Original run commands were `python run598.py controls`, `python run598.py pilot`, `python run598.py main`, `python replay598.py`, and `python deliver598.py`, each using the absolute venv interpreter from the repository root. The delivery script writes the task's report and pending row; run it only in an isolated copy. Controls require the historical 582 source at the stated absolute path; those packets are verification fixtures, not fresh plants. `FREEZE.json` authenticates the actual instrument and arithmetic fixture files. The 582 input list pins the shared producer dependencies, and `HISTORICAL_AUTHENTICATION.json` pins historical full packets and scores.
