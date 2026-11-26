# Reproduce step 1864

The run used the repository checkout on Apple Silicon with Python 3.12, NumPy, SciPy, python-sat with CaDiCaL 3, and clang. Run commands from the repository root with `~/eyeloop/venv/bin` on PATH. The clock in `START.json` bounds the original four-hour run.

```sh
python -B scripts/ew1864_runtime.py stage0
python -B scripts/ew1864_run.py stage1
python -B scripts/ew1864_run.py pilot
```

The main command is `python -B scripts/ew1864_run.py main`. It requires a recorded pilot pass. Stage 1 publishes the frozen protocol. Fresh search workers accept only the packet and proposal hints. The frozen protocol and seeds let the evaluator regenerate the draws.

The pilot's original exact-read workers hit the native root allocation guard before grading. The published continuation command is `python -B scripts/ew1864_resume.py pilot`. It reuses those proposal files and debits the earlier worker charges. It computes the same native root masks before creating SAT clauses. See [the continuation record](STAGE2_RESUME_PROTOCOL.json).

`PINS.json` records the original proposals and W4 reader dependencies, including all six historical packet hashes. `SOURCES.json` gives the Gutenberg editions and exact digest of each downloaded edition. `STAGE2_INPUTS.json` and, where present, `STAGE3_INPUTS.json` give the fresh packet hashes. `RETENTION.json` lists the retained packets and keys. The exact receipt checks replay every glyph in both directions and list each changed position. For a retained solver witness:

```sh
PYTHONPATH=scripts python -B -c '
import json, sys
from pathlib import Path
from ew1864_reader import certify
packet, witness = (json.loads(Path(p).read_text()) for p in sys.argv[1:])
print(certify(packet, witness["key"])["changes"])
' "$packet_file" "$witness_file"
```
