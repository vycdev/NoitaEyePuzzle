# Reproduce CLAUSE716

Use the Python 3.12 environment and package versions pinned in
[ENCODING_FREEZE.json](ENCODING_FREEZE.json), the five historical practice
inputs at the paths in [STAGE0.json](STAGE0.json), and the read-only step
1408 root exporter. The source and executable pins for that exporter are in
[step 1408's build receipt](../satmove83_1408_20261118/STAGE1.json).
Run from the repository root with at least 6 GiB of disk free.

This example recreates a 600-second English 1 control with either frozen
encoding in a separate ignored directory. Replace `variant = "A"` with
`variant = "B"` to run the other one. The clock starts when the replay
directory is created. The runner uses one solver child and the same 4 GiB
watchdog.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B - <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, "scripts")
import sc1409_run as run
from sc1409_stages import cpp_reference
from sc1409_replay_io import parse, read, write

variant = "A"
out = run.OUT
scope = Path("generated/sc1409") / f"replay_en1_{variant}"
scope.mkdir()
run.WORK = run.watchdog.WORK = scope
run.OUT = run.watchdog.OUT = scope / "receipts"
for directory in (scope / "runs", scope / "tmp", scope / "cache", run.OUT):
    directory.mkdir()
write(run.OUT / "START.json", dict(utc=run.utc().isoformat(), awake_clock=run.awake()))
run.local_environment()
source = read(out / "STAGE0.json")["inputs"]["en1"]
path = Path(source["path"])
run.checked(path, source)
run.checked(run.ROOT_EXPORT, read(out / "ENCODING_FREEZE.json")["root_binary"])
root, _ = run.root_export("practice_en1", parse(path))
result = scope / "runs/control.sat"
start = run.awake()
run.watchdog.run("control", [run.PYTHON, "-B", run.SAT, "solve", variant,
                            path, root, result, str(start + 599.2), "1", str(start)],
                 600, run.deadline(), grace=0)
if result.exists():
    cpp_reference(path, read(result)["certificates"])
PY
```

For a storage-disabled count, use `"size", "A", path, root, result` after
`run.SAT` in the child command, omit the solve settings, and set the watchdog
to 300 seconds. To replay the seven-card exactness check, set
`sc1409_stages.WORK = scope`, call `sc1409_stages.toy()` for its packet and
root, and compare the exhausted tagged run's certificate tuples with
`sc1409_stages.brute_force(case)`. The frozen toy has fixed inputs and requires
no historical answer file. Use a 120-second watchdog and key limit zero for
exhaustive blocking. Runtime and conflict snapshots can vary with host load.
