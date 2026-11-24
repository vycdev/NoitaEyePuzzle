"""Compare every output bit of native math against the pinned NumPy operations."""

from ctypes import byref, c_int
import json
import time

from fp1737_checks import WORK
from ft1578_runtime import environment, read


def check():
    import numpy as np

    from fp1737_native import Kernels, fixed_data, ints, tree_data
    from fp1737_propose import archived
    from ji1728_joint import emission_masks, floor_scope, move_counts, prefix_tree, upward
    from ji1728_precheck import ARCHIVE
    import wt1694_solver
    from wt1694_solver import adapt, stock

    case = stock.load_case(archived("en900")[0][0])
    packet, scope = adapt(case), floor_scope(case)
    rng = np.random.default_rng(1737)
    native = Kernels()

    def match(name, actual, expected):
        a, b = np.asarray(actual).view(np.uint64), np.asarray(expected).view(np.uint64)
        unequal = int(np.count_nonzero(a != b))
        print(name, unequal, "/", a.size, flush=True)
        assert not unequal, (name, np.max(abs(np.asarray(actual) - np.asarray(expected))))

    values = rng.random((83, 83))
    mask = rng.random((83, 83)) > .2
    for arr in (values, values.T, values[:, ::-1]):
        match("projection", native.sinkhorn(arr, mask, 20), scope["sinkhorn"](arr, mask, 20))

    wt1694_solver.BINARY = ARCHIVE / "assets/rank.dylib"
    rank = wt1694_solver.NativeRanking().rank
    readers = np.asarray(case.readers, dtype=np.intc)
    for values in (values, np.ones((83, 83))):
        for x in (0, 1, 12, 26):
            old, new = (np.empty((128, 83), dtype=np.intc) for _ in range(2))
            before, after = c_int(), c_int()
            a = rank(83, x, readers, len(readers), values, 128, 0, 0,
                     np.empty(0, dtype=np.intc), old, byref(before))
            b = native.rank(83, x, readers, len(readers), values, 128, new, byref(after))
            assert (a, before.value) == (b, after.value) and old[:a].tobytes() == new[:b].tobytes()
    print("Ranked menu bytes and candidate counts match for eight varied and tied cases.", flush=True)
    row = dict(kind="A string with an escaped quote " + chr(34), sample=[{}, [], {"ñ": [1, 3.75]}])
    assert native.encode(row) == (json.dumps(row, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    print("JSON checkpoint bytes match.", flush=True)

    moves, unknown, _ = scope["initialise"](packet, 172817)
    reset = scope["bootstrap"](packet)[0]
    args = fixed_data(packet, case.readers, unknown)
    for label in ("stock", "native"):
        cpu = time.process_time()
        if label == "stock":
            stock_counts, stock_names, stock_loss, total = scope["joint_step"](packet, moves, reset, unknown, lambda: None)
        else:
            counts, names = np.zeros_like(moves), np.zeros_like(reset)
            loss = native.joint(*args, moves, reset, counts, names, False)
        print(label, "joint CPU", time.process_time() - cpu, flush=True)
    assert total == 900
    match("joint counts", counts, stock_counts)
    match("joint names", names, stock_names)
    match("joint loss", loss, stock_loss)

    nodes = prefix_tree(packet, case.readers, None)
    emissions = emission_masks(nodes, 83, .003)
    edges = tree_data(nodes)
    cpu = time.process_time()
    expected_below, expected_through = upward(nodes, emissions, moves)
    expected_counts = move_counts(nodes, expected_below, expected_through, moves, reset, unknown)
    print("stock tree CPU", time.process_time() - cpu, flush=True)
    cpu = time.process_time()
    below, through = np.empty_like(emissions), np.empty_like(emissions)
    native.up(*edges, emissions, moves, below, through)
    counts = np.zeros_like(moves)
    native.counts(*edges, ints(int(x in unknown) for x in range(27)), below, through, moves, reset,
                  np.empty_like(emissions), counts)
    print("native tree CPU", time.process_time() - cpu, flush=True)
    match("tree below", below, expected_below)
    match("tree through", through[1:], expected_through[1:])
    match("tree counts", counts, expected_counts)


if __name__ == "__main__":
    environment(WORK / "tmp")
    check()
