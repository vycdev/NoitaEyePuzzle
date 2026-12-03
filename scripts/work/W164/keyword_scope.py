"""Necessary-condition check for all low-rank reset orders and disjoint strides."""

from collections import Counter
from itertools import permutations, product
import random
import resource
import time

from literal import HEAD, LENGTHS, PANELS, RING, SEED, eye_inputs, no_doubles, write_result
from phase_certificate import advance_support, backward_viable, bank_tables

LOW = (1 << len(HEAD)) - 1
PHASE_MASK = (1 << RING) - 1
HORIZONS = ('four', '24', 'full')


def rotate_mask(mask, phase):
    return ((mask << phase) | (mask >> (RING - phase))) & PHASE_MASK


def sites(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def return_tables(stride, banks):
    clock_banks = [banks[(stride * t) % RING] for t in range(max(LENGTHS))]
    first = []
    for t, bank in enumerate(clock_banks):
        support = bank
        for earlier in reversed(clock_banks[:t]):
            support = advance_support(support, earlier)
        first.append(support)
    returns = [True]
    support = clock_banks[0]
    for bank in clock_banks[1:]:
        returns.append(bool(support & bank))
        support = advance_support(support, bank)
    return first, returns


def body_domains(body, first, returns):
    domains, last, gaps = {}, {}, Counter()
    failure = None
    for t, rank in enumerate(body):
        if rank not in last:
            domains[rank] = first[t]
        else:
            lag = t - last[rank]
            gaps[lag] += 1
            if not returns[lag]:
                domains[rank] = 0
                if failure is None:
                    failure = (last[rank], t, rank)
        last[rank] = t
    return domains, gaps, failure


def physical_domains(body, stride, bank_sets):
    """Independent backward pass over full glyph observation histories."""
    return {rank: sum(1 << site for site in backward_viable(rank, body, 0, stride, bank_sets))
            for rank in set(body)}


def placement_possible(domains):
    """Augment over a bipartite graph, checking a Hall witness on failure."""
    owners = {}

    def augment(rank):
        checked_ranks.add(rank)
        for site in sites(domains[rank]):
            if site in checked_sites:
                continue
            checked_sites.add(site)
            if site not in owners or augment(owners[site]):
                owners[site] = rank
                return True
        return False

    for card in sorted(domains, key=lambda rank: (bin(domains[rank]).count('1'), rank)):
        checked_sites, checked_ranks = set(), set()
        if not augment(card):
            assert set().union(*(set(sites(domains[r])) for r in checked_ranks)) == checked_sites
            assert len(checked_sites) < len(checked_ranks)
            return False
    return True


def subset_possible(domains):
    occupied = {0}
    for domain in domains.values():
        occupied = {used | (1 << site) for used in occupied for site in sites(domain & ~used)}
    return bool(occupied)


def check_small():
    checked = 0
    for row_count in range(5):
        orders = list(permutations(range(3), row_count))
        for masks in product(range(8), repeat=row_count):
            domains = dict(enumerate(masks))
            truth = any(all(mask & (1 << site) for mask, site in zip(masks, order)) for order in orders)
            assert truth == placement_possible(domains) == subset_possible(domains)
            checked += 1
    return checked


def initial_fit(domains, phase):
    low = {}
    for rank, allowed in domains.items():
        absolute = rotate_mask(allowed, phase)
        if rank >= len(HEAD):
            if not absolute & (1 << rank):
                return 'fixed_rank'
        else:
            low[rank] = absolute & LOW
    return 'pass' if placement_possible(low) else 'hall'


def intersect_domains(all_domains):
    joint = {}
    for domains in all_domains:
        for rank, allowed in domains.items():
            joint[rank] = joint.get(rank, PHASE_MASK) & allowed
    return joint


def plants(strides, masks, point_sets):
    rng = random.Random(SEED)
    controls = 0
    for stride in strides:
        deck = list(range(RING))
        low_ranks = deck[:len(HEAD)]
        rng.shuffle(low_ranks)
        deck[:len(HEAD)] = low_ranks
        phase = rng.randrange(RING)
        positions = {rank: site for site, rank in enumerate(deck)}
        first, returns = return_tables(stride, masks)
        domain_records = []
        for body_size in LENGTHS:
            state = deck.copy()
            output = []
            for index in range(body_size):
                clock = (phase + index * stride) % RING
                bank = [(clock + 2 * letter) % RING for letter in range(len(HEAD))]
                output.append(state[rng.choice(bank)])
                occupants = [state[site] for site in bank]
                moved = occupants[1:] + occupants[:1] if index % 2 == 0 else occupants[::-1]
                for site, rank in zip(bank, moved):
                    state[site] = rank
            assert no_doubles(output)
            domains, _, failure = body_domains(output, first, returns)
            assert failure is None and domains == physical_domains(output, stride, point_sets)
            assert all(rotate_mask(allowed, phase) & (1 << positions[rank])
                       for rank, allowed in domains.items())
            assert initial_fit(domains, phase) == 'pass'
            domain_records.append(domains)
            controls += 1
        assert initial_fit(intersect_domains(domain_records), phase) == 'pass'
    return controls


def summarize(body_list, offset, stride, first, returns, point_sets):
    per_stride = {}
    for horizon in HORIZONS:
        if horizon == 'full':
            bodies = body_list
        else:
            stop = int(horizon) if horizon != 'four' else 4
            bodies = [body[:stop] for body in body_list]
        domains, gaps, contradictions = [], Counter(), []
        for panel, body in zip(PANELS, bodies):
            allowed, seen, failed = body_domains(body, first, returns)
            assert allowed == physical_domains(body, stride, point_sets)
            gaps.update(seen)
            domains.append(allowed)
            if failed is not None:
                start, end, rank = failed
                contradictions.append((panel, start + offset, end + offset, rank))
        rows = [Counter() for _ in PANELS]
        joint = Counter()
        if contradictions:
            failed_panels = {row[0] for row in contradictions}
        else:
            failed_panels = set()
        for panel, allowed, row in zip(PANELS, domains, rows):
            if panel in failed_panels:
                row['return'] = RING
            else:
                row.update(initial_fit(allowed, phase) for phase in range(RING))
        if contradictions:
            joint['return'] = RING
        else:
            shared = intersect_domains(domains)
            joint.update(initial_fit(shared, phase) for phase in range(RING))
        per_stride[horizon] = {'full_histogram': dict(sorted(gaps.items())),
                               'admissible_repeat_count': sum(n for k, n in gaps.items() if returns[k]),
                               'first_repeat_contradictions': contradictions,
                               'body_phases': rows, 'shared_phases': joint}
    return per_stride


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 300))
    began = time.perf_counter()
    tiny = check_small()
    point_sets, masks = bank_tables(RING, len(HEAD))
    strides = [step for step in range(1, RING) if not masks[0] & masks[step]]
    assert strides == [step for step in range(1, RING)
                       if not point_sets[0].intersection(point_sets[step])]
    assert all(not masks[phase] & masks[(phase + step) % RING]
               for step in strides for phase in range(RING))
    plant_count = plants(strides, masks, point_sets)
    _, raw_physical, chart, _ = eye_inputs()
    body_ranks = tuple(tuple(chart.index(value) for value in panel[1:]) for panel in raw_physical)
    rows = []
    for step in strides:
        first, returns = return_tables(step, masks)
        framings = {name: summarize([body[offset:] for body in body_ranks], offset,
                                    step, first, returns, point_sets)
                    for name, offset in (('canonical', 0), ('indicator_removed', 1))}
        rows.append({'stride': step, 'unreachable_return_gaps': [i for i, allowed in enumerate(returns) if not allowed],
                     'framings': framings})
    result = {'panels': PANELS, 'strides': strides, 'tiny_placement_checks': tiny,
              'plant_packets': len(strides), 'plant_bodies': plant_count, 'results': rows,
              'wall_seconds': time.perf_counter() - began}
    write_result('keyword_scope.json', result)
    for name in ('canonical', 'indicator_removed'):
        for horizon in HORIZONS:
            counts = [(row['stride'], row['framings'][name][horizon]) for row in rows]
            print(name, horizon, 'shared', [(step, data['shared_phases']['pass']) for step, data in counts
                                            if data['shared_phases']['pass']],
                  'independent left', [step for step, data in counts
                                       if all(panel['pass'] for panel in data['body_phases'])])
    print('Wall seconds:', result['wall_seconds'], 'allowed strides', strides, 'plants', plant_count)


if __name__ == '__main__':
    main()
