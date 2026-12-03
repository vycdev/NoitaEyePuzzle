"""Reproducible plants, matched controls, and literal tiny chart enumeration."""

from collections import Counter
from itertools import permutations, product
import random
import time

from literal import Literal, check_roles, intersections, supports
from roles import Packed
from search import independent, pair_menu, primary

PERIOD = 83
ALPHABET = 27
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LINKED = frozenset(((0, 1), (1, 2)))
DISJOINT = frozenset(((0, 1), (2, 3)))


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def pad(rows, glyph_count, rng):
    used = [{glyph for glyph in row if glyph is not None} for row in rows]
    for phase, row in enumerate(rows):
        blocked = used[phase - 1] | used[phase] | used[(phase + 1) % len(rows)]
        spare = list(sorted(set(range(glyph_count)) - blocked))
        chosen = iter(rng.sample(spare, row.count(None)))
        for role, glyph in enumerate(row):
            if glyph is None:
                row[role] = next(chosen)
                used[phase].add(row[role])


def verify_chart(rows, bans, packet, origins, source=None):
    period = len(rows)
    inverse = []
    checked = 0
    for row in rows:
        assert len(row) == len(set(row))
        inverse.append({glyph: role for role, glyph in enumerate(row)})
    for left, right in zip(rows, rows[1:] + rows[:1]):
        for a, b in product(range(len(left)), repeat=2):
            checked += 1
            assert left[a] != right[b] or (a, b) in bans
    for index, (body, origin) in enumerate(zip(packet, origins)):
        text = tuple(inverse[(t + origin) % period][glyph] for t, glyph in enumerate(body))
        assert all(pair not in bans for pair in zip(text, text[1:]))
        if source is not None:
            assert text == source[index]
        assert tuple(rows[(t + origin) % period][role] for t, role in enumerate(text)) == body
    return checked


def plant(kind, number):
    rng = random.Random(f"W136|plant|{kind}|{number}")
    origin_rng = random.Random(f"W136|origins|{number}")
    origins = (0,) * len(LENGTHS) if number == 1 else (
        0, *(origin_rng.randrange(PERIOD) for _ in LENGTHS[1:])
    )
    cycle = rng.sample(range(PERIOD), PERIOD)
    if kind == "linked":
        bans = LINKED
        rows = [[cycle[(q + 1) % PERIOD], cycle[q], cycle[q - 1]] for q in range(PERIOD)]
    else:
        bans = DISJOINT
        offset = rng.randrange(3, 81)
        rows = [
            [cycle[q], cycle[q - 1], cycle[(q + offset) % PERIOD], cycle[(q + offset - 1) % PERIOD]]
            for q in range(PERIOD)
        ]
    for row in rows:
        row.extend([None] * (ALPHABET - len(row)))
    pad(rows, PERIOD, rng)

    fixed = [dict() for _ in LENGTHS]
    for q in (0, 17, 39, 61):
        requests = set()
        for left in ((q - 1) % PERIOD, q):
            for a, b in sorted(bans):
                requests.update(((left, a), ((left + 1) % PERIOD, b)))
        for (phase, role), body in zip(sorted(requests), rng.sample(range(len(LENGTHS)), len(requests))):
            position = (phase - origins[body]) % PERIOD
            assert position not in fixed[body]
            fixed[body][position] = role
    source = []
    packet = []
    for length, origin, placements in zip(LENGTHS, origins, fixed):
        text = []
        prior = None
        for t in range(length):
            if t in placements:
                role = placements[t]
            else:
                next_fixed = placements.get(t + 1)
                choices = [a for a in range(ALPHABET)
                           if (prior, a) not in bans and (a, next_fixed) not in bans]
                role = rng.choice(choices)
            assert (prior, role) not in bans
            text.append(role)
            prior = role
        source.append(tuple(text))
        packet.append(tuple(rows[(t + origin) % PERIOD][role] for t, role in enumerate(text)))
    assert all(map(no_doubles, packet))
    checked = verify_chart(rows, bans, packet, origins, source)
    return tuple(packet), origins, checked


def matched_null(packet, number):
    rng = random.Random(f"W136|null|{number}")
    result, attempts = [], []
    for body in packet:
        for attempt in range(1, 2049):
            suffix = list(body[24:])
            rng.shuffle(suffix)
            new = body[:24] + tuple(suffix)
            if no_doubles(new):
                assert Counter(new) == Counter(body)
                result.append(new)
                attempts.append(attempt)
                break
        else:
            return None, [*attempts, 2048]
    return tuple(result), attempts


def construct_synthetic(packet, period, origins, alphabet, glyph_count, rng):
    observed = supports(packet, period, origins)
    assert max(map(len, observed)) <= alphabet - 3 and glyph_count >= 3 * alphabet
    status, roles = check_roles(observed, alphabet, roles=True)
    assert status == "passes"
    rows = [[None] * alphabet for _ in range(period)]
    for (phase, glyph), second in roles.items():
        left, right = (1, 2) if second else (0, 1)
        next_phase = (phase + 1) % period
        assert rows[phase][left] in (None, glyph) and rows[next_phase][right] in (None, glyph)
        rows[phase][left] = rows[next_phase][right] = glyph
    for row, channel in zip(rows, observed):
        for role, glyph in enumerate(sorted(channel - set(row)), 3):
            row[role] = glyph
    pad(rows, glyph_count, rng)
    return verify_chart(rows, LINKED, packet, origins)


class TinyOracle:
    def __init__(self):
        self.charts = tuple(permutations(range(4), 3))
        self.banned = {
            (left, right): frozenset(left[a] for a, b in LINKED if left[a] == right[b])
            for left, right in product(self.charts, repeat=2)
        }
        self.matched = {
            (left, right): frozenset(left).intersection(right)
            for left, right in product(self.charts, repeat=2)
        }
        self.candidates = {
            frozenset(glyph for glyph in range(4) if mask & (1 << glyph)): ()
            for mask in range(16)
        }
        for observed in self.candidates:
            self.candidates[observed] = tuple(
                chart for chart in self.charts if observed.issubset(chart)
            )
        self.cache = {}

    def compare(self, observed):
        observed = tuple(map(frozenset, observed))
        if observed not in self.cache:
            self.cache[observed] = self.enumerate(observed)
        return self.cache[observed]

    def enumerate(self, observed):
        mandatory = intersections(observed)
        candidates = [self.candidates[channel] for channel in observed]
        period = len(candidates)

        def find(full):
            def visit(path):
                index = len(path)
                if index == period:
                    pair = path[-1], path[0]
                    required = self.matched[pair] if full else mandatory[-1]
                    return required.issubset(self.banned[pair])
                for chart in candidates[index]:
                    if path:
                        pair = path[-1], chart
                        required = self.matched[pair] if full else mandatory[index - 1]
                        if not required.issubset(self.banned[pair]):
                            continue
                    if visit((*path, chart)):
                        return True
                return False

            return visit(())

        return find(False), find(True)


def qualification():
    rng = random.Random("W136|tiny")
    oracle = TinyOracle()
    counts = Counter()
    deadline = time.process_time() + 120

    def compare(occupied, packed, word):
        partial, full = oracle.compare(occupied)
        first = packed.check(word)
        second, _ = check_roles(occupied, 3)
        assert first == second, (occupied, first, second)
        assert (first == "passes") == partial, (occupied, first, partial)
        assert not full or partial
        counts["partial_pass"] += partial
        counts["full_pass"] += full
        counts["full_only_fail"] += partial and not full

    for period in (2, 3, 4):
        for _ in range(40):
            # One body per possible label puts that label in the selected phases.
            observed = tuple({glyph for glyph in range(4) if rng.getrandbits(1)}
                             for _ in range(period))
            packet = tuple(tuple(channel) for channel in observed)
            packed = Packed(packet, period, 3)
            packed.check_capacity = True
            word = packed.lanes.pack([sum(1 << x for x in channel) for channel in observed])
            compare(observed, packed, word)
            counts["direct_tables"] += 1
        for _ in range(16):
            packet = tuple(tuple(rng.randrange(4) for _ in range(rng.randrange(1, period + 4)))
                           for _ in range(3))
            packed = Packed(packet, period, 3)
            literal = Literal(packet, period, 3)
            possible = []
            for suffix in product(range(period), repeat=2):
                origins = (0, *suffix)
                occupied = supports(packet, period, origins)
                word = 0
                for table, origin in zip(packed.tables, origins):
                    word |= table[origin]
                assert packed.unpack(word) == tuple(sum(1 << x for x in channel)
                                                     for channel in occupied)
                compare(occupied, packed, word)
                if oracle.compare(occupied)[0]:
                    possible.append(list(origins))
                counts["origin_tuples"] += 1
            pairs = pair_menu(packed, deadline)
            other_pairs = pair_menu(literal, deadline)
            assert pairs == other_pairs
            for route in (primary(packed, pairs, deadline, limit=17),
                          independent(literal, other_pairs, deadline, limit=17)):
                assert route["status"] == "exhausted" and route["survivors"] == possible
            counts["complete_trees"] += 1

    for observed, expected in (
        (({0, 1, 2, 3}, {2, 3}, set(), set(), {0, 1}), "two_two"),
        (({0}, {0}, {0}, set(), {0}), "roles"),
        (({0, 1, 2}, {1, 2}, set(), set(), {0, 1}), "passes"),
    ):
        packed = Packed(tuple(tuple(channel) for channel in observed), len(observed), 4)
        word = packed.lanes.pack([sum(1 << x for x in channel) for channel in observed])
        assert packed.check(word) == check_roles(observed, 4)[0] == expected
        counts["explicit_wrap"] += 1
    return dict(counts)
