"""Single-threaded worker for the width puzzle benchmark."""
from contextlib import ExitStack
import ctypes
from itertools import permutations
import mmap
import os
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

from w83_1758_runtime import ASSETS, check_limit, free_disk, read, write


class Ranking:
    def __init__(self, width):
        import numpy as np

        self.width, self.np = width, np
        self.rank = ctypes.CDLL(str(ASSETS / "rank.dylib")).w83_rank
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
        self.rank.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ints, ctypes.c_int,
                              doubles, ctypes.c_int, ints]
        self.rank.restype = ctypes.c_int

    def row(self, weights, case, letter, limit):
        from w83_1758_common import legal_row, menu_count

        np = self.np
        n = case.n
        if letter in case.moves:
            return [case.moves[letter]], 1
        count = menu_count(n, case.readers, letter, self.width)
        rows = np.empty((min(limit, count), n), dtype=np.intc)
        size = self.rank(n, self.width, letter, np.asarray(case.readers, dtype=np.intc), case.a,
                         np.ascontiguousarray(weights), len(rows), rows)
        assert size == len(rows)
        result = rows.tolist()
        assert len(set(map(tuple, result))) == size
        assert all(legal_row(row, letter, case.readers, n, self.width) for row in result)
        return result, count

    def rows(self, case, moves):
        entries = [self.row(weights, case, letter, 128) for letter, weights in enumerate(moves)]
        return [rows for rows, _ in entries], [count for _, count in entries]


def proposal(width, packet, root, schedule, output, index):
    import wt1694_solver
    from wt1713_worker import proposal as frozen

    ranker = Ranking(width)
    with patch.object(wt1694_solver, "NativeRanking", lambda: ranker):
        frozen(packet, root, schedule, output, int(index))


def native_request(width, case, destination, cap):
    from cs1464_engine import prefix_packet

    prefix_packet(case, destination, cap)
    header, rest = destination.read_text().split("\n", 1)
    tokens = header.split()
    assert tokens[2] == "4"
    tokens[2] = str(width)
    destination.write_text(" ".join(tokens) + "\n" + rest)


def root_adapter(width, stack):
    import ch1704_native

    stack.enter_context(patch.object(ch1704_native, "NATIVE_LIBRARY", ASSETS / "root.dylib"))
    stack.enter_context(patch.object(ch1704_native, "prefix_packet",
                                   lambda case, path, cap: native_request(width, case, path, cap)))
    return ch1704_native.NativeRoot


def root(width, packet, output):
    from wt1694_solver import stock

    with ExitStack() as stack:
        native = root_adapter(width, stack)(output.with_name(output.stem + ".export"))
        case = stock.load_case(packet)
        result = native.propagate(case, [], (), cap=90)
    if result is None:
        raise RuntimeError("Width root propagation capped")
    write(output, {k: result[k] for k in ("status", "root_complete", "root_consistent", "root_domains")})


def exact(width, packet, root, first, config, output, journal, cap):
    import ch1704_solver
    import eh1708_inputs
    import eh1708_solver
    from fm1577_worker import limit_reads
    import rr1702_solver
    from w83_1758_sat import activate
    from ws1709_worker import empty_emission_guard
    from wt1694_solver import stock

    with ExitStack() as stack:
        stack.enter_context(activate(width))
        stack.enter_context(empty_emission_guard(stock))
        root_adapter(width, stack)
        stack.enter_context(patch.object(eh1708_inputs, "NATIVE", ASSETS / "root.dylib"))
        for module in (ch1704_solver, eh1708_solver, rr1702_solver):
            stack.enter_context(patch.object(module, "awake", process_time))
        native = output.with_suffix(".native")
        limit_reads([packet, root, first, config, output, output.with_suffix(".json.tmp"),
                     journal, ASSETS / "root.dylib", native.with_suffix(".prefix"),
                     native.with_suffix(".root.json")])
        eh1708_solver.run(packet, root, first, config, output, journal, None,
                          os.getppid(), float(cap) - .6)


def ranked(width, packet, root, selected, output, cap):
    from w83_1758_sat import activate
    import ws1709_worker
    import wt1694_solver

    with activate(width), patch.object(wt1694_solver, "awake", process_time):
        ws1709_worker.ranked(packet, root, selected, output, float(cap) - .6, os.getppid())


def ranking_test(width, output):
    from types import SimpleNamespace

    import numpy as np
    from w83_1758_common import legal_row, menu_count

    case = SimpleNamespace(n=9, a=3, readers=[0, 3, 6], moves={0: list(range(9))})
    n = case.n
    candidates = [row for row in permutations(range(n)) if legal_row(row, 1, case.readers, n, width)]
    ranker = Ranking(width)
    assert len(candidates) == menu_count(n, case.readers, 1, width)
    rng = np.random.default_rng(175800 + width)
    for weights in (rng.random((n, n)), np.ones((n, n)),
                    np.eye(n)*.5 + .01, np.ones((n, n)) - .5*np.eye(n)):
        logs = np.log(weights)
        def score(row):
            return sum(logs[i, source] - logs[i, i] for i, source in enumerate(row))

        expected = sorted(map(score, candidates), reverse=True)[:128]
        ranked, _ = ranker.row(weights, case, 1, 128)
        assert np.allclose([score(row) for row in ranked], expected, rtol=0, atol=1e-12)
    write(output, dict(status="PASS", width=width, literal_rows=len(candidates), matrices=4))


def known(width, packet, root_path, evaluator, output):
    from ch1704_inputs import audit_domains
    from eh1708_solver import RowPuzzle, certify
    import rr1702_solver
    from w83_1758_common import replay
    from w83_1758_runtime import awake
    from w83_1758_sat import activate
    from ws1709_worker import empty_emission_guard
    from wt1694_solver import solver_for, stock

    case, masks, truth = stock.load_case(packet), read(root_path), read(evaluator)
    disk = free_disk()
    physical = replay(read(packet), truth, width)
    mask_count = audit_domains(case, masks, truth)
    with ExitStack() as stack:
        stack.enter_context(activate(width))
        stack.enter_context(empty_emission_guard(stock))
        puzzle = RowPuzzle(stack, case, masks, truth, awake() + 150, None)
        result, key, _, method = puzzle.query(puzzle.all_rows, 0)
        assert result == "SAT"
        certify(puzzle, key, frozenset())
        # Leave one of the least-used rows variable and use SAT assumptions
        # for the supplied key. This exercises the widened row formula too.
        chosen = min(rr1702_solver.used_rows(case), key=lambda x: sum(row[:-1].count(x) for row in case.crib))
        restricted, reason = rr1702_solver.restrict_root(
            case, masks, rr1702_solver.pull_rows(case, truth["T"]), frozenset({chosen}))
        assert restricted is not None, reason
        with solver_for("compact") as solver:
            model = stock.build(solver, case, restricted, "compact")
            assumptions = stock.assumptions(model, truth)
            assert -1 not in assumptions
            assert solver.solve(assumptions=assumptions)
            got, _ = stock.extract(model, solver, "eager")
            assert got == {x: truth[x] for x in ("q", "T", "plaintext")}
        write(output, dict(status="PASS", replay=physical, root_masks=mask_count, inferred=method,
                           open_row=chosen, cnf=model.formula.counts(), topology=dict(model.topology),
                           free_bytes=disk))


def main():
    limit, mode, *args = sys.argv[1:]
    check_limit(int(limit))
    if mode == "probe":
        with mmap.mmap(-1, 128 << 20, flags=mmap.MAP_PRIVATE | mmap.MAP_ANON) as memory:
            for offset in range(0, len(memory), mmap.PAGESIZE):
                memory[offset] = 1
        raise RuntimeError("The 64 MiB footprint limit failed")
    width, *args = args
    if mode == "proposal":
        paths, tail = args[:-1], args[-1:]
    elif mode in {"exact", "ranked"}:
        paths, tail = args[:-1], args[-1:]
    else:
        paths, tail = args, []
    globals()[mode](int(width), *map(Path, paths), *tail)


if __name__ == "__main__":
    main()
