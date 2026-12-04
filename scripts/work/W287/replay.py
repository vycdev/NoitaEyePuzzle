"""Forward permutation and physical-row replay independent of the trial decoder."""

from dataclasses import dataclass
from functools import lru_cache
from string import ascii_uppercase

LABELS = ascii_uppercase + "ÅÄÖ " + "".join(
    chr(code) for code in range(33, 127) if chr(code) not in ascii_uppercase
)[:53]
# First appearances in the four printed words, manually expanded for replay.
RINGS = tuple(prefix + "".join(c for c in LABELS if c not in prefix)
              for prefix in ("POND", "TRE", "LEDG", "SUN"))


@lru_cache(maxsize=None)
def permutation(clock, sector, reverse):
    """Return all 83 forward images by composing explicit ring dictionaries."""
    signs = [1 - 2 * int(bit) for bit in f"{sector:03b}"[::-1]] + [1]
    operations = []
    for ring, sign in zip(RINGS, signs):
        distance = sign * clock % 83
        turned = ring[distance:] + ring[:distance]
        operations.append(dict(zip(ring, turned)))
    images = LABELS
    for move in reversed(operations) if reverse else operations:
        images = "".join(move[label] for label in images)
    return tuple(map(LABELS.index, images))


def forward(plain, drive, reverse, phased, complement, chart):
    quotient, sector = divmod(drive, 8)
    phase = quotient if phased else 0
    sector = (7 - sector) if complement else sector
    return tuple(
        chart[permutation((position + phase) % 83, sector, reverse)[LABELS.index(label)]]
        for position, label in enumerate(plain)
    )


@dataclass(frozen=True)
class PhysicalPanel:
    rows: tuple
    triangles: tuple
    glyphs: tuple

    @classmethod
    def from_rows(cls, raw_rows):
        rows = tuple(tuple(row) for row in raw_rows)
        if len(rows) % 2:
            raise ValueError("unpaired physical row")
        triangles = []
        for upper in range(0, len(rows), 2):
            lower = upper + 1
            for col in range(max(len(rows[upper]), len(rows[lower]))):
                if col % 3 == 0:
                    sites = ((upper, col), (upper, col + 1), (lower, col))
                elif col % 3 == 2:
                    sites = ((lower, col), (lower, col - 1), (upper, col))
                else:
                    continue
                present = [c < len(rows[r]) for r, c in sites]
                if any(present):
                    if not all(present):
                        raise ValueError(f"partial triangle at {sites}")
                    triangles.append(sites)
        flat = [site for triangle in triangles for site in triangle]
        universe = {(r, c) for r, row in enumerate(rows) for c in range(len(row))}
        if len(flat) != len(universe) or set(flat) != universe:
            raise ValueError("triangles do not partition the physical rows")
        if any(rows[r][c] not in range(5) for r, c in flat):
            raise ValueError("invalid physical orientation")
        glyphs = tuple(int("".join(str(rows[r][c]) for r, c in triangle), 5)
                       for triangle in triangles)
        return cls(rows, tuple(triangles), glyphs)

    def paint(self, glyphs):
        if len(glyphs) != len(self.triangles):
            raise ValueError("wrong number of glyphs for this panel")
        scratch = [[-1] * len(row) for row in self.rows]
        for triangle, glyph in zip(self.triangles, glyphs):
            high, carry = divmod(glyph, 25)
            mid, low = divmod(carry, 5)
            if high not in range(5):
                raise ValueError(f"invalid trigram {glyph}")
            for (row, col), orientation in zip(triangle, (high, mid, low)):
                scratch[row][col] = orientation
        return tuple(tuple(row) for row in scratch)
