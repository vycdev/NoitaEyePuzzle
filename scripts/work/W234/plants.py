"""Literal small oracles and paired full-size chart controls."""

from collections import Counter
from itertools import permutations, product
import random

from rotor import Literal, Packed, census, intersections, literal_grade, supports
from controls import ALPHABET, LENGTHS, LINKED, PERIOD, no_doubles, pad, verify_chart

ARMS = ((), (0,), (0, -1))
FORCED_MIDDLES = (0, 17, 39, 61)


def exact_projection(observed, alphabet, offsets):
    """Enumerate assignments directly under every boundary condition."""
    shared = intersections(observed)
    if any(len(channel) > alphabet for channel in observed):
        return False
    if any(len(labels) > len(offsets) for labels in shared):
        return False
    phases = [(q, glyph) for q, labels in enumerate(shared) for glyph in labels]
    glyphs = {glyph: i for i, glyph in enumerate(sorted(set(g for _, g in phases)))}
    locations = tuple({(q + d) % len(observed) for d in offsets}
                      for q in range(len(observed)))
    return any(all(key[glyphs[glyph]] in locations[q] for q, glyph in phases)
               for key in permutations(range(len(observed)), len(glyphs)))


def projected(observed, arm):
    p = len(observed)
    engine = Packed(((0,) * (3 * p + 1),), p, 3, ARMS[arm])
    word = engine.lanes.pack([sum(1 << x for x in channel) for channel in observed])
    packed = engine.check(word)
    literal = literal_grade(observed, 3, ARMS[arm])[0]
    assert packed == literal
    assert (packed == "passes") == exact_projection(observed, 3, ARMS[arm])
    return packed


def prime_rows(period):
    """Enumerate all cycles modulo address translation and all ordered base rows."""
    for tail in permutations(range(1, period)):
        cycle = (0, *tail)
        for base in permutations(range(period), 3):
            collision = {(a, b) for a, b in product(range(3), repeat=2)
                         if (base[a] - base[b]) % period == 1}
            if not collision <= LINKED:
                continue
            rows = tuple(tuple(cycle[(phase + site) % period] for site in base)
                         for phase in range(period))
            yield cycle, base, collision, rows


def tiny(deadline):
    rng = random.Random("W234|tiny")
    tally = Counter()
    for period in (5, 7):
        full = {arm: set() for arm in range(3)}
        packed = tuple(Packed(((0,),) * 3, period, 3, offsets) for offsets in ARMS)
        for cycle, base, collision, rows in prime_rows(period):
            arm = len(collision)
            occupied = tuple(set(row) for row in rows)
            word = packed[arm].lanes.pack([sum(1 << x for x in channel) for channel in occupied])
            assert packed[arm].check(word) == "passes"
            assert literal_grade(occupied, 3, ARMS[arm])[0] == "passes"
            # Replay the supplied rows by applying the successor repeatedly to each role.
            successor = dict(zip(cycle, cycle[1:] + cycle[:1]))
            state = rows[0]
            text_glyphs = []
            text = tuple((t // 2) % 3 for t in range(2 * period))
            # The emitted source must avoid the two named transitions, even if inactive.
            text = tuple(0 if role == 1 else role for role in text)
            for role in text:
                text_glyphs.append(state[role])
                state = tuple(successor[glyph] for glyph in state)
            assert state == rows[0]
            assert tuple(text_glyphs) == tuple(rows[t % period][role] for t, role in enumerate(text))
            assert no_doubles(text_glyphs)
            assert all(
                {(a, b) for a, b in product(range(3), repeat=2) if left[a] == right[b]} == collision
                for left, right in zip(rows, rows[1:] + rows[:1])
            )
            full[arm].add(word)
            tally[f"literal_p{period}_arm{arm}"] += 1
            tally["literal_emitted_cells"] += len(text)
        assert full[1] and full[2] and bool(full[0]) == (period == 7)

        for _ in range(90):
            observed = tuple(set(rng.sample(range(period), rng.randrange(5))) for _ in range(period))
            for arm in range(3):
                passed = projected(observed, arm) == "passes"
                word = packed[arm].lanes.pack([sum(1 << x for x in channel) for channel in observed])
                completes = any(word & legal == word for legal in full[arm])
                assert not completes or passed
                tally["direct_arm_checks"] += 1
                tally["projection_pass_without_completion"] += passed and not completes

        for _ in range(24):
            packet = tuple(tuple(rng.randrange(period) for _ in range(rng.randrange(2, period + 3)))
                           for _ in range(3))
            for arm, offsets in enumerate(ARMS):
                expected = set()
                for u, v in product(range(period), repeat=2):
                    origins = (0, u, v)
                    if projected(supports(packet, period, origins), arm) == "passes":
                        expected.add(origins)
                    tally["tiny_origin_arm_vectors"] += 1
                first = census(packet, period, 3, offsets, deadline, limit=period**2 + 1)
                second = census(packet, period, 3, offsets, deadline, replay=True, limit=period**2 + 1)
                assert first["pairs"] == second["pairs"]
                for route in (first, second):
                    assert route["tree"]["status"] == "exhausted"
                    assert {tuple(row) for row in route["tree"]["survivors"]} == expected
                tally["tiny_trees_per_route"] += 1
                tally["tiny_survivors"] += len(expected)

    for observed, arm, grade in (
        (({0}, {0}, set(), set(), set(), set(), {0}), 2, "passes"),
        (({0}, {0}, set(), {0}, {0}, set(), set()), 2, "glyph"),
        (({0, 1}, {0, 1}, set(), set(), set(), set(), {0, 1}), 2, "site"),
        (({0, 1}, {0, 1, 2}, {2, 3, 4}, {3, 4}, set(), set(), set()), 2, "site"),
        (({0}, {0}, set(), set(), set(), set(), {0}), 1, "glyph"),
        (({0}, {0}, set(), set(), set(), set(), {0}), 0, "count"),
    ):
        assert projected(observed, arm) == grade
        tally["edge_fixtures"] += 1
    return dict(tally)


def origins_for(number):
    rng = random.Random(f"W234|origins|{number}")
    if (number - 1) % 4 == 0:
        return (0,) * len(LENGTHS)
    return (0, *(rng.randrange(PERIOD) for _ in LENGTHS[1:]))


def choose_sites(rng, arm):
    forced = (0, 82, 81) if arm == 2 else ((0, 82) if arm == 1 else ())
    parity = rng.randrange(2)
    eligible = [site for site in range(parity, PERIOD - 1, 2)
                if all((site - other) % PERIOD not in (0, 1, PERIOD - 1) for other in forced)]
    return (*forced, *rng.sample(eligible, ALPHABET - len(forced)))


def native_chart(rng, arm):
    cycle = rng.sample(range(PERIOD), PERIOD)
    base = choose_sites(rng, arm)
    rows = [[cycle[(q + site) % PERIOD] for site in base] for q in range(PERIOD)]
    collisions = {(a, b) for a, b in product(range(ALPHABET), repeat=2)
                  if (base[a] - base[b]) % PERIOD == 1}
    expected = frozenset(sorted(LINKED)[:arm])
    assert collisions == expected
    return rows, collisions


def padded_chart(rng):
    cycle = rng.sample(range(PERIOD), PERIOD)
    rows = [[cycle[(q + 1) % PERIOD], cycle[q], cycle[q - 1], *([None] * (ALPHABET - 3))]
            for q in range(PERIOD)]
    pad(rows, PERIOD, rng)
    return rows, LINKED


def forced_sources(rng, origins, collisions):
    placements = [dict() for _ in LENGTHS]
    for q in FORCED_MIDDLES:
        requests = set()
        for boundary in ((q - 1) % PERIOD, q):
            for a, b in collisions:
                requests.add((boundary, a))
                requests.add(((boundary + 1) % PERIOD, b))
        for (phase, role), body in zip(sorted(requests), rng.sample(range(len(LENGTHS)), len(requests))):
            t = (phase - origins[body]) % PERIOD
            assert t not in placements[body]
            placements[body][t] = role
    source = []
    for length, planned in zip(LENGTHS, placements):
        text = []
        last = None
        for t in range(length):
            if t in planned:
                role = planned[t]
            else:
                role = rng.choice([candidate for candidate in range(ALPHABET)
                                   if (last, candidate) not in LINKED
                                   and (candidate, planned.get(t + 1)) not in LINKED])
            assert (last, role) not in LINKED
            text.append(role)
            last = role
        source.append(tuple(text))
    return source


def successor_degrees(rows):
    forward = [set() for _ in range(PERIOD)]
    backward = [set() for _ in range(PERIOD)]
    for left, right in zip(rows, rows[1:] + rows[:1]):
        for a, b in zip(left, right):
            forward[a].add(b)
            backward[b].add(a)
    return {
        "multiple_successors": sum(len(values) > 1 for values in forward),
        "multiple_predecessors": sum(len(values) > 1 for values in backward),
    }


def plant(kind, number):
    rng = random.Random(f"W234|{kind}|{number}")
    origins = origins_for(number)
    arm = (number - 1) // 4 if kind == "rotor" else 2
    rows, collisions = native_chart(rng, arm) if kind == "rotor" else padded_chart(rng)
    source = forced_sources(rng, origins, collisions)
    packet = tuple(tuple(rows[(t + origin) % PERIOD][role] for t, role in enumerate(text))
                   for text, origin in zip(source, origins))
    checked = verify_chart(rows, LINKED, packet, origins, source)
    for left, right in zip(rows, rows[1:] + rows[:1]):
        a_map = {glyph: role for role, glyph in enumerate(left)}
        b_map = {glyph: role for role, glyph in enumerate(right)}
        exact = {(a_map[glyph], b_map[glyph]) for glyph in a_map.keys() & b_map.keys()}
        assert exact == collisions
    degrees = successor_degrees(rows)
    assert bool(degrees["multiple_successors"] or degrees["multiple_predecessors"]) == (kind == "padded")
    assert all(map(no_doubles, packet))
    return packet, origins, arm, checked, degrees
