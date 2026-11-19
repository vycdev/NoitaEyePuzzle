# EYETIES practice replay

Use an empty local `generated/et1445` and the workspace Python at
`~/eyeloop/venv/bin/python`. Keep the saved 1445 receipts in Git so their timing
and digests remain available for comparison. To replay in a fresh copy, the
following phases create new local receipts with fresh timings.

```sh
mkdir -p generated/et1445
printf '*\n' > generated/et1445/.gitignore
export PYTHONDONTWRITEBYTECODE=1
~/eyeloop/venv/bin/python scripts/et1445_run.py stage0
~/eyeloop/venv/bin/python scripts/et1445_run.py stage1
~/eyeloop/venv/bin/python scripts/et1445_run.py freeze
```

The published protocol pins the prepared packets and sources. For the original
run, publication preceded either timed experiment. The runner requires the
local protocol to match its bytes as published on `origin/main`.

```sh
~/eyeloop/venv/bin/python scripts/et1445_panel.py pilot
~/eyeloop/venv/bin/python scripts/et1445_panel.py panel
```

The historical inputs are the local 1393 source and build, the 1436 asset and
practice receipts, the 1441 build and freeze pins, and the four 1430 practice
packets and planted keys. The 1400 null is the exact copy saved by 1430.
Window coordinates come from the 1267 S3 original inventory, cross-checked
against 1279's inventory. The opening pair depths come from 1279. Plants use
the original synthetic keys, with copy classes filled by the earliest member
in body and offset order. The shifted-window seed is 144500373. Seven-card toy
seeds are 14457000 through 14457023. The code uses the standard library, the
local 1393 headers, the 1413 and 1417 copy checks, and macOS clang++/CommonCrypto.
No downloads or package installations are needed.

The first shifted-control sampler could not make independently drawn offsets
satisfy the one-anchor condition. The published sampler isolates the shifted
window containing known letters, with the other shifted starts in the tail.
This was settled before testing any solver arm.
