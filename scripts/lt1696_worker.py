"""Single-child entry points for the shortened-prefix puzzle study."""

import argparse
import os
from pathlib import Path
import shutil
import sys


def main(mode, args):
    if mode == "exec":
        executable = shutil.which(args[0])
        if not executable:
            raise FileNotFoundError(args[0])
        os.execv(executable, [executable, *args[1:]])
    if mode in ("tiny-stock", "tiny-core"):
        from ft1578_runtime import write
        from lt1696_checks import check

        (output,) = args
        write(Path(output), check(mode))
    elif mode == "known":
        from ft1578_runtime import read, write
        from nj1606_common import replay
        from sp1665_checks import keyed

        output, packet, root, answer = map(Path, args)
        results = keyed(packet, root, answer)
        modified = read(packet)
        original = modified["crib"][0][0]
        modified["crib"][0][0] = (original + 1) % modified["a"]
        try:
            replay(modified, read(answer), "L1249")
        except AssertionError:
            results["single_supplied_cell_change_rejected"] = True
        else:
            raise AssertionError("Known key replay accepted a changed supplied cell")
        write(output, results)
    elif mode == "core":
        from lt1696_core import core_guided

        parser = argparse.ArgumentParser()
        for name in ("packet", "root", "proposal", "bridge", "output"):
            parser.add_argument(name, type=Path)
        parser.add_argument("started", type=float)
        parser.add_argument("cap", type=float)
        parser.add_argument("parent", type=int)
        core_guided(parser.parse_args(args))
    elif mode == "sources":
        from lt1696_sources import select

        (output,) = args
        select(Path(output))
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
