"""Rebuild the staircase by sorting coordinates and the carriers from pupils."""

from dataclasses import dataclass
from functools import lru_cache


PALETTE = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (PALETTE + "".join(chr(i) for i in range(32, 127) if chr(i) not in PALETTE))[:83]


@lru_cache(maxsize=None)
def tape(order, width, emission):
    staircase = (
        (row, column)
        for column, orb in enumerate(order)
        for row in range(1, orb + 2)
    )
    filled = sorted(staircase)[:width]
    visit = sorted(filled, key=lambda rc: (rc[1], rc[0])) if emission == "column" else filled
    return tuple((filled.index(site), site[0] * order[site[1]]) for site in visit)


def forward(text, order, emission, sign, chart, frame):
    wire = list(frame)
    for start in range(0, len(text), 66):
        block = text[start:start + 66]
        for index, shift in tape(order, len(block), emission):
            wire.append(chart[(ALPHABET.index(block[index]) + sign * shift) % 83])
    return tuple(wire)


def base5_digits(value):
    high, rest = divmod(value, 25)
    middle, low = divmod(rest, 5)
    return high, middle, low


def pupils(rows, sites):
    return tuple(tuple(rows[row][col] for row, col in triangle) for triangle in sites)


@dataclass(frozen=True)
class PhysicalPanel:
    rows: tuple
    sites: tuple
    digits: tuple
    values: tuple
    csv_places: tuple


def read_physical(message):
    raw = message["rendered_stream"]
    assert raw.endswith("5")
    rows = tuple(tuple(map(int, row)) for row in raw[:-1].split("5"))
    assert rows == tuple(map(tuple, message["rows"]))
    assert len(rows) % 2 == 0

    locations = []
    places = []
    for pair, upper in enumerate(range(0, len(rows), 2)):
        lower = upper + 1
        columns = max(len(rows[upper]), len(rows[lower]))
        for start in range(0, columns, 3):
            up = ((upper, start), (upper, start + 1), (lower, start))
            down = ((lower, start + 2), (lower, start + 1), (upper, start + 2))
            for kind, triangle in (("up", up), ("down", down)):
                present = [col < len(rows[row]) for row, col in triangle]
                if any(present):
                    assert all(present)
                    locations.append(triangle)
                    places.append((pair, kind))
    expected_cells = {(r, c) for r, line in enumerate(rows) for c in range(len(line))}
    assert sum(map(len, locations)) == len(expected_cells)
    assert {site for triangle in locations for site in triangle} == expected_cells
    digits = pupils(rows, locations)
    values = tuple(int("".join(map(str, triple)), 5) for triple in digits)
    assert values == tuple(message["values"])
    return PhysicalPanel(rows, tuple(locations), digits, values, tuple(places))


def target_rows(raw_values, message):
    """Make expected rows from the JSON triples' stored coordinates."""
    rows = [list(line) for line in message["rows"]]
    assert len(raw_values) == len(message["trigrams"])
    for value, triple in zip(raw_values, message["trigrams"]):
        for digit, (row, col) in zip(f"{value // 25}{value // 5 % 5}{value % 5}",
                                     triple["coordinates"]):
            rows[row][col] = int(digit)
    return tuple(map(tuple, rows))


def physical_replay(raw_values, panel):
    """Emit pupils using the independently derived native sites."""
    rows = [[-1] * len(row) for row in panel.rows]
    assert len(raw_values) == len(panel.sites)
    for value, triangle in zip(raw_values, panel.sites):
        for digit, (row, col) in zip(base5_digits(value), triangle):
            assert rows[row][col] == -1
            rows[row][col] = digit
    assert all(0 <= digit < 5 for row in rows for digit in row)
    return tuple(map(tuple, rows))
