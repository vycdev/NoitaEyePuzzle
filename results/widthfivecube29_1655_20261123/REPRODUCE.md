# Reproduce step 1655

Use the repository's macOS Python 3.12 environment and the pinned `python-sat` build. The 1655 controller checks the stock solver dependencies against the step 1641 freeze. For each plant and matched shuffle it verifies the exact same full-text bytes against both the 1641 and 1653 receipts. It reads the retained six packets from `generated/supportladder1653/inputs/`. If needed, it reconstructs them from the named step 1635 packets and plaintext fields with the 1641 full-crop adapter. The open EN0 practice answer supplies the two diagnostic clue files. [Input pins](INPUTS.json)

Run a separate copy with fresh ignored scratch so the published receipts stay intact. Use an unused directory name under `generated/wfcube1655/`.

```sh
~/eyeloop/venv/bin/python -B - <<'PY'
import sys
from shutil import disk_usage

sys.path.insert(0, "scripts")
import cw1655_run as run

from fm1577_common import ROOT, awake, utc, write

run.WORK = ROOT / "generated/wfcube1655/replay"
run.OUT = run.WORK / "receipts"
run.WORK.mkdir(parents=True)
(run.WORK / ".gitignore").write_text("*\n")
for name in ("receipts", "inputs", "outputs", "logs", "tmp", "cache"):
    (run.WORK / name).mkdir()
start = awake()
free = disk_usage(run.WORK).free
assert free >= run.MIN_DISK
write(run.OUT / "START.json", dict(utc=utc(), start_awake=start, checked_free_bytes=free,
                                   hard_awake_seconds=run.HARD, max_dispatch_seconds=run.DISPATCH))
write(run.OUT / "STAGE1_START.json", dict(utc=utc(), start_awake=start, limit_seconds=1500))
run.run()
if (run.OUT / "STAGE4.json").is_file():
    result = run.launch("ROW_CHECK", 30, "cw1655_rowcheck.py")
    assert result["status"] == "PASS"
PY
```

Four-hour and solver dispatch limits use measured awake time. Each solver child gets only its named input and result paths. For the split, the worker also receives the frozen settings and, for a shuffle, the corresponding plant's selected coordinates. Those coordinates come from propagation on the supplied source and ciphertext. The shuffled arm uses the same coordinates even if its formula forces a flag. No clue file goes to a split worker. Times and search closure near a cutoff can vary with machine load. [Frozen procedure](FREEZE.json)

The tiny check enumerates legal reset decks and move permutations using the physical card walk. It compares these keys to the eager formula and the union over split leaves. Independent Glucose instances check discarded leaves on separately built eager formulas with no inherited model-blocking clauses. The controller independently encrypts and decrypts every full-size certificate and checks all 1,027 supplied letters. [Exactness](STAGE1.json)
