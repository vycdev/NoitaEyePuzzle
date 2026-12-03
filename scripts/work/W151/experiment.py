"""Generate paired packets, reassign tracts, and score held-out recurrence."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import fsum, log, prod
import random

from source import Registration, SourcePair, disjoint, source_overlap
from phase import (LABELS, LENGTHS, SPLIT, TEST, TRAIN, at_least, non_double,
                   positions, ratio)
from observable17 import build


PERIODS = (17, 34)
REGIONS = ("all", "early", "late", "cross")
ARMS = ("copy_only", "clock17_copies", "clock34_copies", "neither")
REFERENCES = 199
CAP = 4096


@dataclass(frozen=True)
class Donor:
    registration: Registration
    source: SourcePair
    glyphs: tuple

    @property
    def sites(self):
        return self.registration.anchor, self.registration.receiver

    def cells(self):
        for site in self.sites:
            for index, value in enumerate(self.glyphs, site.start):
                yield (site.body, index), value

    def moved(self, new_registration):
        return Donor(new_registration, self.source, self.glyphs)


def donor_closure(donors):
    components = [[i] for i in range(len(donors))]
    for i, j in combinations(range(len(donors)), 2):
        if source_overlap(donors[i].source, donors[j].source) and components[i] != components[j]:
            merged = sorted(components[i] + components[j])
            for member in merged:
                components[member] = merged
    return {cell: components[i][0] for i, donor in enumerate(donors) for cell, _ in donor.cells()}


def fill_uniform(length, rng):
    if not length:
        return []
    previous = rng.randrange(LABELS)
    values = [previous]
    for _ in range(length - 1):
        next_label = rng.randrange(LABELS - 1)
        previous = next_label + (next_label >= previous)
        values.append(previous)
    return values


def uniform_carrier(donors, rng):
    tracts = [[] for _ in LENGTHS]
    for donor in donors:
        for site in donor.sites:
            tracts[site.body].append((site.start, donor.glyphs))
    packet = []
    for placements, length in zip(tracts, LENGTHS):
        body = []
        for start, glyphs in sorted(placements):
            body.extend(fill_uniform(start - len(body), rng))
            body.extend(glyphs)
        body.extend(fill_uniform(length - len(body), rng))
        packet.append(tuple(body))
    return tuple(packet)


def choose_donors(rounded, proposal, sources, rng):
    for _ in range(CAP):
        regs = [proposal[role, rounded].draw(rng) for role in ("cross", "local")]
        if not disjoint(regs):
            continue
        selected = [rng.choice(sources[reg.stratum]) for reg in regs]
        if source_overlap(*selected):
            continue
        donors = []
        for reg, source in zip(regs, selected):
            alphabet = sorted(set(source.donor))
            mapping = dict(zip(alphabet, rng.sample(range(LABELS), len(alphabet))))
            donors.append(Donor(reg, source, tuple(mapping[letter] for letter in source.donor)))
        return tuple(donors)
    raise TimeoutError("Cannot register two independent source donors")


def overlay(packet, donors):
    copies = [list(body) for body in packet]
    for donor in donors:
        for site in donor.sites:
            copies[site.body][site.start:site.start + len(donor.glyphs)] = donor.glyphs
    return tuple(map(tuple, copies))


def make_packets(index, rounded, proposals, sources, prefix, mass=.70):
    stem = f"{prefix}{index}"
    registers = random.Random(stem + "|source")
    carrier = random.Random(stem + "|uniform")
    for attempt in range(1, CAP + 1):
        donors = choose_donors(rounded, proposals, sources, registers)
        packet = uniform_carrier(donors, carrier)
        if all(map(non_double, packet)):
            break
    else:
        raise TimeoutError("Uniform copy packet hit its boundary cap")
    packets = {"copy_only": packet, "neither": uniform_carrier((), random.Random(stem + "|uniform"))}
    attempts = {"copy_only": attempt}
    for clock in PERIODS:
        arm = f"clock{clock}_copies"
        rng = random.Random(stem + "|clock")
        for attempt in range(1, CAP + 1):
            packet = overlay(build(clock, mass, rng), donors)
            if all(map(non_double, packet)):
                packets[arm] = packet
                attempts[arm] = attempt
                break
        else:
            raise TimeoutError(f"{arm} hit its boundary cap")
    return packets, donors, attempts


class BodyNull:
    """One exact rejection block, with any receiving moves in this body."""

    def __init__(self, number, glyphs, eligible, registered, options):
        self.body = number
        self.original = glyphs
        self.eligible = eligible
        self.movable = tuple(i for i, d in enumerate(registered) if d.registration.body == number)
        self.options = tuple(options[i] for i in self.movable)
        self.anchors = tuple((d.registration.anchor.start, d.glyphs)
                             for d in registered if d.registration.anchor.body == number)
        self.receivers = tuple(registered[i].glyphs for i in self.movable)
        self.free_values = ([], [])
        blocked = {t for d in registered for (b, t), _ in d.cells() if b == number}
        for t in eligible:
            if t not in blocked:
                self.free_values[int(t >= SPLIT)].append(glyphs[t])
        self.seen = set()
        self.attempts = 0

    def draw(self, rng):
        free_values = [list(value) for value in self.free_values]
        for _ in range(CAP):
            self.attempts += 1
            received = tuple(options.draw(rng) for options in self.options)
            tracts = self.anchors + tuple((reg.receiving_start, glyphs)
                                         for reg, glyphs in zip(received, self.receivers))
            intervals = sorted((t, t + len(glyphs)) for t, glyphs in tracts)
            if any(end >= next_start for (_, end), (next_start, _) in zip(intervals, intervals[1:])):
                continue
            body = list(self.original)
            for t, glyphs in tracts:
                body[t:t + len(glyphs)] = glyphs
            blocked = {t for lo, hi in intervals for t in range(lo, hi)}
            for values in free_values:
                rng.shuffle(values)
            values = [iter(group) for group in free_values]
            for t in self.eligible:
                if t not in blocked:
                    body[t] = next(values[int(t >= SPLIT)])
            if non_double(body):
                self.seen.add(tuple(reg.receiving_start for reg in received))
                return tuple(body), tuple(zip(self.movable, received))
        raise TimeoutError(f"Body {self.body} reached its exact null rejection cap")


class PacketNull:
    def __init__(self, packet, cells, donors, conditions, rounded):
        self.donors = donors
        self.options = tuple(conditions[role, rounded][d.registration.condition]
                             for role, d in zip(("cross", "local"), donors))
        self.bodies = tuple(BodyNull(i, seq, eligible, donors, self.options)
                            for i, (seq, eligible) in enumerate(zip(packet, cells)))

    def draw(self, rng):
        bodies, moved = zip(*(body.draw(rng) for body in self.bodies))
        new_donors = list(self.donors)
        for group in moved:
            for index, reg in group:
                new_donors[index] = self.donors[index].moved(reg)
        return bodies, tuple(new_donors)

    def mobility(self):
        return {
            "proposal_unique_starts": [len({reg.receiving_start for reg in opts.items}) for opts in self.options],
            "unique_accepted_joint_starts_by_body": {b.body: len(b.seen) for b in self.bodies if b.movable},
            "attempts": [b.attempts for b in self.bodies],
        }


def region(a, b):
    if a < SPLIT and b < SPLIT:
        return "early"
    if a >= SPLIT and b >= SPLIT:
        return "late"
    return "cross"


class PairCounter:
    def __init__(self, runs):
        self.runs = runs
        self.cells = positions(runs)
        self.body_pairs = tuple(combinations(TEST, 2))
        self.geometry = self._raw_count(None)

    def _raw_count(self, packet):
        counts = {name: [[0, 0] for _ in PERIODS] for name in REGIONS}
        if packet is not None:
            rows = {b: defaultdict(list) for b in TEST}
            for body in TEST:
                for t in self.cells[body]:
                    rows[body][packet[body][t]].append(t)
        for i, j in self.body_pairs:
            if packet is None:
                common = [(self.cells[i], self.cells[j])]
            else:
                common = [(rows[i][label], rows[j][label]) for label in rows[i].keys() & rows[j].keys()]
            for left, right in common:
                for a in left:
                    for b in right:
                        d = a - b
                        name = region(a, b)
                        for k, period in enumerate(PERIODS):
                            counts[name][k][0] += d % period == 0
                            counts[name][k][1] += 1
        for k in range(len(PERIODS)):
            counts["all"][k] = [sum(counts[name][k][column] for name in REGIONS[1:])
                                for column in range(2)]
        return counts

    def count(self, packet, family_ids):
        equal = self._raw_count(packet)
        base = {name: {p: (val[0], self.geometry[name][k][0], val[1], self.geometry[name][k][1])
                       for k, (p, val) in enumerate(zip(PERIODS, equal[name]))} for name in REGIONS}
        adjusted = {name: {p: list(values) for p, values in by_period.items()}
                    for name, by_period in base.items()}
        by_family = defaultdict(list)
        for (i, t), family in family_ids.items():
            if i in TEST:
                by_family[family].append((i, t))
        for cells in by_family.values():
            for (i, a), (j, b) in combinations(cells, 2):
                if i == j:
                    continue
                equal_label = int(packet[i][a] == packet[j][b])
                for name in ("all", region(a, b)):
                    for p in PERIODS:
                        values = adjusted[name][p]
                        if (a - b) % p == 0:
                            values[0] -= equal_label
                            values[1] -= 1
                        values[2] -= equal_label
                        values[3] -= 1
        return {"plain": base,
                "oracle": {name: {p: tuple(value) for p, value in by_period.items()}
                           for name, by_period in adjusted.items()}}


def maximum(by_period):
    scores = [value for row in by_period.values() if (value := ratio(row)) is not None]
    best = None
    for value in scores:
        if best is None or at_least(value, best):
            best = value
    return best


def likelihood(packet, cells, period, family_ids, smoothing=1):
    """Add-one predictive likelihood, deleting shared-family training cells per target."""
    total = Counter()
    count = Counter()
    by_family = Counter()
    family_label = Counter()
    for i in TRAIN:
        for t in cells[i]:
            phase, glyph = t % period, packet[i][t]
            total[phase] += 1
            count[phase, glyph] += 1
            if (family := family_ids.get((i, t))) is not None:
                by_family[family, phase] += 1
                family_label[family, phase, glyph] += 1
    terms = []
    for i in TEST:
        for t in cells[i]:
            phase, glyph = t % period, packet[i][t]
            family = family_ids.get((i, t))
            n = smoothing + count[phase, glyph] - family_label[family, phase, glyph]
            d = smoothing * LABELS + total[phase] - by_family[family, phase]
            terms.append((n, d))
    return fsum(log(d / n) for n, d in terms) / len(terms), (prod(n for n, _ in terms), prod(d for _, d in terms))


def prediction(packet, cells, family_ids):
    fits = [likelihood(packet, cells, period, family_ids) for period in PERIODS]
    first, second = fits
    chosen = PERIODS[0] if at_least(first[1], second[1]) else PERIODS[1]
    return {"winner": chosen, "losses": [fit[0] for fit in fits]}
