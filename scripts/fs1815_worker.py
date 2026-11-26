"""Dispatch a single footprint-limited synthetic puzzle worker."""
import sys

from fs1815_run import WORK
from ft1578_runtime import read


def main(limit, phase, *args):
    if phase in {'ranked-conflicts', 'frozen-conflicts', 'fixed-row-rescore'}:
        import sh1723_guarded_worker as guard

        guard.worker.ASSETS = WORK / 'assets'
        guard.check_limit(int(limit))
        if phase == 'fixed-row-rescore':
            import fs1813_joint_worker as frozen

            frozen.WORK = WORK
            source, output = args
            frozen.rescore(read(source), output)
            return
        if phase == 'ranked-conflicts':
            from fs1815_reader import search
        else:
            from fs1813_conflicts import search
        source, output, end, budget = args
        search(read(source), output, float(end), float(budget), WORK / 'assets/deadline.dylib')
        return
    import fs1813_worker as frozen

    frozen.WORK = WORK
    frozen.main(limit, phase, *args)


if __name__ == '__main__':
    main(*sys.argv[1:])
