"""Verify the stored line/plane proof using dense equations and literal residue sets."""

from collections import Counter
from itertools import product
from time import perf_counter

from common import DISCLOSED, ORDER, RESULTS, read_json
from cyclic_fixture import restore_traces
from dose import load_templates
from prepare import read_runes


def reduced_dense(matrix, p):
    echelon = {}
    next_row = 0
    for col in range(len(matrix[0])):
        pivot = next((i for i in range(next_row, len(matrix)) if matrix[i][col]), None)
        if pivot is None:
            continue
        matrix[pivot], matrix[next_row] = matrix[next_row], matrix[pivot]
        source = matrix[next_row]
        scale = pow(source[col], -1, p)
        matrix[next_row] = tuple(value * scale % p for value in source)
        leader = matrix[next_row]
        for i in range(next_row + 1, len(matrix)):
            scale = matrix[i][col]
            if scale:
                matrix[i] = tuple((x - scale * y) % p for x, y in zip(matrix[i], leader))
        echelon[col] = leader
        next_row += 1
        if next_row == len(matrix):
            break
    return echelon


def prove_forms(cells, record, p):
    columns = [
        *(("row", x) for x in sorted({x for x, _, _ in cells})),
        *(("output", y) for y in sorted({y for _, _, y in cells})),
        *(("letter", b) for b in sorted({b for _, b, _ in cells})),
        ("one", 0),
    ]
    position = {item: i for i, item in enumerate(columns)}
    constant = position["one", 0]
    matrix = []
    for x, b, y in cells:
        equation = [0] * len(columns)
        equation[position["row", x]] = 1
        equation[position["letter", b]] = 1
        equation[position["output", y]] = p - 1
        matrix.append(equation)
    for value, b in enumerate(record["gauge_letter_codes"]):
        gauge = [0] * len(columns)
        gauge[position["letter", b]] = 1
        gauge[constant] = -value % p
        matrix.append(gauge)
    basis = reduced_dense(matrix, p)
    assert constant not in basis
    free = [position["letter", b] for b in record["free_letter_coordinates"]]
    assert len(free) == record["dimension"] and not set(free) & basis.keys()

    for cell in record["obstructions"]:
        first, second = map(tuple, cell["axis_pair"])
        assert first != second and first[0] == second[0]
        goal = [0] * len(columns)
        goal[position[first]] = 1
        goal[position[second]] = p - 1
        for pivot, equation in basis.items():
            coefficient = goal[pivot]
            if coefficient:
                goal = [(a - coefficient * b) % p for a, b in zip(goal, equation)]
        possible = set(free) | {constant}
        assert all(not value for i, value in enumerate(goal) if i not in possible)
        observed = [goal[i] for i in (*free, constant)]
        factor = next(value for value in observed[:-1] if value)
        assert [value * pow(factor, -1, p) % p for value in observed] == cell["form"]


def exact_coverage(record, p):
    dimension = record["dimension"]
    assert dimension in (2, 3)
    # This route tests residue membership directly. It shares neither the grouped
    # bit-mask union nor the projection-basis implementation of the producer.
    forms = [list(reversed(entry["form"][:-1])) + [entry["form"][-1]]
             for entry in record["obstructions"]]
    if dimension == 2:
        forms = [[a, b, 0, c] for a, b, c in forms]
    planes = [(a, b, c, d, pow(a, -1, p) if a else 0) for a, b, c, d in forms]
    checked = 0
    rows = range(p) if dimension == 3 else range(1)
    for y, z in product(range(p), rows):
        unblocked = set(range(p))
        for a, b, c, d, inv in planes:
            value = (b * y + c * z + d) % p
            if a:
                unblocked.discard(-value * inv % p)
            elif not value:
                unblocked.clear()
            if not unblocked:
                break
        assert not unblocked, (y, z)
        checked += p
    assert checked == p ** dimension
    return checked


def main():
    before = perf_counter()
    case = next(row for row in read_json(RESULTS / "dose_cases_en.json") if row["case"] == 6)
    runes, _ = read_runes("en")
    trace = restore_traces(case, runes, load_templates())["sparse"][:DISCLOSED]
    counts = Counter(trace)
    receipt = read_json(RESULTS / "compact_certificate.json")
    original, retained = sorted(counts), []
    for row in receipt["retained_cells"]:
        cell = tuple(row["cell"])
        retained.append(cell)
        assert row["positions"] == [i for i, value in enumerate(trace) if value == cell]
    assert set(original) - set(retained) == set(map(tuple, receipt["removed"]))
    for label, rows in (("original", original), ("retained", retained)):
        result = receipt[label]
        prove_forms(rows, result, ORDER)
        count = exact_coverage(result, ORDER)
        print(f"{label}: {len(rows)} disclosed cells, {result['cover_forms']} verified forms, {count} points covered")
    print(f"independent replay completed in {perf_counter() - before:.3f}s")


if __name__ == "__main__":
    main()
