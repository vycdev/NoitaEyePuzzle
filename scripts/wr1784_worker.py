"""Guarded single-process entry points for the repaired W4 reader."""

import os
from pathlib import Path
import signal
import sys
from unittest.mock import patch

from ft1578_runtime import awake, read, write
import lw1780_worker as legacy
import wr1784_rule as rule


def prepare_assets():
    import hw1772_worker
    import sh1723_run
    import sh1723_worker

    legacy.ASSETS = hw1772_worker.ASSETS = sh1723_run.ASSETS = sh1723_worker.ASSETS = rule.ASSETS
    legacy.WORK = rule.WORK


def main(limit, phase, *args):
    prepare_assets()
    if phase.startswith("old-"):
        legacy.ROOT_LIBRARY = rule.ASSETS / "w4-root.dylib"
        return legacy.main(limit, phase.removeprefix("old-"), *args)

    from lw1780_layout import install

    install()
    if phase == "proposal":
        import fp1737_native
        import ji1728_continue
        import ji1728_precheck
        from s83_1739_work import worker

        ji1728_precheck.ARCHIVE = ji1728_continue.ARCHIVE = rule.WORK
        fp1737_native.WORK = rule.ASSETS
        packet = read(args[0])
        original = fp1737_native.install

        def native():
            original()
            rule.proposal_masks(rule.ranking(packet))

        fp1737_native.install = native
        return worker(limit, "native-work", *args)

    from sh1723_guarded_worker import check_limit

    check_limit(int(limit))
    if phase == "root":
        legacy.ROOT_LIBRARY = rule.SOUND_ROOT

        def request(_width, case, path, cap):
            return rule.request(case, path, cap)

        with patch.object(legacy, "native_request", request):
            return legacy.root(*map(Path, args))
    if phase in {"reader", "oracle"}:
        return read_case(phase, *map(Path, args[:5]), *args[5:])
    raise ValueError(phase)


def read_case(phase, packet, domains, proposal, sources, output, horizon, parent):
    import ch1704_native
    from fm1577_worker import limit_reads
    from rr1702_solver import timed_out
    import sh1723_read_compat
    from wt1694_solver import limit_search_reads, stock
    import wr1784_repair

    assert os.getppid() == int(parent)
    end = float(horizon) - 1.5
    signal.signal(signal.SIGALRM, timed_out)
    sh1723_read_compat.install()
    timer = rule.ASSETS / "deadline.dylib"
    with rule.exact(), patch.object(ch1704_native, "NATIVE_LIBRARY", rule.SOUND_ROOT):
        native = ch1704_native.NativeRoot(output.with_suffix(".native"))
        manifest = read(sources)
        fallback = output.with_suffix(".fallback.json")
        allowed = [packet, domains, proposal, sources, timer, output, output.with_suffix(".json.tmp"),
                   fallback, fallback.with_suffix(".json.tmp"),
                   *native.files, Path(str(native.response) + ".tmp"), *map(Path, manifest["menus"])]
        limit_search_reads(allowed)
        limit_reads(allowed)
        case = stock.load_case(packet)
        root = read(domains)
        first = read(proposal)
        if phase == "oracle":
            from contextlib import ExitStack
            from sp1710_search import RepairPuzzle, checked

            with ExitStack() as stack:
                puzzle = RepairPuzzle(stack, case, root, first, end, native)
                status, key, _, method = puzzle.query_rows(puzzle.all_rows, end, timer)
                return write(output, dict(status=status, key=key, method=method,
                                          replay=checked(case, key) if key else None))
        return wr1784_repair.search(case, root, first, manifest, end, timer, output, native)


if __name__ == "__main__":
    main(*sys.argv[1:])
