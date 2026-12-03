"""Independent string, interval, and literal cell reference implementations."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import fsum, log
import unicodedata

from cross_region import literal as w129_cross
from phase import (ATLAS, LABELS, LENGTHS, NAMES, SPLIT, TEST, TRAIN, Analysis, components,
                   equal_distances, fold)
from source import BOOK
from experiment import PERIODS, REGIONS


def literal_groups():
    table = ATLAS.read_text().split("## Passage table")[1].split("## Context termination table")[0]
    masked = [set(range(24)) for _ in LENGTHS]
    tag_count = 0
    for line in table.splitlines():
        bits = [x.strip() for x in line.split("|")]
        if len(bits) < 3 or not bits[1].startswith("P"):
            continue
        tag_count += 1
        for interval in bits[2].split(" / "):
            name, extent = interval.split(" ")
            a, b = map(int, extent[1:-1].split(","))
            masked[NAMES.index(name)].update(range(a, b))
    assert tag_count == 18
    return tuple(tuple(t for t in range(length) if t not in blocked)
                 for length, blocked in zip(LENGTHS, masked))


def tokenize_literal(string):
    line = unicodedata.normalize("NFC", string).casefold()
    buffer = []
    for pos, char in enumerate(line):
        if char.isalpha():
            buffer.append(char)
        elif char in "'’" and buffer and pos + 1 < len(line) and line[pos + 1].isalpha():
            continue
        elif buffer:
            yield "".join(buffer)
            buffer.clear()
    if buffer:
        yield "".join(buffer)


def verify_library():
    verses = []
    lines = BOOK.read_text(encoding="utf-8-sig").splitlines()
    for line in lines:
        if line.startswith("*** END OF THE PROJECT GUTENBERG"):
            break
        tokens = line.strip().split()
        if len(tokens) == 2 and tokens[1] == "runo" and tokens[0].isalpha():
            verses.append([])
        elif verses:
            verses[-1].extend(tokenize_literal(line))
    assert len(verses) == 50
    training = Counter()
    training_legal = Counter()
    later = Counter()
    source_records = set()
    for i, words in enumerate(verses, 1):
        coordinates = [0]
        for word in words:
            coordinates.append(coordinates[-1] + len(word))
        for width in range(2, 6):
            by_words = {}
            for start in range(len(words) - width + 1):
                size = coordinates[start + width] - coordinates[start]
                if not 4 <= size <= 16:
                    continue
                chosen = tuple(words[start:start + width])
                seen = by_words.setdefault(chosen, [])
                for prior in seen:
                    d = coordinates[start] - prior
                    if d < size:
                        continue
                    donor = "".join(chosen)
                    legal = all(donor[k - 1] != donor[k] for k in range(1, size))
                    if i <= 15:
                        training[size, d] += 1
                        if legal:
                            training_legal[size, d] += 1
                    else:
                        later["pair_occurrences"] += 1
                        if d <= 101 and legal:
                            later["eligible_literal_pairs"] += 1
                            source_records.add((chosen, i, (prior, coordinates[start])))
                seen.append(coordinates[start])
    return training, training_legal, later, source_records


def source_cells(donor):
    return {(donor.source.runo, k) for t in donor.source.starts
            for k in range(t, t + sum(map(len, donor.source.words)))}


def literal_closure(donors):
    coverage = [source_cells(donor) for donor in donors]
    literals = ["".join(d.source.words) for d in donors]
    graph = {i: {j for j in range(len(donors))
                 if literals[i] == literals[j] or coverage[i].intersection(coverage[j])}
             for i in range(len(donors))}
    for i in graph:
        frontier = [i]
        reached = {i}
        while frontier:
            k = frontier.pop()
            for neighbor in graph[k] - reached:
                reached.add(neighbor)
                frontier.append(neighbor)
        for placement in [donors[i].registration.anchor, donors[i].registration.receiver]:
            for t in range(placement.start, placement.start + len(literals[i])):
                yield (placement.body, t), min(reached)


def literal_counts(packet, cells, family_ids):
    result = {variant: {r: {p: [0, 0, 0, 0] for p in PERIODS} for r in REGIONS}
              for variant in ("plain", "oracle")}
    for i in TEST:
        for j in TEST:
            if j <= i:
                continue
            for a in cells[i]:
                for b in cells[j]:
                    fa, fb = family_ids.get((i, a)), family_ids.get((j, b))
                    matches = int(packet[i][a] == packet[j][b])
                    allowed = ("plain", "oracle") if fa is None or fa != fb else ("plain",)
                    if a < SPLIT <= b or b < SPLIT <= a:
                        region = "cross"
                    elif a < SPLIT:
                        region = "early"
                    else:
                        region = "late"
                    for variant in allowed:
                        for name in ("all", region):
                            for p in PERIODS:
                                row = result[variant][name][p]
                                if a % p == b % p:
                                    row[0] += matches
                                    row[1] += 1
                                row[2] += matches
                                row[3] += 1
    return {variant: {name: {p: tuple(row) for p, row in counts.items()}
                      for name, counts in by_region.items()} for variant, by_region in result.items()}


def literal_fold(packet, cells, families):
    scores, losses = [], []
    for p in PERIODS:
        loss_terms = []
        likelihood = Fraction(1)
        for body in TEST:
            for t in cells[body]:
                group = families.get((body, t))
                labels = [packet[i][j] for i in TRAIN for j in cells[i] if j % p == t % p
                          and (group is None or families.get((i, j)) != group)]
                matches = labels.count(packet[body][t])
                likelihood *= Fraction(matches + 1, len(labels) + LABELS)
                loss_terms.append(log((len(labels) + LABELS) / (matches + 1)))
        scores.append(likelihood)
        losses.append(fsum(loss_terms) / len(loss_terms))
    return {"winner": 17 if scores[0] >= scores[1] else 34, "losses": losses}


def literal_rank(current, target):
    def score(row):
        return Fraction(row[0], row[1]) - Fraction(row[2], row[3])
    return max(map(score, current.values())) >= max(map(score, target.values()))


def check_w129(packet, runs, observed):
    analysis = Analysis(runs)
    assert w129_cross(packet, analysis) == observed["plain"]["cross"][17]
    for name in ("test", "early", "late"):
        row = observed["plain"]["all" if name == "test" else name]
        for period in PERIODS:
            assert row[period] == components(equal_distances(packet, *analysis.groups[name]),
                                             analysis.geometry[name], period)
    return fold(packet, analysis.cells, 17)


def check_null(original, sample, cells, donors, changed, rounded, prior):
    masked = [set(range(len(body))) - set(eligible) for body, eligible in zip(original, cells)]

    def cell_values(packet, tracts):
        points = {}
        for donor in tracts:
            for site in [donor.registration.anchor, donor.registration.receiver]:
                for i, expected in enumerate(donor.glyphs, site.start):
                    assert i not in masked[site.body]
                    assert (site.body, i) not in points
                    assert expected == packet[site.body][i]
                    points[site.body, i] = expected
        return [[[packet[b][t] for t in eligible if (b, t) not in points and predicate(t)]
                 for predicate in (lambda t: t < SPLIT, lambda t: t >= SPLIT)]
                for b, eligible in enumerate(cells)]

    before, after = cell_values(original, donors), cell_values(sample, changed)
    assert all(Counter(x) == Counter(y) for a, b in zip(before, after) for x, y in zip(a, b))
    for b, body in enumerate(sample):
        assert all(body[t] == original[b][t] for t in masked[b])
        assert all(body[i - 1] != body[i] for i in range(1, len(body)))
    for i, (a, b) in enumerate(zip(donors, changed)):
        initial, target = a.registration, b.registration
        assert a.source == b.source and a.glyphs == b.glyphs
        assert (initial.anchor, initial.body, initial.length) == (target.anchor, target.body, target.length)
        assert any(lo <= abs(initial.raw_offset) <= hi and lo <= abs(target.raw_offset) <= hi
                   for lo, hi in ((1, 33), (34, 67), (68, 101)))
        shift = target.receiving_start - target.anchor.start
        expected = min(range(-119, 120, 17), key=lambda x: (abs(x - target.raw_offset), x)) if rounded else target.raw_offset
        assert expected == shift and prior[target.length, abs(target.raw_offset)] > 0
        assert target.anchor.start + target.length <= SPLIT
        if i == 0:
            assert target.anchor.body == 6 and target.body in (7, 8)
            assert target.receiving_start >= SPLIT
        else:
            assert target.anchor.body in TRAIN and target.body in TEST
            assert target.receiving_start + target.length <= SPLIT
    sites = [(site.body, x) for donor in changed for site in (donor.registration.anchor, donor.registration.receiver)
             for x in (site.start, site.start + donor.registration.length)]
    assert not any(a == b for a, b in combinations(sites, 2))
