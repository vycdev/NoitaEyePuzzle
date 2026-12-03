"""Determine which subsets of synthetic bodies certify the full legal key set."""

import itertools
from collections import Counter
from time import process_time

import controls
import gate
import replay
import solver


NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
FULL = (1 << len(NAMES)) - 1


def sources():
    development = gate.load(gate.BULK / "development.json")
    rows = {packet["id"]: packet["ciphertext"] for packet in development["packets"]}
    for arm in gate.ARMS:
        yield "timing_" + arm, rows[development["case"]["packet_ids"][arm]]
    first_w5 = next(case for case in gate.load(controls.STATE)["cases"] if case["width"] == 5 and "arms" in case)
    yield "width_5_natural", [replay.encode(text, first_w5["key"])
                              for text in first_w5["arms"]["natural"]["text"]]
    alternatives = gate.load(gate.BULK / "ambiguity_cases.json")
    for case in alternatives[:2]:
        yield case["packet"]["id"], case["packet"]["ciphertext"]


def arithmetic(rows, start):
    signatures = {}
    for width in solver.WIDTHS:
        orders = list(itertools.permutations(range(width)))
        layouts = [[solver.inverse_map(len(row), order) for row in rows] for order in orders]
        for second, second_maps in zip(orders, layouts):
            if process_time() - start >= solver.CPU_LIMIT:
                raise TimeoutError("Arithmetic body-set scan exceeded CPU allowance")
            middle = [bytes(row[i] for i in layout) for row, layout in zip(rows, second_maps)]
            for first, first_maps in zip(orders, layouts):
                mask = 0
                for i, (row, layout) in enumerate(zip(middle, first_maps)):
                    if solver.legal_decode(row, layout) is not None:
                        mask |= 1 << i
                if mask:
                    signatures[width, first, second] = mask
    counts = Counter(signatures.values())
    return signatures, [sum(count for mask, count in counts.items() if mask & subset == subset)
                        for subset in range(1, FULL + 1)]


def prefix_matches(prefix):
    counts = {}
    for rank in prefix:
        symbol = replay.CHART[rank]
        block = replay.RANKS[symbol]
        number = counts.get(symbol, 0)
        if rank != block[number % len(block)]:
            return False
        counts[symbol] = number + 1
    return True


def literal(rows, start):
    legal = [set() for _ in rows]
    for width in solver.WIDTHS:
        orders = list(itertools.permutations(range(width)))
        for index, row in enumerate(rows):
            maps = [replay.offsets(len(row), order) for order in orders]
            row_keys = legal[index]
            for first, first_map in zip(orders, maps):
                if process_time() - start >= solver.CPU_LIMIT:
                    raise TimeoutError("Literal body-set scan exceeded CPU allowance")
                head, *rest = first_map[:12]
                for second, second_map in zip(orders, maps):
                    rank = row[second_map[head]]
                    if rank not in replay.HEADS:
                        continue
                    suffix = (row[second_map[i]] for i in rest)
                    if not prefix_matches(itertools.chain((rank,), suffix)):
                        continue
                    candidate = (width, first, second)
                    if replay.decode_all([row], candidate) is not None:
                        row_keys.add(candidate)
    subsets = {1 << i: keys for i, keys in enumerate(legal)}
    for mask in range(1, FULL + 1):
        if mask not in subsets:
            low = mask & -mask
            subsets[mask] = subsets[low] & subsets[mask ^ low]
    return legal, [len(subsets[mask]) for mask in range(1, FULL + 1)]


def run():
    reports = []
    for label, rows in sources():
        report = {"case": label}
        start = process_time()
        try:
            signatures, count = arithmetic([bytes(row) for row in rows], start)
        except TimeoutError:
            reports.append({**report, "status": "arithmetic_cap"})
            continue
        report["arithmetic_cpu"] = process_time() - start
        start = process_time()
        try:
            literal_sets, checked = literal(rows, start)
        except TimeoutError:
            reports.append({**report, "status": "literal_cap"})
            continue
        report["literal_cpu"] = process_time() - start
        assert count == checked
        for i, body_keys in enumerate(literal_sets):
            assert {key for key, mask in signatures.items() if mask & (1 << i)} == body_keys
        exact = count[-1]
        combinations = [
            list(subset) for size in range(1, len(NAMES) + 1) for subset in itertools.combinations(range(9), size)
            if count[sum(1 << i for i in subset) - 1] == exact
        ]
        minimum = len(combinations[0])
        report.update({
            "status": "complete", "full_packet_keys": exact, "shortest_body_count": minimum,
            "shortest_body_subsets": [[NAMES[i] for i in group] for group in combinations if len(group) == minimum],
            "first_three_survivors": count[6],
            "per_body_survivors": dict(zip(NAMES, map(len, literal_sets))),
            "subsets_checked": FULL, "all_subset_counts_binary_mask_order": count,
        })
        reports.append(report)
        print(label, "all bodies", exact, "minimum", minimum, "first three", count[6], flush=True)
    positives = [row for row in reports if row["case"] not in ("timing_histogram", "timing_euler")]
    nulls = [row for row in reports if row["case"] in ("timing_histogram", "timing_euler")]
    good = sum(row.get("shortest_body_count", 10) <= 3 for row in positives)
    clean = sum(row.get("shortest_body_count", 10) <= 3 and row.get("full_packet_keys") == 0 for row in nulls)
    gate.seal(gate.RESULT / "body_support.json", {
        "utc": gate.now(), "full_menu": solver.MENU, "cpu_seconds_per_route_per_case": solver.CPU_LIMIT,
        "positives_within_three": good, "nulls_within_three": clean, "qualified": good >= 3 and clean == 2,
        "cases": reports,
    })


if __name__ == "__main__":
    run()
