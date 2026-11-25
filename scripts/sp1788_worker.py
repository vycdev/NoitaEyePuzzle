"""Redirect the frozen practice worker and guard the site-path ranker."""

import sys

from ft1578_runtime import ROOT
import ho1783_worker as frozen

WORK = ROOT / "generated/sitepath_1788"
ASSETS = WORK / "assets"


def main(limit, phase, *args):
    if phase == "paths":
        import sh1723_guarded_worker as guard

        guard.worker.ASSETS = ASSETS
        guard.check_limit(int(limit))
        from sp1788_rank import rank_worker

        rank_worker(*args)
        return
    frozen.WORK, frozen.ASSETS = WORK, ASSETS
    frozen.main(limit, phase, *args)


if __name__ == "__main__":
    main(*sys.argv[1:])
