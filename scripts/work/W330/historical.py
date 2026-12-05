"""Audit the quoted string's occurrences and bound edits at the fixed origin."""

import csv
import itertools
import json
import time
from collections import Counter, defaultdict
from pathlib import Path

from row_match import (
    CSV, JSON, NOMINATED, NAMES, PANELS, REPORTED, RESULT, file_info, now, save,
)


def csv_grid(layout):
    """Read one coordinate at a time by its column class and row-pair membership."""
    pairs = defaultdict(list)
    with CSV.open(newline="") as stream:
        for glyph in csv.DictReader(stream):
            pairs[glyph["message"], int(glyph["row_pair"])].append(glyph)
    upper = [(0, 0), (0, 1), (1, 2)]
    lower = [(0, 2), (1, 1), (1, 0)]
    grids, owners = {}, {}
    for p, name in zip(PANELS, NAMES):
        grids[p] = []
        owners[p] = {}
        for r, width in enumerate(map(len, layout[name]["rows"])):
            digits = []
            for c in range(width):
                orientation, slot = (lower if r % 2 else upper)[c % 3]
                glyph = pairs[name, r // 2][2 * (c // 3) + orientation]
                assert glyph["type"] == ("down" if orientation else "up")
                digits.append(glyph["digits_base5"][slot])
                owners[p][r, c] = int(glyph["index"]), slot
            grids[p].append("".join(digits))
    return grids, owners


def literal_census(grid, quote):
    within, flattened = [], []
    for panel, rows in grid.items():
        locations = [(r, c) for r, row in enumerate(rows) for c in range(len(row))]
        stream = "".join(rows)
        for start in range(len(stream) - len(quote) + 1):
            if stream[start:start + len(quote)] == quote:
                first, last = locations[start], locations[start + len(quote) - 1]
                hit = (panel, *first, *last)
                flattened.append(hit)
                if first[0] == last[0]:
                    within.append(hit)
    return within, flattened


def overlapping_matches(text, pattern):
    start = text.find(pattern)
    while start >= 0:
        yield start
        start = text.find(pattern, start + 1)


def replay_census(grid, quote):
    within, flattened = [], []
    for p, rows in grid.items():
        starts = list(itertools.accumulate([0, *map(len, rows)]))

        def physical(index):
            row = next(r for r in range(len(rows)) if starts[r + 1] > index)
            return row, index - starts[row]

        for r, row in enumerate(rows):
            within.extend((p, r, c, r, c + len(quote) - 1)
                          for c in overlapping_matches(row, quote))
        flattened.extend((p, *physical(c), *physical(c + len(quote) - 1))
                         for c in overlapping_matches("".join(rows), quote))
    return within, flattened


def distances(a, b):
    """Unit-cost edit table with a deterministic traceback."""
    table = [list(range(len(b) + 1))]
    for i, x in enumerate(a, 1):
        previous = table[-1]
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(previous[j] + 1, row[-1] + 1, previous[j - 1] + (x != y)))
        table.append(row)
    i, j = len(a), len(b)
    trace = []
    while i or j:
        if i and j and table[i][j] == table[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            trace.append((a[i - 1], b[j - 1]))
            i -= 1
            j -= 1
        elif i and table[i][j] == table[i - 1][j] + 1:
            trace.append((a[i - 1], ""))
            i -= 1
        else:
            assert j and table[i][j] == table[i][j - 1] + 1
            trace.append(("", b[j - 1]))
            j -= 1
    trace.reverse()
    assert "".join(x for x, _ in trace) == a and "".join(y for _, y in trace) == b
    assert sum(x != y for x, y in trace) == table[-1][-1]
    return table[-1][-1], trace


def edit_bitvector(pattern, text):
    """Independent bit-parallel recurrence for global unit-cost edit distance."""
    if not pattern:
        return len(text)
    masks = defaultdict(int)
    for i, symbol in enumerate(pattern):
        masks[symbol] |= 1 << i
    positive, negative, score = ~0, 0, len(pattern)
    last = 1 << (len(pattern) - 1)
    for symbol in text:
        match = masks[symbol]
        vertical = match | negative
        horizontal = (((match & positive) + positive) ^ positive) | match
        ph = negative | ~(horizontal | positive)
        mh = positive & horizontal
        score += bool(ph & last) - bool(mh & last)
        ph = (ph << 1) | 1
        mh <<= 1
        positive = mh | ~(vertical | ph)
        negative = ph & vertical
    return score


def exhaustive_short_edits(a, b, alphabet):
    """Breadth-first edit paths, used on only the bounded synthetic controls."""
    if a == b:
        return 0
    visited, frontier = {a}, {a}
    for depth in range(1, max(len(a), len(b)) + 1):
        candidates = set()
        for row in frontier:
            for i in range(len(row)):
                candidates.add(row[:i] + row[i + 1:])
                candidates.update(row[:i] + c + row[i + 1:] for c in alphabet)
            for i in range(len(row) + 1):
                candidates.update(row[:i] + c + row[i:] for c in alphabet)
        if b in candidates:
            return depth
        frontier = candidates - visited
        visited.update(frontier)
    raise AssertionError((a, b))


def control():
    toy = {"A": ["019", "01", "90"], "B": ["01"], "C": ["9"]}
    exact = [("A", 0, 0, 0, 2)]
    joined = [*exact, ("A", 1, 0, 2, 0)]
    assert literal_census(toy, "019") == replay_census(toy, "019") == (exact, joined)
    binary = ["".join(p) for length in range(5) for p in itertools.product("01", repeat=length)]
    for a, b in itertools.product(binary, repeat=2):
        assert distances(a, b)[0] == edit_bitvector(a, b) == exhaustive_short_edits(a, b, "01")
    planted = "0123401234"
    transposed = planted.translate(str.maketrans("01234", "12340"))
    inverse = str.maketrans("12340", "01234")
    for a, b, edits in (
            (planted, planted, 0), (planted, transposed.translate(inverse), 0),
            (planted, "1123401234", 1), (planted, "1123401230", 2),
            (planted, "1234012340", 2)):
        assert distances(a, b)[0] == edit_bitvector(a, b) == edits
    assert sum(a != b for a, b in zip(planted, "1234012340")) == len(planted)
    return len(binary) ** 2 + 5


def edit_census(a, b):
    digits = "01234"
    rows = []
    contingency = Counter(zip(a, b))
    for images in map("".join, itertools.permutations(digits)):
        mapped = a.translate(str.maketrans(digits, images))
        full_hamming = sum(x != y for x, y in zip(mapped, b))
        assert full_hamming == len(a) - sum(contingency[x, y] for x, y in zip(digits, images))
        observed, trace = distances(mapped, b)
        assert observed == edit_bitvector(mapped, b)
        compatible = mapped[:15] == b[:15] == REPORTED
        record = dict(map=images, hamming=full_hamming, edit=observed, exact_prefix=compatible)
        if compatible:
            suffix_a, suffix_b = mapped[15:], b[15:]
            cost, suffix_trace = distances(suffix_a, suffix_b)
            assert cost == edit_bitvector(suffix_a, suffix_b)
            record["fixed_prefix_edit"] = cost
            record["suffix_histogram_lower_bound"] = sum((Counter(suffix_a) - Counter(suffix_b)).values())
            record["fixed_prefix_trace"] = suffix_trace
        rows.append(record)
    best = min(rows, key=lambda row: (row["edit"], row["map"]))
    mapped = a.translate(str.maketrans(digits, best["map"]))
    return dict(rows=rows, min_hamming=min(row["hamming"] for row in rows),
                best_edit=best["edit"], best_edit_map=best["map"],
                best_edit_trace=distances(mapped, b)[1],
                prefix_maps=[row for row in rows if row["exact_prefix"]])


def main():
    start, wall, cpu = now(), time.monotonic(), time.process_time()
    count = control()
    layout = json.loads(JSON.read_text())["messages"]
    grid = {p: ["".join(map(str, r)) for r in layout[name]["rows"]]
            for p, name in zip(PANELS, NAMES)}
    replay_grid, owners = csv_grid(layout)
    assert grid == replay_grid
    within, flattened = literal_census(grid, REPORTED)
    assert (within, flattened) == replay_census(replay_grid, REPORTED)
    primary = json.loads((RESULT / "primary.json").read_text())
    a, b = [grid[p][1] for p in NOMINATED]
    assert [a, b] == [primary["row_1"][p] for p in NOMINATED]
    assert len(a) == len(b) == 39
    hits = []
    for p, row, col, end_row, end_col in flattened:
        coordinates = list(owners[p])
        begin, end = coordinates.index((row, col)), coordinates.index((end_row, end_col))
        hits.append(dict(panel=p, first=[row, col], last=[end_row, end_col],
                         owners=[owners[p][cell] for cell in coordinates[begin:end + 1]]))
    within_menu = sum(max(0, len(r) - len(REPORTED) + 1) for rows in grid.values() for r in rows)
    panel_menu = sum(max(0, sum(map(len, rows)) - len(REPORTED) + 1) for rows in grid.values())
    edit = edit_census(a, b)
    receipt = dict(
        start_utc=start, end_utc=now(), cpu_seconds=time.process_time() - cpu,
        wall_seconds=time.monotonic() - wall, control_edit_pairs=count,
        physical_rows=sum(map(len, grid.values())),
        substring=dict(within_menu=within_menu, panel_menu=panel_menu,
                       within=within, flattened=flattened, hits=hits),
        edit=edit, inputs=[file_info(path) for path in (JSON, CSV, RESULT / "primary.json")],
        script=file_info(Path(__file__).resolve()))
    save("historical.json", receipt)
    print("Occurrences", within, flattened, "of", within_menu, panel_menu)
    print("Best distances", edit["min_hamming"], edit["best_edit"],
          [(r["map"], r["hamming"], r["fixed_prefix_edit"]) for r in edit["prefix_maps"]])


if __name__ == "__main__":
    main()
