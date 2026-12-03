"""Screen supplied Latin cells for noncommuting common-base move ratios."""

from hashlib import sha256
from itertools import combinations, permutations, product
import json
from math import comb
from pathlib import Path
from random import Random
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from work.W038.qualify import W013_PAIRS, check_latin, proper_lengths, scan_pair


ORDER = 83
SEED = 20261203076
DOSES = (24, 48, ORDER)
ARMS = ("cyclic", "parker", "affine")
W038_PAIRS = {(52, 50), (31, 69), (67, 53), (27, 65), (45, 13), (76, 34), (56, 14), (71, 22)}
OUT = ROOT / "results/work/W076"


def chart_table(row, letter, symbol, law):
    return [[symbol[law(x, b)] for b in letter] for x in row]


def make_tables(q, n, shift, axes, order, squares):
    row, letter, symbol = (axes[name] for name in ("row", "letter", "symbol"))
    theta = [(shift + (q if d in squares else n) * d) % order for d in range(order)]
    theta_affine = [(shift + q * d) % order for d in range(order)]
    for theta_column in (theta, theta_affine):
        assert len(set(theta_column)) == order
        assert len({(value - d) % order for d, value in enumerate(theta_column)}) == order
    tables = {
        "cyclic": chart_table(row, letter, symbol, lambda x, b: (x + b) % order),
        "parker": chart_table(row, letter, symbol, lambda x, b: (x + theta[(b - x) % order]) % order),
        "affine": chart_table(row, letter, symbol, lambda x, b: (x + theta_affine[(b - x) % order]) % order),
    }
    for table in tables.values():
        check_latin(table)
    return tables


def ratios_at_base(columns, base):
    return {
        b: {columns[base][r]: (column[r], r) for r in columns[base].keys() & column.keys()}
        for b, column in columns.items() if b != base
    }


def square_at(first, second, y):
    if y not in first or y not in second:
        return None
    after_first, start_row = first[y]
    after_second, _ = second[y]
    if after_first not in second or after_second not in first:
        return None
    first_then_second, row_after_first = second[after_first]
    second_then_first, row_after_second = first[after_second]
    return (y, start_row, row_after_first, row_after_second,
            after_first, after_second, first_then_second, second_then_first)


def scan_square_packet(columns):
    defined = failures = 0
    digest = sha256()
    first_certificate = None
    for c in sorted(columns):
        ratios = ratios_at_base(columns, c)
        for b, d in combinations(sorted(ratios), 2):
            first, second = ratios[b], ratios[d]
            for y in sorted(first.keys() & second.keys()):
                square = square_at(first, second, y)
                if square is None:
                    continue
                defined += 1
                if square[-2] != square[-1]:
                    certificate = (c, b, d, *square)
                    if first_certificate is None:
                        first_certificate = certificate
                    failures += 1
                    digest.update((json.dumps(certificate, separators=(",", ":")) + "\n").encode())
    return {"defined": defined, "failures": failures, "digest": digest.hexdigest(),
            "first": first_certificate}


def columns_from_rows(table, masks):
    return {b: {r: table[r][b] for r in rows} for b, rows in masks.items()}


def check_tiny():
    axis_permutations = list(permutations(range(3)))
    subsets = [{r for r in range(3) if mask & (1 << r)} for mask in range(8)]
    full_identities = defined = packets = 0
    for row, letter, symbol in product(axis_permutations, repeat=3):
        table = chart_table(row, letter, symbol, lambda x, b: (x + b) % 3)
        columns = columns_from_rows(table, {b: range(3) for b in range(3)})
        for c in range(3):
            ratios = ratios_at_base(columns, c)
            for b, ratio in ratios.items():
                for v, source in enumerate(symbol):
                    target = symbol[(v + letter[b] - letter[c]) % 3]
                    assert ratio[source][0] == target
                    full_identities += 1
        issue = scan_square_packet(columns)
        assert issue["defined"] == 9 and issue["failures"] == 0
        for masks in product(subsets, repeat=3):
            result = scan_square_packet(columns_from_rows(table, dict(enumerate(masks))))
            assert result["failures"] == 0
            defined += result["defined"]
            packets += 1

    fixture = [tuple(map(int, row)) for row in ("01234", "10342", "23401", "34120", "42013")]
    check_latin(fixture)
    support = ((0, 0), (1, 0), (3, 0), (1, 1), (3, 1), (0, 2), (1, 2))
    for mask in range(1 << len(support)):
        rows = {b: [] for b in range(3)}
        for index, (r, b) in enumerate(support):
            if mask & (1 << index):
                rows[b].append(r)
        ratios = ratios_at_base(columns_from_rows(fixture, rows), 0)
        square = square_at(ratios[1], ratios[2], 1)
        assert square == ((1, 1, 0, 3, 0, 3, 2, 4) if mask == 127 else None)
    return {"full_ratio_identities": full_identities, "order_3_packets": packets,
            "order_3_defined": defined, "order_5_support_subsets": 1 << len(support)}


def multiplier_pool():
    squares = {x * x % ORDER for x in range(1, ORDER)}
    legal = [(q, n) for q, n in product(range(2, ORDER), repeat=2)
             if q != n and q * n % ORDER in squares and (q - 1) * (n - 1) % ORDER in squares]
    return squares, legal, [pair for pair in legal if pair not in W013_PAIRS | W038_PAIRS]


def fixed_cases(fresh):
    rng = Random(SEED)
    labels = range(ORDER)
    for q, n in rng.sample(fresh, 8):
        shift = rng.randrange(ORDER)
        axes = {name: rng.sample(labels, ORDER) for name in ("row", "letter", "symbol")}
        letters = sorted(rng.sample(labels, 6))
        rows = {b: {k: sorted(rng.sample(labels, k)) for k in DOSES[:-1]} for b in letters}
        yield {"multipliers": (q, n), "shift": shift, "axes": axes,
               "letters": letters, "sampled_rows": rows}


def both_screens(table, masks):
    columns = columns_from_rows(table, masks)
    result = scan_square_packet(columns)
    pair_reports = [scan_pair(columns[b], columns[c], len(table)) for b, c in combinations(columns, 2)]
    result["proper_cycles"] = sum(proper_lengths(pair_reports).values())
    return result


def main():
    start = perf_counter()
    tiny = check_tiny()
    after_tiny = perf_counter()
    squares, legal, fresh = multiplier_pool()
    cases = []
    for case in fixed_cases(fresh):
        ac, an = case["multipliers"]
        tables = make_tables(ac, an, case["shift"], case["axes"], ORDER, squares)
        case["arms"] = {}
        for arm, table in tables.items():
            case["arms"][arm] = {
                dose: both_screens(
                    table, {b: case["sampled_rows"][b][dose] if dose < ORDER else range(ORDER)
                            for b in case["letters"]})
                for dose in DOSES
            }
        cases.append(case)
    summary = {
        arm: {dose: {key: [case["arms"][arm][dose][key] for case in cases]
                     for key in ("defined", "failures", "proper_cycles")}
              for dose in DOSES}
        for arm in ARMS
    }
    visibility = {dose: (comb(dose, 3) / comb(ORDER, 3)) * (comb(dose, 2) / comb(ORDER, 2)) ** 2
                  for dose in DOSES}
    result = {"order": ORDER, "seed": SEED, "doses": DOSES, "legal_multiplier_count": len(legal),
              "fresh_multiplier_count": len(fresh), "tiny": tiny, "cases": cases, "summary": summary,
              "per_square_visibility": visibility,
              "seconds": {"tiny": after_tiny - start, "main": perf_counter() - after_tiny}}
    data = json.dumps(result, separators=(",", ":")) + "\n"
    assert len(data.encode()) < 2 ** 20
    (OUT / "qualification.json").write_text(data, encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("tiny", "summary", "per_square_visibility", "seconds")}))


if __name__ == "__main__":
    main()
