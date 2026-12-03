"""Generate and screen W038's synthetic matched pairs. No corpus inputs."""

from collections import Counter
from itertools import combinations, permutations, product
import json
from math import prod
from pathlib import Path
from random import Random
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from isomorph_sigma_deck_moves_20261024 import complete, cycles


P = 83
SEED = 20261203038
DOSES = (24, 48, P)
ARMS = ("cyclic", "parker")
W013_PAIRS = {(39, 62), (37, 78), (43, 46), (34, 32), (70, 30), (70, 49), (20, 47), (65, 41)}
RECEIPT = ROOT / "results/work/W038/qualification.json"


def scan_pair(left, right, order):
    shared = sorted(left.keys() & right.keys())
    ratio = {right[x]: left[x] for x in shared}
    # Completion supplies a permutation for the repository's cycle routine.
    # An observed cycle uses only edges present before completion.
    closed = [cycle for cycle in cycles(complete(ratio, order))
              if all(vertex in ratio for vertex in cycle)]
    rectangles = [(x, y) for x, y in combinations(shared, 2)
                  if left[x] != right[x] and left[x] == right[y] and right[x] == left[y]]
    return {"common_rows": len(shared), "closed_cycles": closed, "intercalates": rectangles}


def check_latin(table):
    order = len(table)
    labels = set(range(order))
    assert all(len(row) == order and set(row) == labels for row in table)
    assert all(set(column) == labels for column in zip(*table))


def tiny_audit():
    charts = list(permutations(range(3)))
    subsets = [tuple(x for x in range(3) if mask & (1 << x)) for mask in range(8)]
    pair_checks = full_cycles = 0
    distinct_squares = set()
    for row, letter, symbol in product(charts, repeat=3):
        table = tuple(tuple(symbol[(x + b) % 3] for b in letter) for x in row)
        distinct_squares.add(table)
        partial = [[{x: table[x][b] for x in states} for states in subsets] for b in range(3)]
        for indices in product(range(8), repeat=3):
            for b, c in combinations(range(3), 2):
                result = scan_pair(partial[b][indices[b]], partial[c][indices[c]], 3)
                expect_full = indices[b] == indices[c] == 7
                assert [len(cycle) for cycle in result["closed_cycles"]] == ([3] if expect_full else [])
                assert not result["intercalates"]
                full_cycles += expect_full
                pair_checks += 1

    table = [tuple(map(int, row)) for row in ("01234", "10342", "23401", "34120", "42013")]
    check_latin(table)
    dropout_checks = 0
    for states, outputs, rectangles in [((0, 1), [0, 1], [(0, 1)]),
                                        ((2, 3, 4), [2, 4, 3], [])]:
        left, right = [{x: table[x][b] for x in states} for b in (0, 1)]
        full = scan_pair(left, right, 5)
        assert full["closed_cycles"] == [outputs] and full["intercalates"] == rectangles
        for x in states:
            for column in (left, right):
                saved = column.pop(x)
                dropped = scan_pair(left, right, 5)
                assert not dropped["closed_cycles"] and not dropped["intercalates"]
                column[x] = saved
                dropout_checks += 1

    return {"charts": len(charts) ** 3, "distinct_squares": len(distinct_squares),
            "masks_per_chart": len(subsets) ** 3, "pair_checks": pair_checks,
            "full_cycles": full_cycles, "proper_cycles": 0, "intercalates": 0,
            "order_5_witnesses": 2, "order_5_single_cell_dropouts": dropout_checks}


def screen(table, masks, letters):
    reports = {}
    for dose in DOSES:
        columns = {b: {x: table[x][b] for x in masks[b][dose]} for b in letters}
        reports[dose] = [{"letters": (b, c), **scan_pair(columns[b], columns[c], P)}
                         for b, c in combinations(letters, 2)]
    return reports


def matched_cases():
    rng = Random(SEED)
    labels = range(P)
    squares = {x * x % P for x in range(1, P)}
    pairs = [(a, b) for a, b in product(range(2, P), repeat=2)
             if a != b and a * b % P in squares and (a - 1) * (b - 1) % P in squares]
    eligible = [pair for pair in pairs if pair not in W013_PAIRS]
    reports = []
    for a_q, a_n in rng.sample(eligible, 8):
        shift = rng.randrange(P)
        row, letter, symbol = [rng.sample(labels, P) for _ in range(3)]
        letters = sorted(rng.sample(labels, 6))
        masks = {b: {k: sorted(rng.sample(labels, k)) for k in DOSES[:-1]} for b in letters}
        theta = [(shift + (a_q if d in squares else a_n) * d) % P for d in labels]
        assert len(set(theta)) == len({(y - d) % P for d, y in enumerate(theta)}) == P
        cyclic = [[symbol[(x + b) % P] for b in letter] for x in row]
        parker = [[symbol[(x + theta[(b - x) % P]) % P] for b in letter] for x in row]
        check_latin(cyclic)
        check_latin(parker)
        full_masks = {b: {**masks[b], P: labels} for b in letters}
        reports.append({"multipliers": (a_q, a_n), "shift": shift,
                        "axes": {"row": row, "letter": letter, "symbol": symbol},
                        "letters": letters, "sampled_rows": masks,
                        "arms": {arm: screen(table, full_masks, letters)
                                 for arm, table in zip(ARMS, (cyclic, parker))}})
    return len(pairs), len(eligible), reports


def proper_lengths(pairs):
    return Counter(len(cycle) for pair in pairs for cycle in pair["closed_cycles"] if len(cycle) < P)


def expected_cycles(lengths, dose):
    return sum(count * prod((dose - i) / (P - i) for i in range(length)) ** 2
               for length, count in lengths.items() if length <= dose)


def summarize(reports):
    summary = {}
    for arm in ARMS:
        summary[arm] = {}
        for dose in DOSES:
            packets = [case["arms"][arm][dose] for case in reports]
            lengths = [proper_lengths(packet) for packet in packets]
            counts = [sum(counts.values()) for counts in lengths]
            rectangles = [sum(len(pair["intercalates"]) for pair in packet) for packet in packets]
            overlaps = [pair["common_rows"] for packet in packets for pair in packet]
            expected = [expected_cycles(proper_lengths(case["arms"][arm][P]), dose) for case in reports]
            summary[arm][dose] = {"proper_cycles_per_case": counts,
                                  "intercalates_per_case": rectangles,
                                  "cases_with_either": sum(bool(a or b) for a, b in zip(counts, rectangles)),
                                  "cases_with_intercalate": sum(bool(n) for n in rectangles),
                                  "proper_cycle_lengths": dict(sorted(sum(lengths, Counter()).items())),
                                  "common_rows_min_max_mean": [min(overlaps), max(overlaps),
                                                               sum(overlaps) / len(overlaps)],
                                  "expected_proper_cycles_per_case": expected}
    return summary


def main():
    start = perf_counter()
    tiny = tiny_audit()
    after_tiny = perf_counter()
    pair_count, fresh_pair_count, cases = matched_cases()
    summary = summarize(cases)
    end = perf_counter()
    receipt = {"field": P, "seed": SEED, "doses": DOSES, "eligible_multiplier_pairs": pair_count,
               "eligible_fresh_multiplier_pairs": fresh_pair_count, "tiny_audit": tiny,
               "cases": cases, "summary": summary,
               "seconds": {"tiny": after_tiny - start, "main": end - after_tiny, "total": end - start}}
    data = json.dumps(receipt, separators=(",", ":")) + "\n"
    assert len(data.encode("utf-8")) < 1024 ** 2
    RECEIPT.write_text(data, encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("tiny_audit", "summary", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
