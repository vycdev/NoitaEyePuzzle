"""Run one guarded W4 worker on an explicit practice reader bank."""
from contextlib import ExitStack
import os
from pathlib import Path
import sys
from unittest.mock import patch

from ft1578_runtime import awake, read, write
from lw1780_layout import ASSETS, ROOT_LIBRARY, WORK, exact_layout, install, native_request


def root(packet, output):
    import ch1704_native
    from fm1577_worker import limit_reads
    from wt1694_solver import stock

    with patch.multiple(ch1704_native, NATIVE_LIBRARY=ROOT_LIBRARY,
                        prefix_packet=lambda case, path, cap: native_request(4, case, path, cap)):
        native = ch1704_native.NativeRoot(output.with_suffix(".export"))
        limit_reads([packet, output, output.with_suffix(".json.tmp"), *native.files])
        result = native.propagate(stock.load_case(packet), [], (), cap=90)
    if result is None:
        raise RuntimeError("Explicit-layout root propagation capped")
    write(output, {k: result[k] for k in ("status", "root_complete", "root_consistent", "root_domains")})


def repair(phase, packet, domains, proposal, soft, output, deadline, parent):
    import sh1723_read_compat
    import sp1710_search
    from sp1710_run import make_first

    invoked = awake()
    sh1723_read_compat.install()
    first = make_first(read(proposal), soft, output.with_suffix(".first.json"))
    with exact_layout():
        return sp1710_search.run(packet, domains, first, ASSETS / "deadline.dylib", ROOT_LIBRARY,
                                 output, "repair", invoked, float(deadline) - invoked, int(parent))


def query(packet, domains, guess, output, deadline, parent, *freed):
    """Run precisely one frozen exact branch with reset names inferred."""
    import ch1704_native
    from fm1577_worker import limit_reads
    from rr1702_solver import timed_out
    import sh1723_read_compat
    from sp1710_search import RepairPuzzle, checked
    from wt1694_solver import limit_search_reads, stock
    import signal

    assert os.getppid() == int(parent)
    end = float(deadline) - 1.5
    sh1723_read_compat.install()
    signal.signal(signal.SIGALRM, timed_out)
    with ExitStack() as stack:
        stack.enter_context(exact_layout())
        stack.enter_context(patch.object(ch1704_native, "NATIVE_LIBRARY", ROOT_LIBRARY))
        native = ch1704_native.NativeRoot(output.with_suffix(".native"))
        timer = ASSETS / "deadline.dylib"
        allowed = [packet, domains, guess, timer, output, output.with_suffix(".json.tmp"),
                   *native.files, Path(str(native.response) + ".tmp")]
        limit_search_reads(allowed)
        limit_reads(allowed)
        case = stock.load_case(packet)
        puzzle = RepairPuzzle(stack, case, read(domains), read(guess), end, native)
        freed = frozenset(map(int, freed))
        assert freed <= puzzle.all_rows
        status, key, _, method = puzzle.query_rows(puzzle.all_rows - freed, end, timer)
        replay = checked(case, key) if key else None
        write(output, dict(status=status, key=key, replay=replay, method=method,
                           rows_freed=sorted(freed), counts=dict(puzzle.counts)))


def main(limit, phase, *args):
    import hw1772_worker as frozen
    import sh1723_run
    import sh1723_worker
    from sh1723_guarded_worker import check_limit

    frozen.ASSETS = sh1723_run.ASSETS = sh1723_worker.ASSETS = ASSETS
    frozen.WORK = WORK
    install()
    if phase == "proposal":
        assert args[0] == "B"
        args = args[1:]
        return frozen.run_proposal(limit, "B", args)
    check_limit(int(limit))
    if phase != "query":
        assert args[0] == "B"
        args = args[1:]
    if phase == "root":
        return root(*map(Path, args))
    if phase == "query":
        return query(*map(Path, args[:4]), *args[4:])
    if phase.startswith("repair"):
        return repair(phase, *map(Path, args[:5]), *args[5:])
    if phase == "engine":
        # The last phase's historical verifier calls its row law L1249 even
        # though 1772 gives its formula W4. Certify against the actual W4 law.
        import nj1606_common
        from w83_1758_common import legal_row

        with patch.object(nj1606_common, "legal",
                          lambda row, x, sites, law, n: legal_row(row, x, sites, n, 4)):
            return frozen.run_reader(phase, "B", *args)
    assert phase == "v2"
    return frozen.run_reader(phase, "B", *args)


if __name__ == "__main__":
    main(*sys.argv[1:])
