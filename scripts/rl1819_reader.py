"""Run the frozen W4 exact reader with explicitly selected move rows held."""

from contextlib import ExitStack
import os
from pathlib import Path
import signal
import sys
from time import process_time
from unittest.mock import patch

from ft1578_runtime import GIB, awake, read, write


def run(config_path, output, end, parent):
    import ch1704_native
    from fm1577_worker import limit_reads
    from lw1780_layout import install
    from rr1702_solver import BranchTimeout, timed_out
    from sh1723_guarded_worker import check_limit
    import sh1723_read_compat
    import sh1723_worker
    from sp1710_search import RepairPuzzle
    from wt1694_solver import limit_search_reads, stock
    import wr1784_rule

    assert os.getppid() == parent
    options = read(config_path)
    assets = Path(options["assets"])
    packet, root, proposal = map(Path, (options["packet"], options["root"], options["proposal"]))
    sh1723_worker.ASSETS = assets
    check_limit(5 * GIB)
    install()
    sh1723_read_compat.install()
    signal.signal(signal.SIGALRM, timed_out)
    timer = assets / "deadline.dylib"
    started = process_time()
    state = dict(status="RUNNING", key=None, active=options["active"])

    def save(**fields):
        state.update(fields, reader_process_cpu_seconds=round(process_time() - started, 6))
        write(output, state)

    with wr1784_rule.exact(), patch.object(
        ch1704_native, "NATIVE_LIBRARY", assets / "sound-root.dylib"
    ):
        native = ch1704_native.NativeRoot(output.with_suffix(".native"))
        allowed = [config_path, output, output.with_suffix(".json.tmp"), timer, packet, root,
                   proposal, *native.files, Path(str(native.response) + ".tmp")]
        limit_search_reads(allowed)
        limit_reads(allowed)
        save(phase="load")
        case, domains, guess = stock.load_case(packet), read(root), read(proposal)
        if not domains["root_consistent"]:
            save(status="UNSAT", method="unrestricted root", global_unsat=True)
            return
        with ExitStack() as stack:
            puzzle = RepairPuzzle(stack, case, domains, guess, end, native)
            active = frozenset(options["active"])
            assert active <= puzzle.all_rows
            if options.get("ranked"):
                from rl1819_rank import run as ranked

                ranked(puzzle, active, end, timer, save)
                return
            save(phase="exact held-row reader")
            try:
                status, key, _, method = puzzle.query_rows(active, end, timer)
            except BranchTimeout:
                status, key, method = "TIME_CAP", None, "exact reader deadline"
            if key:
                assert all(key["T"][row] == guess["T"][row] for row in active)
            save(status=status, key=key, method=method, diagnostics=dict(puzzle.counts),
                 global_unsat=status == "UNSAT" and not active)


def main():
    phase, *args = sys.argv[1:]
    if phase == "launch":
        config_path, output, deadline, parent, budget = args
        guard = Path(read(config_path)["assets"]) / "sh1723_footprint"
        os.execv(guard, [str(guard), str(5 * GIB), budget, sys.executable, "-B", __file__,
                         "reader", config_path, output, deadline, parent])
    if phase == "reader":
        config_path, output, deadline, parent = args
        run(Path(config_path), Path(output), float(deadline), int(parent))
    else:
        raise ValueError(phase)


if __name__ == "__main__":
    main()
