"""Set lane-local paths before the pinned 1767 puzzle worker is imported."""
import os
from pathlib import Path
import sys

import cs1767_packets
from sc1773_gate import ASSETS, WORK

cs1767_packets.ASSETS = ASSETS
cs1767_packets.WORK = WORK

from cs1767_worker import main

def deny_evaluator_reads(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, Path)):
        path = Path(os.fsdecode(args[0])).resolve()
        if path.is_relative_to(WORK / "evaluator"):
            raise PermissionError("Evaluator files are outside the puzzle worker inputs")


if __name__ == "__main__":
    sys.addaudithook(deny_evaluator_reads)
    main(*sys.argv[1:])
