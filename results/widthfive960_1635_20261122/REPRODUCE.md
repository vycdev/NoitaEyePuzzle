# Reproduce step 1635

`FREEZE.json` pins the four public source bodies, the geometry, the two scoring assets per language, the guard file, the Python and solver versions, and the search and generator code. `INPUTS.json` records all four plants, all four controls, all four cropped packets and the four evaluator answers. The input paths in these receipts are repository-relative except the installed native solver library. The solver workers accept only their masked packet, a recovered prefix certificate if available, and the declared scoring assets. The practice answers are for the evaluator.

Regenerate the packet digests in memory without overwriting retained inputs. Run from the repository root using the pinned Python 3.12 environment.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
import hashlib
import json
from cf1583_worker import prefix_packet
from fm1577_common import awake, read
from wf1635_inputs import CASES, paired_packets, practice
from wf1635_runtime import OUT

frozen = read(OUT / "FREEZE.json")
expected = read(OUT / "INPUTS.json")["cases"]
geometry, branches = practice.read_geometry()
stop = awake() + 120
for tag in CASES:
    plant, shuffle, answer, _ = paired_packets(
        tag, frozen["sources"][tag], geometry, branches, stop)
    for name, value in dict(plant=plant, crop=prefix_packet(plant), control=shuffle, answer=answer).items():
        payload = (json.dumps(value, indent=2) + "\n").encode()
        assert hashlib.sha256(payload).hexdigest() == expected[tag][name]["sha256"]
    print(tag, "all four digests match")
PY
```

To replay a selected result, use its `*_SEALED.json` receipt and the key at its `selection` path. Call `wf1635_panel.validate_replay(packet, certificate, width)` with its matching masked packet. It checks the width, both directions, and the independent rotate-and-push re-encryption. `RETENTION.json` lists the local replay files. For a later 899-letter practice comparison, recrop the plants using the recorded 899 cuts, rebuild each shuffle for those cuts and run freshly from the crop. The published 960-letter controls deliberately leave the entire 960-letter crop unchanged.
