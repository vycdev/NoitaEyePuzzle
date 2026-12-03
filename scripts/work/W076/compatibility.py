"""Verify exact cyclic compatibility and the limits of partial certificates."""

from itertools import combinations, permutations
import json
from random import Random
from time import perf_counter

from linear import graph_equalities
from qualify import OUT


P = 5
SEED = 20261203776
DOSES = (8, 10, 12, 14, 16)


def reduced_squares():
    rows_by_first = {x: [] for x in range(P)}
    for row in permutations(range(P)):
        rows_by_first[row[0]].append(row)

    def extend(rows):
        if len(rows) == P:
            yield rows
            return
        used = [set(values) for values in zip(*rows)]
        for nxt in rows_by_first[len(rows)]:
            if all(y not in used[b] for b, y in enumerate(nxt)):
                yield from extend((*rows, nxt))

    yield from extend((tuple(range(P)),))


def letter_charts():
    for perm in permutations(range(2, P)):
        yield (0, 1, *perm)


def index_cyclic_squares():
    by_cell = {}
    found = set()
    full = 0
    for rows in permutations(range(1, P)):
        for letters in letter_charts():
            for symbols in permutations(range(P)):
                square = tuple(symbols[(r + b) % P] for r in (0, *rows) for b in letters)
                assert square not in found
                bit = 1 << len(found)
                found.add(square)
                for position, y in enumerate(square):
                    key = (position // P, position % P, y)
                    by_cell[key] = by_cell.get(key, 0) | bit
                full |= bit
    return by_cell, full, len(found)


def cyclic_extensions(cells, by_cell, full):
    remaining = full
    for cell in cells:
        remaining &= by_cell[cell]
        if remaining == 0:
            break
    return remaining


def complete_anchor(cells, base, anchor):
    moves = [{r: y for r, b, y in cells if b == letter} for letter in (base, anchor)]
    rel = {y: moves[1][r] for r, y in moves[0].items()}
    chart = {}
    y = 0
    for i in range(P):
        if y in chart:
            return False
        chart[y] = i
        y = rel[y]
    assert y == 0
    row_coord = {r: chart[y] for r, y in moves[0].items()}
    letters = {}
    for r, b, y in cells:
        offset = (chart[y] - row_coord[r]) % P
        if b in letters and letters[b] != offset:
            return False
        letters[b] = offset
    return len(set(letters.values())) == len(letters)


def direct_chart_search(cells):
    # Normalize R[0]=C[0]=0 and C[1]=1. Each reported row must either be
    # unassigned or get the same value from all of its observed cells.
    for letters in letter_charts():
        for output in permutations(range(P)):
            rows = {0: 0}
            for x, b, y in cells:
                coord = (output[y] - letters[b]) % P
                if rows.setdefault(x, coord) != coord:
                    break
            else:
                if len(set(rows.values())) == len(rows):
                    free = iter(set(range(P)) - set(rows.values()))
                    full = [rows[x] if x in rows else next(free) for x in range(P)]
                    assert all((full[x] + letters[b]) % P == output[y] for x, b, y in cells)
                    return {"row": full, "letter": letters, "output": output}
    return None


def check_complete_anchors(squares, by_cell, full):
    tested = compatible = 0
    for square in squares:
        for base, anchor in combinations(range(P), 2):
            pinned = [(r, b, row[b]) for r, row in enumerate(square) for b in (base, anchor)]
            rest = [(r, b, y) for r, row in enumerate(square) for b, y in enumerate(row) if b not in (base, anchor)]
            initial = cyclic_extensions(pinned, by_cell, full)
            for k in (0, 1, 2):
                for extra in combinations(rest, k):
                    cells = pinned + list(extra)
                    yes = bool(cyclic_extensions(extra, by_cell, initial))
                    assert yes == complete_anchor(cells, base, anchor)
                    assert yes == (not graph_equalities(cells, P, P))
                    compatible += yes
                    tested += 1
    return {"packets": tested, "compatible": compatible}


def check_quiet_incompatibility(squares, by_cell, full):
    rng = Random(SEED)
    stats = {k: {"total": 0, "eligible": 0, "incompatible": 0, "quiet_incompatible": 0} for k in DOSES}
    first = None
    for k in DOSES:
        for index, square in enumerate(squares, 1):
            for _ in range(64):
                cells = sorted((i // P, i % P, square[i // P][i % P]) for i in rng.sample(range(P ** 2), k))
                stats[k]["total"] += 1
                if sum(sum(b == letter for _, b, _ in cells) == P for letter in range(P)) >= 2:
                    continue
                stats[k]["eligible"] += 1
                if cyclic_extensions(cells, by_cell, full):
                    continue
                stats[k]["incompatible"] += 1
                if graph_equalities(cells, P, P):
                    continue
                stats[k]["quiet_incompatible"] += 1
                if first is None:
                    first = {"dose": k, "square": index, "original": cells}
    if first:
        minimal = first["original"].copy()
        for cell in first["original"]:
            removed = [item for item in minimal if item != cell]
            if not cyclic_extensions(removed, by_cell, full):
                minimal = removed
        assert not graph_equalities(minimal, P, P)
        assert direct_chart_search(minimal) is None
        deletions = []
        for cell in minimal:
            removed = [item for item in minimal if item != cell]
            assert cyclic_extensions(removed, by_cell, full)
            chart = direct_chart_search(removed)
            assert chart is not None
            deletions.append({"removed": cell, "chart": chart})
        first["minimal"] = minimal
        first["deletion_charts"] = deletions
    return stats, first


def main():
    start = perf_counter()
    squares = list(reduced_squares())
    by_cell, full, count = index_cyclic_squares()
    assert len(squares) == 56 and count == 17280
    complete = check_complete_anchors(squares, by_cell, full)
    quiet, example = check_quiet_incompatibility(squares, by_cell, full)
    receipt = {"order": P, "seed": SEED, "reduced_latin_squares": len(squares), "cyclic_squares": count,
               "two_complete_moves": complete, "quiet_counts": quiet, "first_quiet_incompatibility": example,
               "seconds": perf_counter() - start}
    data = json.dumps(receipt, indent=2) + "\n"
    (OUT / "compatibility.json").write_text(data, encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key != "first_quiet_incompatibility"}, indent=2))


if __name__ == "__main__":
    main()
