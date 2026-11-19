# Reproduce STRUCTGATE716

Run from the repository root with `/Users/vycdev/eyeloop/venv/bin/python -B`, Python 3.12, NumPy, python-sat with CaDiCaL 3.0, Apple Clang, and the pinned 1412 language tables. Consult `PROTOCOL.json` for exact seeds, the versioned source generator, the source editions, the reader menu, and the two selectors. `SOURCES.json` has the exact download routes and hashes. All active outputs go under `generated/sg1470` and the task receipt directory.

The pre-generation checkpoint is the commit that added `PROTOCOL.json`. To regenerate the packets, start from that checkpoint in an isolated clone, fetch the four pinned public editions, and restore the raw editions and delimiter-trimmed bodies under `generated/sg1470/sources`. Compare size and SHA-256 against `SOURCES.json`. Restore the four scoring tables at their pinned paths. In the isolated clone, initialize a new local awake clock before generating:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B - <<'PYTHON'
import shutil
import sys
sys.path.insert(0, "scripts")
from sg1470_common import ROOT, START, awake, load, setup, utc, write
from sg1470_packets import BOOKS, PLANTS, RESERVATION, checked, fetch

setup()
write(START, dict(utc=utc(), awake_clock=awake(), free_bytes=shutil.disk_usage(ROOT).free))
for tag, entry, source in zip(PLANTS, BOOKS, load(RESERVATION)["books"], strict=True):
    checked(source["raw"])
    fetch(tag, entry)
    checked(source["body"])
PYTHON
```

With the original protocol still on `origin/main`, regenerate the packets:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/sg1470_packets.py generate
```

Compare each case's packet, answer commitment, and suffix score against the published input seal. The generator keeps the answers in memory. The independent evaluator regenerates them after the published decision seal.

If the engine and opened comparison pass, `ENGINE_PIN.json` gives the CLAUSELEAN revision, root adapter source hash and toolchain. The local parser build starts from the pinned 1466 generated C++ source and compiles an explicit object before linking. The commands are `scripts/sg1470_gate.py replay`, then `scripts/sg1470_gate.py run` after publishing the input and engine receipts. Each command is executed with the same Python invocation above. Publish `OUTPUT_SEAL.json` and `DECISION_SEAL.json` in the same commit before calling `scripts/sg1470_gate.py grade`. `scripts/sg1470_refute_resume.py` runs the exact 1458 layout check on supplied prefixes when the clock allows it. The timing and binary hashes can vary on a different machine. The experiment uses single-shot search, so reproduction belongs in an independent workspace.
