"""Literal replays for the guarded period comparison."""

from collections import Counter
from fractions import Fraction

from edge_plants import ATLAS, LENGTHS, OPENING, SPLIT, TRAIN, TEST, GUARDS, positions
from phase import NAMES
from conditional import BODY_STARTS


def masks_from_physical_indices(base_runs, masks):
    table = ATLAS.read_text().split("## Passage table", 1)[1].split("## Context termination table", 1)[0]
    endpoints = [list() for _ in NAMES]
    for line in table.splitlines():
        if not line.startswith("| P"):
            continue
        columns = line.split("|")
        for leg in columns[2].split("/"):
            name, interval = leg.strip().split()
            first, last = map(int, interval.strip("[)").split(","))
            assert last - first == int(columns[4])
            endpoints[NAMES.index(name)].append(set(range(first + 1, last + 1)))
    assert sum(map(len, endpoints)) == 36
    expected_base = []
    expected = {width: [] for width in GUARDS}
    for length, groups in zip(LENGTHS, endpoints):
        body = tuple(index for index in range(OPENING + 1, length + 1)
                     if not any(index in core for core in groups))
        expected_base.append(tuple(index - 1 for index in body))
        for width in GUARDS:
            retained = tuple(index - 1 for index in body if index != length
                             and all(abs(index - endpoint) > width + 1
                                     for core in groups for endpoint in (min(core), max(core))))
            expected[width].append(retained)
    assert tuple(expected_base) == positions(base_runs)
    assert all(tuple(expected[width]) == masks[width] for width in GUARDS)
    return {"atlas_legs": 36, "atlas_edges": 72, "independent_body_counts": {
        "base": list(map(len, expected_base)),
        **{str(width): list(map(len, expected[width])) for width in GUARDS},
    }}


class LiteralPairs:
    def __init__(self, cells):
        self.pairs = []
        self.n17 = self.n34 = 0
        for b in TRAIN:
            for other in TEST:
                for t in cells[b]:
                    for u in cells[other]:
                        d = abs(t - u)
                        same17 = d % 17 == 0
                        same34 = d % 34 == 0
                        self.pairs.append((BODY_STARTS[b] + t, BODY_STARTS[other] + u, same17, same34))
                        self.n17 += same17
                        self.n34 += same34

    def counts(self, content):
        a17 = a34 = total = 0
        for left, right, same17, same34 in self.pairs:
            if content[left] == content[right]:
                a17 += same17
                a34 += same34
                total += 1
        return {17: (a17, self.n17, total, len(self.pairs)),
                34: (a34, self.n34, total, len(self.pairs))}


def fraction_stats(counts):
    equal17, n17, overall_equal, overall_size = counts[17]
    equal34, n34, overall_equal34, overall_size34 = counts[34]
    assert (overall_equal, overall_size) == (overall_equal34, overall_size34)
    assert n17 > n34 > 0 and overall_size >= n17
    baseline = Fraction(overall_equal, overall_size)
    maximum = max(Fraction(equal17, n17), Fraction(equal34, n34)) - baseline
    refinement = Fraction(equal34, n34) - Fraction(equal17 - equal34, n17 - n34)
    return maximum, refinement


def exact_rank(rows, observed, index):
    target = fraction_stats(observed)[index]
    return 1 + sum(fraction_stats(row)[index] >= target for row in rows)


class ShuffleAudit:
    def __init__(self, cells, original, law):
        eligible = {base + p for base, row in zip(BODY_STARTS, cells) for p in row}
        self.groups = {}
        self.adjacencies = []
        self.fixed = {}
        for b, (base, length) in enumerate(zip(BODY_STARTS, LENGTHS)):
            self.adjacencies.extend(range(base + 1, base + length))
            for t in range(length):
                position = base + t
                if position not in eligible:
                    self.fixed[position] = original[position]
                    continue
                if law == "uniform":
                    key = (b, t < SPLIT)
                else:
                    key = (b in TRAIN, t % 17)
                self.groups.setdefault(key, []).append(position)
        self.before = {key: Counter(original[t] for t in group) for key, group in self.groups.items()}

    def check(self, drawn):
        assert all(drawn[t] == value for t, value in self.fixed.items())
        assert all(drawn[t - 1] != drawn[t] for t in self.adjacencies)
        for key, group in self.groups.items():
            assert Counter(drawn[t] for t in group) == self.before[key]


def check_plant(layout, donor, edited, packets, masks, coverage, alias, base):
    size, anchor, receiver, left_edge, right_edge, _ = layout
    assert donor.sites == (anchor, receiver) and len(donor.glyphs) == size
    assert donor.source.separation >= size
    assert (receiver.start - anchor.start) % alias == 0 and receiver.start != anchor.start
    original_labels = donor.glyphs
    for i, letter in enumerate(donor.source.donor):
        for j, other in enumerate(donor.source.donor):
            assert (letter == other) == (original_labels[i] == original_labels[j])
    for site, edge, role in ((anchor, left_edge, "anchor"), (receiver, right_edge, "receiver")):
        assert site.body == edge.body
        occupied = set(range(site.start, site.start + size))
        assert occupied <= set(base[site.body])
        assert all((1 <= edge.boundary - t <= 8 if edge.outside == "left"
                    else 0 <= t - edge.boundary < 8) for t in occupied)
        assert max(occupied) < SPLIT or min(occupied) >= SPLIT
        guarded = set(range(max(0, site.start - 1), min(LENGTHS[site.body], site.start + size + 1)))
        for width, cells in masks.items():
            compared = set(cells[site.body])
            check = coverage[width]["sites"][role]
            assert sorted(t - site.start for t in occupied & compared) == check["unmasked_offsets"]
            assert sorted((guarded - occupied) & compared) == check["unmasked_borders"]
        assert guarded.isdisjoint(masks[8][site.body])
    for arm, packet in packets.items():
        assert tuple(map(len, packet)) == LENGTHS
        assert all(a != b for row in packet for a, b in zip(row, row[1:]))
        if arm == "neither":
            continue
        first = packet[anchor.body][anchor.start:anchor.start + size]
        second = packet[receiver.body][receiver.start:receiver.start + size]
        mismatches = [i for i, (a, b) in enumerate(zip(first, second)) if a != b]
        assert first == original_labels and mismatches == ([] if edited is None else [edited[0]])
        if edited is not None:
            assert second[edited[0]] == edited[1] and edited[1] not in first
