"""Certify plaintext profile bounds without selecting a glyph chart."""

import random
import signal
import sys
import time
from collections import Counter
from itertools import permutations

import replay
import trial

sys.path.insert(0, str(trial.ROOT / 'scripts/work/W060'))
from gate import euler_draw

SIZE = trial.SIZE
PUNCTUATION = '"\'(),-.:;!?'
PROFILES = tuple(frozenset(trial.ALPHABET.index(c) for c in chars) for chars in (
    trial.HEAD,
    trial.HEAD + PUNCTUATION,
    trial.HEAD + PUNCTUATION + '0123456789',
    trial.HEAD + PUNCTUATION + '0123456789abcdefghijklmno',
))
STEPS = tuple(range(1, SIZE))
EULER_SEED = 20261203223
PLANT_SEED = 20261203224
CONTROL_COUNT = 8
WALL_LIMIT = 900


def destinations(details, law=None):
    length = len(details['body'])
    if law is not None:
        reset, mask = law
        return tuple((t,) for t in replay.destinations(details['pairs'], length, reset, mask))
    locations = [(t,) for t in range(length)]
    for first, second, _, _ in details['pairs']:
        locations[first] = locations[second] = (first, second)
    return tuple(locations)


def stamps(locations, size):
    """Use indices 0..size−1 for one slot and size..2*size−1 for adjacent pairs."""
    return tuple(slots[0] % size + (size if len(slots) == 2 else 0) for slots in locations)


def packed_miss_vectors(allowed, step, size):
    missed = [bytes(int((rank - step * t) % size not in allowed) for rank in range(size))
              for t in range(size)]
    paired = [bytes(a & b for a, b in zip(missed[t], missed[(t + 1) % size])) for t in range(size)]
    return [int.from_bytes(bits, 'little') for bits in missed + paired]


def packed_costs(body, codes, vectors, size):
    counts = [0] * size
    assert max(Counter(body).values()) < 256
    for glyph, code in zip(body, codes):
        counts[glyph] += vectors[code]
    return counts


def unpack(counts, size):
    return [tuple(vector.to_bytes(size, 'little')) for vector in counts]


def independent_costs(body, locations, size, legal):
    """Forward shift permitted ranks and then tally misses by glyph."""
    # Counts initially charge for every occurrence. The independently built
    # allowable unions erase one charge per compatible inverse-chart rank.
    counts = Counter(body)
    costs = [[counts[glyph]] * size for glyph in range(size)]
    for glyph, slots in zip(body, locations):
        for rank in legal[slots]:
            costs[glyph][rank] -= 1
    return [tuple(row) for row in costs]


def forward_sets(locations, allowed, step, size):
    return {slots: {(rank + step * t) % size for t in slots for rank in allowed}
            for locs in locations for slots in set(locs)}


def reductions(matrix):
    first = tuple(map(min, matrix))
    zero = (0,) * len(matrix)
    if zero in matrix:
        return (first, zero), (first, zero)
    columns = list(zip(*matrix))
    second = tuple(map(min, columns))
    row_residual = [tuple(x - base for x in row) if base else row for row, base in zip(matrix, first)]
    col_residual = [tuple(x - base for x in col) if base else col for col, base in zip(columns, second)]
    return (first, tuple(map(min, zip(*row_residual)))), (tuple(map(min, zip(*col_residual))), second)


def verified_bound(matrix, verify):
    duals = reductions(matrix)
    if verify:
        for rows, columns in duals:
            assert all(potential + crossing <= cost
                       for potential, row in zip(rows, matrix) for crossing, cost in zip(columns, row))
    return max(sum(rows) + sum(columns) for rows, columns in duals)


def packet_bound(bodies, locations, codes, allowed, step, vectors, verify=False):
    totals = [0] * SIZE
    independent_sum = [[0] * SIZE for _ in range(SIZE)] if verify else None
    forward = forward_sets(locations, allowed, step, SIZE) if verify else None
    separate = []
    for body, locs, indices in zip(bodies, locations, codes):
        costs = packed_costs(body, indices, vectors, SIZE)
        matrix = unpack(costs, SIZE)
        if verify:
            independent = independent_costs(body, locs, SIZE, forward)
            assert independent == matrix
            independent_sum = [[a + b for a, b in zip(first, second)]
                               for first, second in zip(independent_sum, independent)]
        separate.append(verified_bound(matrix, verify))
        totals = [x + y for x, y in zip(totals, costs)]
    assert max(Counter(glyph for body in bodies for glyph in body).values()) < 256
    pooled = unpack(totals, SIZE)
    if verify:
        assert pooled == [tuple(row) for row in independent_sum]
    return {'pooled': verified_bound(pooled, verify), 'separate': sum(separate), 'by_body': separate}


def random_plant(lengths, pair_lists, allowed, size, step, rng, no_double):
    chart = list(range(size))
    rng.shuffle(chart)
    result = []
    for n, pairs in zip(lengths, pair_lists):
        mapping = list(range(n))
        for a, b in pairs:
            if rng.randrange(2):
                mapping[a], mapping[b] = b, a
        body = [None] * n
        for usize, t in enumerate(mapping):
            neighbors = {body[i] for i in (usize - 1, usize + 1) if 0 <= i < n} if no_double else set()
            possible = [chart[(p + step * t) % size] for p in sorted(allowed)]
            body[usize] = rng.choice([glyph for glyph in possible if glyph not in neighbors])
        result.append(body)
    return result


def tiny_optimum(body, pairs, step, size, allowed):
    paired = {t for pair in pairs for t in pair}
    return min(
        sum(int((rank[g] - step * t) % size not in allowed)
            for t, g in enumerate(body) if t not in paired)
        + sum(min(
            int((rank[body[a]] - step * a) % size not in allowed)
            + int((rank[body[b]] - step * b) % size not in allowed),
            int((rank[body[a]] - step * b) % size not in allowed)
            + int((rank[body[b]] - step * a) % size not in allowed)) for a, b in pairs)
        for rank in permutations(range(size))
    )


def qualify(geometry, locations, codes):
    rng = random.Random(PLANT_SEED)
    lengths = [len(item['body']) for item in geometry]
    pairs = [[(a, b) for a, b, _, _ in item['pairs']] for item in geometry]
    plants = []
    for allowed in PROFILES:
        for step in (1, 23, 58, 82):
            planted = random_plant(lengths, pairs, allowed, SIZE, step, rng, True)
            vectors = packed_miss_vectors(allowed, step, SIZE)
            result = packet_bound(planted, locations, codes, allowed, step, vectors, verify=True)
            assert result['pooled'] == result['separate'] == 0
            assert all(all(a != b for a, b in zip(body, body[1:])) for body in planted)
            plants.append({'profile': len(allowed), 'step': step, **result})
    tiny = Counter()
    for i in range(96):
        size = (3, 5, 7)[i % 3]
        n = rng.randrange(5, 10)
        step = rng.randrange(1, size)
        pairs = [(a, a + 1) for a in range(0, n - 1, 2)]
        if i % 4 >= 2:
            pairs.pop(1)
        detail = {'body': [None] * n, 'pairs': [(a, b, q, q) for q, (a, b) in enumerate(pairs)]}
        locs = destinations(detail)
        allowed = frozenset(rng.sample(range(size), rng.randrange(1, size)))
        planted = i % 2 == 0
        if planted:
            body, = random_plant([n], [pairs], allowed, size, step, rng, False)
        else:
            body = rng.choices(range(size), k=n)
        test = packed_costs(body, stamps(locs, size), packed_miss_vectors(allowed, step, size), size)
        matrix = unpack(test, size)
        assert matrix == independent_costs(body, locs, size, forward_sets([locs], allowed, step, size))
        bound = verified_bound(matrix, True)
        exact = tiny_optimum(body, pairs, step, size, allowed)
        assert 0 <= bound <= exact and (not planted or exact == 0)
        tiny['cases'] += 1
        tiny['exact_zero'] += exact == 0
        tiny['tight'] += bound == exact
        tiny['strictly_positive_certificate'] += bound > 0
    return {'full': plants, 'tiny': dict(tiny)}


def controls(bodies):
    hist_rng = random.Random(trial.SEED)
    euler_rng = random.Random(EULER_SEED)
    hist, euler, draws = [], [], []
    for _ in range(CONTROL_COUNT):
        hist_body, metadata = trial.matched_null(bodies, hist_rng)
        hist.append(hist_body)
        seeds = [euler_rng.getrandbits(64) for _ in bodies]
        walks = []
        for body, seed in zip(bodies, seeds):
            candidate = body[:trial.PREFIX - 1] + euler_draw(body[trial.PREFIX - 1:], random.Random(seed))
            assert candidate[:trial.PREFIX] == body[:trial.PREFIX] and candidate[-1] == body[-1]
            assert Counter(candidate) == Counter(body)
            assert Counter(zip(body, body[1:])) == Counter(zip(candidate, candidate[1:]))
            walks.append(candidate)
        euler.append(walks)
        draws.append({'histogram': metadata, 'euler_child_seeds': seeds,
                      'euler_changed': sum(a != b for x, y in zip(bodies, walks) for a, b in zip(x, y))})
    return hist, euler, draws


def exact_locations(geometry, bodies):
    result = {}
    for reset, mask in (('body', 'original'), ('row', 'original'), ('body', 'zero'),
                        ('body', 'complement'), ('row', 'complement')):
        locations = [destinations(item, (reset, mask)) for item in geometry]
        codes = [stamps(locs, SIZE) for locs in locations]
        for body, loc, details in zip(bodies, locations, geometry):
            assert [body[t] for (t,) in loc] == trial.undo_swaps(body, details['pairs'], reset, mask)
        result[f'{mask}/{reset}'] = [packet_bound(bodies, locations, codes, allowed, 1,
                                                 packed_miss_vectors(allowed, 1, SIZE), verify=True)
                                     for allowed in PROFILES]
    return result


class WallLimitReached(Exception):
    pass


def stop_at_cap(signum, frame):
    raise WallLimitReached()


def main():
    started = time.monotonic()
    assert [len(profile) for profile in PROFILES] == [30, 41, 51, 66]
    signal.signal(signal.SIGALRM, stop_at_cap)
    signal.alarm(WALL_LIMIT)
    completed, details = [], {}
    try:
        eyes = trial.read_eyes()
        geometry = list(eyes.values())
        raw_bodies = [item['body'] for item in geometry]
        ordered = sorted({glyph for body in raw_bodies for glyph in body})
        inverse = {glyph: rank for rank, glyph in enumerate(ordered)}
        bodies = [[inverse[glyph] for glyph in body] for body in raw_bodies]
        locations = [destinations(item) for item in geometry]
        codes = [stamps(locs, SIZE) for locs in locations]
        details['qualification'] = qualify(geometry, locations, codes)
        histogram, euler, details['null_seeds'] = controls(bodies)
        details['exact_location_plus_one'] = exact_locations(geometry, bodies)
        for step in STEPS:
            entry = {'step': step, 'eye': [], 'histogram': [], 'euler': []}
            for allowed in PROFILES:
                vectors = packed_miss_vectors(allowed, step, SIZE)
                entry['eye'].append(packet_bound(bodies, locations, codes, allowed, step, vectors, verify=True))
                for label, packets in (('histogram', histogram), ('euler', euler)):
                    bounds = [packet_bound(p, locations, codes, allowed, step, vectors) for p in packets]
                    entry[label].append([[b['pooled'], b['separate']] for b in bounds])
            completed.append(entry)
    except WallLimitReached:
        details['capped'] = True
    else:
        details['capped'] = False
    finally:
        signal.alarm(0)
    bulk = trial.OUT / 'profile_steps.json'
    trial.write_json(bulk, completed)
    details.update({'profiles': [len(p) for p in PROFILES], 'euler_seed': EULER_SEED,
                    'plant_seed': PLANT_SEED, 'completed_steps': len(completed),
                    'command': 'python3 -B scripts/work/W222/profiles.py', 'steps': trial.manifest(bulk),
                    'wall_seconds': round(time.monotonic() - started, 6)})
    trial.write_json(trial.RECEIPTS / 'profiles.json', details)
    print(f'{len(completed)} steps certified; cap reached: {details["capped"]}')


if __name__ == '__main__':
    main()
