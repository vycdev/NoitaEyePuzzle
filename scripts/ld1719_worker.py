"""Dispatch the frozen puzzle workers with explicit, lane-local solver paths."""
import os
from pathlib import Path
import signal
import sys

import he1699_engine
import ms1705_worker
from ld1719_runtime import ASSETS, TMP

he1699_engine.ASSETS = ms1705_worker.ASSETS = ASSETS


def main(mode, *args):
    if mode == "start":
        ms1705_worker.start(*map(Path, args[:-1]), int(args[-1]))
    elif mode == "archive":
        request = TMP / "ld1719_pause_before_primary"
        if request.is_file() and request.read_text().strip() == Path(args[0]).name:
            parent = int(args[-1])
            assert os.getppid() == parent
            request.rename(TMP / "ld1719_primary_handoff_ack")
            print("Controller handoff before exact search", flush=True)
            os.kill(parent, signal.SIGTERM)
            return
        he1699_engine.main("core", *args)
    elif mode == "rerank":
        from hf1715_rerank import run

        run(*map(Path, args))
    elif mode == "exact":
        from sp1710_search import run

        packet, root, proposal, timer, native, output, method, start, cap, parent = args
        run(*map(Path, (packet, root, proposal, timer)), None if native == "-" else Path(native),
            Path(output), method, float(start), float(cap), int(parent))
    elif mode == "oracle":
        from hl1712_oracle import diagnose

        diagnose(*map(Path, args[:-4]), args[-4], float(args[-3]), float(args[-2]), int(args[-1]))
    elif mode == "known":
        he1699_engine.main("known", *args)
    elif mode == "versions":
        import numpy
        import pysolvers
        import scipy
        from ft1578_runtime import pin, write
        from hf1715_rerank import CAP, MENU, SWEEPS, TRIALS
        from sp1710_search import BRANCH_CAP, ROW_BOUND

        write(Path(args[0]), dict(python=sys.version.split()[0], numpy=numpy.__version__,
                                  scipy=scipy.__version__, pysolvers=pin(Path(pysolvers.__file__)),
                                  rerank=[CAP, MENU, SWEEPS, TRIALS], repair=[ROW_BOUND, BRANCH_CAP]))
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main(*sys.argv[1:])
