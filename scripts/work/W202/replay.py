"""Physical trigram replay and pairwise checks for W202."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


def physical_packets():
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    packets = []
    for name in NAMES:
        message = messages[name]
        rows = message["rows"]
        assert len(rows) % 2 == 0
        physical = []
        for top, bottom in zip(rows[::2], rows[1::2]):
            used = set()
            triangles = (((0, 0), (0, 1), (1, 0)), ((1, 2), (1, 1), (0, 2)))
            for col in range(0, max(len(top), len(bottom)), 3):
                for triangle in triangles:
                    cells = [(r, col + c) for r, c in triangle if col + c < len((top, bottom)[r])]
                    if not cells:
                        continue
                    assert len(cells) == 3 and not used.intersection(cells)
                    used.update(cells)
                    digits = "".join(str((top, bottom)[r][c]) for r, c in cells)
                    assert all(digit in "01234" for digit in digits)
                    physical.append(int(digits, 5))
            assert len(used) == len(top) + len(bottom)
        assert physical == message["values"]
        packets.append(tuple(physical))
    return tuple(packets)


def clock_rows(alphabet, length, step):
    """The row at time t gives the raw glyph at each corrected rank."""
    row = tuple(alphabet)
    rows = []
    for _ in range(length):
        rows.append(row)
        if step:
            row = row[-step:] + row[:-step]
    return rows


def pairwise_consistent(text, ids):
    assert len(text) == len(ids)
    for j in range(len(text)):
        for i in range(j):
            if (text[j] == text[i]) != (ids[j] == ids[i]):
                return False
    return True


def verify_row(source, boundary, start, body, rows, result):
    segment = body[start : start + len(source)]
    assert len(segment) == len(source)
    ids = tuple(rows[start + i].index(glyph) for i, glyph in enumerate(segment))
    issuer = source[:boundary]
    issuer_ok = pairwise_consistent(issuer, ids[:boundary])
    assert (result["stage"] != "issuer") == issuer_ok
    if issuer_ok:
        forecasts = []
        for i in range(boundary, len(source)):
            if source[i] in issuer:
                j = issuer.index(source[i])
                expected = rows[start + i][ids[j]]
                forecasts.append((start + i, source[i], expected, segment[i]))
        assert result["forecasts"] == forecasts
        forecast_ok = all(expected == seen for _, _, expected, seen in forecasts)
        assert (result["stage"] != "forecast") == forecast_ok
        fits = pairwise_consistent(source, ids)
        assert (result["stage"] == "compatible") == fits
        if fits:
            # Build the chart from literal first occurrences. Then encode every cell,
            # including cells for newly bound issue symbols, by physical rotation.
            encoded = tuple(rows[start + i][ids[source.index(letter)]] for i, letter in enumerate(source))
            assert encoded == segment
    if result["conflict"]:
        i, j = (position - start for position in result["conflict"]["body_cells"])
        assert (source[i] == source[j]) != (ids[i] == ids[j])
        assert result["conflict"]["raw_indices"] == [start + i + 1, start + j + 1]
        assert result["conflict"]["raw_glyphs"] == [segment[i], segment[j]]


def branch_count(rows, bodies, end):
    witnesses = [i for i, row in enumerate(rows) if row["stage"] == "compatible"
                 and len(row["forecasts"]) >= 5]
    prefix_representatives = [
        i for i in witnesses if not any(j < i and bodies[j][:end] == bodies[i][:end] for j in witnesses)
    ]
    forecast_patterns = {
        tuple((pos, expected) for pos, _, expected, _ in rows[i]["forecasts"])
        for i in prefix_representatives
    }
    return len(prefix_representatives), len(forecast_patterns)
