# Reproduce LAYOUTREAD1776

The pushed protocol fixes the code, public text hashes, geometry, seeds, supplied-letter cuts, clock weighting, decision rules and budgets. The start receipt records the pinned upstream revision. Each `FIT_*.json` gives the selected layout, the runner or tie witness, objective bounds, solver status and timings. The full-text cells share a call because both shapes supply the same positions. Capped solver incumbents and elapsed times can vary with machine load. [Protocol](PROTOCOL.json) · [Start](START.json) · [Draws](DRAWS.json)

From this checkout on macOS, the following command restores the ignored public and practice inputs and verifies their hashes. It uses Python 3.12 and the versions pinned in the protocol. Set one numerical worker, as the controller does.

```sh
~/eyeloop/venv/bin/python -B - <<'PY'
from pathlib import Path
import sys
from urllib.request import urlopen

sys.path.insert(0, "scripts")
from ft1578_runtime import ROOT, environment, free_disk, read, verify
from lr1776_data import PLANTS, draw, shuffled, source_practice
from lr1776_run import NULLS, commit_input
from lr1776_width import OUT, WORK

environment(WORK / "tmp")
free_disk()
for kind in ("sources", "inputs", "solve"):
    (WORK / kind).mkdir(exist_ok=True)
protocol = read(OUT / "PROTOCOL.json")
sources = protocol["public_sources"]
for spec in sources.values():
    path = ROOT / spec["raw"]["path"]
    if not path.is_file():
        with urlopen(spec["fetch_url"], timeout=20) as stream:
            path.write_bytes(stream.read(4_000_001))
    verify(spec["raw"])
practice = source_practice(sources)
packets = {}
for tag, (book, law, layout) in PLANTS.items():
    packet, key, _ = draw(practice, sources[book], law, layout, tag)
    packets[tag] = packet
    commit_input(tag, packet, key)
for tag, parent in NULLS.items():
    commit_input(tag, shuffled(packets[parent], tag))
for record in read(OUT / "DRAWS.json")["cases"].values():
    verify(record["input"])
    if "evaluator" in record:
        verify(record["evaluator"])
PY
```

To repeat a fit, call `lr1776_fit.infer(packet, cuts)` with a restored `*.infer.json` and the cuts for that level and shape in `PROTOCOL.json`. `lr1776_fit.finite_checks()` exhaustively checks the tiny objectives. For the supplied-layout and archived-floor checks, use `lr1776_controls.py` with a fresh local awake clock and the exact solver-input pins in `STAGE0.json`. The archived floor proposal check substitutes the recorded elapsed-time field before computing its comparison hash. [Controls](STAGE0.json)
