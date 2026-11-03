# Reproduction and retained inputs

Use Python and compiler versions in `DEPENDENCIES.json`. All numerical calls use one worker. The native build is `clang++ -O3 -std=c++17 scripts/sact970_solver.cpp -o results/struct_actions_970_20261103/generated/solver` with TMPDIR pointing into that generated directory.

The original lane2 ignored directories retain the actual sealed inputs, outputs, answers, public books and binaries. `SHA_MANIFEST.json` records every byte commitment. Other lanes may read these retained data, as permitted by the task, but must write only into their own clone.

The current completed record must not be rerun in place. The recovery controllers refuse to overwrite seals. The exact command sequence used by this run was:

```sh
~/eyeloop/venv/bin/python -B scripts/sact970_stage1.py
~/eyeloop/venv/bin/python -B scripts/sact970_pilot.py
~/eyeloop/venv/bin/python -B scripts/sact970_diagnostics.py
~/eyeloop/venv/bin/python -B scripts/sact970_cribs.py
~/eyeloop/venv/bin/python -B scripts/sact970_fault_solver.py
~/eyeloop/venv/bin/python -B scripts/sact970_recount.py
~/eyeloop/venv/bin/python -B scripts/sact970_close.py
```

These historical controllers retain the original START timestamp and result paths. A later replication needs a new declared clock window and fresh owned output storage before freezing new cases. Do not overwrite the tracked protocols or historical data to make a replay run. The algorithm, seeds, input recipes, caps and compiler flags above are the reproducible experiment; elapsed-time fields will naturally differ.

The frozen source module reads only `tree` and `passages` from the ignored965 synthetic pilot metadata. Those exact non-glyph fields are also committed in `FRAMING.json`. If the ignored metadata are absent in a fresh disposable checkout, this bootstrap recreates the metadata dependency without supplying a965 plant or answer. Never replace an existing historical file:

```python
import json
from pathlib import Path
frame = json.loads(Path('results/struct_actions_970_20261103/FRAMING.json').read_text())
path = Path('results/kp_redteam_965_20261103/generated/inputs/pilot0.json')
metadata = {k: frame[k] for k in ('tree', 'passages')}
if path.exists():
    old = json.loads(path.read_text())
    assert {k: old[k] for k in metadata} == metadata
else:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(metadata) + '\n')
```

Stage1 fetches public PG158, PG1998 and PG1023 from the exact URLs in `BOOKS.json`. Use the retained pinned bytes if Gutenberg later changes a source. Source, key, solver and null seeds are in the committed family, rung and input receipts. The source law includes copied passage fields and three preceding context letters; it permits broken seams.

The new run includes a preserved failed engineering draft, so a clean regeneration of only the corrected protocol produces fewer engineering records. `ENGINEERING_V0.json` and the ignored `engineering_v0/` directory retain the earlier bytes and outcomes without regrading. Stage1's post-freeze accounting-only controller amendment and Stage3's matched enclosing budget are recorded separately.

The original965 final source and helpers are missing. Its final executable is retained and pinned, but it cannot be rebuilt exactly from the two surviving older snapshots. Its completed record can be recounted with `scripts/kprt965_recount.py` when the retained965 ignored data are available. Do not treat the framing-only bootstrap above as a965 test packet.

No owner gate or Eye run is part of this completed outcome. The gate helper refuses to generate cases without a qualifying1x result and pushed rule-specific freeze.
