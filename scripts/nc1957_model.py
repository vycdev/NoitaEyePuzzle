"""Frame and structural controls for the Step 1957 Noita puzzle test."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from random import Random

from cz1759_model import prefix_lengths, signature_hits

CARDS = 83
SEAM_LIMIT = 4


class Components:
    def __init__(self):
        self.parents = {}

    def root(self, cell):
        parent = self.parents.setdefault(cell, cell)
        if parent != cell:
            self.parents[cell] = self.root(parent)
        return self.parents[cell]

    def join(self, left, right):
        a, b = sorted((self.root(left), self.root(right)))
        self.parents[b] = a


@dataclass(frozen=True)
class Frame:
    lengths: tuple
    forks: tuple
    windows: tuple

    def cells(self):
        return [(i, t) for i, n in enumerate(self.lengths) for t in range(n)]

    def seams(self):
        cells = {(i, s) for i, s, _, _, _ in self.windows}
        cells.update((j, t) for _, _, j, t, _ in self.windows)
        for i, j, depth in self.forks:
            if depth:
                cells.update(((i, depth - 1), (j, depth - 1)))
        return frozenset(cells)

    def cuts(self, protect_difference):
        cuts = [0] * len(self.lengths)
        for i, j, depth in self.forks:
            cuts[j] = max(cuts[j], depth + protect_difference)
            if protect_difference:
                cuts[i] = max(cuts[i], depth + 1)
        return cuts

    def adjacent(self):
        return [((i, t - 1), (i, t)) for i, n in enumerate(self.lengths) for t in range(1, n)]

    def protected(self):
        result = set(self.seams())
        for i, cut in enumerate(self.cuts(True)):
            result.update((i, t) for t in range(cut))
        for i, s, j, t, width in self.windows:
            for row, start in ((i, s), (j, t)):
                result.update((row, k) for k in range(max(0, start - 1), min(self.lengths[row], start + width + 1)))
        return result


def cell_value(cipher, cell):
    i, t = cell
    return cipher[i][t]


def score(cipher, frame):
    return len({cell_value(cipher, cell) for cell in frame.seams()})


def audit(cipher, frame, exact_windows):
    assert tuple(map(len, cipher)) == frame.lengths
    assert prefix_lengths(cipher) == list(frame.forks)
    assert all(0 <= glyph < CARDS for body in cipher for glyph in body)
    assert all(cell_value(cipher, a) != cell_value(cipher, b) for a, b in frame.adjacent())
    if exact_windows == "anchors":
        assert set(frame.windows) <= set(signature_hits(cipher))
    elif exact_windows:
        assert signature_hits(cipher) == list(frame.windows)


def refill(cipher, frame, rng, allowed, tick, cap):
    """Keep the fork tree and every nominated detector window through a refill."""
    pinned = frame.protected()
    target = set(frame.windows)
    for attempt in range(1, cap + 1):
        tick()
        trial = [row.copy() for row in cipher]
        for i, row in enumerate(trial):
            for t in range(len(row)):
                if (i, t) in pinned:
                    continue
                neighbors = (row[t - 1] if t else None, row[t + 1] if t + 1 < len(row) else None)
                row[t] = rng.choice([g for g in allowed(i, t) if g not in neighbors])
        if target <= set(signature_hits(trial)):
            audit(trial, frame, "anchors")
            return trial, attempt
    raise TimeoutError(f"Layout exhausted {cap} background refills")


def chart(order, palette, previous, seam):
    return [glyph for glyph in order if glyph != previous and (not seam or glyph in palette)]


def frame_code(rows, frame, order, palette, *, inverse):
    """At seams use a four-glyph rank chart. Else use the full repeat-free chart."""
    assert sorted(order) == list(range(CARDS)) and len(palette) == SEAM_LIMIT
    seams = frame.seams()
    result = []
    for i, body in enumerate(rows):
        previous = None
        line = []
        for t, item in enumerate(body):
            allowed = chart(order, palette, previous, (i, t) in seams)
            if inverse:
                line.append(allowed.index(item))
                previous = item
            else:
                assert 0 <= item < len(allowed)
                previous = allowed[item]
                line.append(previous)
        result.append(line)
    return result


def select_check(cipher, frame, order, palette):
    """Independent rank arithmetic for the supplied-key plant control."""
    ranks = {glyph: rank for rank, glyph in enumerate(order)}
    seams = frame.seams()
    result = []
    for i, body in enumerate(cipher):
        row = []
        previous = None
        for t, glyph in enumerate(body):
            domain = palette if (i, t) in seams else ranks
            assert glyph in domain and glyph != previous
            row.append(sum(ranks[g] < ranks[glyph] for g in domain if g != previous))
            previous = glyph
        result.append(row)
    return result


def relabel(cipher, frame, rng, mode):
    """Leave the opening tree and all within-window equalities intact."""
    assert mode in {"message", "blocks"}
    output = []
    for i, (body, cut) in enumerate(zip(cipher, frame.cuts(True), strict=True)):
        if mode == "message":
            blocks = [(cut, len(body))]
        else:
            spans = [(s, s + w) for a, s, b, t, w in frame.windows if a == i]
            spans.extend((t, t + w) for a, s, b, t, w in frame.windows if b == i)
            spans = sorted((max(cut, s - 1), min(len(body), t + 1)) for s, t in spans if t > cut)
            merged = []
            for start, stop in spans:
                if merged and start < merged[-1][1]:
                    merged[-1] = (merged[-1][0], max(merged[-1][1], stop))
                else:
                    merged.append((start, stop))
            blocks = []
            for start, stop in merged:
                blocks.extend((k, k + 1) for k in range(cut, start))
                blocks.append((start, stop))
                cut = stop
            blocks.extend((k, k + 1) for k in range(cut, len(body)))
        if not blocks:
            output.append(body.copy())
            continue
        pinned = set(body[:blocks[0][0]])
        row = body.copy()
        movable = [g for g in range(CARDS) if g not in pinned]
        for start, stop in blocks:
            used = sorted(set(body[start:stop]) - pinned)
            first = body[start]
            if start and first in used:
                first_image = rng.choice([g for g in movable if g != row[start - 1]])
                order = [first] + [g for g in used if g != first]
                image = [first_image] + rng.sample([g for g in movable if g != first_image], len(used) - 1)
            else:
                order = used
                image = rng.sample(movable, len(used))
            permutation = dict(zip(order, image, strict=True))
            row[start:stop] = [permutation.get(g, g) for g in body[start:stop]]
        output.append(row)
    return output


def exact_relabel(cipher, frame, rng, mode, tick, cap, *, full_profile):
    target = set(signature_hits(cipher)) if full_profile else set(frame.windows)
    for attempt in range(1, cap + 1):
        tick()
        trial = relabel(cipher, frame, rng, mode)
        if any(a == b for body in trial for a, b in zip(body, body[1:])):
            continue
        found = set(signature_hits(trial))
        if found == target or (not full_profile and target <= found):
            assert prefix_lengths(trial) == list(frame.forks)
            return trial, attempt
    raise TimeoutError(f"No exact window-preserving {mode} shuffle within {cap} draws")


def layout(frame, rng):
    """Create independent ranks on the shared opening and declared source copies."""
    cells = Components()
    for i, j, depth in frame.forks:
        for t in range(depth):
            cells.join((i, t), (j, t))
    for i, s, j, t, width in frame.windows:
        for offset in range(width):
            cells.join((i, s + offset), (j, t + offset))
    groups = {}
    for cell in frame.cells():
        root = cells.root(cell)
        if root not in groups:
            groups[root] = rng.randrange(27)
    for t in sorted({d for _, _, d in frame.forks}):
        nodes = defaultdict(set)
        for i, j, depth in frame.forks:
            if depth == t:
                branch = cells.root((i, t - 1))
                nodes[branch].update((cells.root((i, t)), cells.root((j, t))))
        for roots in nodes.values():
            for root, rank in zip(sorted(roots), rng.sample(range(27), len(roots)), strict=True):
                groups[root] = rank
    return [[groups[cells.root((i, t))] for t in range(n)] for i, n in enumerate(frame.lengths)]
