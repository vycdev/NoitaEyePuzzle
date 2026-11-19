# FRONTIER38 reproduction

Run from the lane 1 repository root on an Apple Silicon Mac with Python 3.12
from `~/eyeloop/venv/bin/python`, NumPy and the pinned python-sat CaDiCaL 3.0.0
extension. Use a separate reproduction checkout with the required historical
generated files at the relative paths in the pins. Keep the original receipts
and streams. The lane 3 opened FRESHGATE38 archive and the lane 2 native root
exporter are read-only dependencies.

```sh
~/eyeloop/venv/bin/python -B scripts/f38_1477_run.py preflight
~/eyeloop/venv/bin/python -B scripts/f38_1477_run.py opened
~/eyeloop/venv/bin/python -B scripts/f38_1477_run.py diagnose
~/eyeloop/venv/bin/python -B scripts/f38_1477_close.py resources
```

The `diagnose` command applies after a failed opened admission. The first
command records the awake clock and disk floor, checks pins and replays the
earlier controls. It uses the historical 3/8 mask only when framing the probe
or 3/8 packets. The second command performs the finite toy comparison and uses
the search seeds and shuffle seeds in `OPENED_INTAKE.json`. The toy seed is
147720261119. It writes each batch's decisions before loading planted answers
for grading. The decision receipt and streams identify the exact witnesses for
all returned texts and the best legal texts.

Native search uses inclusive 1,200-second certificate cutoffs. Child deadlines,
launch disk readings and memory checks are preserved in `launch.json`,
`child.json` and `rss.json` under the ignored bulk directory. Proofs have a
600-second watchdog and a 599.35-second in-process deadline measured from launch.
Elapsed-time fields and capped search streams can vary with machine load.
