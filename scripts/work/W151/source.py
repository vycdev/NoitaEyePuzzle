"""Kalevala occurrence pairs and the frozen registration law for W151."""

from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import re
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W129"))
from phase import ROOT, SPLIT, TEST, TRAIN

BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
HEADER = re.compile(r"\s*([^\W\d_]+) runo\s*$")
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")
BANDS = (33, 67, 101)


@dataclass(frozen=True)
class SourcePair:
    words: tuple
    runo: int
    starts: tuple

    @property
    def donor(self):
        return "".join(self.words)

    @property
    def separation(self):
        return self.starts[1] - self.starts[0]


@dataclass(frozen=True)
class Site:
    body: int
    start: int


@dataclass(frozen=True)
class Registration:
    length: int
    anchor: Site
    body: int
    raw_offset: int
    receiving_start: int

    @property
    def receiver(self):
        return Site(self.body, self.receiving_start)

    @property
    def stratum(self):
        return self.length, separation_band(self.raw_offset)

    @property
    def condition(self):
        return self.stratum, self.anchor, self.body


class Weighted:
    def __init__(self, rows):
        self.items = []
        self.cumulative = [0]
        for item, weight in rows:
            assert weight > 0
            self.items.append(item)
            self.cumulative.append(self.cumulative[-1] + weight)

    def draw(self, rng):
        return self.items[bisect_right(self.cumulative, rng.randrange(self.cumulative[-1])) - 1]

    def rows(self):
        return zip(self.items, (b - a for a, b in zip(self.cumulative, self.cumulative[1:])))


def runos(last):
    number = 0
    words = []
    with BOOK.open(encoding="utf-8-sig") as file:
        for line in file:
            if HEADER.fullmatch(line) or line.startswith("*** END OF THE PROJECT GUTENBERG"):
                if number:
                    yield number, words
                number += 1
                words = []
                if number > last:
                    return
            elif number:
                normalized = unicodedata.normalize("NFC", line).casefold()
                words.extend(word.replace("'", "").replace("’", "") for word in WORD.findall(normalized))
    raise ValueError(f"Missing paragraph boundary for runo {last}")


def occurrences(first, last):
    for number, tokens in runos(last):
        if number < first:
            continue
        groups = defaultdict(list)
        start = 0
        for index, word in enumerate(tokens):
            for width in range(2, 6):
                span = tuple(tokens[index:index + width])
                if len(span) < width:
                    break
                length = sum(map(len, span))
                if length > 16:
                    break
                if length >= 4:
                    groups[span].append(start)
            start += len(word)
        for span, starts in groups.items():
            size = sum(map(len, span))
            for a, b in combinations(starts, 2):
                if b - a >= size:
                    yield SourcePair(span, number, (a, b))


def separation_band(displacement):
    return next((upper for upper in BANDS if abs(displacement) <= upper), None)


def source_overlap(left, right):
    if left.donor == right.donor:
        return True
    if left.runo != right.runo:
        return False
    return any(a < b + len(right.donor) and b < a + len(left.donor)
               for a in left.starts for b in right.starts)


def calibration():
    histogram = Counter()
    legal = Counter()
    for pair in occurrences(1, 15):
        literal = pair.donor
        key = len(literal), pair.separation
        histogram[key] += 1
        if all(a != b for a, b in zip(literal, literal[1:])):
            legal[key] += 1
    assert histogram
    return histogram, legal


def heldout():
    pools = defaultdict(list)
    counts = Counter()
    for pair in occurrences(16, 50):
        literal = pair.donor
        band = separation_band(pair.separation)
        counts["pair_occurrences"] += 1
        if band is not None and all(a != b for a, b in zip(literal, literal[1:])):
            pools[len(literal), band].append(pair)
            counts["eligible_literal_pairs"] += 1
    return pools, counts


def rounded_offset(displacement):
    lower = (displacement // 17) * 17
    return lower if displacement - lower <= 17 - (displacement - lower) else lower + 17


def placements(runs, prior, sources, role, rounded):
    start_bodies, end_bodies = ((TEST[:1], TEST[1:]) if role == "cross" else (TRAIN, TEST))
    end_early = role == "local"

    def start_points(body, size, early):
        for lo, hi in runs[body]:
            for t in range(lo, hi - size + 1):
                if early and t + size <= SPLIT or not early and t >= SPLIT:
                    yield t

    for length in range(4, 17):
        for i in start_bodies:
            for a in start_points(i, length, True):
                for j in end_bodies:
                    for b in start_points(j, length, end_early):
                        shift = b - a
                        if rounded and shift % 17:
                            continue
                        raw = range(shift - 8, shift + 9) if rounded else (shift,)
                        for offset in raw:
                            weight = prior.get((length, abs(offset)), 0)
                            if weight and (length, separation_band(offset)) in sources:
                                assert (rounded_offset(offset) if rounded else offset) == shift
                                yield Registration(length, Site(i, a), j, offset, b), weight


def registration_tables(runs, prior, sources):
    proposals = {}
    conditions = {}
    for rounded in (False, True):
        for role in ("cross", "local"):
            rows = list(placements(runs, prior, sources, role, rounded))
            key = role, rounded
            proposals[key] = Weighted(rows)
            same_condition = defaultdict(list)
            for reg, weight in rows:
                same_condition[reg.condition].append((reg, weight))
            conditions[key] = {cell: Weighted(options) for cell, options in same_condition.items()}
    return proposals, conditions


def disjoint(registrations):
    sites = [(site, reg.length) for reg in registrations for site in (reg.anchor, reg.receiver)]
    return all(a.body != b.body or a.start + size_a < b.start or b.start + size_b < a.start
               for (a, size_a), (b, size_b) in combinations(sites, 2))
