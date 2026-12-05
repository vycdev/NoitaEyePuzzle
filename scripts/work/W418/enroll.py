"""Construct fresh W384-law normalized fit words and masked oracle tickets."""

from collections import Counter
from itertools import combinations
from random import Random
from time import process_time

from settings418 import (BULK, DIRECTIONS, FIT, FIT_ROWS, HERE, LAWS, NOTE, P, PHASES,
                         PREVIOUS, RESERVE, ROOT, SEED, pin, read_json, repair_cells, write_json)
from different_site_trial import candidates, canonical_cells
from focus384 import canonical_menu, construct
from model import possible_fit
from plant import proposal
from probe335 import ChartHistogram
from replay384 import legal_places
from settings384 import PROPOSALS, SEED as PRIMARY_SEED
from w317_replay import rename
from w352_replay import independent_grid

RECEIPTS = ('comparison', 'focus_comparison', 'all_repair_sites', 'different_site_trial')


def normalized(axes, raw):
    (a, b), (_, d), (e, f) = axes
    return tuple(((z-f)*pow(e, -1, P)-b-d)*pow(a, -1, P) % P for z in raw)


def replay_primary(receipt, histogram):
    rng = Random(PRIMARY_SEED)
    selected = set()
    for group, row in enumerate(receipt['enrollment']):
        attempts = Counter()
        for index in range(1, PROPOSALS+1):
            outcome, plant = proposal(rng, index, group % len(DIRECTIONS), histogram)
            attempts[outcome] += 1
            if plant:
                break
        assert index == row['attempts'] and attempts == row['outcomes']
        axes, cells, chart, _, pair, _ = plant
        outside = sorted(set(range(P))-{x for x, _ in possible_fit(cells)})
        invisible = rng.choice(list(combinations(outside, 2)))
        for law, swaps in (('linear_sum', pair), (LAWS[group//8], None), ('linear_sum', invisible)):
            table = independent_grid(axes, law, swaps)
            selected.add(normalized(axes, [rename(chart, table[x][y]) for x, y in FIT]))
    return selected


def prior_words(receipts, pools, histogram):
    census = set()
    for row in receipts['all_repair_sites']['records']:
        direction, site, _, slope = row['key']
        cells = canonical_cells(direction, site)
        census.add(tuple((x+slope*y) % P for x, y in repair_cells(cells, row['repair'], P)))
    selected = {tuple(row['canonical']) for row in receipts['different_site_trial']['tickets']}
    paired = {row['raw'] for pool in pools.values() for row in pool.values() if row['key'] in selected}
    assert len({row['key'] for pool in pools.values() for row in pool.values()
                if row['key'] in selected}) == len(selected) == 24
    # Multiple repair directions can share a canonical key. Include them all.
    focus = canonical_menu()
    focused = set()
    focus_keys = {tuple(row['canonical']) for row in receipts['focus_comparison']['tickets']}
    for key in focus_keys:
        status, row = construct(key, focus[key], histogram)
        assert status.startswith('minimum_')
        focused.add(row['labels'])
    assert len(focus_keys) == 24 and len(receipts['all_repair_sites']['records']) == 128
    primary = replay_primary(receipts['comparison'], histogram)
    blocked = primary | focused | census | paired
    return blocked, {'primary': len(primary), 'focused': len(focused), 'audited': len(census),
                     'different_site_conservative': len(paired), 'union': len(blocked)}


def build_group(case, strict_law, rng):
    scale, offset = rng.randrange(1, P), rng.randrange(P)
    cells = case['cells']
    axes = ((1, 0), (case['key'][-1], 0), (scale, offset))
    image = lambda z: (scale*z+offset) % P
    chart = tuple(sorted(map(image, case['chart'])))
    outside = sorted(set(range(P))-{x for x, _ in possible_fit(cells)})
    invisible = tuple(sorted(rng.sample(outside, 2)))
    permitted = set(legal_places(cells))
    tickets = []
    for kind, law, pair, swap, repair in (
        ('hard', 'linear_sum', case['pair'], chart, case['repair']),
        ('affine', 'linear_sum', None, (), case['alias_repair']),
        ('invisible', 'linear_sum', invisible, (), case['alias_repair']),
        ('strict', strict_law, None, chart, case['repair']),
    ):
        table = independent_grid(axes, law, pair)
        grid = bytes(rename(swap, z) for row in table for z in row)
        raw = [grid[x*P+y] for x, y in repair_cells(cells, repair, P)]
        if kind != 'strict':
            assert raw == list(map(image, case['raw']))
        public = {'axes': axes, 'cells': cells, 'labels': raw}
        answer = {'kind': kind, 'law': law, 'pair': pair, 'chart': swap, 'repair': repair,
                  'reserves': [grid[x*P+y] for x, y in RESERVE], 'role': case['role'],
                  'canonical': case['key'], 'raw_normalized': case['raw']}
        oracle = bytes(z if i in permitted else 255 for i, z in enumerate(grid))
        tickets.append((public, answer, oracle.hex()))
    rng.shuffle(tickets)
    return tickets


def main():
    started = process_time()
    assert not (BULK / 'enrollment.json').exists()
    frozen = BULK / 'protocol_frozen.md'
    frozen.write_bytes(NOTE.read_bytes())
    receipts = {name: read_json(PREVIOUS / f'{name}.json') for name in RECEIPTS}
    histogram = ChartHistogram(P)
    pools = candidates(receipts['all_repair_sites']['records'], histogram)
    assert [len(pools[role]) for role in (1, 2)] == [41, 566]
    blocked, blocked_counts = prior_words(receipts, pools, histogram)
    rng = Random(SEED)
    chosen = {phase: [] for phase in PHASES}
    eligible_counts = {}
    for role in (1, 2):
        eligible = {}
        for _, case in sorted(pools[role].items()):
            if case['raw'] not in blocked:
                eligible.setdefault(case['raw'], case)
        eligible_counts[role] = len(eligible)
        sample = rng.sample(list(eligible.values()), 18)
        blocked.update(case['raw'] for case in sample)
        chosen['development'].extend(sample[:6])
        chosen['holdout'].extend(sample[6:])
    all_sampled = [case['raw'] for pool in chosen.values() for case in pool]
    assert len(all_sampled) == len(set(all_sampled)) == 36
    batches = {}
    for phase, cases in chosen.items():
        out = BULK / phase
        rng.shuffle(cases)
        groups, answers, flags = [], {}, {}
        for i, case in enumerate(cases):
            rows = []
            for k, (public, answer, grid) in enumerate(build_group(case, LAWS[i % len(LAWS)], rng)):
                name = f'{phase[0]}-{i:02}-{k}'
                rows.append({'id': name, **public})
                answers[name], flags[name] = answer, grid
            groups.append(rows)
        batches[phase] = {'public': write_json(out / 'public.json', groups),
                          'oracle': write_json(out / 'oracle.json', flags),
                          'answer': write_json(out / 'answer.json', answers), 'groups': len(groups)}
    summary = {'seed': SEED, 'protocol': pin(frozen), 'batches': batches,
               'prior_receipts': [pin(PREVIOUS / f'{n}.json') for n in RECEIPTS],
               'f5': pin(ROOT / 'results/work/W418/f5.json'),
               'prior_word_counts': blocked_counts, 'candidate_pool_sizes': {1: 41, 2: 566},
               'eligible_normalized_words': eligible_counts, 'cpu_seconds': process_time()-started,
               'sources': [pin(source) for source in sorted(HERE.glob('*.py'))]}
    print('Enrollment SHA-256', write_json(BULK / 'enrollment.json', summary), flush=True)
    print({k: summary[k] for k in ('prior_word_counts', 'eligible_normalized_words', 'cpu_seconds')}, flush=True)


if __name__ == '__main__':
    main()
