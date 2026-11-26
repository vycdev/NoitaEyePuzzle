"""Dispatch one pre-exec footprint-limited practice worker."""
import sys

from fs1817_run import WORK
from ft1578_runtime import read


def main(limit, phase, *args):
    if phase != 'letter-conflicts':
        import fs1815_worker as frozen

        frozen.WORK = WORK
        frozen.main(limit, phase, *args)
        return
    import sh1723_guarded_worker as guard

    guard.worker.ASSETS = WORK / 'assets'
    guard.check_limit(int(limit))
    from fs1817_reader import search

    source, output, end, budget = args
    search(read(source), output, float(end), float(budget), WORK / 'assets/deadline.dylib')


if __name__ == '__main__':
    main(*sys.argv[1:])
