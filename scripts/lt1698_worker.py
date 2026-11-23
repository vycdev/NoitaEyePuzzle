"""Single-child entries for controls, suffix selection, and edition preparation."""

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
    elif mode == "known":
        from ft1578_runtime import read, write
        from nj1606_common import replay
        from sp1665_checks import keyed

        output, packet, root, answer = map(Path, args)
        results = keyed(packet, root, answer)
        physical = read(packet)
        truth = read(answer)
        original = physical["crib"][0][0]
        physical["crib"][0][0] = (original + 1) % physical["a"]
        try:
            replay(physical, truth, "L1249")
        except AssertionError:
            results["single_supplied_cell_change_rejected"] = True
        else:
            raise AssertionError("Known key accepted a changed supplied letter")
        write(output, results)
    elif mode == "tiny":
        from ft1578_runtime import write
        from lt1698_checks import check

        output, specimens = map(Path, args)
        write(output, check(specimens))
    elif mode == "rank":
        from lt1698_endings import select_in_child

        packet, raw, output, spec, stop = args
        select_in_child(Path(packet), Path(raw), Path(output), Path(spec), float(stop))
    elif mode == "sources":
        from lt1698_source_retry import choose

        (output,) = args
        choose(Path(output))
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
