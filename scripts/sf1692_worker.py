"""Run one allowlisted frequent-row worker on synthetic puzzle input."""

import ctypes
from pathlib import Path
import sys

from fm1577_common import read, write
from sm1645_prefix import restrict_worker


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    mode, destination, deadline, *args = sys.argv[1:]
    output, stop = Path(destination), float(deadline)
    files = [output, output.with_suffix('.json.tmp')]
    if mode == 'check':
        from sf1692_checks import check

        restrict_worker(files)
        write(output, check(stop))
    elif mode == 'solve':
        import numpy as np
        from cg1689_sat import LEVELS
        from sf1692_pins import search
        from tr1687_rank import top_domains

        full, tables = map(Path, args[:2])
        restrict_worker(files + [full, tables])
        with np.load(tables) as data:
            ranked = top_domains(data['weights'], data['mask'], LEVELS[-2], 1692002)['smoother']
        search(read(full), ranked, int(args[2]), stop, lambda row: write(output, row))
    elif mode == 'generate':
        from sf1692_generate import generate

        generate(output, stop, Path(args[0]), args[1])
    else:
        raise ValueError(mode)


if __name__ == '__main__':
    main()
