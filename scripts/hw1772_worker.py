"""Keep v4w's work schedule and reader while changing the admitted move law."""
from contextlib import ExitStack, contextmanager
from pathlib import Path
import ctypes
import sys
from unittest.mock import patch

from ft1578_runtime import awake, read, write
from hw1772_runtime import ASSETS, WORK


def wide_ranking():
    """The W4 bank includes every L1249 shape. Rank their union to the same cap."""
    import numpy as np
    import wt1694_solver
    from w83_1758_common import menu_count

    ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
    doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
    native = ctypes.CDLL(str(ASSETS / "w4-rank.dylib")).w83_rank
    native.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ints, ctypes.c_int,
                       doubles, ctypes.c_int, ints]
    native.restype = ctypes.c_int

    def ranked(n, letter, readers, a, weights, limit, mode, seed, truth, output, count):
        assert mode == 0 and n == 83 and 0 < limit <= 128
        total = menu_count(n, readers, letter, 4)
        count._obj.value = total
        size = native(n, 4, letter, readers, a, weights, min(limit, total), output)
        assert size == min(limit, total)
        return size

    prior_init = wt1694_solver.NativeRanking.__init__

    def init(self):
        prior_init(self)
        self.rank = ranked

    wt1694_solver.NativeRanking.__init__ = init


def run_proposal(limit, law, args):
    import fp1737_native
    import ji1728_continue
    import ji1728_precheck
    import sh1723_run
    from s83_1739_work import worker

    sh1723_run.ASSETS = ASSETS
    ji1728_precheck.ARCHIVE = ji1728_continue.ARCHIVE = WORK
    fp1737_native.WORK = ASSETS
    if law == "B":
        from ds1484_packets import legal_row as narrow
        import ds1484_packets
        from w83_1758_common import legal_row

        def wide_legal(row, letter, readers, n):
            return legal_row(row, letter, readers, n, 4)

        native_install = fp1737_native.install

        def install():
            native_install()
            wide_ranking()
            ds1484_packets.legal_row = ji1728_continue.legal_row = wide_legal

        assert narrow is ji1728_continue.legal_row
        fp1737_native.install = install
    worker(limit, "native-work", *args)


@contextmanager
def wide_repair():
    import ch1704_native
    import kn25_1493_eager as eager
    import sp1710_search
    from dc1483_lean import CompactPool
    from w83_1758_sat import WidePool, activate
    from w83_1758_worker import native_request
    from wt1694_solver import stock

    class WideExactPool(WidePool):
        width_limit = 4
        # These two methods require immediate copies in the plain SAT solver.
        # The factorization and transfers they call are the exact W4 versions.
        move_deck = CompactPool.move_deck

        def compact_suffix(self, edge, choices):
            if choices:
                return CompactPool.compact_suffix(self, edge, choices)
            # The emitter already added an empty clause. Keep extending the
            # known-unsatisfiable formula without a zero-way transport mux.
            self.decks[edge] = self.decks[edge[:-1]]

    def layout(mode, case, root):
        return WideExactPool, (0,), {}, True, {}

    base_build = stock.build
    with ExitStack() as stack:
        stack.enter_context(activate(4))
        # Preserve the frozen eager builder and use exact copies in both the
        # lazy-prefix repair and the plain ranked solver.
        stack.enter_context(patch.object(stock, "build", base_build))
        stack.enter_context(patch.object(eager, "compact_layout", layout))
        stack.enter_context(patch.object(sp1710_search, "compact_layout", layout))
        stack.enter_context(patch.object(ch1704_native, "prefix_packet",
                                       lambda case, path, cap: native_request(4, case, path, cap)))
        yield


def run_reader(phase, law, packet, root, proposal, soft, output, end, parent):
    import hl1720_read
    import sh1723_read_compat
    import sp1710_search
    from sp1710_run import make_first
    packet, root, proposal, soft, output = map(Path, (packet, root, proposal, soft, output))
    hl1720_read.ASSETS = ASSETS
    invoked = awake()
    cap = float(end) - invoked
    with ExitStack() as stack:
        if phase.startswith("repair"):
            sh1723_read_compat.install()
            first = make_first(read(proposal), soft, output.with_suffix(".first.json"))
            if law == "B":
                stack.enter_context(wide_repair())
            native = ASSETS / ("w4-root.dylib" if law == "B" else "sp1710_root.dylib")
            return sp1710_search.run(packet, root, first, ASSETS / "deadline.dylib", native,
                                     output, "repair", invoked, cap, int(parent))
        if law == "B" and phase == "v2":
            wide_ranking()
        if law == "B" and phase == "engine":
            stack.enter_context(wide_repair())
        hl1720_read.dispatch(phase, packet, root, proposal, soft, Path("-"), output,
                             str(invoked), str(cap), parent)


def root(law, packet, output):
    import ch1704_native
    from fm1577_worker import limit_reads
    from w83_1758_worker import native_request
    from wt1694_solver import stock

    packet, output = Path(packet), Path(output)
    name = "w4-root.dylib" if law == "B" else "ws1709_root.dylib"
    ch1704_native.NATIVE_LIBRARY = ASSETS / name
    if law == "B":
        ch1704_native.prefix_packet = lambda case, path, cap: native_request(4, case, path, cap)
    native = ch1704_native.NativeRoot(output.with_suffix(".export"))
    limit_reads([packet, output, output.with_suffix(".json.tmp"), *native.files])
    state = native.propagate(stock.load_case(packet), [], (), cap=90)
    if state is None:
        raise RuntimeError("Native root propagation capped")
    write(output, {k: state[k] for k in ("status", "root_complete", "root_consistent", "root_domains")})


def main(limit, phase, *args):
    import sh1723_run
    import sh1723_worker
    from sh1723_guarded_worker import check_limit

    sh1723_run.ASSETS = sh1723_worker.ASSETS = ASSETS
    if phase == "proposal":
        return run_proposal(limit, args[0], args[1:])
    check_limit(int(limit))
    if phase == "root":
        return root(*args)
    return run_reader(phase, *args)


if __name__ == "__main__":
    main(*sys.argv[1:])
