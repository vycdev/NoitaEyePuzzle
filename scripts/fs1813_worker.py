"""Dispatch one footprint-guarded step 1813 synthetic puzzle child."""
import sys

from fs1813_run import WORK
from ft1578_runtime import read


def main(limit, phase, *args):
    if phase == 'conflicts':
        import sh1723_guarded_worker as guard

        guard.worker.ASSETS = WORK / 'assets'
        guard.check_limit(int(limit))
        from fs1813_conflicts import search

        src, out, end, budget = args
        search(read(src), out, float(end), float(budget), WORK / 'assets/deadline.dylib')
    elif phase == 'frozen-roundtrip':
        import fs1811_worker as frozen

        frozen.WORK = WORK
        frozen.main(limit, 'roundtrip', *args)
    else:
        import fs1811_worker as frozen

        frozen.WORK = WORK
        frozen.main(limit, phase, *args)


if __name__ == '__main__':
    main(*sys.argv[1:])
