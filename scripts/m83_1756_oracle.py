"""Measure pooled and supplied-prefix row admission on the three opened misses."""

from collections import defaultdict
import ctypes as c
from pathlib import Path
import subprocess
import sys

from ft1578_runtime import GIB, ROOT, awake, environment, interruptible, pin, read, write
from m83_1756_checks import BRACKET, MISSES, OUT, WORK, begin, checkpoint, deadline
from se1731_panel import checked, confirm_pushed, publish

SOURCE = ROOT / "scripts/m83_1756_rows.cpp"
LIBRARY = WORK / "rows.dylib"
DEPTHS = (128, 256, 384, 512)
MAX_DEPTH = 1024
CPU_CAP = 600


class Counter:
    def __init__(self):
        import numpy as np

        self.np = np
        native = c.CDLL(str(LIBRARY))
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        weights = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
        mask = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
        self.count = native.m83_1756_rows
        self.count.argtypes = [c.c_int, c.c_int, ints, c.c_int, mask, weights, c.c_void_p, c.c_int, ints, ints]
        self.count.restype = c.c_int
        self.order = native.m83_1756_sort
        self.order.argtypes = [c.c_int, weights, c.c_int, ints, ints]
        self.order.restype = None

    def ranked(self, rows, weights):
        np = self.np
        values = list(rows)
        if not values:
            return []
        dense = np.asarray(values, dtype=np.intc)
        ordering = np.empty(len(values), dtype=np.intc)
        self.order(dense.shape[1], weights, len(values), dense, ordering)
        return [values[index] for index in ordering]

    def prefix(self, letter, readers, masks, weights, target, depth):
        np = self.np
        n = len(weights)
        allows = np.asarray([[(mask >> ((old + 1) % n)) & 1 for old in range(n)] for mask in masks],
                            dtype=np.uint8)
        target_array = np.asarray(target, dtype=np.intc) if target is not None else None
        counts = np.zeros(4, dtype=np.intc)
        options = np.empty((depth, n), dtype=np.intc)
        size = self.count(n, letter, readers, len(readers), allows, weights,
                          target_array.ctypes.data if target_array is not None else None, depth, options, counts)
        assert size == min(int(counts[1]), depth)
        return tuple(map(int, counts)), list(map(tuple, options[:size].tolist()))


def root_member(row, masks):
    return all(mask & (1 << ((old + 1) % len(row))) for old, mask in zip(row, masks, strict=True))


def validation(counter, original):
    from cs1464_engine import legal_rows
    from ds1484_packets import legal_row

    np = counter.np
    checks = 0
    rng = np.random.default_rng(1756)
    for n, a in ((5, 2), (7, 3), (11, 4)):
        readers = np.asarray([n * x // a for x in range(a)], dtype=np.intc)
        catalogue = list(map(tuple, legal_rows(n)))
        for letter in range(a):
            rows = [row for row in catalogue if legal_row(row, letter, readers, n)]
            for weights in (np.ones((n, n)), rng.random((n, n))):
                target = rows[len(rows) // 2]
                masks = [(1 << ((old + 1) % n)) | int(rng.integers(1, 1 << n)) for old in target]
                (legal, compatible, raw_rank, root_rank), choices = counter.prefix(
                    letter, readers, masks, weights, target, len(rows))
                filtered = [row for row in rows if root_member(row, masks)]
                count = c.c_int()
                output = np.empty((len(rows), n), dtype=np.intc)
                empty = np.empty(0, dtype=np.intc)
                size = original(n, letter, readers, a, weights, len(rows), 0, 0, empty, output, c.byref(count))
                native_order = list(map(tuple, output[:size].tolist()))
                assert legal == size == count.value == len(rows) and compatible == len(filtered)
                assert choices == [row for row in native_order if root_member(row, masks)]
                assert raw_rank == native_order.index(target) + 1 and root_rank == choices.index(target) + 1
                assert counter.ranked(rows, weights) == native_order
                checks += 1
    return checks


def first_extra(depth, order, existing):
    if depth > len(order):
        return depth - len(existing), False
    return sum(row not in existing for row in order[:depth]), True


def measure(tag, counter, original, diagnostics, preflight):
    from ds1484_packets import legal_row

    np = counter.np
    source = preflight["cases"][tag]
    decision = read(checked(source["decision"]))
    data, root = (read(checked(decision[key])) for key in ("packet", "root"))
    proposal = read(checked(source["proposal_summary"]))
    selected = proposal["selection"]
    baseline = read(checked(selected["proposal"]))["rankings"]
    oracle = diagnostics["misses"][tag]["oracle"]
    replay = diagnostics["misses"][tag]["true_row_reader"]
    assert source["witness"] == replay["witness"] and replay["correct"] == 1027
    # The archived replay fixed the true moves, then independently certified the complete read.
    truth = read(checked(source["witness"]))["T"]
    targets = {row["letter"]: row for row in oracle["rows"]}
    n, a = data["n"], data["a"]
    readers = np.asarray(data["sites"], dtype=np.intc)
    pools = [set() for _ in range(a)]
    for start in proposal["starts"]:
        for pool, menu in zip(pools, read(checked(start["proposal"]))["rankings"], strict=True):
            pool.update(map(tuple, menu))
    widths = defaultdict(int)
    cumulative = {name: np.zeros(MAX_DEPTH + 1, dtype=np.int64) for name in ("prefix", "filtered_pool_prefix")}
    details, sizes = [], []
    with np.load(checked(selected["soft"]), allow_pickle=False) as bank:
        for letter, (row, pooled, weights) in enumerate(zip(baseline, pools, bank["moves"], strict=True)):
            stored = set(map(tuple, row))
            assert len(stored) == len(row) and stored <= pooled
            assert all(legal_row(choice, letter, data["sites"], n) for choice in pooled)
            masks = root["root_domains"][letter * n:(letter + 1) * n]
            compatible_pool = {choice for choice in pooled if root_member(choice, masks)}
            compatible_base = stored & compatible_pool
            target = tuple(truth[letter]) if letter in targets else None
            (total, compatible, native_rank, prefix_rank), top = counter.prefix(
                letter, readers, masks, weights, target, MAX_DEPTH)
            assert all(root_member(choice, masks) for choice in top)
            assert native_rank <= total and compatible >= len(compatible_pool)
            assert root_member(tuple(truth[letter]), masks)
            widths["v4w"] += len(stored)
            widths["pooled"] += len(pooled)
            widths["prefix_only"] += compatible
            widths["prefix_all_plus_v4w"] += compatible + len(stored) - len(compatible_base)
            widths["filtered_pool_plus_v4w"] += len(stored | compatible_pool)
            widths["pool_plus_prefix_all"] += compatible + len(pooled) - len(compatible_pool)
            for name, existing in (("prefix", stored), ("filtered_pool_prefix", stored | compatible_pool)):
                extras = np.zeros(MAX_DEPTH + 1, dtype=np.int64)
                extras[0] = len(existing)
                extras[1:1 + len(top)] = [choice not in existing for choice in top]
                cumulative[name] += extras.cumsum()
            sizes.append(dict(letter=letter, v4w=len(stored), pooled=len(pooled), prefix=compatible,
                              compatible_pooled=len(compatible_pool), compatible_v4w=len(compatible_base)))
            if target is None:
                continue
            count = c.c_int()
            exact = original(n, letter, readers, a, weights, 0, 2, 0, np.asarray(target, dtype=np.intc),
                             np.empty(0, dtype=np.intc), c.byref(count))
            assert exact == native_rank and count.value == total
            historical = targets[letter]
            assert historical.get("v4_native_rank", native_rank) == native_rank
            ranked_pool = counter.ranked(pooled, weights)
            pooled_rank = ranked_pool.index(target) + 1 if target in pooled else None
            extra, exact_extra = first_extra(prefix_rank, top, stored)
            extra_filtered, exact_filtered = first_extra(prefix_rank, top, stored | compatible_pool)
            if prefix_rank <= len(top):
                assert top[prefix_rank - 1] == target
            details.append(sizes[-1] | dict(supplied=historical["supplied"], v4w_rank=historical["stored_rank"],
                           pooled_rank=pooled_rank, prefix_rank=prefix_rank, native_rank=native_rank,
                           filtered_pool_rank=(sum(choice in compatible_pool for choice in ranked_pool[:pooled_rank])
                                               if pooled_rank else None),
                           prefix_additions_lower_bound=extra, prefix_additions_exact=exact_extra,
                           filtered_pool_prefix_additions_lower_bound=extra_filtered,
                           filtered_pool_prefix_additions_exact=exact_filtered))
    assert sum(row["v4w_rank"] is None for row in details) == oracle["absent_rows"]
    return dict(details=details, per_letter=sizes, widths=dict(widths),
                caps={name: values.tolist() for name, values in cumulative.items()},
                wrong_reset_names=oracle["wrong_reset_names"], selected=selected["proposal"],
                soft=selected["soft"], prefix_hits=selected["hits"])


def summarize(cases):
    absent = [row for case in cases.values() for row in case["details"] if row["v4w_rank"] is None]
    assert len(absent) == 14
    base = sum(case["widths"]["v4w"] for case in cases.values())
    arms = {}

    def add(name, sizes, covered):
        arms[name] = dict(absent_covered=covered, total_rows=sum(sizes.values()),
                          growth=round(sum(sizes.values()) / base, 6),
                          per_case={tag: dict(rows=size, growth=round(size / cases[tag]["widths"]["v4w"], 6))
                                    for tag, size in sizes.items()})

    pooled = sum(row["pooled_rank"] is not None for row in absent)
    for name, covered in (("v4w", 0), ("pooled", pooled), ("prefix_only", len(absent)),
                          ("prefix_all_plus_v4w", len(absent)), ("filtered_pool_plus_v4w", pooled),
                          ("pool_plus_prefix_all", len(absent))):
        add(name, {tag: case["widths"][name] for tag, case in cases.items()}, covered)

    for name in ("prefix", "filtered_pool_prefix"):
        largest = max((depth for depth in range(MAX_DEPTH + 1)
                       if all(case["caps"][name][depth] <= 4 * case["widths"]["v4w"]
                              for case in cases.values())), default=None)
        assert largest is None or largest < MAX_DEPTH
        caps = set(DEPTHS)
        if largest is not None:
            caps.add(largest)
        for depth in sorted(caps):
            add(f"{name}_cap_{depth}", {tag: case["caps"][name][depth] for tag, case in cases.items()},
                sum(row["prefix_rank"] <= depth or (name.startswith("filtered") and row["pooled_rank"] is not None)
                    for row in absent))

    # An optimistic bound also allows uneven caps and shifts the extra budget between cases.
    # Reaching a target still requires all earlier prefix-compatible ranks for its letter.
    costs = sorted(row["prefix_additions_lower_bound"] for row in absent)
    keep_base_bound = sum(sum(costs[:count]) <= 3 * base for count in range(1, len(costs) + 1))
    ranks = sorted(row["prefix_rank"] for row in absent)
    replace_base_bound = sum(sum(ranks[:count]) <= 4 * base for count in range(1, len(ranks) + 1))
    eligible = [name for name, arm in arms.items() if arm["absent_covered"] >= 10 and arm["growth"] <= 4
                and all(case["growth"] <= 4 for case in arm["per_case"].values())]
    return dict(arms=arms, baseline_rows=base, missing_rows=len(absent), eligible=eligible,
                optimistic_bound_keep_base=keep_base_bound, optimistic_bound_replace_base=replace_base_bound,
                tenth_best_prefix_rank=ranks[9], tenth_best_prefix_additions_lower_bound=costs[9])


def worker(limit, output):
    from sh1723_guarded_worker import check_limit

    check_limit(int(limit))
    from ji1728_precheck import ARCHIVE
    import wt1694_solver as frozen

    frozen.BINARY = ARCHIVE / "assets/rank.dylib"
    original = frozen.NativeRanking().rank
    counter = Counter()
    tiny = validation(counter, original)
    diagnostics = read(BRACKET / "SESSION2_DIAGNOSTICS.json")
    preflight = read(OUT / "STAGE0.json")
    cases = {tag: measure(tag, counter, original, diagnostics, preflight) for tag in MISSES}
    summary = summarize(cases)
    for case in cases.values():
        del case["caps"]
    write(Path(output), dict(cases=cases, summary=summary, tiny_controls=tiny))


def stage1():
    from sh1723_run import ASSETS
    import sh1723_run as frozen

    assert read(OUT / "STAGE0.json")["status"] == "PASS" and confirm_pushed(OUT / "STAGE0.json")
    begin(1)
    command = ["clang++", "-std=c++20", "-O3", "-ffp-contract=off", "-Wall", "-Wextra", "-Werror",
               "-dynamiclib", str(SOURCE), "-o", str(LIBRARY)]
    subprocess.run(command, check=True, timeout=45)
    output = WORK / "oracle.json"
    frozen.SOLVER = WORK
    frozen.command = lambda phase, cap, *args: [str(ASSETS / "sh1723_footprint"), str(5 * GIB), str(cap),
                                               sys.executable, "-B", str(Path(__file__).resolve()),
                                               str(5 * GIB), *map(str, args)]
    timing = frozen.wait(frozen.Worker("oracle", "measure", CPU_CAP, (output,)), deadline() - 300)
    assert timing["status"] == "FINISHED", timing
    assert f"FOOTPRINT_ACTIVE {5 * GIB}" in (ROOT / timing["log"]["path"]).read_text()
    result = read(output)
    passed = bool(result["summary"]["eligible"])
    checkpoint("STAGE1", status="PASS" if passed else "DID_NOT_PASS", report_only=True,
               prefix_definition="Legal rows respecting every move-entry domain propagated from the 720 supplied "
                                 "observations. This is a row-wise necessary condition for joint prefix replay.",
               scoring="Selected v4w soft-bank natural log score, with the frozen native enumeration tie order. "
                       "Stored v4w rank retains the original incumbent promotion.",
               timing=timing, binary=pin(LIBRARY), archived_diagnostics=pin(BRACKET / "SESSION2_DIAGNOSTICS.json"),
               full_output=pin(output), **result)
    publish("Measure the pooled and prefix-compatible 83-card row menus",
            [OUT / "STAGE1_START.json", OUT / "STAGE1.json", SOURCE, Path(__file__).resolve()])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        worker(*sys.argv[1:])
    else:
        environment(WORK / "tmp")
        interruptible()
        stage1()
