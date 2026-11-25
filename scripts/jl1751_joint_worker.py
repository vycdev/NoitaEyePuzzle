"""Run one joint formula in a fresh process with its own RSS accounting."""

from pathlib import Path
import sys
from unittest.mock import patch

from ft1578_runtime import environment
import jl1751_run as runner
from jl1751_solver import solve_case


if __name__ == "__main__":
    label, packet, root, proposal, budget, wall = sys.argv[1:]
    environment((runner.WORK / "tmp").resolve())
    with patch.object(runner, "solve_case", solve_case):
        result, _ = runner.run_joint(label, Path(packet), Path(root),
                                     Path(proposal) if proposal != "-" else None,
                                     float(budget), float(wall))
    runner.sync_write(runner.WORK / "joint" / label / "SUMMARY.json", result)
