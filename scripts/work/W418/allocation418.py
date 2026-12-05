"""Optimize the location and timing of mandatory reserve-name queries."""

from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import median
from time import process_time

from settings418 import BULK, CHARTS, DEPTH, NOTE, P, RESERVE, RESULTS, CpuCap, cpu_cap, pin, read_json, repair_cells, write_json
from policy import PairReplies, fit
from probe335 import ChartHistogram
from replay418 import ForwardRanks, chart_tables, fit_again, held_domains
from run418 import sealed
from tiny418 import literal_scores
from w335 import iter_bits, proof


def mandatory_outside(names, hard_edges):
    return next(subset for count in range(len(names)+1)
                for subset in combinations(sorted(names), count)
                if all(set(subset).intersection(edge) for edge in hard_edges))


def due_menu(points, grid, p, left, pending, outside, constrained):
    if left > len(pending):
        return points
    return [point for point in points if grid[point] in pending
            and (grid[point] not in constrained or point//p in outside)]


def deadline_tiny():
    alphabet = range(5)
    outside = {3, 4}
    image = bytes((x+y) % 5 for x in alphabet for y in alphabet)
    free = [p for p in range(25) if p not in (0, 5, 6, 9, 19, 20, 24)]
    hist = ChartHistogram(5)
    maps, _ = chart_tables(5, hist.menu)
    rank = PairReplies(hist)
    replay = ForwardRanks(5, hist.menu, maps)
    pairs = tuple(combinations(alphabet, 2))
    alternatives = [bytes(image[(b if x == a else a if x == b else x)*5+y] for x in alphabet for y in alphabet)
                    for a, b in pairs]
    full_maps = [row+bytes(range(5, 256)) for row in maps]
    charted = [[table.translate(permutation) for permutation in full_maps] for table in (image, *alternatives)]
    masks = tuple((1 << (i+1)) | 1 if i < 8 else hist.full for i in range(len(pairs)))
    stats = Counter()
    for menu_size in range(1, 4):
        for names in combinations(alphabet, menu_size):
            for k in range(len(names)+1):
                for constrained in combinations(names, k):
                    for slots in (len(names), len(names)+1):
                        # Coordinates of unlike names are disjoint, so a literal
                        # completion requires one unused witness per pending name.
                        legal = []
                        for first in free:
                            fixed = {image[first]} if first//5 in outside or image[first] not in constrained else set()
                            needed = set(names)-fixed
                            options = [{p for p in free if p != first and image[p] == z
                                        and (p//5 in outside or z not in constrained)} for z in needed]
                            if len(options) < slots and all(options):
                                legal.append(first)
                        got = due_menu(free, image, 5, slots, set(names), outside, set(constrained))
                        assert legal == got
                        expected = min((score, pt) for pt, score in literal_scores(got, charted, (hist.full, *masks)).items())
                        assert rank.winner(got, image, pairs, masks, hist.full) == expected
                        assert replay.winner(got, image, pairs, masks, hist.full) == expected
                        stats['menus'] += 1
                        stats['positions'] += len(free)
    return stats


def trial(packet, oracle, fitted, reference, initial_replay, ranker, independent, buckets):
    info, cubic, initial, rows, masks, available = fitted
    assert info['row'] == reference['fit']['row'] and info['cubic'] == reference['fit']['cubic']
    seed = info['seed']
    parent = rows.parents
    outside = set(seed['outside'])
    all_edges = {CHARTS[i] for _, mask in seed['hard'] for i in iter_bits(int(mask, 16))}
    required = set(seed['names'])
    constrained = set(mandatory_outside(seed['names'], all_edges))
    assert constrained.issubset(required)
    assert all(constrained.intersection(edge) for edge in all_edges)
    used, pending = set(), required.copy()
    live, swaps = initial, masks
    trace = []
    for i in range(DEPTH):
        score = None
        remaining = [point for point in available if point not in used]
        if any(live):
            menu = due_menu(remaining, parent, P, DEPTH-i, pending, outside, constrained)
            score, point = ranker.winner(menu, parent, rows.pairs, swaps, live[0])
        else:
            point = remaining[0]
        used.add(point)
        z = parent[point]
        if point//P in outside or z not in constrained:
            pending.discard(z)
        answer = oracle[point]
        assert 0 <= answer < P
        live = cubic.update(live, point, answer)
        swaps = rows.update(swaps, point, answer)
        trace.append({'point': point, 'reply': answer, 'score': score, 'cubic': proof(live),
                      'row': proof(swaps), 'domains': cubic.domains(live)})
    assert not any(live) or not pending
    parent, patches, rest, grids, possible, independent_places = initial_replay
    remain = set(independent_places)
    delivered = set()
    for i, step in enumerate(trace):
        point, yes = step['point'], step['reply']
        if any(possible):
            menu = []
            for candidate in sorted(remain):
                name = parent[candidate]
                satisfied = delivered | ({name} if name in required and
                                          (candidate//P in outside or name not in constrained) else set())
                if len(required-satisfied) <= DEPTH-i-1:
                    menu.append(candidate)
            assert independent.winner(menu, parent, rows.pairs, rest, possible[0]) == (step['score'], point)
        else:
            assert point == min(remain) and step['score'] is None
        remain.remove(point)
        z = parent[point]
        if z in required and (point//P in outside or z not in constrained):
            delivered.add(z)
        rest = [mask & buckets[patch.get(point, parent[point])][yes] for patch, mask in zip(patches, rest)]
        possible = [mask & buckets[grid[point]][yes] for grid, mask in zip(grids, possible)]
        assert proof(rest) == step['row'] and proof(possible) == step['cubic']
        assert held_domains(grids, possible, buckets) == step['domains']
    assert list(possible) == list(live)
    return {'trace': trace, 'required': sorted(required), 'hard_outside': sorted(constrained),
            'live_mask': hex(live[0]), 'first_rejection': next((i for i, step in enumerate(trace, 1)
                                                              if not step['cubic']['tables']), None)}


def verify(packet, answer, trace, maps, parent):
    chart = CHARTS.index(tuple(answer['chart']))
    image = maps[chart]
    pair = answer['pair']
    def symbol(point):
        x, y = divmod(point, P)
        if pair and x in pair:
            x = pair[1-pair.index(x)]
        return image[parent[x*P+y]]
    assert [symbol(x*P+y) for x, y in repair_cells(tuple(map(tuple, packet['cells'])), answer['repair'], P)] == packet['labels']
    assert [symbol(step['point']) for step in trace['trace']] == [step['reply'] for step in trace['trace']]
    target = [symbol(x*P+y) for x, y in RESERVE]
    assert target == answer['reserves']
    domains = trace['trace'][-1]['domains']
    right = sum(domain == [z] for domain, z in zip(domains, target))
    wrong = sum(len(domain) == 1 and domain != [z] for domain, z in zip(domains, target))
    legal = answer['kind'] == 'affine'
    assert not legal or int(trace['live_mask'], 16) & (1 << chart)
    return {'kind': answer['kind'], 'correct': right, 'wrong': wrong, 'rejected': not int(trace['live_mask'], 16),
            'final_pairs': trace['trace'][-1]['row']['tables'], 'trace': trace}


def main():
    assert not (RESULTS / 'allocation.json').exists()
    snapshot = BULK / 'allocation_frozen.md'
    snapshot.write_bytes(NOTE.read_bytes())
    tiny = deadline_tiny()
    path, commitment, groups, digest, dialogue, _ = sealed('holdout')
    grade = read_json(RESULTS / 'holdout.json')
    assert grade['dialogue'] == digest
    answers = read_json(path / 'answer.json', commitment['answer'])
    oracle = read_json(path / 'oracle.json', commitment['oracle'])
    histogram = ChartHistogram(P)
    maps, buckets = chart_tables(P, CHARTS)
    rank = PairReplies(histogram)
    independent = ForwardRanks(P, CHARTS, maps)
    start = process_time()
    output = []
    for packets, group, receipt in zip(groups, dialogue['groups'], grade['groups']):
        begin = process_time()
        selected = {row['id'] for row in receipt['tickets'] if row['kind'] in ('affine', 'hard')}
        local = [p for p in packets if p['id'] in selected]
        records = []
        try:
            remaining = 1800-(begin-start)
            if remaining <= 0:
                raise CpuCap()
            with cpu_cap(min(75, remaining)):
                reference = group['tickets'][local[0]['id']]
                fitted = fit(local[0], histogram)
                replay = fit_again(local[0], reference['fit'], maps, buckets)
                assert local[0]['labels'] == local[1]['labels']
                for packet in local:
                    name = packet['id']
                    trace = trial(packet, bytes.fromhex(oracle[name]), fitted, group['tickets'][name], replay,
                                  rank, independent, buckets)
                    verdict = verify(packet, answers[name], trace, maps, fitted[3].parents)
                    records.append({'id': name, **verdict})
        except CpuCap:
            records = []
        cpu = process_time()-begin
        output.append({'tickets': records, 'cpu_seconds': cpu, 'capped': not records})
        print('Allocated', len(output), 'of', len(groups), round(cpu, 3), flush=True)
    twins = [row for group in output for row in group['tickets'] if row['kind'] == 'affine']
    hard = [row for group in output for row in group['tickets'] if row['kind'] == 'hard']
    baseline = grade['effect']['baseline']
    middle = median(row['final_pairs'] for row in twins) if twins else None
    summary = {'cases': len(twins), 'eight_correct': sum(row['correct'] >= 8 for row in twins),
               'incorrect': sum(row['wrong'] for row in twins), 'hard_rejected': sum(row['rejected'] for row in hard),
               'median': middle, 'reference': baseline, 'reduction': (baseline-middle)/baseline if twins and baseline else None,
               'qualifies': len(twins) == 24 and sum(row['correct'] >= 8 for row in twins) >= 22
               and not any(row['wrong'] for row in twins) and all(row['rejected'] for row in hard)
               and middle < baseline and 4*middle <= 3*baseline}
    bulk_trace = BULK / 'allocation_dialogues.json'
    write_json(bulk_trace, output)
    compact = []
    for group in output:
        tickets = []
        for original in group['tickets']:
            row = {key: value for key, value in original.items() if key != 'trace'}
            plan = original['trace']
            row.update({'required': plan['required'], 'hard_outside': plan['hard_outside'],
                        'points': [step['point'] for step in plan['trace']],
                        'first_rejection': plan['first_rejection']})
            tickets.append(row)
        compact.append({**group, 'tickets': tickets})
    data = {'protocol': pin(snapshot), 'source': pin(Path(__file__).resolve()), 'source_seal': digest,
            'tiny': tiny, 'summary': summary, 'records': compact, 'dialogues': pin(bulk_trace),
            'cpu_seconds': process_time()-start}
    print('Allocation receipt', write_json(RESULTS / 'allocation.json', data), summary, flush=True)


if __name__ == '__main__':
    main()
