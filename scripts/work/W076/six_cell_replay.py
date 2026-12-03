"""Verify the paired dose study by testing complete six-cell supports."""

from hashlib import sha256
from itertools import combinations
import json
from random import Random
from time import perf_counter

from replay import ARMS, EXCLUDED, OUT, rebuild, square_class


def full_supports(table, letters, bits, reverse):
    p = len(table)
    columns = {b: tuple(row[b] for row in table) for b in letters}
    inverses = {b: tuple(sorted(range(p), key=columns[b].__getitem__)) for b in letters}
    moves, inv = (inverses, columns) if reverse else (columns, inverses)
    for c in letters:
        base_inverse = inv[c]
        c_bits = bits[c]
        for b, d in combinations([letter for letter in letters if letter != c], 2):
            left, right = moves[b], moves[d]
            b_bits, d_bits = bits[b], bits[d]
            for start in range(p):
                first, second = left[start], right[start]
                via_b, via_d = base_inverse[first], base_inverse[second]
                end_bd, end_db = right[via_b], left[via_d]
                if reverse:
                    support = c_bits[first] | c_bits[second] | b_bits[first] | b_bits[end_db] | +                              d_bits[second] | d_bits[end_bd]
                    anchor = 0
                else:
                    support = c_bits[via_b] | c_bits[via_d] | b_bits[start] | b_bits[via_d] | +                              d_bits[start] | d_bits[via_b]
                    anchor = c_bits[start]
                yield ((c, b, d, start, first, second, via_b, via_d, end_bd, end_db), support, anchor)


def evaluate_disclosures(table, letters, bits, disclosures):
    defined = [[0, 0, 0] for _ in disclosures]
    fails = [[[], [], []] for _ in disclosures]
    full_fails = [0, 0]
    for reverse in (False, True):
        index = 2 if reverse else 1
        for rec, support, anchor in full_supports(table, letters, bits, reverse):
            failed = rec[-2] != rec[-1]
            full_fails[int(reverse)] += failed
            for j in range(len(disclosures) - 1, -1, -1):
                observed = disclosures[j]
                if support & observed != support:
                    break
                defined[j][index] += 1
                anchored = bool(anchor & observed)
                defined[j][0] += anchored
                if failed:
                    fails[j][index].append(rec)
                    if anchored:
                        fails[j][0].append(rec)
    result = []
    for counts, findings in zip(defined, fails):
        digest = sha256(json.dumps(findings, separators=(",", ":")).encode()).hexdigest()
        result.append({"defined": counts, "failures": [len(records) for records in findings],
                       "first": [list(records[0]) if records else None for records in findings],
                       "digest": digest})
    return result, full_fails


def encode_bits(letters, order):
    return {b: tuple(1 << (i * order + r) for r in range(order)) for i, b in enumerate(letters)}


def verify_dropouts():
    fixture = [[int(v) for v in row] for row in ("01234", "10342", "23401", "34120", "42013")]
    bits = encode_bits(range(3), 5)
    sizes = {}
    for reverse, key in ((False, "forward"), (True, "reverse")):
        rec, support, anchor = next(entry for entry in full_supports(fixture, range(3), bits, reverse)
                                    if entry[0][:4] == (0, 1, 2, 1))
        required = tuple(1 << i for i in range(15) if (1 << i) & support)
        assert len(required) == 6 and anchor & support == 0
        assert rec[-2:] == ((4, 2) if reverse else (2, 4))
        admitted, masks = 0, 0
        for size in range(len(required) + 1):
            for subset in combinations(required, size):
                admitted += (sum(subset) & support == support)
                masks += 1
        assert admitted == 1
        sizes[key] = masks
    return sizes


def main():
    start = perf_counter()
    data = (OUT / "six_cell.json").read_bytes()
    receipt = json.loads(data)
    assert (receipt["seed"], receipt["case_count"], receipt["doses"]) == (
        20261203176, 256, [12, 16, 20, 24, 28, 32])
    assert receipt["fixture_support_subsets"] == verify_dropouts()
    main_receipt = json.loads((OUT / "qualification.json").read_text(encoding="utf-8"))
    prior = EXCLUDED | {tuple(case["multipliers"]) for case in main_receipt["cases"]}
    p, doses = 83, receipt["doses"]
    eligible = [(q, n) for q in range(2, p) for n in range(2, p)
                if q != n and square_class(q, p) == square_class(n, p)
                and square_class(q - 1, p) == square_class(n - 1, p) and (q, n) not in prior]
    rng = Random(receipt["seed"])
    assert len(receipt["cases"]) == receipt["case_count"]
    summary = {arm: {str(k): {"cases": dict.fromkeys(("original", "forward", "reverse", "union", "both_six"), 0),
                              "defined_counts": [0, 0, 0], "failure_counts": [0, 0, 0]} for k in doses}
               for arm in ARMS}
    full_failures = {arm: [] for arm in ARMS}
    for case, (q, n) in zip(receipt["cases"], rng.sample(eligible, receipt["case_count"])):
        assert case["multipliers"] == [q, n]
        shift = rng.randrange(p)
        axes = dict(zip(("row", "letter", "symbol"), [rng.sample(range(p), p) for _ in range(3)]))
        letters = sorted(rng.sample(range(p), 6))
        perms = {b: rng.sample(range(p), p) for b in letters}
        assert case["input_sha256"] == sha256(json.dumps([shift, axes, letters, perms]).encode()).hexdigest()
        bits = encode_bits(letters, p)
        masks = [sum(bits[b][r] for b in letters for r in perms[b][:k]) for k in doses]
        tables = rebuild({"axes": axes, "shift": shift, "multipliers": (q, n)}, p)
        for arm, table in tables.items():
            verified, full_fails = evaluate_disclosures(table, letters, bits, masks)
            full_failures[arm].append(full_fails)
            for k, item in zip(doses, verified):
                assert item == case["arms"][arm][str(k)]
                row = summary[arm][str(k)]
                for values, key in ((item["defined"], "defined_counts"), (item["failures"], "failure_counts")):
                    for j, value in enumerate(values):
                        row[key][j] += value
                original, forward, reverse = map(bool, item["failures"])
                for key, hit in zip(row["cases"], (original, forward, reverse, forward or reverse, forward and reverse)):
                    row["cases"][key] += hit
    assert summary == receipt["summary"]
    assert all(lo > 0 and lo == hi for lo, hi in full_failures["parker"])
    assert all(lo == hi == 0 for arm in ("cyclic", "affine") for lo, hi in full_failures[arm])
    attempts_per_orientation = 6 * 10 * p
    verification = {
        "sha256": sha256(data).hexdigest(),
        "replayed_packets": receipt["case_count"] * len(doses) * len(ARMS),
        "complete_supports_replayed": receipt["case_count"] * len(ARMS) * attempts_per_orientation * 2,
        "complete_parker_failure_range_per_orientation": [min(f for f, _ in full_failures["parker"]),
                                                         max(f for f, _ in full_failures["parker"])],
        "seconds": perf_counter() - start,
    }
    out = json.dumps(verification, indent=2) + "\n"
    (OUT / "six_cell_replay.json").write_text(out, encoding="utf-8")
    print(out, end="")


if __name__ == "__main__":
    main()
