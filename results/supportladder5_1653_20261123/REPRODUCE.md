# Reproduce the step 1653 support ladder

Run on macOS with the Python 3.12 environment used for the historical width-five study. The `python-sat` version and stock source hashes are checked against [the step 1641 freeze](../fullwidthfive_1641_20261122/FREEZE.json). Seed 1409, floor readers, the original reset framing and the stock conflict and decision budgets carry forward. The support study uses one child at a time with a 6 GiB free-disk launch floor. [Start receipt](START.json) · [Input and code pins](INPUTS.json)

The controller opens the exact `generated/wf1635/packets/{EN0,EN1,FI1}{,-prefix,-shuffle}.json` and `generated/wf1635/answers/{EN0,EN1,FI0,FI1}.json` files. It checks them against the committed step 1635 and 1641 receipts. FI0 supplies wrong-support control rows for FI1. The six reconstructed full-text inputs match the step 1641 worker-input byte counts and SHA-256 hashes. The derived files are written to task-owned scratch. Workers receive the full-text input and a separate moved-site clue file. The complete original keys stay with the controller.

From the repository root, the following runs a new copy under ignored task scratch and preserves the published receipts.

```sh
~/eyeloop/venv/bin/python -B - <<'PY'
import sys
from shutil import disk_usage

sys.path.insert(0, "scripts")
import sl1653_run as run
from fm1577_common import awake, utc, write

run.WORK.mkdir(parents=True, exist_ok=True)
ignore = run.WORK / ".gitignore"
if not ignore.exists():
    ignore.write_text("*\n")
scratch = run.WORK / "replay"
scratch.mkdir()
run.WORK = scratch
run.OUT = scratch / "receipts"
for name in ("receipts", "inputs", "outputs", "logs", "tmp", "cache"):
    (scratch / name).mkdir()
write(run.OUT / "START.json", dict(utc=utc(), start_awake=awake(),
                                  hard_awake_seconds=run.LIMIT,
                                  initial_free_bytes=disk_usage(scratch).free))
run.main()
if (run.OUT / "STAGE4.json").is_file():
    from fm1577_common import read
    if read(run.OUT / "STAGE4.json")["proposal_required"]:
        import sl1653_space as space
        space.OUT = run.OUT
        space.main()
PY
```

The replay writes one `RUN_*.json` receipt per child, including its output hash. Elapsed times can differ with machine load. The support orders, literal projections and finite support-space counts follow from the inputs and solver settings. The controller grades every returned key by an independent physical deck walk. [Parity](STAGE1.json) · [Pilot](STAGE2.json) · [Ladder and controls](STAGE3.json) · [Support-space counts](STAGE4.json)
