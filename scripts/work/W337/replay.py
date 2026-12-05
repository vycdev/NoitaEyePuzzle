"""Forward oracle with live permutations and a separate physical data route."""

import json
from string import ascii_uppercase


FRONTS = ((10, 14, 8, 15), (18, 8, 11, 12, 27), (18, 24, 3, 27, 13))
ORACLE_ALPHABET = (ascii_uppercase + "ÅÄÖ " + "".join(
    filter(lambda char: char not in ascii_uppercase, map(chr, range(33, 127)))
))[:83]


def digits(value):
    upper, low = divmod(value, 5)
    high, mid = divmod(upper, 5)
    assert 0 <= high < 5
    return high, mid, low


class Encoder:
    def __init__(self, glyphs, setting, orientation, wrong_chart=False):
        fronts = list(FRONTS)
        if setting.order != "natural":
            fronts[0], fronts[1] = fronts[1], fronts[0]
        if wrong_chart:
            fronts[0], fronts[2] = fronts[2], fronts[0]
        charts = []
        for front in fronts:
            priority = {rank: i for i, rank in enumerate(front)}
            ordered = sorted(range(83), key=lambda rank: (priority.get(rank, 83), rank))
            charts.append(tuple(glyphs[rank] for rank in ordered))
        self.charts = tuple(charts)
        self.glyphs = glyphs
        self.setting = setting
        self.orientation = orientation
        self.output = [66] if setting.frame == "external" else []
        self.trace = []
        self.offset = 0

    def advance(self, char=None, forced_glyph=None):
        if self.setting.driver == "cyclic-feedback":
            selected = len(self.trace) % 3
        elif self.output:
            previous = self.orientation[self.output[-1]]
            selected = 0 if previous == 1 else 1 if previous == 3 else 2
        else:
            selected = 2
        chart = self.charts[selected]
        # A left rotation gives an explicit plaintext-to-physical-glyph permutation.
        addressed = chart[self.offset:] + chart[:self.offset]
        if forced_glyph is not None:
            char = ORACLE_ALPHABET[addressed.index(forced_glyph)]
        glyph = addressed[ORACLE_ALPHABET.index(char)]
        rank = self.glyphs.index(glyph)
        self.output.append(glyph)
        self.trace.append((self.offset, selected, rank))
        self.offset += 1
        if self.setting.driver != "pupil-unit":
            self.offset += rank % 5
        self.offset %= 83
        return char


def encode(text, glyphs, setting, orientation):
    encoder = Encoder(glyphs, setting, orientation)
    for char in text:
        encoder.advance(char)
    return tuple(encoder.output), tuple(encoder.trace)


def row_geometry(rows):
    """Follow the apex of each triangle along consecutive native row pairs."""
    assert len(rows) % 2 == 0
    covered = set()
    triples = []
    for upper in range(0, len(rows), 2):
        lower = upper + 1
        height_pair = rows[upper:upper + 2]
        for apex in range(max(map(len, height_pair))):
            if apex % 3 == 0 and apex < len(rows[lower]):
                kind = "up"
                coordinates = ((upper, apex), (upper, apex + 1), (lower, apex))
            elif apex % 3 == 2 and apex < len(rows[upper]):
                kind = "down"
                coordinates = ((lower, apex), (lower, apex - 1), (upper, apex))
            else:
                continue
            for r, c in coordinates:
                assert 0 <= c < len(rows[r]) and (r, c) not in covered
                covered.add((r, c))
            triples.append((upper // 2, kind, coordinates))
    expected = {(r, c) for r, row in enumerate(rows) for c in range(len(row))}
    assert covered == expected
    return tuple(triples)


def read_physical(data, names, records):
    payload = json.loads(data)
    assert payload["orientation_labels"] == ["center", "up", "right", "down", "left"]
    atlas, native_middle = [], {}
    for name in names:
        message = payload["messages"][name]
        rows = tuple(tuple(row) for row in message["rows"])
        geometry = row_geometry(rows)
        assert len(geometry) == len(message["trigrams"]) == len(message["values"])
        assert len(geometry) == len(records[name])
        assert "".join("".join(map(str, row)) + "5" for row in rows) == message["rendered_stream"]
        for cell, (row_pair, kind, coords) in enumerate(geometry):
            observed = tuple(rows[r][c] for r, c in coords)
            assert all(pupil in range(5) for pupil in observed)
            digit_string = "".join(map(str, observed))
            value = int(digit_string, 5)
            assert (cell, row_pair, kind, digit_string, value) == records[name][cell], (name, cell)
            stored = message["trigrams"][cell]
            assert stored == {
                "index": cell, "row_pair": row_pair, "type": kind,
                "coordinates": [list(coord) for coord in coords],
                "digits": list(observed), "value": value,
            }
            assert value == message["values"][cell]
            native_middle.setdefault(value, observed[1])
            assert native_middle[value] == observed[1]
        atlas.append((rows, geometry))
    return tuple(atlas), native_middle


def draw_rows(values, panel):
    original_rows, geometry = panel
    assert len(values) == len(geometry)
    rows = [[-1] * len(row) for row in original_rows]
    for value, (_, _, coords) in zip(values, geometry):
        for (r, c), pupil in zip(coords, digits(value)):
            rows[r][c] = pupil
    return tuple(tuple(row) for row in rows)
