"""Single-worker adapter for the frozen L1249 practice pipeline."""

from pathlib import Path
import sys

import he1699_engine
import ms1705_worker
from ft1578_runtime import ROOT

ARCHIVE = ROOT / "generated/shuffleproof43_1710/sp1710_assets"
WORK = ROOT / "generated/hidden57_1712"
he1699_engine.ASSETS = ms1705_worker.ASSETS = ARCHIVE


def main(mode, *args):
    if mode == "start":
        ms1705_worker.start(*map(Path, args[:-1]), int(args[-1]))
    elif mode == "archive":
        he1699_engine.main("core", *args)
    elif mode == "exact":
        from sp1710_search import run

        packet, root, proposal, timer, native, output, method, start, cap, parent = args
        validation = WORK / "exact_validation.json"
        if not validation.exists():
            from sp1710_checks import audit

            audit(Path(timer), validation)
        run(*map(Path, (packet, root, proposal, timer)), None if native == "-" else Path(native),
            Path(output), method, float(start), float(cap), int(parent))
    elif mode == "oracle":
        from hl1712_oracle import diagnose

        diagnose(*map(Path, args[:-4]), args[-4], float(args[-3]), float(args[-2]), int(args[-1]))
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main(*sys.argv[1:])
