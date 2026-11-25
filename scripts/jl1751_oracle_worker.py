"""Check planted move rows in an isolated process after a practice miss."""

from pathlib import Path
import sys
from unittest.mock import patch

from ft1578_runtime import environment
from jl1751_ladder import Meter, oracle
from jl1751_model import build
from jl1751_run import REPORT, WORK, read, sync_write
import jp1746_forcing


if __name__ == "__main__":
    label, packet, root, answer, proposal, output, budget, end = sys.argv[1:]
    environment((WORK / "tmp").resolve())
    meter = Meter()
    meter.limit = float(budget)
    joint = read(REPORT / f"JOINT_{label}.json")["result"]
    paths = tuple(map(Path, (packet, root, answer)))
    with patch.object(jp1746_forcing, "build", build):
        result = oracle(label, paths, None if proposal == "-" else Path(proposal), joint, meter, float(end))
    sync_write(Path(output), result)
