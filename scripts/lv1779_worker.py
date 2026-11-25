"""Pass packet sites to the 1739 proposer and reader without changing their row law."""
import sys
from pathlib import Path

from ft1578_runtime import ROOT
from s83_1739_work import replace

WORK = ROOT / "generated/layoutv4w_1779"
ASSETS = WORK / "assets"


def install_sites():
    import ch1704_native
    import nj1606_common
    import ss1686_moves
    import wt1694_solver

    checked_packet = replace(nj1606_common.check_packet, ((
        "    assert readers == [n * x // a for x in range(a)] and len(set(readers)) == a",
        "    assert len(readers) == len(set(readers)) == a\n"
        "    assert all(type(site) is int and 0 <= site < n for site in readers)",
    ),))
    nj1606_common.check_packet = ss1686_moves.check_packet = checked_packet
    nj1606_common.replay.__globals__["check_packet"] = checked_packet
    wt1694_solver.adapt = replace(wt1694_solver.adapt, ((
        "    assert case.readers == [case.n * x // case.a for x in range(case.a)]\n", "",
    ),))

    original = ch1704_native.prefix_packet

    def prefix_packet(case, destination, cap):
        original(case, destination, cap)
        lines = destination.read_text().splitlines(keepends=True)
        lines.insert(2 + case.a, " ".join(map(str, case.readers)) + "\n")
        destination.write_text("".join(lines))

    ch1704_native.prefix_packet = prefix_packet


def main(limit, phase, *args):
    import ji1728_continue
    import ji1728_precheck
    import sh1723_guarded_worker as guard
    import sh1723_run
    import sh1723_worker
    import s83_1739_work

    ji1728_precheck.ARCHIVE = ji1728_continue.ARCHIVE = WORK
    sh1723_run.ASSETS = sh1723_worker.ASSETS = ASSETS
    install_sites()
    if phase == "native-work":
        import fp1737_native

        fp1737_native.WORK = WORK
        return s83_1739_work.worker(limit, phase, *args)

    if phase.startswith("repair"):
        from sh1723_read_compat import install

        install()
    sh1723_worker.check_limit = guard.check_limit
    sh1723_worker.main()


if __name__ == "__main__":
    main(*sys.argv[1:])
