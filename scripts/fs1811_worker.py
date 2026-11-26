"""Dispatch one footprint-guarded step 1811 puzzle child."""
import sys

from fs1811_run import WORK


def main(limit, phase, *args):
    if phase in {'rescore', 'row-repair', 'site-constraints'}:
        import sh1723_guarded_worker as guard
        from ft1578_runtime import read

        guard.worker.ASSETS = WORK / 'assets'
        guard.check_limit(int(limit))
        source, output, end, budget = args
        if phase == 'rescore':
            from fs1811_bank import rescore
            rescore(read(source), output, WORK / 'assets/js1789.dylib')
        else:
            from fs1811_repair import worker
            worker(phase, read(source), output, float(end), float(budget), WORK / 'assets/deadline.dylib')
        return
    import fs1805_worker as frozen
    import fs1805_reader as scheduler
    from fs1805_run import OUT
    frozen.WORK = WORK
    scheduler.RULE = OUT / 'READER_RULE.json'
    frozen.main(limit, phase, *args)


if __name__ == '__main__':
    main(*sys.argv[1:])
