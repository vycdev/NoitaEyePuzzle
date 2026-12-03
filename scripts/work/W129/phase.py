"""Pair coincidence, shared-phase prediction, and mask geometry for W129."""

from itertools import combinations
from math import log, prod
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LABELS = 83
OPENING = 24
TRAIN = tuple(range(6))
TEST = tuple(range(6, 9))
PERIODS = tuple(range(2, 41))
SPLIT = 46


def atlas_rows():
    pattern = re.compile(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \|",
        re.MULTILINE,
    )
    rows = []
    for tag, a, lo, hi, b, start, end, offset, length in pattern.findall(ATLAS.read_text()):
        ends = ((NAMES.index(a), int(lo), int(hi)), (NAMES.index(b), int(start), int(end)))
        assert int(start) - int(lo) == int(offset)
        assert all(OPENING <= first < last <= LENGTHS[i] and last - first == int(length)
                   for i, first, last in ends)
        rows.append((tag, ends))
    assert [tag for tag, _ in rows] == [f"P{i:02d}" for i in range(1, 19)]
    return rows


def mask_runs(rows):
    """Combine the published runs and return the gaps without closing them."""
    masked = [[(0, OPENING)] for _ in NAMES]
    for _, ends in rows:
        for body, lo, hi in ends:
            masked[body].append((lo, hi))
    gaps = []
    for intervals, length in zip(masked, LENGTHS):
        body_gaps = []
        cursor = 0
        for lo, hi in sorted(intervals):
            if cursor < lo:
                body_gaps.append((cursor, lo))
            cursor = max(cursor, hi)
        if cursor < length:
            body_gaps.append((cursor, length))
        gaps.append(tuple(body_gaps))
    return tuple(gaps)


def positions(runs):
    return tuple(tuple(t for lo, hi in body for t in range(lo, hi)) for body in runs)


def accepted_pairs(cells, group, minimum):
    return tuple((i, j) for i, j in combinations(group, 2)
                 if len(cells[i]) >= minimum and len(cells[j]) >= minimum)


def distance_histogram(cells, pairs):
    counts = [0] * max(LENGTHS)
    for i, j in pairs:
        for a in cells[i]:
            for b in cells[j]:
                counts[abs(a - b)] += 1
    return counts


def equal_distances(packet, cells, pairs):
    by_label = []
    for body, eligible in zip(packet, cells):
        occurrences = {}
        for position in eligible:
            occurrences.setdefault(body[position], []).append(position)
        by_label.append(occurrences)
    counts = [0] * max(LENGTHS)
    for i, j in pairs:
        left, right = by_label[i], by_label[j]
        for label in left.keys() & right.keys():
            for a in left[label]:
                for b in right[label]:
                    counts[abs(a - b)] += 1
    return counts


def components(equal, total, p):
    return (sum(equal[::p]), sum(total[::p]), sum(equal), sum(total))


def ratio(counts):
    """Exact signed excess, returned as an unreduced (numerator, denominator)."""
    same_equal, same_total, all_equal, all_total = counts
    if not same_total or not all_total:
        return None
    return (same_equal * all_total - all_equal * same_total, same_total * all_total)


def at_least(a, b):
    return a[0] * b[1] >= b[0] * a[1]


def non_double(sequence):
    return all(a != b for a, b in zip(sequence, sequence[1:]))


LOG = tuple(log(x) if x else 0.0 for x in range(sum(LENGTHS) + LABELS + 1))


def likelihood(packet, cells, period):
    """Return held-out per-cell loss and exact unnormalized likelihood ratio."""
    counts = [[1] * LABELS for _ in range(period)]
    totals = [LABELS] * period
    for i in TRAIN:
        for t in cells[i]:
            phase = t % period
            counts[phase][packet[i][t]] += 1
            totals[phase] += 1
    numerators, denominators = [], []
    loss = 0.0
    for i in TEST:
        for t in cells[i]:
            phase = t % period
            n, d = counts[phase][packet[i][t]], totals[phase]
            numerators.append(n)
            denominators.append(d)
            loss += LOG[d] - LOG[n]
    if not denominators:
        return None
    return loss / len(denominators), (prod(numerators), prod(denominators))


def fold(packet, cells, p):
    small = likelihood(packet, cells, p)
    large = likelihood(packet, cells, 2 * p)
    if small is None or large is None:
        return None
    return {"periods": (p, 2 * p), "winner": p if at_least(small[1], large[1]) else 2 * p,
            "losses": (small[0], large[0])}


class Analysis:
    def __init__(self, runs):
        self.runs = runs
        self.cells = positions(runs)
        early = tuple(tuple(t for t in body if t < SPLIT) for body in self.cells)
        late = tuple(tuple(t for t in body if t >= SPLIT) for body in self.cells)
        self.groups = {
            "train": (self.cells, accepted_pairs(self.cells, TRAIN, 30)),
            "test": (self.cells, accepted_pairs(self.cells, TEST, 1)),
            "early": (early, accepted_pairs(early, TEST, 1)),
            "late": (late, accepted_pairs(late, TEST, 1)),
        }
        self.geometry = {name: distance_histogram(cells, pairs)
                         for name, (cells, pairs) in self.groups.items()}

    def evaluate(self, packet, detailed=False):
        train_distances = equal_distances(packet, *self.groups["train"])
        train_geometry = self.geometry["train"]
        total, equal = sum(train_geometry), sum(train_distances)
        chosen = None
        best_rate = None
        menu = []
        for p in PERIODS:
            same_total, same_equal = sum(train_geometry[::p]), sum(train_distances[::p])
            if detailed:
                menu.append((same_equal, same_total, equal, total))
            if same_total and (best_rate is None or
                               same_equal * best_rate[1] > best_rate[0] * same_total):
                chosen, best_rate = p, (same_equal, same_total)
        if chosen is None:
            return None
        raw = {}
        for name in ("test", "early", "late"):
            equal = equal_distances(packet, *self.groups[name])
            raw[name] = components(equal, self.geometry[name], chosen)
        scores = {name: ratio(value) for name, value in raw.items()}
        losses = fold(packet, self.cells, chosen)
        if any(value is None for value in scores.values()) or losses is None:
            return None
        output = {"nomination": chosen, "components": raw, "scores": scores, "fold": losses}
        if detailed:
            output.update(menu=menu, phase_blind_loss=likelihood(packet, self.cells, 1)[0])
        return output
