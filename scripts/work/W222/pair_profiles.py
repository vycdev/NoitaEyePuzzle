"""Prove profile incompatibility with a common direction for each swap pair."""

import random
import signal
import time
from collections import Counter, defaultdict
from itertools import combinations

import profiles
import replay
import trial

FIELD = trial.SIZE
WALL_LIMIT = 600
PLANT_SEED = 20261203230
MENU = [(1, profile) for profile in profiles.PROFILES] + [(s, profiles.PROFILES[-1]) for s in range(2, FIELD)]


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def mask_of(ranks):
    return sum(1 << x for x in set(ranks))


def domain_sizes(domains):
    return [bin(domain).count('1') for domain in domains]


def build(bodies, pairs, step, allowed, size):
    temporal = [mask_of((p + step * t) % size for p in allowed) for t in range(size)]
    unary = [(1 << size) - 1] * size
    occurrences = defaultdict(set)
    for body, body_pairs in zip(bodies, pairs):
        occupied = set()
        for a, b in body_pairs:
            occupied.update((a, b))
            left, right = sorted((body[a], body[b]))
            first, second = temporal[a % size], temporal[b % size]
            if left == right:
                unary[left] &= first & second
            else:
                unary[left] &= first | second
                unary[right] &= first | second
                occurrences[left, right].add(tuple(sorted((first, second))))
        for t, glyph in enumerate(body):
            if t not in occupied:
                unary[glyph] &= temporal[t % size]
    relations = {}
    for pair, occurrences_at_pair in sorted(occurrences.items()):
        supports = [(1 << size) - 1 ^ (1 << rank) for rank in range(size)]
        for first, second in occurrences_at_pair:
            for rank in range(size):
                allowed_other = (second if first & (1 << rank) else 0) | (first if second & (1 << rank) else 0)
                supports[rank] &= allowed_other
        relations[pair] = supports
    return unary, relations


def transpose(domains):
    columns = [0] * len(domains)
    for g, domain in enumerate(domains):
        for r in bits(domain):
            columns[r] |= 1 << g
    return columns


def hall(domains):
    sizes = domain_sizes(domains)
    for count in (1, 2, 3):
        eligible = [i for i, size in enumerate(sizes) if size <= count]
        for group in combinations(eligible, count):
            union = 0
            for i in group:
                union |= domains[i]
            union_count = bin(union).count('1')
            if union_count < count:
                return 'shortage', group
            if union_count == count and any(mask & union for i, mask in enumerate(domains) if i not in group):
                return 'saturation', group
    return None


def retain_group(domains, group):
    union = 0
    for i in group:
        union |= domains[i]
    return [mask if i in group else mask & ~union for i, mask in enumerate(domains)]


def propagate(unary, pair_relations):
    domains = unary.copy()
    trace = []
    while True:
        if 0 in domains:
            return 'glyph_empty', trace, domains.index(0), sum(domain_sizes(domains))
        changed = False
        for (g, h), supports in pair_relations.items():
            first = sum(1 << x for x in bits(domains[g]) if supports[x] & domains[h])
            second = sum(1 << y for y in bits(domains[h]) if supports[y] & domains[g])
            if first != domains[g] or second != domains[h]:
                changed = True
                domains[g], domains[h] = first, second
                trace.append(('pair', g, h))
                if 0 in (first, second):
                    return 'glyph_empty', trace, g if not first else h, sum(domain_sizes(domains))
        for side in ('glyph', 'rank'):
            view = domains if side == 'glyph' else transpose(domains)
            action = hall(view)
            if action is None:
                continue
            kind, group = action
            trace.append((side, kind, group))
            if kind == 'shortage':
                return 'hall_shortage', trace, None, sum(domain_sizes(domains))
            narrowed = retain_group(view, group)
            domains = narrowed if side == 'glyph' else transpose(narrowed)
            changed = True
        if not changed:
            return 'open', trace, None, sum(domain_sizes(domains))


def independent_problem(bodies, pairs, step, allowed, size):
    """List literal slot options by forward emission, without packed pair tables."""
    domains = [set(range(size)) for _ in range(size)]
    constraints = defaultdict(list)
    for body, physical in zip(bodies, pairs):
        mate = {index: other for a, b in physical for index, other in ((a, b), (b, a))}
        for t, glyph in enumerate(body):
            forward = {(p + step * t) % size for p in allowed}
            other = mate.get(t)
            if other is None:
                domains[glyph].intersection_update(forward)
                continue
            second = {(p + step * other) % size for p in allowed}
            if body[other] == glyph:
                domains[glyph].intersection_update(forward & second)
            else:
                domains[glyph].intersection_update(forward | second)
                if t < other:
                    constraints[tuple(sorted((glyph, body[other])))].append((forward, second))
    return domains, constraints


def compatible(x, y, supports):
    return x != y and all((x in a and y in b) or (x in b and y in a) for a, b in supports)


def audit(bodies, pairs, step, allowed, size, outcome, unary):
    kind, trace, glyph, remaining = outcome
    domains, relations = independent_problem(bodies, pairs, step, allowed, size)
    assert unary == [mask_of(d) for d in domains]
    for side, left, right in trace:
        if side == 'pair':
            rules = relations[left, right]
            xs, ys = domains[left], domains[right]
            legal = {(x, y) for x in xs for y in ys if compatible(x, y, rules)}
            domains[left], domains[right] = {x for x, _ in legal}, {y for _, y in legal}
            continue
        view = domains if side == 'glyph' else [{g for g, d in enumerate(domains) if r in d} for r in range(size)]
        union = set().union(*(view[i] for i in right))
        if left == 'shortage':
            assert len(union) < len(right) and kind == 'hall_shortage'
            assert sum(map(len, domains)) == remaining
            return
        assert len(union) == len(right) and left == 'saturation'
        updated = [d if i in right else d - union for i, d in enumerate(view)]
        domains = updated if side == 'glyph' else [{r for r, d in enumerate(updated) if g in d} for g in range(size)]
    assert (not domains[glyph]) if kind == 'glyph_empty' else (kind == 'open' and all(domains))
    assert sum(map(len, domains)) == remaining


def check_packet(bodies, pairs, step, allowed, size, verify):
    unary, supports = build(bodies, pairs, step, allowed, size)
    result = propagate(unary, supports)
    if verify:
        audit(bodies, pairs, step, allowed, size, result, unary)
    kind, trace, glyph, remaining = result
    return {'outcome': kind, 'start_options': sum(domain_sizes(unary)), 'remaining_options': remaining,
            'pair_relations': len(supports), 'actions': len(trace),
            'proof': {'glyph': glyph, 'trace': trace} if kind != 'open' else None}


def qualify(geometry):
    rng = random.Random(PLANT_SEED)
    lengths = [len(item['body']) for item in geometry]
    pairs = [[(a, b) for a, b, _, _ in item['pairs']] for item in geometry]
    for allowed in profiles.PROFILES:
        for step in (1, 23, 58, 82):
            planted = profiles.random_plant(lengths, pairs, allowed, FIELD, step, rng, True)
            assert check_packet(planted, pairs, step, allowed, FIELD, True)['outcome'] == 'open'
    tiny = Counter()
    for case in range(128):
        size = (3, 5, 7)[case % 3]
        length = rng.randrange(4, 10)
        pairs = [(a, a + 1) for a in range(0, length - 1, 2)]
        if case % 4 >= 2:
            pairs = pairs[1:]
        step = rng.randrange(1, size)
        allowed = frozenset(rng.sample(range(size), rng.randrange(1, size)))
        planted = case % 2 == 0
        if planted:
            body, = profiles.random_plant([length], [pairs], allowed, size, step, rng, False)
        else:
            body = rng.choices(range(size), k=length)
        outcome = check_packet([body], [pairs], step, allowed, size, True)['outcome']
        optimum = profiles.tiny_optimum(body, pairs, step, size, allowed)
        assert optimum or outcome == 'open'
        assert not planted or not optimum
        tiny['cases'] += 1
        tiny['exact_feasible'] += optimum == 0
        tiny['certified_incompatible'] += outcome != 'open'
        tiny['infeasible_left_open'] += optimum != 0 and outcome == 'open'

    # Domains 0 and 2 are distinct but both can only go into the first slot.
    domains = [1 << 0, 1 << 2] + [31] * 3
    compatible_in_first = {0, 2}
    restricted = { (0, 1): [mask_of(y for y in range(5) if compatible(x, y, [(compatible_in_first, {1, 3})]))
                            for x in range(5)]}
    result = propagate(domains, restricted)
    assert result[:2] == ('glyph_empty', [('pair', 0, 1)])
    return {'full_planted': 16, 'tiny': dict(tiny), 'pair_direction_conflict': True}


class WallLimitReached(Exception):
    pass


def stop_at_cap(signum, frame):
    raise WallLimitReached()


def main():
    started = time.monotonic()
    signal.signal(signal.SIGALRM, stop_at_cap)
    signal.alarm(WALL_LIMIT)
    qualifications, null_seeds, results, witnesses = {}, [], [], []
    try:
        eyes = trial.read_eyes()
        geometry = list(eyes.values())
        bodies = [item['body'] for item in geometry]
        assert all(g in range(FIELD) for body in bodies for g in body)
        pairs = [[(a, b) for a, b, _, _ in item['pairs']] for item in geometry]
        assert pairs == [[(a, b) for a, b, _, _ in replay.plan(item['stencil'])[0]] for item in geometry]
        qualifications = qualify(geometry)
        histogram, euler, null_seeds = profiles.controls(bodies)
        for step, allowed in MENU:
            eye = check_packet(bodies, pairs, step, allowed, FIELD, True)
            proof = eye.pop('proof')
            if proof is not None:
                witnesses.append({'step': step, 'profile': len(allowed), 'outcome': eye['outcome'], **proof})
            controls = {kind: [check_packet(b, pairs, step, allowed, FIELD, False)['outcome'] for b in packets]
                        for kind, packets in (('histogram', histogram), ('euler', euler))}
            results.append({'step': step, 'profile': len(allowed), 'eye': eye, **controls})
    except WallLimitReached:
        capped = True
    else:
        capped = False
    finally:
        signal.alarm(0)
    witness_path = trial.OUT / 'paired_profile_certificates.json'
    trial.write_json(witness_path, witnesses)
    trial.write_json(trial.RECEIPTS / 'paired_profiles.json', {
        'qualification': qualifications, 'null_seeds': null_seeds, 'plant_seed': PLANT_SEED,
        'menu': len(MENU), 'results': results, 'proofs': trial.manifest(witness_path), 'capped': capped,
        'command': 'python3 -B scripts/work/W222/pair_profiles.py',
        'wall_seconds': round(time.monotonic() - started, 6),
    })
    print(f'{len(witnesses)} certificates in {len(results)} profile settings; cap: {capped}')


if __name__ == '__main__':
    main()
