"""Compare seven-cell and six-cell obstructions on the same disclosures."""

from hashlib import sha256
from itertools import combinations
import json
from random import Random
from time import perf_counter

from qualify import ARMS, ORDER, OUT, columns_from_rows, make_tables, multiplier_pool, ratios_at_base


SEED = 20261203176
CASE_COUNT = 256
DOSES = (12, 16, 20, 24, 28, 32)
MODES = ("original", "forward", "reverse")
FIXTURE = tuple(tuple(map(int, row)) for row in ("01234", "10342", "23401", "34120", "42013"))
FIXTURE_SUPPORTS = {
    "forward": ((1, 1), (1, 2), (0, 0), (3, 0), (0, 2), (3, 1)),
    "reverse": ((0, 1), (3, 2), (0, 0), (3, 0), (4, 2), (2, 1)),
}


def chart_draws(rng, letters_count):
    labels = range(ORDER)
    shift = rng.randrange(ORDER)
    axes = {name: rng.sample(labels, ORDER) for name in ("row", "letter", "symbol")}
    letters = sorted(rng.sample(labels, letters_count))
    return shift, axes, letters


def label_paths(columns):
    """Use only the disclosed cells in either chart orientation."""
    for c in sorted(columns):
        ratios = ratios_at_base(columns, c)
        for b, d in combinations(sorted(ratios), 2):
            first, second = columns[b], columns[d]
            cb, cd = ratios[b], ratios[d]
            for start in sorted(first.keys() & second.keys()):
                after_b, after_d = first[start], second[start]
                if after_b not in cd or after_d not in cb:
                    continue
                end_bd, via_b = cd[after_b]
                end_db, via_d = cb[after_d]
                yield ((c, b, d, start, after_b, after_d, via_b, via_d, end_bd, end_db),
                       start in columns[c])


def transpose_partial(columns):
    return {b: {y: x for x, y in move.items()} for b, move in columns.items()}


def packet_report(columns):
    defined, failures = [0, 0, 0], [[], [], []]
    for cert, anchors_original in label_paths(columns):
        defined[1] += 1
        defined[0] += anchors_original
        if cert[-2] != cert[-1]:
            failures[1].append(cert)
            if anchors_original:
                failures[0].append(cert)
    for cert, _ in label_paths(transpose_partial(columns)):
        defined[2] += 1
        if cert[-2] != cert[-1]:
            failures[2].append(cert)
    digest = sha256(json.dumps(failures, separators=(",", ":")).encode())
    return {"defined": defined, "failures": [len(items) for items in failures],
            "first": [items[0] if items else None for items in failures], "digest": digest.hexdigest()}


def test_dropouts():
    count = {}
    for mode, support in FIXTURE_SUPPORTS.items():
        expected = (2, 4) if mode == "forward" else (4, 2)
        checked = 0
        for k in range(len(support) + 1):
            for subset in combinations(support, k):
                masks = {b: {r for r, letter in subset if b == letter} for b in range(3)}
                columns = columns_from_rows(FIXTURE, masks)
                if mode == "reverse":
                    columns = transpose_partial(columns)
                target = [cert[-2:] for cert, _ in label_paths(columns) if cert[:4] == (0, 1, 2, 1)]
                assert target == ([expected] if k == len(support) else [])
                checked += 1
        count[mode] = checked
    return count


def summarize(cases):
    summary = {}
    for arm in ARMS:
        summary[arm] = {}
        for k in DOSES:
            packets = [case["arms"][arm][k] for case in cases]
            by_mode = [[packet["failures"][m] for packet in packets] for m in range(len(MODES))]
            hits = [sum(map(bool, failures)) for failures in by_mode]
            union = sum(bool(a or b) for a, b in zip(by_mode[1], by_mode[2]))
            overlap = sum(bool(a and b) for a, b in zip(by_mode[1], by_mode[2]))
            summary[arm][k] = {
                "cases": dict(zip(MODES + ("union", "both_six"), hits + [union, overlap])),
                "defined_counts": [sum(packet["defined"][m] for packet in packets) for m in range(len(MODES))],
                "failure_counts": [sum(failures) for failures in by_mode],
            }
    return summary


def main():
    start = perf_counter()
    dropouts = test_dropouts()
    main_receipt = json.loads((OUT / "qualification.json").read_text(encoding="utf-8"))
    prior = {tuple(case["multipliers"]) for case in main_receipt["cases"]}
    squares, _, eligible = multiplier_pool()
    fresh = [pair for pair in eligible if pair not in prior]
    rng = Random(SEED)
    cases = []
    for q, n in rng.sample(fresh, CASE_COUNT):
        shift, axes, letters = chart_draws(rng, 6)
        permutations = {b: rng.sample(range(ORDER), ORDER) for b in letters}
        tables = make_tables(q, n, shift, axes, ORDER, squares)
        masks = {k: {b: permutations[b][:k] for b in letters} for k in DOSES}
        case = {
            "multipliers": (q, n),
            "input_sha256": sha256(json.dumps([shift, axes, letters, permutations]).encode()).hexdigest(),
            "arms": {
                arm: {k: packet_report(columns_from_rows(table, masks[k])) for k in DOSES}
                for arm, table in tables.items()
            },
        }
        cases.append(case)
    summary = summarize(cases)
    counts24 = summary["parker"][24]["cases"]
    no_false = all(summary[arm][k]["cases"]["union"] == 0 for arm in ("cyclic", "affine") for k in DOSES)
    result = {
        "seed": SEED, "doses": DOSES, "case_count": CASE_COUNT, "cases": cases, "summary": summary,
        "fixture_support_subsets": dropouts,
        "qualified_at_24": no_false and counts24["union"] >= 230 and counts24["union"] - counts24["original"] >= 26,
        "at_least_205_at_20": summary["parker"][20]["cases"]["union"] >= 205,
        "seconds": perf_counter() - start,
    }
    data = json.dumps(result, separators=(",", ":")) + "\n"
    assert len(data.encode()) < 2 ** 20
    (OUT / "six_cell.json").write_text(data, encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()
