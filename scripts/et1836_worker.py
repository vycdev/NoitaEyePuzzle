"""Dispatch the frozen synthetic reader using step 1836's asset copies."""
import sys
from time import process_time

from et1836_run import WORK
from ft1578_runtime import read


def main(limit, phase, *args):
    if phase == "tolerant":
        from sh1723_guarded_worker import check_limit, worker

        worker.ASSETS = WORK / "assets"
        check_limit(int(limit))
        src, output, deadline, budget = args
        from et1836_tolerant import search

        search(read(src), output, float(deadline), float(budget) - process_time(),
               WORK / "assets/deadline.dylib")
    else:
        import fs1817_worker

        fs1817_worker.WORK = WORK
        fs1817_worker.main(limit, phase, *args)


if __name__ == "__main__":
    main(*sys.argv[1:])
