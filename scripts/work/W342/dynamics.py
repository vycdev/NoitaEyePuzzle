"""Exact collision and synchronization certificates for the literal clocks."""

from collections import Counter, defaultdict, deque

from replay import Rotation
from trial import ALPHABET, Clock, Setting


SIZE = len(ALPHABET)
PERIOD = 12
INVENTORY = tuple(range(SIZE))
HORIZONS = (1, 4, 12, 24, 48, 97, 135)


def rotated(reference, q):
    chart = deque(reference.initial_chart)
    chart.rotate(-q)
    return chart


def collision_table(setting, updates):
    table = []
    affirmative, zero_increment = None, None
    replayed = 0
    for phase, increments in enumerate(updates):
        forbidden = tuple((rank - shift) % SIZE for rank, shift in enumerate(increments))
        table.append(forbidden)
        for keyword in ("MWYAESA", "ESAMWYA"):
            alternate = Setting(keyword, True, setting.sign, setting.clock)
            reference = Rotation(alternate, INVENTORY)
            for q in (0, 82):
                for rank, expected in enumerate(forbidden):
                    live = rotated(reference, q)
                    emitted = live[rank]
                    reference.advance(live, phase, ALPHABET[rank])
                    assert expected == live.index(emitted)
                    assert increments[rank] == (reference.initial_chart.index(live[0]) - q) % SIZE
                    replayed += 1
        for rank, successor in enumerate(forbidden[:30]):
            if rank != successor and successor < 30 and affirmative is None:
                affirmative = {"phase": phase, "pair": ALPHABET[rank] + ALPHABET[successor]}
            if rank == successor and zero_increment is None:
                zero_increment = {"phase": phase, "pair": 2 * ALPHABET[rank]}
    return table, {
        "p83_pairs_per_phase": [len(row) for row in table],
        "a30_pairs_per_phase": [sum(successor < 30 for successor in row[:30]) for row in table],
        "nonzero_increment_witness": affirmative, "zero_increment_witness": zero_increment,
        "literal_collision_checks": replayed,
    }


def difference_table(updates):
    return tuple(
        tuple(
            tuple((d + increments[(p - d) % SIZE] - increments[p]) % SIZE for p in range(SIZE))
            for d in range(SIZE)
        )
        for increments in updates
    )


def check_differences(setting, differences):
    """Build update maps from live charts indexed by the common displayed glyph."""
    for keyword in ("MWYAESA", "ESAMWYA"):
        reference = Rotation(Setting(keyword, True, setting.sign, setting.clock), INVENTORY)
        origin_index = {glyph: index for index, glyph in enumerate(reference.initial_chart)}
        for phase in range(PERIOD):
            for q in (0, 1, 29, 82):
                first = rotated(reference, q)
                for d in range(SIZE):
                    second = rotated(reference, (q + d) % SIZE)
                    for p, glyph in enumerate(first):
                        other_p = second.index(glyph)
                        next_first, next_second = first.copy(), second.copy()
                        reference.advance(next_first, phase, ALPHABET[p])
                        reference.advance(next_second, phase, ALPHABET[other_p])
                        observed = (origin_index[next_second[0]] - origin_index[next_first[0]]) % SIZE
                        assert differences[phase][d][p] == observed
    return 2 * PERIOD * 4 * SIZE**2


def distances_to_join(differences):
    incoming = defaultdict(list)
    onward = {}
    for phase in range(PERIOD):
        for d in range(SIZE):
            start = (phase, d)
            successors = {((phase + 1) % PERIOD, next_d) for next_d in differences[phase][d]}
            onward[start] = successors
            for successor in successors:
                incoming[successor].append(start)
    joins = [(phase, 0) for phase in range(PERIOD)]
    distance = dict.fromkeys(joins, 0)
    queue = deque(joins)
    while queue:
        target = queue.popleft()
        for start in incoming[target]:
            if start not in distance:
                distance[start] = distance[target] + 1
                queue.append(start)

    seen = set(joins)
    depth = 1
    while True:
        layer = {start for start, targets in onward.items() if start not in seen and targets & seen}
        if not layer:
            break
        assert all(distance[start] == depth for start in layer)
        seen.update(layer)
        depth += 1
    assert seen == set(distance)
    return distance


def join_word(q, other_q, start, differences, distance, updates, chart):
    phase = start % PERIOD
    d = (other_q - q) % SIZE
    word = []
    while d != 0:
        target_depth = distance[phase, d] - 1
        successor_phase = (phase + 1) % PERIOD
        for p, successor in enumerate(differences[phase][d]):
            if distance.get((successor_phase, successor)) == target_depth:
                word.append(chart[(p + q) % SIZE])
                q = (q + updates[phase][p]) % SIZE
                d = successor
                phase = successor_phase
                break
        else:
            raise AssertionError("A finite distance needs a continuing edge")
    return word


def rotation_end(reference, q, start, word):
    live = rotated(reference, q)
    for phase, glyph in enumerate(word, start):
        letter = ALPHABET[live.index(glyph)]
        reference.advance(live, phase, letter)
    return reference.initial_chart.index(live[0])


def uniform_join_probabilities(differences):
    transitions = [[Counter(row) for row in phase] for phase in differences]
    weights = [0] * SIZE
    weights[1] = 1
    result = {}
    denominator = 1
    for index in range(HORIZONS[-1]):
        following = [0] * SIZE
        for d, weight in enumerate(weights):
            for next_d, ways in transitions[index % PERIOD][d].items():
                following[next_d] += weight * ways
        denominator *= SIZE
        assert sum(following) == denominator
        weights = following
        if index + 1 in HORIZONS:
            result[index + 1] = {
                "count": str(weights[0]), "denominator": str(denominator),
                "probability": weights[0] / denominator,
            }
    return result


def synchronization(setting, updates):
    reference = Rotation(setting, INVENTORY)
    differences = difference_table(updates)
    replay_checks = check_differences(setting, differences)
    distance = distances_to_join(differences)
    if setting.clock == "open":
        assert all(set(row) == {d} for phase in differences for d, row in enumerate(phase))
    for (phase, d), depth in sorted(distance.items()):
        word = join_word(0, d, phase, differences, distance, updates, reference.initial_chart)
        assert len(word) == depth
        assert rotation_end(reference, 0, phase, word) == rotation_end(reference, d, phase, word)

    synchronizer = None
    if len(distance) == PERIOD * SIZE:
        word, live_shifts = [], set(INVENTORY)
        while len(live_shifts) > 1:
            q, other_q, *_ = sorted(live_shifts)
            patch = join_word(q, other_q, len(word), differences, distance, updates, reference.initial_chart)
            following = {
                rotation_end(reference, shift, len(word), patch) for shift in live_shifts
            }
            assert 0 < len(following) < len(live_shifts)
            word.extend(patch)
            live_shifts = following
        final = {rotation_end(reference, shift, 0, word) for shift in INVENTORY}
        assert final == live_shifts
        synchronizer = {"glyphs": word, "final_shift": final.pop(), "length": len(word)}
    return {
        "literal_transition_checks": replay_checks,
        "finite_nonzero_pairs": len(distance) - PERIOD,
        "shortest_distance_census": dict(sorted(Counter(
            depth for depth in distance.values() if depth
        ).items())),
        "full_state_witness": synchronizer,
        "uniform_first_unit_difference": uniform_join_probabilities(differences),
    }


def compare_primers(body, clock, reference, updates):
    q, second_q = 0, 1
    first_equal = None
    for t, glyph in enumerate(body):
        x = clock.inverse[glyph]
        shift = updates[t % PERIOD]
        q = (q + shift[(x - q) % SIZE]) % SIZE
        second_q = (second_q + shift[(x - second_q) % SIZE]) % SIZE
        if q == second_q:
            first_equal = t + 1
            break

    chart0, chart1 = rotated(reference, 0), rotated(reference, 1)
    replay_equal = None
    for t, glyph in enumerate(body):
        p0, p1 = chart0.index(glyph), chart1.index(glyph)
        if replay_equal is not None:
            assert p0 == p1
        reference.advance(chart0, t, ALPHABET[p0])
        reference.advance(chart1, t, ALPHABET[p1])
        if replay_equal is None and chart0[0] == chart1[0]:
            replay_equal = t + 1
    assert first_equal == replay_equal
    return first_equal


def clock_updates(setting):
    clock = Clock(setting, INVENTORY)
    updates = tuple(tuple(clock.advance(0, t, p) for p in INVENTORY) for t in range(PERIOD))
    assert updates == tuple(
        tuple(clock.advance(0, t + PERIOD, p) for p in INVENTORY) for t in range(PERIOD)
    )
    return clock, updates
