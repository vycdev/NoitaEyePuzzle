"""Adversarial legal chart branches selected by a frozen static catalogue."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from statistics import median
from time import process_time

from settings418 import BULK, CHARTS, NOTE, P, REFERENCES, RESERVE, RESULTS, CpuCap, cpu_cap, pin, read_json, repair_cells, write_json
from audit335 import explicit_projections
from policy import PairReplies, fit, run_ticket
from probe335 import ChartHistogram
from replay418 import ForwardRanks, chart_tables, fit_again, replay_ticket
from run418 import sealed
from w335 import iter_bits, proof


def full_profile(parent_word, affine_mask, normalized_trades, maps):
    words = defaultdict(list)
    for i in iter_bits(affine_mask):
        words[parent_word.translate(maps[i])].append(i)
    totals = dict.fromkeys(words, 0)
    multiplicity = Counter((word, mask) for word, mask in normalized_trades if mask)
    for (word, mask), weight in multiplicity.items():
        possible = {word.translate(maps[i]) for i in iter_bits(mask)}
        for shared in possible.intersection(words):
            totals[shared] += weight
    return words, totals


def tiny():
    alphabet = range(5)
    menu = ((), *combinations(alphabet, 2))
    canonical, _ = chart_tables(5, menu)
    images = [image+bytes(range(5, 256)) for image in canonical]
    parent = bytes((x+2*y) % 5 for x in alphabet for y in alphabet)
    swaps = [bytes(parent[(b if x == a else a if x == b else x)*5+y] for x in alphabet for y in alphabet)
             for a, b in combinations(alphabet, 2)]
    masks = tuple((1 << len(menu))-1 if i < 6 else (1 << i) | 1 for i in range(len(swaps)))
    checked = 0
    for coords in combinations(range(25), 3):
        word = bytes(parent[p] for p in coords)
        variants = [bytes(grid[p] for p in coords) for grid in swaps]
        legal, totals = full_profile(word, (1 << len(menu))-1, zip(variants, masks), images)
        for raw, cs in legal.items():
            assert all(bytes(images[i][parent[p]] for p in coords) == raw for i in cs)
            count = 0
            for grid, mask in zip(swaps, masks):
                if any(all(images[i][grid[p]] == symbol for p, symbol in zip(coords, raw)) for i in iter_bits(mask)):
                    count += 1
            assert count == totals[raw]
            checked += 1
    return checked


def test(packet, original, chosen, histogram, ranking, maps, full_maps, buckets, independent):
    model = fit(packet, histogram)
    info, cubic, initial, rows, row_masks, _ = model
    # Replay the sealed fit even though these profiles use new legal replies.
    checked = fit_again(packet, original['fit'], maps, buckets)
    assert proof(initial) == original['fit']['cubic'] and proof(row_masks) == original['fit']['row']
    parent, patches, literal_masks, _, _, _ = checked
    assert parent == rows.parents and literal_masks == row_masks
    static = info['seed']['points']
    prefix = [static[i] for i in info['seed']['subsets'][chosen == 'reserve_hard']]
    word, prefix_word = (bytes(parent[p] for p in points) for points in (static, prefix))
    alternatives = [(bytes(patch.get(point, parent[point]) for point in static), mask)
                    for patch, mask in zip(patches, row_masks)]
    legal, profile = full_profile(word, initial[0], alternatives, full_maps)
    candidates = defaultdict(list)
    for raw, menus in legal.items():
        for i in menus:
            if i:
                switched = sum(full_maps[i][z] != z for z in prefix_word)
                candidates[bool(switched)].append((-profile[raw], -switched, i, raw))
    values = {}
    for moved, kind in ((False, 'prefix_unchanged'), (True, 'prefix_changed')):
        if not candidates[moved]:
            values[kind] = {'unfilled': True}
            continue
        negative, changed, chart, raw = min(candidates[moved])
        selected = full_maps[chart]
        points = tuple(map(tuple, packet['cells']))
        fit_repair = min(i for i, ids in info['tables'][0][1] if chart in ids)
        assert [selected[parent[x*P+y]] for x, y in repair_cells(points, fit_repair, P)] == packet['labels']
        target = [selected[parent[x*P+y]] for x, y in RESERVE]
        assert bytes(selected[parent[p]] for p in static) == raw
        inverse = explicit_projections(raw, P)

        @lru_cache(maxsize=None)
        def forward(word, mask):
            return sum(1 << i for i in iter_bits(mask) if word.translate(full_maps[i]) == raw)

        survivors = []
        for normal, mask in alternatives:
            exact = inverse.get(tuple(normal), 0) & mask
            assert forward(normal, mask) == exact
            survivors.append(exact)
        assert sum(bool(mask) for mask in survivors) == -negative
        trace = run_ticket(packet, (*REFERENCES, chosen), lambda _name, _arm, p: selected[parent[p]],
                           histogram, ranking, model)
        replay = replay_ticket(trace, checked, independent, buckets)
        results = {}
        for arm, path in trace['arms'].items():
            last = path['dialogue'][-1]
            assert int(path['live_cubic'][0], 16) & (1 << chart)
            assert not any(len(domain) == 1 and domain != [z] for domain, z in zip(last['domains'], target))
            results[arm] = {'pairs': last['row']['tables'], 'correct': sum(domain == [z] for domain, z in zip(last['domains'], target)),
                            'trace': [[step['point'], step['reply']] for step in path['dialogue']]}
        allowed_charts = legal[raw]
        domains = [{full_maps[j][parent[x*P+y]] for j in allowed_charts} for x, y in RESERVE]
        results['outside_full'] = {'pairs': -negative, 'correct': sum(domain == {z} for domain, z in zip(domains, target)),
                                   'trace': list(zip(static, raw))}
        assert results['outside_full']['correct'] >= 8
        values[kind] = {'arms': results, 'chart': CHARTS[chart], 'chart_id': chart, 'fit_repair': fit_repair,
                        'rank_replays': replay['ranks'], 'prefix_changes': -changed,
                        'allowed_charts': len(candidates[moved]), 'target': target}
    return {'stress': values, 'static_words': len(legal), 'affine_charts': sum(map(len, legal.values())),
            'worst_static': max(profile.values())}


def main():
    assert not (RESULTS / 'chart_stress.json').exists()
    snapshot = BULK / 'chart_stress_frozen.md'
    snapshot.write_bytes(NOTE.read_bytes())
    f5 = tiny()
    begin = process_time()
    _, _, groups, digest, dialogue, _ = sealed('holdout')
    graded = read_json(RESULTS / 'holdout.json')
    assert digest == graded['dialogue']
    chosen = graded['effect']['selected']
    histogram = ChartHistogram(P)
    rank = PairReplies(histogram)
    maps, buckets = chart_tables(P, CHARTS)
    full_maps = [image + bytes(range(P, 256)) for image in maps]
    independent = ForwardRanks(P, CHARTS, maps)
    results = []
    for packets, group, receipt in zip(groups, dialogue['groups'], graded['groups']):
        name, = [ticket['id'] for ticket in receipt['tickets'] if ticket['kind'] == 'affine']
        packet, = [p for p in packets if p['id'] == name]
        start = process_time()
        try:
            remaining = 1320-(start-begin)
            if remaining <= 0:
                raise CpuCap()
            with cpu_cap(min(55, remaining)):
                record = test(packet, group['tickets'][name], chosen, histogram, rank, maps, full_maps, buckets, independent)
        except CpuCap:
            record = {'capped': True}
        cpu = process_time()-start
        results.append({'id': name, 'cpu_seconds': cpu, **record})
        print('Stress finished', len(results), 'of', len(groups), round(cpu, 3), flush=True)
    summary = {}
    for kind in ('prefix_unchanged', 'prefix_changed'):
        cases = [row['stress'][kind] for row in results if 'stress' in row and 'arms' in row['stress'][kind]]
        summary[kind] = {}
        for arm in (*REFERENCES, chosen, 'outside_full'):
            if cases:
                stats = [row['arms'][arm] for row in cases]
                summary[kind][arm] = {'cases': len(stats), 'eight_correct': sum(row['correct'] >= 8 for row in stats),
                                      'median': median(row['pairs'] for row in stats),
                                      'range': [min(row['pairs'] for row in stats), max(row['pairs'] for row in stats)]}
    output = {'protocol': pin(snapshot), 'source': pin(Path(__file__).resolve()), 'f5_words': f5,
              'source_seal': digest, 'selected': chosen, 'results': results, 'summary': summary,
              'cpu_seconds': process_time()-begin}
    print('Stress receipt', write_json(RESULTS / 'chart_stress.json', output), summary, flush=True)


if __name__ == '__main__':
    main()
