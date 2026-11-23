"""Run a single allowlisted step 1689 synthetic puzzle worker."""

import ctypes
from pathlib import Path
import sys

from fm1577_common import awake, read, write
from sm1645_prefix import restrict_worker


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    mode, output, stop, *args = sys.argv[1:]
    output, stop = Path(output), float(stop)
    files = [output, output.with_suffix(output.suffix + '.tmp')]
    if mode == 'check':
        from cg1689_checks import check

        restrict_worker(files)
        write(output, check(stop))
    elif mode == 'solve':
        import numpy as np
        from cg1689_sat import LEVELS, search
        from tr1687_rank import top_domains

        full, tables, seed, kind = args
        full, tables = Path(full), Path(tables)
        restrict_worker(files + [full, tables])
        with np.load(tables) as data:
            ranked = top_domains(data['weights'], data['mask'], LEVELS[-2], int(seed))
        search(read(full), ranked[kind], stop, lambda row: write(output, row))
    elif mode == 'smooth':
        import numpy as np
        from tr1687_sat import SMOOTH_SECONDS
        from tr1687_smoother import match_counts, smooth

        crop, tables = map(Path, args)
        restrict_worker(files + [crop, tables])
        packet = read(crop)
        key, metrics, weights, masks, _ = smooth(packet, min(awake() + SMOOTH_SECONDS, stop - 7))
        with tables.open('wb') as stream:
            np.savez(stream, weights=weights, mask=masks)
        write(output, dict(status='RANKED', proposal_matches=sum(match_counts(packet, key)),
                           smoother=metrics))
    else:
        raise ValueError(mode)


if __name__ == '__main__':
    main()
