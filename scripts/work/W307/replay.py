"""Physical geometry, rail-wise forward replay, and residue-class inversion."""

from collections import Counter
from dataclasses import dataclass
from itertools import chain, cycle, islice


@dataclass(frozen=True)
class Triangle:
    rail: str
    coordinates: tuple
    digits: tuple

    @property
    def value(self):
        value = 0
        for digit in self.digits:
            value = value * 5 + digit
        return value


def physical_triangles(rows):
    """Derive membership from the paired-row geometry, independent of CSV."""
    assert len(rows) % 2 == 0
    triangles = []
    coordinates = {(r, c) for r, line in enumerate(rows) for c in range(len(line))}
    for r, upper in enumerate(rows):
        if r % 2:
            continue
        for c in range(len(upper)):
            if c % 3 == 0:
                group = ((r, c), (r, c + 1), (r + 1, c))
                rail = "up"
            elif c % 3 == 2:
                group = ((r + 1, c), (r + 1, c - 1), (r, c))
                rail = "down"
            else:
                continue
            assert all(coord in coordinates for coord in group)
            triangles.append(Triangle(rail, group, tuple(rows[i][j] for i, j in group)))
    expected = Counter({coord: 1 for coord in coordinates})
    assert Counter(chain.from_iterable(t.coordinates for t in triangles)) == expected
    assert all(0 <= digit < 5 for t in triangles for digit in t.digits)
    return triangles


def render(values, triangles, row_lengths):
    """Place three independent base-5 digits at each triangle's coordinates."""
    assert len(values) == len(triangles)
    rows = [[None] * width for width in row_lengths]
    for glyph, triangle in zip(values, triangles):
        high, low = divmod(glyph, 5)
        top, middle = divmod(high, 5)
        assert 0 <= top < 5
        for (r, c), digit in zip(triangle.coordinates, (top, middle, low)):
            assert rows[r][c] is None
            rows[r][c] = digit
    assert all(digit is not None for line in rows for digit in line)
    return rows


def partition(triangles, primers, frame, mechanism):
    start = 2 if frame == "clear" else 1
    assert set(primers) == ({"all"} if mechanism == "single" else {"up", "down"})
    if mechanism == "single":
        return {"all": list(range(start, len(triangles)))}
    return {
        rail: [i for i in range(start, len(triangles)) if triangles[i].rail == rail]
        for rail in primers
    }


def encode(plain, triangles, prefix, primers, sign, mechanism, frame, alphabet, chart):
    groups = partition(triangles, primers, frame, mechanism)
    assert sum(map(len, groups.values())) == len(plain)
    start = len(prefix)
    assert start == (2 if frame == "clear" else 1)
    assert frame != "clear" or prefix[1] == 66
    output = list(prefix) + [None] * len(plain)
    for name, cells in groups.items():
        ranks = [alphabet.index(plain[i - start]) for i in cells]
        primer = [alphabet.index(letter) for letter in primers[name]]
        key = cycle(primer) if mechanism == "repeat" else chain(primer, ranks)
        for i, rank, k in zip(cells, ranks, islice(key, len(ranks))):
            output[i] = chart[(rank + sign * k) % len(chart)]
    assert all(glyph is not None for glyph in output)
    return output


def invert(values, triangles, primers, sign, mechanism, frame, alphabet, chart):
    groups = partition(triangles, primers, frame, mechanism)
    start = 2 if frame == "clear" else 1
    output = [None] * (len(values) - start)
    modulus = len(chart)
    for name, cells in groups.items():
        c = [chart.index(values[i]) for i in cells]
        for phase, letter in enumerate(primers[name]):
            positions = cells[phase::len(primers[name])]
            residues = c[phase::len(primers[name])]
            primer_rank = alphabet.index(letter)
            for j, i in enumerate(positions):
                if mechanism == "repeat":
                    value = residues[j] - sign * primer_rank
                else:
                    value = sum((-sign) ** (j - k) * x for k, x in enumerate(residues[:j + 1]))
                    value += (-sign) ** (j + 1) * primer_rank
                output[i - start] = alphabet[value % modulus]
    assert all(letter is not None for letter in output)
    return "".join(output)
