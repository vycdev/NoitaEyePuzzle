"""Run one footprint-guarded 840-letter practice child."""
import sys

from fs1808_run import WORK


def main(limit, phase, *args):
    if phase == 'short-paths':
        from ft1578_runtime import read
        import sh1723_guarded_worker as guard
        from fs1808_paths import audit

        guard.worker.ASSETS = WORK / 'assets'
        guard.check_limit(int(limit))
        source, output, end, budget, bridge = args
        audit(read(source), output, float(end), float(budget), bridge)
        return

    import fs1805_worker as frozen
    frozen.WORK = WORK
    frozen.main(limit, phase, *args)


if __name__ == '__main__':
    main(*sys.argv[1:])
