"""Explicit inverse-rank and affected-position certificates for W326."""

from bisect import bisect_right
from dataclasses import dataclass
from itertools import accumulate, cycle

from adapters import ADAPTERS, ALPHABET
from corpus import triangles


SIZE = 83
RANK = {char: i for i, char in enumerate(ALPHABET)}
PINS = "110011110100111100101001010110"
KEYS = ("HIISIANVIL", "SUMMONPORTAL")


def segments(sizes):
    ends = tuple(accumulate(sizes, initial=0))
    return tuple((left, right) for left, right in zip(ends, ends[1:]) if left != right)


@dataclass
class Geometry:
    widths: tuple
    spans: tuple
    row_ids: tuple
    pairs: tuple
    singletons: tuple
    stencil: list
    sites: list


def geometry(length, packet, leg):
    first = 128 + (packet + leg) % 5
    widths = ([1, first] if (packet + leg) % 4 == 0 else [first])
    widths += [1, 7 + (packet + leg) % 4, 2, 5]
    remainder = length + 1 - sum(widths)
    for size in cycle((7, 9, 11, 12)):
        widths.append(min(size, remainder))
        remainder -= widths[-1]
        if remainder == 0:
            break

    return geometry_from_widths(widths)


def geometry_from_widths(widths):
    length = sum(widths) - 1
    swaps = ADAPTERS["W222"]
    carry = ADAPTERS["W279"]
    rows = swaps.replay.layout(widths)
    stencil = swaps.replay.reconstruct(rows)
    sites = carry.replay.pupil_sites(rows)
    assert [entry.coordinates for entry in stencil] == sites
    assert [tuple(map(tuple, entry["coordinates"])) for entry in triangles(rows)] == sites
    row_ids = tuple(row for row, width in enumerate(widths)
                    for _ in range(width - int(row == 0)))
    assert row_ids == tuple(entry.row_pair for entry in stencil[1:])
    pairs, singletons = swaps.trial.physical_plan(row_ids)
    assert (pairs, singletons) == swaps.replay.plan(stencil)
    spans = segments((widths[0] - 1, *widths[1:]))
    assert list(spans) == carry.row.physical_ranges(rows)
    assert len(stencil) == length + 1
    return Geometry(tuple(widths), spans, row_ids, pairs, singletons, stencil, sites)


def physical_check(raw, geom):
    rows = ADAPTERS["W222"].replay.scatter(raw, geom.stencil)
    assert [entry["value"] for entry in triangles(rows)] == raw
    assert ADAPTERS["W279"].replay.read_pupils(rows, geom.sites) == raw
    rebuilt = ADAPTERS["W279"].replay.render_pupils(raw, list(map(len, rows)), geom.sites)
    assert rebuilt == rows


def order(keyword, chart):
    prefix = [RANK[char] for char in dict.fromkeys(keyword)]
    return dict(zip((chart[rank] for rank in prefix + [r for r in range(SIZE) if r not in prefix]),
                    range(SIZE)))


def clock(key, schedule, position):
    t = max(position - 1, 0) if schedule == "late" else position
    cycles, within = divmod(t, 27)
    skips = 0 if schedule == "unbroken" else 6 * cycles + bisect_right((1, 5, 7, 15, 20), within)
    return RANK[key[(t + skips) % len(key)]]


def pin_index(position, frame, origin):
    return (position + (frame if origin == "frame" else 0)) % len(PINS)


def translations(arm, geom, setting, chart, frame):
    """For scalar and swap arms, return (logical index, chart, shift) per raw body input."""
    n = len(geom.row_ids)
    if arm == "W004":
        chart_rank = {glyph: r for r, glyph in enumerate(chart)}
        return [(pos, chart_rank, clock(*setting, pos)) for pos in range(n - 1)]
    if arm == "W170":
        origin, assignment, step = setting
        charts = [order(keyword, chart) for keyword in KEYS]
        return [(pos, charts[int(PINS[pin_index(pos, frame, origin)]) ^ assignment], step * pos)
                for pos in range(n)]
    mask, keyword, reset = setting
    chart_rank = order(keyword, chart)
    targets = list(range(n))
    preceding_pairs = 0
    for start, stop in geom.spans:
        pair_count = (stop - start) // 2
        for offset in range(pair_count):
            phase = offset + (preceding_pairs if reset == "body" else 0)
            bit = PINS[phase % len(PINS)]
            a = start + 2 * offset
            if (mask, bit) in (("original", "1"), ("complement", "0")):
                targets[a:a + 2] = [a + 1, a]
        preceding_pairs += pair_count
    return [(target, chart_rank, target) for target in targets]


def blocks(arm, geom, width):
    spans = geom.spans if arm.endswith("-row") else ((0, len(geom.row_ids)),)
    return tuple((start, min(stop, start + width))
                 for left, stop in spans for start in range(left, stop, width))


def block_trace(digits, endian, delta, digitwise):
    """Derive each output from lower-digit quotient, without either codec's loop."""
    low_first = digits if endian == "little" else digits[::-1]
    result = []
    for j, digit in enumerate(low_first):
        base = SIZE ** j
        lower = sum(lower_digit * SIZE ** k for k, lower_digit in enumerate(low_first[:j]))
        quotient = (1 if delta > 0 else -1) * (111 // base) if digitwise else (lower + delta) // base
        result.append((digit + quotient) % SIZE)
    return result if endian == "little" else result[::-1]


class Trace:
    def __init__(self, arm, geom, setting, chart, frame):
        self.offset = 2 if arm == "W004" else 1
        self.rank = dict(zip(chart, range(SIZE)))
        self.n = len(geom.row_ids) + 1 - self.offset
        self.setting = setting
        self.scalars = None
        self.block_at = {}
        if arm.startswith("W279"):
            self.width, self.endian, self.mode = setting
            self.delta = 111 if self.mode == "add" else -111
            self.blocks = blocks(arm, geom, self.width)
            self.block_at = {pos: (left, right) for left, right in self.blocks for pos in range(left, right)}
        else:
            self.scalars = translations(arm, geom, setting, chart, frame)

    def decode(self, raw):
        if self.scalars is None:
            return "".join(self.block_text(raw[left + self.offset:right + self.offset])
                           for left, right in self.blocks)
        result = [""] * self.n
        for pos, (dest, chart, shift) in enumerate(self.scalars):
            result[dest] = ALPHABET[(chart[raw[pos + self.offset]] - shift) % SIZE]
        return "".join(result)

    def block_text(self, glyphs):
        digits = [self.rank[glyph] for glyph in glyphs]
        output = block_trace(digits, self.endian, self.delta, self.mode == "digitwise")
        return "".join(ALPHABET[digit] for digit in output)

    def mutation(self, raw, original, raw_index, replacement):
        pos = raw_index - self.offset
        if self.scalars is not None:
            dest, chart, shift = self.scalars[pos]
            return dest, original[dest:dest + 1], ALPHABET[(chart[replacement] - shift) % SIZE]
        left, right = self.block_at[pos]
        block = raw[left + self.offset:right + self.offset]
        block[pos - left] = replacement
        return left, original[left:right], self.block_text(block)


def changed_positions(left, right):
    assert len(left) == len(right)
    return [i for i, (a, b) in enumerate(zip(left, right)) if a != b]
