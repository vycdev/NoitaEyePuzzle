# Step 2045 reproduction

The [pilot freeze](FREEZE.json) pins the scripts, rebuilt launcher, resource
guard, SAT backend, source packet bundle, exact pilot inputs, cube order,
CPU budget, pricing method and Gate J. Stage 0 replays a previously graded
30-cell witness from lane 2. The 36-cell intake and pricing use previously
generated synthetic packets from the step 2005 archive in lane 1. The
later grade reads the corresponding step 1999 synthetic answers only after
the pilot seals. [Intake](STAGE0.json) · [Correctness](STAGE1.json)

The measured sequence, on the Mac with the archived practice files and pinned
virtual environment, was:

```sh
mkdir -p results/longcrib_2045_20261128/generated/build
LC2045_START_UTC=2026-11-28T21:57:11+00:00 ~/eyeloop/venv/bin/python -B scripts/lc2045_intake.py
~/eyeloop/venv/bin/python -B scripts/lc2045_check.py
~/eyeloop/venv/bin/python -B scripts/lc2045_check.py restart-audit
~/eyeloop/venv/bin/python -B scripts/lc2045_pilot.py freeze
```

The original failed selection check and oracle results are retained beside
the corrected receipts. The corrected check uses fresh toy seeds. Its
restart audit compares the complete ordered outcome against a separate,
uninterrupted sweep. Commit and push the freeze before launching the ten
pilot calls.

```sh
~/eyeloop/venv/bin/python -B scripts/lc2045_pilot.py run
```

An independent reproduction needs a fresh local timing anchor and results
directory. Preserve the committed freeze, inputs and timing receipts.
To reconstruct the pilot inputs in place without replacing any receipts:

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from lc2045_pilot import FREEZE
from lc2045_runtime import LANE1, ROOT, read, verify, write
from sb2005_run import crop

plan = read(FREEZE)
bundle_pin = plan["inputs_bundle"]
verify(bundle_pin, LANE1 / bundle_pin["path"])
bundle = read(LANE1 / bundle_pin["path"])
for row in plan["cases"].values():
    path = ROOT / row["input"]["path"]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        write(path, crop(bundle[row["tag"]], row["rung"]))
    verify(row["input"], path)
PY
```
