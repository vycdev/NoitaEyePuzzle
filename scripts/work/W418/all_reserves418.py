"""Require every reserve forecast while preserving the original probe budget."""

from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from time import process_time

from settings418 import BULK, CHARTS, DEPTH, NOTE, P, RESERVE, RESULTS, CpuCap, cpu_cap, pin, read_json, repair_cells, write_json
from outside384 import literal_cover, minimum_cover
from policy import PairReplies, fit, run_ticket
from probe335 import ChartHistogram
from replay418 import ForwardRanks, chart_tables, fit_again, replay_ticket
from run418 import sealed
from w335 import iter_bits, proof


def name_cover(raw, target, affine, hard):
    unseen = set(range(P))-set(raw)
    assert len(unseen) > DEPTH+1
    affine_charts = {CHARTS[i] for i in iter_bits(affine) if i}
    hard_charts = {CHARTS[i] for i in iter_bits(hard)}
    assert affine & 1 and not (affine & hard)
    assert () not in hard_charts
    forced = unseen.intersection(target)
    assert all(tuple(sorted((v, w))) in affine_charts for v in forced for w in unseen-{v})
    edges = hard_charts | {edge for edge in affine_charts if set(edge).intersection(target)}
    residual = tuple(sorted(edge for edge in edges if forced.isdisjoint(edge)))
    extra = minimum_cover(residual)
    assert extra == literal_cover(residual)
    return tuple(sorted(forced.union(extra)))


def trial(packet, original, chosen, stress, bound, hist, primary, maps, full_maps, buckets, secondary):
    original_fit = fit(packet, hist)
    info, cubic, initial, rows, row_masks, available = original_fit
    checked = fit_again(packet, original['fit'], maps, buckets)
    parent, patches, literal_masks, _, _, _ = checked
    assert parent == rows.parents and row_masks == literal_masks
    assert proof(initial) == original['fit']['cubic']
    reserve_indices = [x*P+y for x, y in RESERVE]
    target = bytes(parent[p] for p in reserve_indices)
    seed = info['seed']
    hard = 0
    for _, mask in seed['hard']:
        hard |= int(mask, 16)
    names = name_cover(packet['labels'], set(target), initial[0], hard)
    if len(names) > DEPTH:
        return {'exceeds_budget': len(names)}
    points = tuple(x*P+parent[x*P:(x+1)*P].index(z) for x, z in zip(seed['outside'], names))
    assert set(points) <= set(available)
    forecast = defaultdict(set)
    for i in iter_bits(initial[0]):
        image = full_maps[i]
        raw_prefix = bytes(parent[p] for p in points).translate(image)
        forecast[raw_prefix].add(target.translate(image))
    assert all(len(words) == 1 for words in forecast.values())
    exact_hard = 0
    for pair, mask in seed['hard']:
        patch = patches[rows.pairs.index(tuple(pair))]
        word = bytes(patch.get(point, parent[point]) for point in points)
        for i in iter_bits(int(mask, 16)):
            assert word.translate(full_maps[i]) not in forecast
            exact_hard += 1
    updated_seed = {**seed, 'points': points, 'subsets': [list(range(len(names)))]*2}
    updated = ({**info, 'seed': updated_seed}, cubic, initial, rows, row_masks, available)
    variants = {'identity': (0, original['arms'][chosen]['dialogue'][-1]['row']['tables'])}
    for flavor, previous in stress.items():
        if 'arms' in previous:
            variants[flavor] = (previous['chart_id'], previous['arms'][chosen]['pairs'])
    result = {}
    for flavor, (i, baseline) in variants.items():
        image = full_maps[i]
        coords = tuple(map(tuple, packet['cells']))
        repair = min(j for j, ids in info['tables'][0][1] if i in ids)
        assert [image[parent[x*P+y]] for x, y in repair_cells(coords, repair, P)] == packet['labels']
        trace = run_ticket(packet, (chosen,), lambda _name, _arm, p: image[parent[p]], hist, primary, updated)
        counts = replay_ticket(trace, checked, secondary, buckets)
        path = trace['arms'][chosen]
        final = path['dialogue'][-1]
        assert int(path['live_cubic'][0], 16) & (1 << i)
        assert final['domains'] == [[z] for z in target.translate(image)]
        pairs_left = final['row']['tables']
        result[flavor] = {'pairs': pairs_left, 'original_pairs': baseline,
                          'matches_identity_floor': pairs_left == bound if flavor == 'identity' else None,
                          'rank_replays': counts['ranks'], 'chart_id': i,
                          'points': [step['point'] for step in path['dialogue']],
                          'pair_path': [step['row']['tables'] for step in path['dialogue']],
                          'reserve_path': [sum(len(domain) == 1 for domain in step['domains'])
                                           for step in path['dialogue']]}
    return {'seed_width': len(names), 'seed_points': points, 'legal_raw_prefixes': len(forecast),
            'hard_worlds_separated': exact_hard, 'verified': result}


def main():
    assert not (RESULTS / 'all_reserves.json').exists()
    snapshot = BULK / 'all_reserves_frozen.md'
    snapshot.write_bytes(NOTE.read_bytes())
    _, _, groups, digest, dialogue, _ = sealed('holdout')
    graded = read_json(RESULTS / 'holdout.json')
    geometry = read_json(RESULTS / 'geometry.json')
    stress = read_json(RESULTS / 'chart_stress.json')
    assert digest == graded['dialogue'] == geometry['source_seal'] == stress['source_seal']
    chosen = graded['effect']['selected']
    bounds = {row['id']: row['unrestricted'][0] for row in geometry['records'] if 'unrestricted' in row}
    controls = {row['id']: row['stress'] for row in stress['results'] if 'stress' in row}
    hist = ChartHistogram(P)
    primary = PairReplies(hist)
    maps, buckets = chart_tables(P, CHARTS)
    full_maps = [image+bytes(range(P, 256)) for image in maps]
    secondary = ForwardRanks(P, CHARTS, maps)
    results = []
    start = process_time()
    for packets, group, receipt in zip(groups, dialogue['groups'], graded['groups']):
        name, = [ticket['id'] for ticket in receipt['tickets'] if ticket['kind'] == 'affine']
        packet, = [p for p in packets if p['id'] == name]
        begin = process_time()
        try:
            remaining = 1320-(begin-start)
            if remaining <= 0:
                raise CpuCap()
            with cpu_cap(min(55, remaining)):
                record = trial(packet, group['tickets'][name], chosen, controls.get(name, {}), bounds.get(name),
                               hist, primary, maps, full_maps, buckets, secondary)
        except CpuCap:
            record = {'capped': True}
        cpu = process_time()-begin
        results.append({'id': name, 'cpu_seconds': cpu, **record})
        print('Nine-reserve check', len(results), 'of', len(groups), round(cpu, 3), flush=True)
    summary = {}
    for flavor in ('identity', 'prefix_changed', 'prefix_unchanged'):
        eligible = [row['verified'][flavor] for row in results if flavor in row.get('verified', {})]
        if eligible:
            summary[flavor] = {'verified': len(eligible), 'median': median(row['pairs'] for row in eligible),
                               'original_median': median(row['original_pairs'] for row in eligible),
                               'at_identity_floor': sum(bool(row['matches_identity_floor']) for row in eligible),
                               'deltas': dict(Counter(row['pairs']-row['original_pairs'] for row in eligible))}
    identity = summary.get('identity', {})
    passed = identity.get('verified') == len(groups) and identity['median'] <= identity['original_median']
    output = {'protocol': pin(snapshot), 'source': pin(Path(__file__).resolve()), 'source_seal': digest,
              'selected': chosen, 'summary': summary, 'no_penalty_improvement': passed, 'results': results,
              'cpu_seconds': process_time()-start}
    print('Nine-reserve receipt', write_json(RESULTS / 'all_reserves.json', output), summary, flush=True)


if __name__ == '__main__':
    main()
