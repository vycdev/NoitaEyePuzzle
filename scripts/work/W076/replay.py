"""Rebuild W076 plants and replay the certificates by their seven cells."""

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
from work.W038.verify import first_nonassociative_triple, full_orbits


OUT = ROOT / "results/work/W076"
ARMS = ("cyclic", "parker", "affine")
EXCLUDED = {
    (39, 62), (37, 78), (43, 46), (34, 32), (70, 30), (70, 49), (20, 47), (65, 41),
    (52, 50), (31, 69), (67, 53), (27, 65), (45, 13), (76, 34), (56, 14), (71, 22),
}


def square_class(value, p):
    return pow(value, (p - 1) // 2, p) == 1


def verify_draws(cases, p, seed):
    eligible = [(q, n) for q in range(2, p) for n in range(2, p)
                if q != n and square_class(q, p) == square_class(n, p)
                and square_class(q - 1, p) == square_class(n - 1, p)]
    assert EXCLUDED <= set(eligible)
    fresh = [pair for pair in eligible if pair not in EXCLUDED]
    rng = Random(seed)
    labels = range(p)
    assert len(cases) == 8
    for case, pair in zip(cases, rng.sample(fresh, 8)):
        assert case["multipliers"] == list(pair)
        assert case["shift"] == rng.randrange(p)
        for axis in ("row", "letter", "symbol"):
            assert case["axes"][axis] == rng.sample(labels, p)
        assert case["letters"] == sorted(rng.sample(labels, 6))
        assert set(case["sampled_rows"]) == {str(b) for b in case["letters"]}
        for b in case["letters"]:
            masks = case["sampled_rows"][str(b)]
            assert set(masks) == {"24", "48"}
            for dose in (24, 48):
                assert masks[str(dose)] == sorted(rng.sample(labels, dose))
    return len(eligible), len(fresh)


def rebuild(case, p):
    labels = range(p)
    axes = case["axes"]
    q, n = case["multipliers"]
    row_chart = [axes["row"].index(x) for x in labels]
    letter_chart = [axes["letter"].index(b) for b in labels]
    tables = {arm: [[-1] * p for _ in labels] for arm in ARMS}
    for x, b in product(labels, repeat=2):
        diff = (b - x) % p
        slope = q if square_class(diff, p) else n
        values = (b + x, b + case["shift"] + (slope - 1) * diff,
                  b + case["shift"] + (q - 1) * diff)
        r, c = row_chart[x], letter_chart[b]
        for arm, value in zip(ARMS, values):
            tables[arm][r][c] = axes["symbol"][value % p]
    for table in tables.values():
        assert all(sorted(row) == list(labels) for row in table)
        assert all(sorted(column) == list(labels) for column in zip(*table))
    return tables


def replay_one(table, inverse, masks, c, b, d, start_row):
    to_b, to_d = table[start_row][b], table[start_row][d]
    r_b, r_d = inverse[to_b], inverse[to_d]
    support = ((start_row, c), (r_b, c), (r_d, c),
               (start_row, b), (r_d, b), (start_row, d), (r_b, d))
    assert len(set(support)) == 7
    if not all(r in masks[letter] for r, letter in support):
        return None
    path_b_d, path_d_b = table[r_b][d], table[r_d][b]
    return (c, b, d, table[start_row][c], start_row, r_b, r_d, to_b, to_d, path_b_d, path_d_b)


def replay_packet(table, masks):
    columns = dict((b, [row[b] for row in table]) for b in masks)
    defined, certificates = 0, []
    for c, base in columns.items():
        inverse = {output: r for r, output in enumerate(base)}
        for b, d in combinations(sorted(columns.keys() - {c}), 2):
            for r in range(len(table)):
                certificate = replay_one(table, inverse, masks, c, b, d, r)
                if certificate is None:
                    continue
                defined += 1
                if certificate[-2] != certificate[-1]:
                    certificates.append(certificate)
    certificates.sort()
    data = "".join(json.dumps(item, separators=(",", ":")) + "\n" for item in certificates)
    proper_cycles = 0
    for b, c in combinations(columns, 2):
        inverse = {output: r for r, output in enumerate(columns[c])}
        shared = masks[b] & masks[c]
        for orbit, rows in full_orbits(columns[b], columns[c], inverse):
            proper_cycles += len(orbit) < len(table) and rows <= shared
    return {"defined": defined, "failures": len(certificates), "digest": sha256(data.encode()).hexdigest(),
            "first": list(certificates[0]) if certificates else None, "proper_cycles": proper_cycles}


def verify_tiny(tiny):
    fixture = [[int(v) for v in row] for row in ("01234", "10342", "23401", "34120", "42013")]
    cells = ((1, 0), (0, 0), (3, 0), (1, 1), (3, 1), (1, 2), (0, 2))
    subsets = 0
    for k in range(len(cells) + 1):
        for selection in combinations(cells, k):
            masks = {b: {r for r, letter in selection if letter == b} for b in range(3)}
            result = replay_one(fixture, tuple(range(5)), masks, 0, 1, 2, 1)
            assert (None if result is None else result[-2:]) == ((2, 4) if k == 7 else None)
            subsets += 1
    charts = list(permutations(range(3)))
    complete_checks = 0
    for row, letter, symbol in product(charts, repeat=3):
        table = [[symbol[(b + x) % 3] for b in letter] for x in row]
        masks = {b: set(range(3)) for b in range(3)}
        for c in range(3):
            b, d = sorted({0, 1, 2} - {c})
            inverse = {line[c]: r for r, line in enumerate(table)}
            for r, field_state in enumerate(row):
                rec = replay_one(table, inverse, masks, c, b, d, r)
                end = symbol[(field_state + letter[b] + letter[d] - letter[c]) % 3]
                assert rec[-2:] == (end, end)
                complete_checks += 1
    # Each complete square forces all three base rows and two rows at each
    # target. Exactly four of the 512 masks include those seven cells.
    expected = {"full_ratio_identities": complete_checks * 2, "order_3_packets": len(charts) ** 3 * 512,
                "order_3_defined": complete_checks * 4, "order_5_support_subsets": subsets}
    assert tiny == expected


def main():
    start = perf_counter()
    raw = (OUT / "qualification.json").read_bytes()
    receipt = json.loads(raw)
    p, seed, doses = receipt["order"], receipt["seed"], receipt["doses"]
    assert (p, seed, doses) == (83, 20261203076, [24, 48, 83])
    assert verify_draws(receipt["cases"], p, seed) == (receipt["legal_multiplier_count"],
                                                      receipt["fresh_multiplier_count"])
    verify_tiny(receipt["tiny"])
    summary = {arm: {str(k): {key: [] for key in ("defined", "failures", "proper_cycles")} for k in doses}
               for arm in ARMS}
    classification = []
    for case in receipt["cases"]:
        tables = rebuild(case, p)
        witnesses = {arm: first_nonassociative_triple(table) for arm, table in tables.items()}
        assert witnesses["cyclic"] is None and witnesses["affine"] is None and witnesses["parker"] is not None
        classification.append(witnesses)
        for k in doses:
            masks = {b: set(case["sampled_rows"][str(b)][str(k)]) if k < p else set(range(p))
                     for b in case["letters"]}
            for arm, table in tables.items():
                observed = replay_packet(table, masks)
                assert observed == case["arms"][arm][str(k)]
                for key in summary[arm][str(k)]:
                    summary[arm][str(k)][key].append(observed[key])
    assert summary == receipt["summary"]
    assert all(receipt["per_square_visibility"][str(k)] == (comb(k, 3) / comb(p, 3)) *
               (comb(k, 2) / comb(p, 2)) ** 2 for k in doses)
    hits = {arm: {k: sum(map(bool, row["failures"])) for k, row in rows.items()}
            for arm, rows in summary.items()}
    verdict = "TOOL" if hits["parker"]["48"] >= 6 and all(not any(hits[arm].values())
                                                         for arm in ("cyclic", "affine")) else "UNCLEAR"
    record = {
        "qualification_sha256": sha256(raw).hexdigest(),
        "classification": classification,
        "hit_cases": hits,
        "packets": 8 * len(doses) * len(ARMS),
        "seven_cell_checks_attempted": 8 * len(doses) * len(ARMS) * 6 * comb(5, 2) * p,
        "defined_checks_replayed": sum(sum(row["defined"]) for rows in summary.values() for row in rows.values()),
        "certificates_replayed": sum(sum(row["failures"]) for rows in summary.values() for row in rows.values()),
        "verdict": verdict,
        "seconds": perf_counter() - start,
    }
    data = json.dumps(record, indent=2) + "\n"
    (OUT / "replay.json").write_text(data, encoding="utf-8")
    print(data, end="")


if __name__ == "__main__":
    main()
