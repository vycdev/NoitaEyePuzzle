"""Independent coordinate and unit-step checks for the W111 packet."""

from collections import Counter
import csv
from io import StringIO


def require(condition, message):
    if not condition:
        raise ValueError(message)


def layout(rows):
    for top in range(0, len(rows), 2):
        bottom = top + 1
        for column in range(0, len(rows[top]), 3):
            yield top // 2, "up", ((top, column), (top, column + 1), (bottom, column))
            if column + 2 < len(rows[top]):
                yield top // 2, "down", ((bottom, column + 2), (bottom, column + 1), (top, column + 2))


def restore_coordinates(values, slots, expected_rows):
    require(len(values) == len(slots), "Wrong number of trigrams for coordinates")
    rebuilt = [[None] * len(row) for row in expected_rows]
    for value, (_, _, coords) in zip(values, slots):
        digits = (value // 25, value // 5 % 5, value % 5)
        for (row, column), digit in zip(coords, digits):
            require(rebuilt[row][column] is None, "A physical cell was assigned twice")
            rebuilt[row][column] = digit
    require(rebuilt == expected_rows, "Rebuilt physical coordinates differ")


def check_input(csv_content, names, panels, expected):
    reader = csv.DictReader(StringIO(csv_content.decode("utf-8"), newline=""))
    numeric = {}
    for row in reader:
        key = (row["message"], int(row["index"]))
        require(key not in numeric, "Duplicate CSV cell")
        numeric[key] = (int(row["row_pair"]), row["type"], row["digits_base5"], int(row["value"]))
    physical = []
    for name, panel in zip(names, panels):
        rows = panel["rows"]
        slots = list(layout(rows))
        glyphs = {}
        for eye in panel["glyphs"]:
            row, column = eye["row"], eye["col"]
            require((row, column) not in glyphs, f"{name}: duplicate eye coordinate")
            require(eye["x2"] == 2 * column + row % 2, f"{name}: spacing differs")
            glyphs[row, column] = eye["orientation"]
        coverage = Counter(coord for _, _, coords in slots for coord in coords)
        require(set(coverage) == set(glyphs) and set(coverage.values()) == {1},
                f"{name}: coordinates do not tile the panel")
        require(len(slots) == len(panel["trigrams"]), f"{name}: triangle count differs")
        values = []
        for index, (pair, kind, coords) in enumerate(slots):
            digits = [glyphs[coord] for coord in coords]
            value = (digits[0] * 5 + digits[1]) * 5 + digits[2]
            text = "".join(map(str, digits))
            require(numeric.pop((name, index)) == (pair, kind, text, value),
                    f"{name}: CSV differs from coordinate reading at {index}")
            metadata = panel["trigrams"][index]
            require(metadata == {"index": index, "row_pair": pair, "type": kind,
                                 "coordinates": [list(coord) for coord in coords],
                                 "digits": digits, "value": value},
                    f"{name}: JSON triangle metadata differs at {index}")
            values.append(value)
        restore_coordinates(values, slots, rows)
        physical.append(values)
    require(not numeric, "Unmatched CSV trigrams")
    used = {value for row in physical for value in row[1:]}
    rank = {label: sum(other < label for other in used) for label in range(125) if label in used}
    ranked = [[rank[value] for value in row[1:]] for row in physical]
    require(len(rank) == 83 and ranked == expected, "Independent rank packet differs")
    return physical


def decode_glyphs(body, ring, direction, cut, start_outer, start_inner):
    """Turn both hands until the next literal glyph appears at the short hand."""
    outer, inner = start_outer, start_inner
    stops, travel = [], []
    for clock, glyph in enumerate(body):
        if clock == cut:
            outer, inner = start_outer, start_inner
        for distance in range(1, 84):
            outer = (outer + direction) % 84
            inner = (inner + direction) % 83
            if ring[inner] == glyph:
                require(outer != 83, f"Forbidden outer stop at body index {clock}")
                stops.append(outer)
                travel.append(distance)
                break
        else:
            raise ValueError(f"Glyph absent from literal dial at body index {clock}")
    return stops, travel


def check_decoded(actual, expected):
    require(actual == expected, "Independent unit-step decode differs")


def rejected(callback):
    try:
        callback()
    except ValueError:
        return
    raise ValueError("An intentionally corrupted replay passed")
