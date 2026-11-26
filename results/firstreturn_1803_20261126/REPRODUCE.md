# Step 1803 reproduction

Use the repository root on macOS with Python 3.12, NumPy and one worker. The
scripts use the Mac uptime clock and the same non-adjacent practice generator
as steps 1799 and 1800. Hashes and exact public download URLs are in
[SOURCES.json](SOURCES.json) and the historical
[1799 source receipt](../gaplayout_1799_20261126/PILOT_PROTOCOL.json). Public
copies can be restored to the task's ignored directory and are verified
against the receipts before use.

This command regenerates the pilot, verifies all saved case counts and
recomputes the cutoff and decisions. It reads the committed receipts and
runs without opening the Eye input.

```sh
mkdir -p generated/firstreturn_1803/tmp
printf '*\n' > generated/firstreturn_1803/.gitignore
TMPDIR="$PWD/generated/firstreturn_1803/tmp" \
  "$HOME/eyeloop/venv/bin/python" -B scripts/fr1803_verify.py --replay
```

To regenerate the historical synthetic controls and training fingerprints,
run the following from the same directory. The fresh clock is local to this
replay. The code reads the historical aggregate profile for the all-return
receipt check and never loads the Eye messages.

```sh
TMPDIR="$PWD/generated/firstreturn_1803/tmp" \
"$HOME/eyeloop/venv/bin/python" -B - <<'PY'
import sys
from unittest.mock import patch

sys.path.insert(0, "scripts")
import fr1803_run as study

with patch.object(study, "start", return_value={
    "start_awake": study.awake(), "hard_awake_seconds": 9000,
}):
    stage0 = study.read(study.OUT / "STAGE0.json")
    assert study.archive_count() == stage0["all_return_replay"]
    assert study.archive_controls() == stage0["control_regeneration"]
    frozen = study.read(study.OUT / "FREEZE.json")
    training = study.read(study.OUT / "TRAINING.json")
    cells, rates, weights, quantiles, cutoff = study.train(frozen["primary"])
    assert cells == training["cells"] and rates == training["rates"]
    assert quantiles == training["calibration_quantiles"]
    assert weights == frozen["weights"] and cutoff == frozen["threshold"]
PY
```
