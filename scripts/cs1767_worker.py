"""Route frozen v4w workers to lane-local assets and accept empty supplied prefixes."""
import sys

from cs1767_packets import ASSETS, WORK
from s83_1739_work import replace


def allow_empty_prefixes():
    import ss1686_moves
    import wt1694_solver

    old, new = "assert cut and all(", "assert all("
    ss1686_moves.adapter = replace(ss1686_moves.adapter, ((old, new),))
    # An empty message contributes no prefix observations. Keep its whole
    # ciphertext in the reader packet and omit it only from this scoring view.
    wt1694_solver.adapt = replace(wt1694_solver.adapt, ((old, new), (
        "        text.append(known[:cut])",
        "        if not cut:\n            continue\n        text.append(known[:cut])",
    )))


def main(limit, phase, *args):
    import ji1728_precheck
    import s83_1739_work
    import sh1723_guarded_worker
    import sh1723_run
    import sh1723_worker

    ji1728_precheck.ARCHIVE = WORK
    sh1723_run.ASSETS = sh1723_worker.ASSETS = ASSETS
    if phase == "work-probe":
        s83_1739_work.check_limit(int(limit))
        return sh1723_guarded_worker.probe()
    if phase == "footprint-probe":
        sh1723_guarded_worker.check_limit(int(limit))
        return sh1723_guarded_worker.probe()

    allow_empty_prefixes()
    if phase == "native-work":
        import fp1737_native

        fp1737_native.WORK = WORK
        return s83_1739_work.worker(limit, phase, *args)
    if phase.startswith("repair"):
        sh1723_guarded_worker.check_limit(int(limit))
        from sh1723_read_compat import install

        install()
    sh1723_worker.check_limit = sh1723_guarded_worker.check_limit
    sh1723_worker.main()


if __name__ == "__main__":
    main(*sys.argv[1:])
