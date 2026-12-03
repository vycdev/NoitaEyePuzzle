"""Necessary one- and two-card constraints under the exact Sampo moves."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product
import random
import resource
import time

from keyword_scope import LOW, intersect_domains, placement_possible, rotate_mask, sites
from literal import HEAD, LENGTHS, MASKS, PANELS, PARTNERS, RING, SEED, eye_inputs, no_doubles, write_result
from phase_certificate import bank_tables


class Actions:
    def __init__(self, size, stride, partners, mask):
        self.size = size
        self.stride = stride
        self.full = (1 << size) - 1
        self.ends = tuple((2 * i, 2 * p if mask[i] else 2 * i) for i, p in enumerate(partners))
        self.active = tuple((emit, partner) for emit, partner in self.ends if emit != partner)
        self.emit_sites = sum(1 << emit for emit, _ in self.ends)
        incidents = [0] * size
        for i, (emit, partner) in enumerate(self.ends):
            incidents[emit] |= 1 << i
            incidents[partner] |= 1 << i
        all_reads = (1 << len(self.ends)) - 1
        self.unaffected = sum(1 << x for x in range(size) if incidents[x] != all_reads)
        self.pair_unaffected = [sum(1 << y for y in range(size)
                                    if x != y and (incidents[x] | incidents[y]) != all_reads)
                                for x in range(size)]
        self.inverse = lru_cache(maxsize=8192)(self._inverse)
        self.one_pattern = lru_cache(maxsize=8192)(self._one_pattern)
        self.forward_accepts = lru_cache(maxsize=16384)(self._forward_accepts)
        self.direct = tuple(tuple((partner if site == emit else emit if site == partner else site)
                                  for site in range(size)) for emit, partner in self.ends)
        emit_maps, skip_maps, transitions = [], [], []
        for site in range(size):
            emit_mask, skip_mask = 0, 0
            for i, (emit, _) in enumerate(self.ends):
                dest = (self.direct[i][site] - self.stride) % size
                if site == emit:
                    emit_mask |= 1 << dest
                else:
                    skip_mask |= 1 << dest
                transitions.append((i, site, dest))
            emit_maps.append(emit_mask)
            skip_maps.append(skip_mask)
        self.direct_masks = (tuple(skip_maps), tuple(emit_maps))
        self.transition_count = len(transitions)
        for observed in (0, 1):
            for dest in range(size):
                unit = 1 << dest
                assert self.inverse(unit, observed) == sum(
                    1 << x for x in range(size) if self.direct_masks[observed][x] & unit
                )

    def rotate(self, mask, offset):
        return ((mask << offset) | (mask >> (self.size - offset))) & self.full

    def _inverse(self, after, observed):
        before_rotation = self.rotate(after, self.stride)
        if observed:
            return sum(1 << emit for emit, partner in self.ends if before_rotation & (1 << partner))
        before_swap = before_rotation & self.unaffected
        for emit, partner in self.active:
            if before_rotation & (1 << emit):
                before_swap |= 1 << partner
        return before_swap

    def _one_pattern(self, pattern):
        reachable = self.full
        for is_observed in reversed(pattern):
            reachable = self.inverse(reachable, is_observed)
            if not reachable:
                break
        return reachable

    def direct_next(self, mask, observed):
        result = 0
        for site in sites(mask):
            result |= self.direct_masks[observed][site]
        return result

    def _forward_accepts(self, pattern, site):
        possible = 1 << site
        for observed in pattern:
            possible = self.direct_next(possible, observed)
            if not possible:
                return False
        return bool(possible)

    def pair_inverse(self, after, observed):
        previous = [0] * self.size
        unrotated = [self.rotate(after[(x - self.stride) % self.size], self.stride)
                     for x in range(self.size)]
        if observed == 1:
            for emit, partner in self.ends:
                row = unrotated[partner]
                keep = row & ~((1 << emit) | (1 << partner))
                previous[emit] = keep | (1 << partner if emit != partner and row & (1 << emit) else 0)
        elif observed == 2:
            for emit, partner in self.ends:
                for x in range(self.size):
                    if x != emit:
                        new_x = emit if x == partner else x
                        if unrotated[new_x] & (1 << partner):
                            previous[x] |= 1 << emit
        else:
            previous = [row & allowed for row, allowed in zip(unrotated, self.pair_unaffected)]
            for emit, partner in self.active:
                e_bit = 1 << emit
                p_bit = 1 << partner
                previous[partner] |= unrotated[emit] & ~(e_bit | p_bit)
                for x, row in enumerate(unrotated):
                    if x not in (emit, partner) and row & e_bit:
                        previous[x] |= p_bit
        return previous

    def two_pattern(self, pattern):
        possible = [self.full ^ (1 << x) for x in range(self.size)]
        for observed in reversed(pattern):
            possible = self.pair_inverse(possible, observed)
            if not any(possible):
                break
        return possible


def physical_step(deck, reader, stride, partners, activity):
    deck = list(deck)
    emit = deck[reader * 2]
    if activity[reader]:
        a, b = 2 * reader, 2 * partners[reader]
        deck[a], deck[b] = deck[b], deck[a]
    return emit, deck[stride:] + deck[:stride]


def check_small():
    checks = 0
    for step, mask in product((1, 4), ((True, True), (True, False))):
        toy = Actions(5, step, (1, 0), mask)
        distinct_pairs = tuple((x, y) for x in range(5) for y in range(5) if x != y)
        transitions = {pair: {read: set() for read in (0, 1, 2)} for pair in distinct_pairs}
        for x, y in distinct_pairs:
            filler = iter((3, 4, 5))
            deck = [1 if site == x else 2 if site == y else next(filler) for site in range(5)]
            for reader in range(2):
                emitted, moved = physical_step(deck, reader, step, (1, 0), mask)
                category = emitted if emitted in (1, 2) else 0
                transitions[x, y][category].add((moved.index(1), moved.index(2)))
        for pattern in product((0, 1, 2), repeat=6):
            actual = set(distinct_pairs)
            for event in reversed(pattern):
                actual = {old for old in distinct_pairs if actual & transitions[old][event]}
            rows = toy.two_pattern(pattern)
            assert actual == {(x, y) for x, y in distinct_pairs if rows[x] & (1 << y)}
            checks += len(distinct_pairs)
    return checks


def observations(body, rank):
    last = len(body) - 1 - body[::-1].index(rank)
    return tuple(int(glyph == rank) for glyph in body[:last + 1])


def single_domains(actions, body):
    traces = {rank: observations(body, rank) for rank in sorted(set(body))}
    return {rank: actions.one_pattern(trace) for rank, trace in traces.items()}, traces


def pair_domains(actions, body):
    prefix = body[:24]
    first_four = list(dict.fromkeys(prefix))[:4]
    for first, second in combinations(first_four, 2):
        pattern = tuple(1 if rank == first else 2 if rank == second else 0 for rank in prefix)
        yield first, second, pattern, actions.two_pattern(pattern)


def check_plant(actions, partners, mask, rng):
    deck = list(range(RING))
    low_ranks = deck[:len(HEAD)]
    rng.shuffle(low_ranks)
    deck[:len(HEAD)] = low_ranks
    phase = rng.randrange(RING)
    initial = deck[phase:] + deck[:phase]
    positions = {rank: site for site, rank in enumerate(initial)}
    pair_count = 0
    for length in LENGTHS:
        state = initial
        body = []
        for _ in range(length):
            read = rng.randrange(len(HEAD))
            card, state = physical_step(state, read, actions.stride, partners, mask)
            body.append(card)
        assert no_doubles(body)
        domains, _ = single_domains(actions, body)
        assert all(mask & (1 << positions[rank]) for rank, mask in domains.items())
        for a, b, _, rows in pair_domains(actions, body):
            assert rows[positions[a]] & (1 << positions[b])
            pair_count += 1
    return pair_count


def gap_table(actions):
    possible = actions.direct_next(actions.full, 1)
    outcomes = [False]
    for _ in range(1, max(LENGTHS)):
        outcomes.append(bool(possible & actions.emit_sites))
        possible = actions.direct_next(possible, 0)
    for gap in range(1, len(outcomes)):
        pattern = (1,) + (0,) * (gap - 1) + (1,)
        assert outcomes[gap] == bool(actions.one_pattern(pattern))
    return outcomes


def repeat_contradictions(body, gaps, actions):
    last = {}
    counts = Counter()
    first = None
    for t, rank in enumerate(body):
        if rank in last:
            gap = t - last[rank]
            counts[gap] += 1
            if not gaps[gap] and first is None:
                first = (last[rank], t, rank)
                assert not actions.one_pattern((1,) + (0,) * (gap - 1) + (1,))
        last[rank] = t
    return counts, first


def initial_check(actions, domains, traces, phase):
    low = {}
    for rank, allowed in domains.items():
        if rank >= len(HEAD):
            site = (rank - phase) % RING
            if not allowed & (1 << site):
                assert any(not actions.forward_accepts(pattern, site) for pattern in traces[rank])
                return 'fixed_rank'
        else:
            low[rank] = rotate_mask(allowed, phase) & LOW
    return 'pass' if placement_possible(low) else 'hall'


def pass_phases(actions, domains, traces):
    rows = Counter()
    viable = set()
    for phase in range(RING):
        reason = initial_check(actions, domains, traces, phase)
        rows[reason] += 1
        if reason == 'pass':
            viable.add(phase)
    return rows, viable


def pair_placements(rank, phase):
    if rank >= len(HEAD):
        return 1 << ((rank - phase) % RING)
    return rotate_mask(LOW, (-phase) % RING)


def direct_pair_accepts(actions, pattern, x_mask, y_mask):
    possible = {(x, y) for x in sites(x_mask) for y in sites(y_mask) if x != y}
    for observed in pattern:
        advanced = set()
        for x, y in possible:
            for i, (emit, _) in enumerate(actions.ends):
                actual = 1 if x == emit else 2 if y == emit else 0
                if actual == observed:
                    ax = (actions.direct[i][x] - actions.stride) % RING
                    by = (actions.direct[i][y] - actions.stride) % RING
                    advanced.add((ax, by))
        if not advanced:
            return False
        possible = advanced
    return bool(possible)


def check_pairs(actions, bodies, allowed):
    audit_count = 0
    for panel, row in zip(bodies, allowed):
        for a, b, pattern, projection in pair_domains(actions, panel):
            for phase in tuple(row):
                left, right = pair_placements(a, phase), pair_placements(b, phase)
                if not any(projection[site] & right for site in sites(left)):
                    assert not direct_pair_accepts(actions, pattern, left, right)
                    row.remove(phase)
                    audit_count += 1
    return audit_count


def summarize(actions, bodies, offset, gaps):
    domain_rows, packet_traces = [], {}
    per_body, allowed, failures = [], [], []
    gap_counts = Counter()
    for panel, body in zip(PANELS, bodies):
        domain, traces = single_domains(actions, body)
        observed, failed = repeat_contradictions(body, gaps, actions)
        gap_counts.update(observed)
        if failed:
            a, b, glyph = failed
            failures.append((panel, a + offset, b + offset, glyph))
        counts, viable = pass_phases(actions, domain, {r: [trace] for r, trace in traces.items()})
        per_body.append(counts)
        allowed.append(viable)
        domain_rows.append(domain)
        for rank, pattern in traces.items():
            packet_traces.setdefault(rank, []).append(pattern)
    shared_counts, shared = pass_phases(actions, intersect_domains(domain_rows), packet_traces)
    assert shared <= set.intersection(*allowed)
    after_one = [len(row) for row in allowed]
    two_checks = check_pairs(actions, bodies, allowed) if all(allowed) else None
    shared_after = shared.intersection(*allowed)
    return {'admissible_repeats': sum(count for gap, count in gap_counts.items() if gaps[gap]),
            'observed_repeats': sum(gap_counts.values()), 'first_return_contradictions': failures,
            'per_body_one_card': per_body, 'shared_one_card': shared_counts,
            'per_body_two_card': [len(row) for row in allowed] if two_checks is not None else None,
            'shared_two_card': len(shared_after) if two_checks is not None else None,
            'initial_any_by_body': after_one, 'independent_pair_replays': two_checks}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 300))
    start = time.perf_counter()
    tiny = check_small()
    _, banks = bank_tables(RING, len(HEAD))
    strides = [step for step in range(1, RING) if not banks[0] & banks[step]]
    rng = random.Random(SEED)
    controls = []
    transition_checks = pairs = 0
    for stride, (name, mask) in product(strides, MASKS.items()):
        actions = Actions(RING, stride, PARTNERS, mask)
        transition_checks += actions.transition_count
        pairs += check_plant(actions, PARTNERS, mask, rng)
        controls.append((stride, name))
    _, raw, chart, _ = eye_inputs()
    canonical = [tuple(chart.index(value) for value in panel[1:]) for panel in raw]
    rows = []
    for stride, (name, mask) in product(strides, MASKS.items()):
        actions = Actions(RING, stride, PARTNERS, mask)
        gaps = gap_table(actions)
        streams = {frame: summarize(actions, [body[offset:] for body in canonical], offset, gaps)
                   for frame, offset in (('canonical', 0), ('indicator_removed', 1))}
        rows.append({'stride': stride, 'mask': name, 'frames': streams,
                     'unreachable_gaps': [gap for gap in range(1, len(gaps)) if not gaps[gap]]})
    output = {'stride_count': len(strides), 'controls': controls, 'single_move_checks': transition_checks,
              'tiny_pair_start_checks': tiny, 'planted_pairs': pairs, 'panel_order': PANELS,
              'rows': rows, 'wall_seconds': time.perf_counter() - start}
    write_result('title_projection.json', output)
    for frame in ('canonical', 'indicator_removed'):
        for field in ('initial_any_by_body', 'per_body_two_card'):
            print(frame, field, [(r['stride'], r['mask'], r['frames'][frame]['shared_one_card']['pass'],
                                  r['frames'][frame]['shared_two_card']) for r in rows
                                 if r['frames'][frame][field] and all(r['frames'][frame][field])])
    print('Wall seconds:', output['wall_seconds'], 'toy pair checks:', tiny, 'full plant pairs:', pairs)


if __name__ == '__main__':
    main()
