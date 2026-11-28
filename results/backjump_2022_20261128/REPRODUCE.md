# Step 2022 reproduction

Use macOS on Apple Silicon, Clang with C++20, Python 3.12, and the pinned practice archives in their original paths. All search inputs are synthetic. The intake receipt pins the 2021 sources, retained binaries and English 2 curve files, the 2017 all-flags packet, the 2014 builds, and the synthetic packet references. The word-length hazard is read from step 2021's tracked `PRIOR.json`. No corpus training or network access is needed to replay the search.

In a fresh checkout with those archives present, initialize a new clock for the reproduction. Keep the original start and stage receipts in the original checkout.

```shell
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=scripts python -B - <<'PY'
from pathlib import Path
from ft1578_runtime import awake, free_disk, utc, write

folder = Path("results/backjump_2022_20261128")
start = awake()
write(folder / "START.json", dict(utc=utc(), start_awake=start, hard_awake_seconds=12600,
                                 free_disk_bytes=free_disk(), worker_limit=2))
write(folder / "STAGE0_START.json", dict(utc=utc(), status="RUNNING", deadline_awake=start+1500))
PY
python -B scripts/bj2022_run.py intake
python -B scripts/bj2022_run.py pilot
```

The first eight SHA-256 bytes of `bj2022/exhaustive-toys` and `bj2022/<case>/<cut>`, interpreted as unsigned big-endian integers, seed the toys and wrong-root samples. The pilot records both worker wires and a job manifest. Each `jump` wire stores the supplied move, glyphs, opening groups, prior and starting prefix. The unrestricted jobs use an empty starting prefix. The evaluator compares the returned prefixes to the reference separately.

To replay a retained worker wire without rebuilding inputs, replace each `jump <cpu_cap> <awake_deadline>` header's deadline with a future `CLOCK_UPTIME_RAW` timestamp. Then run `generated/bj2022 < generated/pilot-worker1.in` or the corresponding worker 2 input from this folder. The same deadline convention applies to the retained toy wire and the archived English 2 curve. Timing and CPU-capped frontiers can vary across runs. The retained-file manifest pins the exact binaries, inputs and outputs for this run.
