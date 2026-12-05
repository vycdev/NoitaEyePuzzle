"""Exhaustive F3/F5 whole-column and physical deck controls, with no Eye I/O."""

from itertools import combinations, permutations, product
import json

from repair_audit import Independent, lower_audit
from model import Columns, RESULTS, finish, projection


def physical_trace(row, reset):
    deck, shifts = tuple(reset), []
    for glyph in row:
        for shift in range(len(deck)):
            rotated = deck[shift:] + deck[:shift]
            if rotated[0] == glyph:
                deck = rotated
                shifts.append(shift)
                break
        else:
            raise AssertionError(glyph)
    return tuple(shifts)


def oracle(columns, kept, traces):
    count = 0
    for shifts in product(*traces):
        if all(len({shifts[p][t - 1] for p, t in columns[column]}) == 1 for column in kept):
            count += 1
    return count


def reject(operation):
    try:
        operation()
    except AssertionError:
        return
    raise AssertionError("corruption accepted")


def qualify(prime, rows, columns, anchors, expected, linear_expected):
    menu = Columns(rows, columns, anchors)
    independent = Independent(rows, columns, anchors)
    traces = [tuple(physical_trace(row, reset) for reset in permutations(range(prime))) for row in rows]
    outcomes = []
    cuts = []
    corrupted_proof = corrupted_witness = False
    for size in range(len(menu.removable) + 1):
        for removed in combinations(sorted(menu.removable), size):
            kept = set(columns) - set(removed)
            count = oracle(columns, kept, traces)
            words, forms, proof = projection(menu, kept, prime, float("inf"))
            assert words == tuple(tuple(independent.labels(kept)[p, t]
                                        for t in range(1, len(row) + 1))
                                  for p, row in enumerate(rows))
            if proof is not None:
                support = menu.dependencies(proof, words, kept)
                entry = {"modulus": prime, "support": support, "proof": proof}
                independent.proof(entry)
                cuts.append(entry)
                if not corrupted_proof:
                    first, *rest = proof["terms"]
                    bad = {**proof, "terms": [[*first[:2], first[2] + 1], *rest]}
                    reject(lambda: independent.proof({**entry, "proof": bad}))
                    corrupted_proof = True
                status = "COLLISION"
            else:
                witness, report = finish(menu, kept, forms, prime, None, 0, 3, 378)
                status = report["status"]
                assert status in ("FEASIBLE", "EXHAUSTED"), report
                if status == "EXHAUSTED":
                    capped, cap_report = finish(menu, kept, forms, prime, None, 0, 0, 378)
                    assert capped is None and cap_report["status"] == "UNKNOWN", cap_report
                else:
                    selected = {"deletions": removed, "witness": witness}
                    independent.witness(selected)
                    if not corrupted_witness:
                        decks = list(witness["reset_decks"])
                        decks[0] = (decks[0][1], decks[0][0], *decks[0][2:])
                        reject(lambda: independent.witness(
                            {**selected, "witness": {**witness, "reset_decks": decks}}))
                        corrupted_witness = True
            assert bool(count) == (status == "FEASIBLE"), (removed, count, status)
            outcomes.append({"deletions": removed, "physical_assignments": count, "status": status})
    assert min(len(row["deletions"]) for row in outcomes if row["physical_assignments"]) == expected
    assert min(len(row["deletions"]) for row in outcomes if row["status"] != "COLLISION") == linear_expected
    for size in range(len(menu.removable) + 1):
        possible, _ = lower_audit(cuts, size)
        assert possible == (size >= linear_expected)
    return {"prime": prime, "decks_per_mask": len(traces[0]) ** len(rows), "masks": outcomes,
            "linear_minimum": linear_expected, "physical_minimum": expected,
            "corrupt_proof_rejected": corrupted_proof, "corrupt_witness_rejected": corrupted_witness}


def main():
    report = {}
    for prime in (3, 5):
        row = tuple(glyph for label in range(1, prime) for glyph in (0, label))
        columns = {
            0: ((0, 2), (0, 4)),
            1: ((0, 2), (0, 4)),
            2: ((0, 2), (1, 2)),
            3: ((0, 3), (1, 3)),
        }
        report[f"paired_F{prime}"] = qualify(prime, (row, row), columns, {3}, 2, 2)
    rectangle = (0, 1, 3, 0, 2, 3, 0, 3, 4)
    rectangle_columns = {0: ((0, 2), (0, 6)), 1: ((0, 3), (0, 5)), 2: ((0, 8), (0, 9))}
    report["nonlinear_F5"] = qualify(5, (rectangle,), rectangle_columns, {0, 1}, 1, 0)
    (RESULTS / "controls.json").write_text(json.dumps(report, indent=2) + "\n")
    print({name: (len(data["masks"]), data["decks_per_mask"], data["physical_minimum"])
           for name, data in report.items()})


if __name__ == "__main__":
    main()
