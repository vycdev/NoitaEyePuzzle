"""Run the historical practice workers with a lane-local output allowlist."""
from pathlib import Path
import sys

import he1699_engine
import ms1705_worker
from ft1578_runtime import ROOT

ASSETS = ROOT / "generated/shuffleproof43_1710/sp1710_assets"
he1699_engine.ASSETS = ms1705_worker.ASSETS = ASSETS


def main(mode, *args):
    if mode == "start":
        ms1705_worker.start(*map(Path, args[:-1]), int(args[-1]))
    elif mode == "archive":
        he1699_engine.main("core", *args)
    elif mode == "rerank":
        from hf1715_rerank import run

        run(*map(Path, args))
    elif mode == "exact":
        from sp1710_search import run

        packet, root, proposal, timer, native, output, method, start, cap, parent = args
        run(*map(Path, (packet, root, proposal, timer)), None if native == "-" else Path(native),
            Path(output), method, float(start), float(cap), int(parent))
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main(*sys.argv[1:])
