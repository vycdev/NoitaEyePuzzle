"""Cumulative-sum encryption and independent audit of native triangle geometry."""

import csv
from itertools import accumulate, zip_longest


def rail_indices(length, bits):
    return tuple(
        sorted(i for start, bit in enumerate(bits) if bit == str(rail)
               for i in range(start, length, len(bits)))
        for rail in range(2)
    )


def encode(text, bits, shared, start, chart, alphabet, header):
    ranks = [alphabet.index(char) for char in text]
    increments = [None] * len(text)
    for rail, indices in enumerate(rail_indices(len(text), bits)):
        lane = [ranks[t] + (1 + 2 * rail) * k for k, t in enumerate(indices)]
        if not shared:
            lane = list(accumulate(lane))
        for i, index in enumerate(indices):
            increments[index] = lane[i]
    if shared:
        increments = accumulate(increments)
    assert len(header) == start
    return list(header) + [chart[x % 83] for x in increments]


def physical_layout(rows):
    """Partition each pair via its two-column ownership pattern."""
    assert len(rows) % 2 == 0
    cells = []
    for row in range(0, len(rows), 2):
        upper = rows[row]
        lower = rows[row + 1]
        corners = [
            (row, row + 1, col, col + 1, col)
            for col in range(0, len(upper), 3)
        ]
        downward = [
            (row + 1, row, col, col - 1, col)
            for col in range(2, len(lower), 3)
        ]
        for up, down in zip_longest(corners, downward):
            for kind, triangle in (("up", up), ("down", down)):
                if triangle is None:
                    continue
                first, other, a, b, c = triangle
                points = ((first, a), (first, b), (other, c))
                digits = tuple(rows[y][x] for y, x in points)
                assert all(0 <= d <= 4 for d in digits)
                cells.append((row // 2, kind, points, digits))
    all_points = [point for _, _, group, _ in cells for point in group]
    assert len(all_points) == len(set(all_points))
    assert set(all_points) == {(r, c) for r, line in enumerate(rows) for c in range(len(line))}
    return cells


def base5(digits):
    return int("".join(map(str, digits)), 5)


def verify_input(csv_path, json_messages, names):
    layouts = {}
    for name in names:
        panel = json_messages[name]
        rows = panel["rows"]
        layout = physical_layout(rows)
        assert panel["rendered_stream"] == "".join("".join(map(str, row)) + "5" for row in rows)
        assert panel["values"] == [base5(digits) for *_, digits in layout]
        assert len(layout) == len(panel["trigrams"])
        for index, (registered, cell) in enumerate(zip(panel["trigrams"], layout)):
            pair, kind, points, digits = cell
            assert registered == {
                "index": index,
                "row_pair": pair,
                "type": kind,
                "coordinates": [list(point) for point in points],
                "digits": list(digits),
                "value": base5(digits),
            }
        coordinates = {(r, c): value for r, row in enumerate(rows) for c, value in enumerate(row)}
        glyphs = panel["glyphs"]
        assert len(glyphs) == len(coordinates)
        assert {(g["row"], g["col"]): g["orientation"] for g in glyphs} == coordinates
        assert all(g["x2"] == 2 * g["col"] + g["row"] % 2 for g in glyphs)
        layouts[name] = layout
    count = dict.fromkeys(names, 0)
    with csv_path.open(newline="", encoding="utf-8") as file:
        for item in csv.DictReader(file):
            name = item["message"]
            index = count[name]
            pair, kind, _, digits = layouts[name][index]
            assert index == int(item["index"])
            assert (int(item["row_pair"]), item["type"]) == (pair, kind)
            assert item["digits_base5"] == "".join(map(str, digits))
            assert item["value"] == str(base5(digits))
            count[name] += 1
    assert all(count[name] == len(layouts[name]) for name in names)
    return layouts


def digits_for(value):
    top, rest = divmod(value, 25)
    middle, low = divmod(rest, 5)
    return top, middle, low


def rendered_rows(values, template):
    assert len(values) == len(template)
    shape = {}
    for value, (_, _, points, _) in zip(values, template):
        for point, digit in zip(points, digits_for(value)):
            assert point not in shape
            shape[point] = digit
    result = [[] for _ in range(max(row for row, _ in shape) + 1)]
    for (row, col), orientation in sorted(shape.items()):
        assert col == len(result[row])
        result[row].append(orientation)
    return result


def mismatches(values, layout):
    assert len(values) == len(layout)
    return [
        (row, col, expected, actual)
        for value, (_, _, points, old) in zip(values, layout)
        for (row, col), expected, actual in zip(points, old, digits_for(value))
        if expected != actual
    ]
