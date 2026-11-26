# Reproduce step 1834

The pushed protocol pins the generator, source maps, move priors, accepted draw counts, seeds, and pilot bars. `REFERENCE_PLANTS.csv` and `HELDOUT_PLANTS.csv` record every accepted plant's used count, nominal reader count, entropy, and source draw. `HELDOUT_SCORES.csv` records each prediction and the five compatibility ranks. `REFERENCE.json` hashes the full reference feature stream in draw order. [Protocol](PROTOCOL.json) · [Pushed freeze](STAGE1.json)

From the repository root, use the task's Python 3.12 environment. The commands below restore the exact public editions and rerun the deterministic synthetic benchmark into a new ignored folder. The replay compares the three CSV hashes with the archived results. It calls only the synthetic stage and never opens the Eye CSV.

```sh
python -B scripts/as1834_sources.py
python -B - <<'PY'
import sys
from time import monotonic
sys.path.insert(0, "scripts")
from as1834_clock import WORK, disk_check, read
import as1834_pilot as pilot

disk_check()
pilot.OUT = WORK / "replay"
pilot.OUT.mkdir(exist_ok=False)
pilot.checkpoint = lambda *args, **kwargs: None
deadline = monotonic() + 4500

def check():
    if monotonic() >= deadline:
        raise TimeoutError("Synthetic replay deadline")

pilot.stage2(check)
for pin in read("STAGE2")["receipts"]:
    assert pilot.summarize_receipt(pilot.OUT / pin["file"]) == pin
PY
```

Step 1834 deleted its restored source copies after the audit. The source-restoration command checks the raw editions and historical normalized text against step 1810's manifest. [Audit](AUDIT.json) · [Cleanup](STAGE4.json)
