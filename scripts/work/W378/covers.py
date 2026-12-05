"""Exact finite projective cover audit for collision-free six-deletion masks."""

from collections import defaultdict
from itertools import combinations, product
from time import process_time

from model import Columns, RESULTS, normalize, projection
from repair_audit import Independent, archive_eye
from solve import load, store
from split_start import BudgetReached, literal_prefix, Echelon
from tagged_decks import peel


def pair_forms(forms, prime):
    active, _, _ = peel(forms, prime)
    panels = defaultdict(list)
    for card in active:
        panels[card[0]].append(card)
    result = {}
    for cards in panels.values():
        for left, right in combinations(cards, 2):
            a, b = forms[left], forms[right]
            difference = [(variable, coefficient) for variable in sorted(a.keys() | b.keys())
                          if (coefficient := (a.get(variable, 0) - b.get(variable, 0)) % prime)]
            assert difference
            result.setdefault(normalize(difference, prime), (left, right))
    return result


def noncovered(rows, prime, dimension):
    """Return one uncovered projective vector, or certify every direction."""
    for first in range(dimension):
        for suffix in product(range(prime), repeat=dimension - first - 1):
            values = (0,) * first + (1,) + suffix
            if all(sum(a * b for a, b in zip(row, values)) % prime for row in rows):
                return values
    return None


def reduce_by(row, axis, prime):
    pivot, _ = axis[0]
    coefficient = next((value for column, value in row if column == pivot), 0)
    if not coefficient:
        return row
    residual = dict(row)
    for column, value in axis:
        result = (residual.get(column, 0) - coefficient * value) % prime
        if result:
            residual[column] = result
        else:
            residual.pop(column, None)
    if not residual:
        return ()
    return normalize(sorted(residual.items()), prime)


def pencil(rows, prime, deadline):
    ordered = sorted(rows, key=lambda row: (len(row), row))
    best = 0
    axes = 0
    for axis in ordered[:96]:
        if process_time() >= deadline:
            raise BudgetReached
        axes += 1
        groups = defaultdict(list)
        for row in rows:
            if row == axis:
                continue
            quotient = reduce_by(row, axis, prime)
            assert quotient
            group = groups[quotient]
            group.append(row)
            best = max(best, len(group) + 1)
            if len(group) == prime:
                return [axis, *group], best, axes
    return None, best, axes


def subspaces(rows, prime, deadline):
    support_rows = defaultdict(list)
    variables = set()
    for row in rows:
        support = tuple(c for c, _ in row)
        variables.update(support)
        if len(support) <= 3:
            support_rows[support].append(row)
    menus = []
    best = examined = 0
    for dimension in (2, 3):
        for scope in combinations(sorted(variables), dimension):
            if process_time() >= deadline:
                raise BudgetReached
            selected = []
            for width in range(1, dimension + 1):
                for coordinates in combinations(scope, width):
                    selected.extend(support_rows[coordinates])
            best = max(best, len(selected))
            if len(selected) >= prime + 1:
                menus.append((len(selected), scope, selected))
    for _, scope, selected in sorted(menus, key=lambda item: (-item[0], item[1])):
        if process_time() >= deadline:
            raise BudgetReached
        coefficients = [dict(row) for row in selected]
        reduced = [tuple(row.get(col, 0) for col in scope) for row in coefficients]
        examined += 1
        if noncovered(reduced, prime, len(scope)) is None:
            return selected, best, examined, len(menus)
    return None, best, examined, len(menus)


def independent_certificate(audit, kept, pairs, prime, deadline):
    labels = audit.labels(kept)
    words = tuple(tuple(labels[p, t] for t in range(1, len(row) + 1))
                  for p, row in enumerate(audit.rows))
    cards = tuple(sorted({(p, glyph) for p, row in enumerate(audit.rows) for glyph in row}))
    indices = {card: i for i, card in enumerate(cards, 1)}
    tagged = tuple(tuple((p, glyph) for glyph in row) for p, row in enumerate(audit.rows))
    system, _, _ = literal_prefix(words, tagged, cards, prime, deadline)
    vectors = []
    span = Echelon(prime)
    for a, b in pairs:
        assert a[0] == b[0] and a[1] != b[1]
        vector, _ = system.reduce({indices[a]: 1, indices[b]: prime - 1})
        assert vector
        vectors.append(vector)
        span.insert(dict(vector))
    pivots = sorted(span.pivots)
    assert 1 < len(pivots) <= 3
    projected = [tuple(row.get(pivot, 0) for pivot in pivots) for row in vectors]
    assert all(any(row) for row in projected)
    return noncovered(projected, prime, len(pivots)), len(pivots)


def control():
    rows = ((0, 1, 3, 0, 2, 3, 0, 3, 4),)
    columns = {0: ((0, 2), (0, 6)), 1: ((0, 3), (0, 5)), 2: ((0, 8), (0, 9))}
    menu = Columns(rows, columns, {0, 1})
    audit = Independent(rows, columns, {0, 1})
    _, forms, proof = projection(menu, set(columns), 5, process_time() + 2)
    assert proof is None
    pairs = pair_forms(forms, 5)
    found, best, axes = pencil(pairs, 5, process_time() + 2)
    assert found and best == 6 and axes > 0
    cert = [pairs[row] for row in found]
    result, rank = independent_certificate(audit, set(columns), cert, 5, process_time() + 2)
    missing, smaller_rank = independent_certificate(audit, set(columns), cert[:-1], 5, process_time() + 2)
    assert result is None and rank == smaller_rank == 2 and missing is not None
    return {"cover_rows": len(cert), "corruption_has_uncovered_projective_vector": missing}


def main():
    began = process_time()
    deadline = began + 240
    checks = control()
    audit, _ = archive_eye()
    menu = Columns(audit.rows, audit.columns, audit.anchors)
    frontier = load(RESULTS / "frontier_field.json")
    report = {"controls": checks, "attempts": [], "capped": False}
    for candidate in frontier["open"]:
        deletions = candidate["deletions"]
        kept = set(menu.columns) - set(deletions)
        entry = {"deletions": deletions}
        report["attempts"].append(entry)
        try:
            _, forms, proof = projection(menu, kept, 83, deadline)
            assert proof is None
            pairs = pair_forms(forms, 83)
            found, largest, examined, eligible = subspaces(pairs, 83, deadline)
            entry.update(cartesian_largest=largest, cartesian_tested=examined, cartesian_eligible=eligible)
            if found is None:
                found, largest, axes = pencil(pairs, 83, deadline)
                entry.update(projective_largest=largest, projective_axes=axes)
            if found is not None:
                selected = [pairs[row] for row in found]
                remaining, rank = independent_certificate(audit, kept, selected, 83, deadline)
                assert remaining is None
                entry.update(status="EXCLUDED", pairs=selected, rank=rank)
            else:
                entry["status"] = "UNKNOWN"
        except BudgetReached:
            entry["status"] = "UNKNOWN"
            report["capped"] = True
            break
    report["cpu_seconds"] = process_time() - began
    store(RESULTS / "finite_covers.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    main()
