"""Run the frozen v6 worker with step-local outputs and its original memory guard."""

import ctypes
import os
from pathlib import Path
import resource
import sys

import c57_1734_exec as frozen
from ft1578_runtime import ROOT, environment

WORK = ROOT / "generated/sealed57_800_1738"
VAULT = ROOT / "generated/top8_57_1734/sealed-800/evaluator"


def guard_inputs(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, Path)):
        path = Path(os.path.abspath(os.fsdecode(args[0])))
        if path.is_relative_to(VAULT):
            raise PermissionError("The sealed evaluator is outside the puzzle worker inputs")
    if event in {"socket.connect", "socket.getaddrinfo"}:
        raise PermissionError("The puzzle worker uses local inputs")


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "exec":
        frozen.__file__ = __file__
        frozen.exec_guard(*args)
    else:
        assert action == "worker"
        if os.environ.get("LP1722_MEMORY_DYLIB"):
            assert ctypes.CDLL(str(frozen.GUARD), mode=16).lp1722_memory_limit_mib() == 5120
        else:
            assert resource.getrlimit(resource.RLIMIT_AS) == (frozen.LIMIT, frozen.LIMIT)
        environment(WORK / "tmp")
        sys.addaudithook(guard_inputs)
        frozen.WORK = WORK
        frozen.dispatch(*args)
