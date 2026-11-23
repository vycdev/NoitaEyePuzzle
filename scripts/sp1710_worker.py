"""Dispatch one practice-puzzle worker with explicit input paths."""
from pathlib import Path
import sys

import he1699_engine
import ms1705_worker
from sp1710_run import ASSETS, WORK

he1699_engine.ASSETS = ms1705_worker.ASSETS = ASSETS

if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "start":
        ms1705_worker.start(*map(Path, args[:-1]), int(args[-1]))
    elif mode == "archive":
        he1699_engine.main("core", *args)
    elif mode == "exact":
        from sp1710_search import run

        packet, root, proposal, timer, native, output, method, start, cap, parent = args
        validation = WORK / "sp1710_exact_validation.json"
        if not validation.exists():
            from sp1710_checks import audit

            audit(Path(timer), validation)
        run(*map(Path, (packet, root, proposal, timer)), None if native == "-" else Path(native),
            Path(output), method, float(start), float(cap), int(parent))
    elif mode == "tiny":
        from sp1710_checks import audit

        audit(*map(Path, args))
    elif mode == "exec":
        he1699_engine.main("exec", *args)
    else:
        raise ValueError(mode)
