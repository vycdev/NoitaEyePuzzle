"""Run the frozen reader with one caller-selected scope."""
import sys

from ft1578_runtime import ROOT, read

WORK = ROOT / 'generated/freesite9_1830'


def main(limit, phase, *args):
    if phase != 'release-scope':
        import fs1817_worker as frozen

        frozen.WORK = WORK
        frozen.main(limit, phase, *args)
        return

    import sh1723_guarded_worker as guard

    guard.worker.ASSETS = WORK / 'assets'
    guard.check_limit(int(limit))
    import fs1817_reader as frozen

    source, output, end, budget = args
    data = read(source)
    choices = iter([data['release_units']])

    def choose(_conflicts, _tried, order, _limit):
        units = next(choices, None)
        if units is not None:
            assert all(tuple(unit) in order for unit in units)
        return units

    frozen.select_release = choose
    frozen.search(data, output, float(end), float(budget), WORK / 'assets/deadline.dylib')


if __name__ == '__main__':
    main(*sys.argv[1:])
