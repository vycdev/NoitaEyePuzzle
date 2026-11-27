"""Common-reset puzzle deck whose emitted glyph picks the next move."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import pairwise
from random import Random


def inverse(row):
    result = [0] * len(row)
    for i, value in enumerate(row):
        result[value] = i
    return tuple(result)


def support(row):
    return tuple(i for i, value in enumerate(row) if i != value)


def advance_push(residual):
    """Move one site left, then apply a residual permutation (push notation)."""
    n = len(residual)
    return tuple(residual[(i - 1) % n] for i in range(n))


def separated(sites, n):
    bank = set(sites)
    return all((i + 1) % n not in bank for i in bank)


@dataclass(frozen=True)
class Key:
    reset: tuple
    rows: tuple
    bits: tuple
    readers: tuple

    def validate(self, n, width, bank_size):
        assert sorted(self.reset) == list(range(n))
        assert len(self.rows) == 2
        assert all(sorted(row) == list(range(n)) and len(support(row)) == width
                   for row in self.rows)
        assert len(self.bits) == n and set(self.bits) <= {0, 1}
        assert len(self.readers) == len(set(self.readers)) == bank_size
        assert all(0 <= r < n for r in self.readers)
        assert separated(self.readers, n)


def key_draw(seed, minority, n=83, width=7, bank_size=27):
    from nj1775_model import bank

    generator = Random(seed)
    reset = tuple(generator.sample(range(n), n))
    readers = bank("no-adjacent", generator.getrandbits(64), n, bank_size)
    rows = []
    for _ in range(2):
        sites = sorted(generator.sample(range(n), width))
        order = sites[:]
        while True:
            generator.shuffle(order)
            if all(i != j for i, j in zip(sites, order, strict=True)):
                break
        row = list(range(n))
        for i, j in zip(sites, order, strict=True):
            row[i] = j
        rows.append(tuple(row))
    minority_glyphs = set(generator.sample(range(n), minority))
    key = Key(reset, tuple(rows), tuple(int(g in minority_glyphs) for g in range(n)), readers)
    key.validate(n, width, bank_size)
    return key


def encode(plain, key):
    """Physically rotate and place cards after emission."""
    pulls = tuple(tuple((dest, old) for dest, old in enumerate(inverse(move)) if dest != old)
                  for move in key.rows)
    packet = []
    for word in plain:
        deck = key.reset
        output = []
        for letter in word:
            glyph = deck[key.readers[letter]]
            output.append(glyph)
            shifted = deck[1:] + deck[:1]
            deck = list(shifted)
            for dest, old in pulls[key.bits[glyph]]:
                deck[dest] = shifted[old]
        packet.append(output)
    return packet


def emitted_sites(packet, key):
    """Independent replay of each glyph's position along its observed history."""
    moves = tuple(advance_push(row) for row in key.rows)
    reset_locations = inverse(key.reset)
    result = []
    for message in packet:
        locations = reset_locations
        sites = []
        for glyph in message:
            sites.append(locations[glyph])
            locations = tuple(moves[key.bits[glyph]][p] for p in locations)
        result.append(sites)
    return result


def decode(packet, key):
    letters = {site: letter for letter, site in enumerate(key.readers)}
    return [[letters[p] for p in row] for row in emitted_sites(packet, key)]


def window_cells(window):
    i, s, j, t, width = (window[field] for field in ("i", "s", "j", "t", "n"))
    return [((i, s + k), (j, t + k)) for k in range(width)]


def clause_cells(openings, windows):
    equal = [((i, p), (j, p)) for i, j, width in openings for p in range(width)]
    equal.extend(edge for window in windows for edge in window_cells(window))
    forks = [((i, width), (j, width)) for i, j, width in openings]
    return equal, forks


def certificate(packet, key, equal, forks):
    n = len(key.reset)
    sites = emitted_sites(packet, key)
    bank = set(key.readers)
    assert all(p in bank for row in sites for p in row)
    assert all(sites[i][p] == sites[j][q] for (i, p), (j, q) in equal)
    assert all(sites[i][p] != sites[j][q] for (i, p), (j, q) in forks)
    site_index = {site: index for index, site in enumerate(key.readers)}
    readers_used = [[site_index[site] for site in row] for row in sites]
    assert encode(readers_used, key) == [list(row) for row in packet]
    return dict(bank=sorted(bank), row_supports=[support(row) for row in key.rows],
                labels=list(key.bits), physically_distinct_rows=key.rows[0] != key.rows[1],
                rows_used_by_an_update=sorted({key.bits[g] for row in packet for g in row[:-1]}),
                card_count=n, reset_deck=key.reset, residual_push_rows=key.rows)


def bijective_prefix(first, second):
    forward, reverse = {}, {}
    for k, (a, b) in enumerate(zip(first, second, strict=True)):
        if forward.get(a, b) != b or reverse.get(b, a) != a:
            return k
        forward[a], reverse[b] = b, a
    return len(first)


def nodes_for(packet):
    """Share precisely the observed prefix states, retaining needed glyphs only."""
    edges = {}
    parents = [None]
    requests = [set()]
    emissions = []
    for message in packet:
        node = 0
        events = []
        for glyph in message:
            requests[node].add(glyph)
            events.append((node, glyph))
            edge = node, glyph
            if edge not in edges:
                edges[edge] = len(parents)
                parents.append(edge)
                requests.append(set())
            node = edges[edge]
        emissions.append(events)
    for node in range(len(parents) - 1, 0, -1):
        parent, _ = parents[node]
        requests[parent].update(requests[node])
    return parents, requests, emissions


def adjacency(glyph_positions, n):
    return [(glyph_positions[i], glyph_positions[j])
            for i, j in pairwise([*range(n), 0])]


def probe_groups(solver, bits, witness_bits, move_sites, deadline):
    """Certify forced bit classes and per-row support domains where time allows."""
    import z3

    bit_groups = defaultdict(list)
    unresolved = 0
    for glyph, bit in enumerate(bits):
        for representative in tuple(bit_groups):
            if witness_bits[glyph] != witness_bits[representative]:
                continue
            result = probe(solver, bit != bits[representative], deadline)
            if result == z3.unsat:
                bit_groups[representative].append(glyph)
                break
            if result == z3.unknown:
                unresolved += 1
        else:
            bit_groups[glyph] = [glyph]
    domains = []
    for row in move_sites:
        classified = defaultdict(list)
        for i, moved in enumerate(row):
            present = probe(solver, moved, deadline)
            absent = probe(solver, z3.Not(moved), deadline)
            if present == z3.unsat:
                classified["impossible"].append(i)
            elif absent == z3.unsat:
                classified["forced"].append(i)
            elif present == absent == z3.sat:
                classified["optional"].append(i)
            else:
                classified["unresolved"].append(i)
        domains.append(dict(classified))
    return dict(certified_equal_label_classes=list(bit_groups.values()),
                unresolved_label_comparisons=unresolved, row_support_domains=domains)


def probe(solver, clause, deadline):
    import math
    import time
    import z3

    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return z3.unknown
    solver.set(timeout=max(1, math.floor(1000 * min(remaining, .1))))
    return solver.check(clause)
