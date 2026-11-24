"""Run the pinned v6 comparison with step-local work paths and answer guards."""

import ctypes
import os
from pathlib import Path
import resource
import sys

import c57_1734_exec as frozen
from ft1578_runtime import ROOT, environment

WORK = ROOT / "generated/jointpair_1746/v6"


def guard(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, Path)):
        path = Path(os.path.abspath(os.fsdecode(args[0])))
        if "evaluator" in path.parts or any(part.endswith("-evaluator") for part in path.parts):
            raise PermissionError("Practice worker cannot open evaluator files")
    if event in {"socket.connect", "socket.getaddrinfo"}:
        raise PermissionError("Practice worker uses local files")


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
        sys.addaudithook(guard)
        frozen.WORK = WORK
        frozen.dispatch(*args)
