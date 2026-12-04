"""Physical honeycomb reconstruction and direct-index encryption for W222."""

from collections import defaultdict
from dataclasses import dataclass
from string import ascii_uppercase

PRINTED_BITS = '1100111101001111001010010101101'
PINS = PRINTED_BITS[:-1]
HEAD = ascii_uppercase + 'ÅÄÖ '
ALPHABET = HEAD + ''.join(c for c in map(chr, range(33, 127)) if c not in HEAD)[:53]
SIZE = len(ALPHABET)


@dataclass(frozen=True)
class Trigram:
    row_pair: int
    direction: str
    coordinates: tuple
    digits: tuple
    value: int


def coordinates(row_pair, within_row):
    row = 2 * row_pair
    col = 3 * (within_row // 2)
    if within_row % 2:
        return ((row + 1, col + 2), (row + 1, col + 1), (row, col + 2))
    return ((row, col), (row, col + 1), (row + 1, col))


def reconstruct(rows):
    """Use each unit's upper-row anchor and check the whole physical cover."""
    assert len(rows) % 2 == 0
    answer, covered = [], set()
    for pair, upper in enumerate(rows[::2]):
        for col in range(len(upper)):
            if col % 3 == 1:
                continue
            within = 2 * (col // 3) + int(col % 3 == 2)
            cells = coordinates(pair, within)
            assert covered.isdisjoint(cells)
            digits = tuple(rows[r][c] for r, c in cells)
            assert all(digit in range(5) for digit in digits)
            covered.update(cells)
            answer.append(Trigram(pair, ('up', 'down')[within % 2], cells, digits,
                                  int(''.join(map(str, digits)), 5)))
    assert covered == {(r, c) for r, line in enumerate(rows) for c in range(len(line))}
    return answer


def layout(raw_row_widths):
    """Renderable synthetic stencil for one raw frame and ragged row pairs."""
    rows = []
    for width in raw_row_widths:
        blocks, up_only = divmod(width, 2)
        rows.extend(([0] * (3 * blocks + 2 * up_only), [0] * (3 * blocks + up_only)))
    return rows


def scatter(raw, stencil):
    """Write numeric trigrams to every coordinate of a checked stencil."""
    assert len(raw) == len(stencil)
    rows = defaultdict(dict)
    for value, slot in zip(raw, stencil):
        high, low = divmod(value, 25)
        middle, low = divmod(low, 5)
        for (r, c), digit in zip(slot.coordinates, (high, middle, low)):
            assert c not in rows[r] and 0 <= digit < 5
            rows[r][c] = digit
    return [[row[c] for c in range(len(row))] for _, row in sorted(rows.items())]


def plan(stencil):
    """Use the raw slots' offsets from physical row-pair starts after framing."""
    groups = defaultdict(list)
    for raw, slot in enumerate(stencil):
        if raw:
            groups[slot.row_pair].append(raw - 1)
    pairs, singletons, preceding = [], [], 0
    for group in groups.values():
        slots = {i: body for i, body in enumerate(group)}
        for pair in range(len(slots) // 2):
            pairs.append((slots[2 * pair], slots[2 * pair + 1], preceding + pair, pair))
        if len(slots) % 2:
            singletons.append(slots[len(slots) - 1])
        preceding += len(slots) // 2
    return tuple(pairs), tuple(singletons)


def pin(mask, phase):
    bit = int(PINS[phase % len(PINS)])
    return {'original': bit, 'zero': 0, 'complement': 1 - bit}[mask]


def chart(keyword, inventory):
    unique = [letter for i, letter in enumerate(keyword) if letter not in keyword[:i]]
    order = [ALPHABET.index(letter) for letter in unique]
    return [inventory[rank] for rank in order + sorted(set(range(SIZE)) - set(order))]


def destinations(pairs, length, reset, mask):
    """Map every logical index to its raw body slot by direct assignment."""
    destinations = list(range(length))
    for first, second, body_pair, row_pair in pairs:
        phase = body_pair if reset == 'body' else row_pair
        if pin(mask, phase):
            destinations[first] = second
            destinations[second] = first
    return destinations


def encode(text, frame, keyword, reset, mask, inventory, pairs):
    wheel = chart(keyword, inventory)
    output = [frame] + [None] * len(text)
    for t, (letter, destination) in enumerate(zip(text, destinations(pairs, len(text), reset, mask))):
        output[destination + 1] = wheel[(ALPHABET.index(letter) + t) % SIZE]
    assert all(value is not None for value in output)
    return output
