"""Check the exact multiplicity bound that reduces full trade minimax to cubic counts."""

from collections import defaultdict
from functools import lru_cache
from time import process_time

from w335 import ARMS, BULK, DIRECTIONS, P, RESERVE, RESULTS, charts, coordinates, eligibility, read_edits, write_json
from pairs335 import coverage, fit_source
from w317_replay import literal, rename


def repair(cells, ordinal):
    if ordinal == 0:
        return cells
    site, direction = divmod(ordinal-1, len(DIRECTIONS))
    x, y = cells[site]
    dx, dy = DIRECTIONS[direction]
    return cells[:site] + (((x+dx) % P, (y+dy) % P),) + cells[site+1:]


def check_packet(packet, sealed, edits):
    (a, b), (c, d), (e, f) = packet['axes']
    axes = tuple(map(tuple, packet['axes']))
    tables = sealed['fit_cubics']
    if not tables:
        return 'cubic empty', {}
    if len(tables) != 1:
        return 'multiple cubic tables', {}
    form, groups = tables[0]
    form = tuple(form)
    grid = tuple(literal(form, x, y) for x, y in coordinates())
    if grid != tuple((e*(a*x+b+c*y+d)+f) % P for x, y in coordinates()):
        return 'different cubic table', {}
    cells = tuple(map(tuple, packet['cells']))
    catalogue = charts(P)
    by_chart = {}
    for ordinal, indices in groups:
        coords = repair(cells, ordinal)
        values = tuple(grid[x*P+y] for x, y in coords)
        for chart in indices:
            if chart not in by_chart:
                assert [rename(catalogue[chart], z) for z in values] == packet['labels']
                by_chart[chart] = coords
    initial = tuple(sorted(by_chart))
    reserve = {i: tuple(rename(catalogue[i], grid[x*P+y]) for x, y in RESERVE) for i in initial}

    @lru_cache(maxsize=256)
    def min_hidden(scope):
        return P*P-len(coverage(scope, axes, edits))

    @lru_cache(maxsize=4096)
    def vote(indices, label):
        branch = defaultdict(list)
        for i in indices:
            branch[rename(catalogue[i], label)].append(i)
        overlap = max((len(worlds) for worlds in branch.values()), default=0)
        ambiguity = max((sum(len(set(column))-1 for column in zip(*(reserve[i] for i in worlds)))
                         for worlds in branch.values()), default=0)
        return branch, overlap, ambiguity

    arms = {}
    for arm in ARMS:
        done = []
        allowed = eligibility(cells)
        indices = initial
        steps = []
        for row in sealed[arm]['dialogue']:
            if not indices:
                break
            pick = row['probe']
            at = divmod(pick, P)
            groups, overlap, ambiguity = vote(indices, grid[pick])
            assert row['score'] == [overlap, ambiguity]
            if arm == 'adaptive':
                best = min((vote(indices, grid[where])[1:], where) for where in allowed)
                assert best == ((overlap, ambiguity), pick)
            size = max(len(set((*by_chart[i], *done, at))) for i in indices)
            uniform_guarantee = P*P-len(edits)*size
            lower = [0]*P
            for label, good in groups.items():
                for i in good:
                    look = tuple(sorted(set((*by_chart[i], *done, at))))
                    witnesses = min_hidden(look)
                    assert witnesses >= uniform_guarantee
                    lower[label] += witnesses
            c, t = row['partitions']
            assert c == [len(groups.get(r, ())) for r in range(P)]
            assert all(actual >= multiple >= uniform_guarantee*count for actual, multiple, count in zip(t, lower, c))
            available_ratios = [(v//n, bound//n) for v, bound, n in zip(t, lower, c) if n]
            steps.append({'location': at, 'chart_worlds': len(indices), 'cells': size,
                          'minimum_theoretical_multiplier': uniform_guarantee,
                          'minimum_exact_injection_multiplier': min(b for _, b in available_ratios),
                          'minimum_trade_to_cubic_integer_ratio': min(b for b, _ in available_ratios)})
            done.append(at)
            allowed.remove(pick)
            indices = tuple(groups.get(row['answer'], ()))
        arms[arm] = steps
    return 'affine parent', arms


def main():
    _, public, records, seal = fit_source(BULK, False)
    edits = read_edits()
    result = {}
    for packet in public['packets']:
        name = packet['id']
        start = process_time()
        status, arms = check_packet(packet, records[name], edits)
        result[name] = {'status': status, 'arms': arms, 'cpu_seconds': round(process_time()-start, 6)}
    summary = {}
    for arm in ARMS:
        all_steps = [step for row in result.values() for step in row['arms'].get(arm, ())]
        summary[arm] = {'steps': len(all_steps),
                        'minimum_exact_injection_multiplier': min(row['minimum_exact_injection_multiplier'] for row in all_steps),
                        'minimum_ratio': min(row['minimum_trade_to_cubic_integer_ratio'] for row in all_steps)}
    write_json(RESULTS / 'dominance.json', {'main_seal_sha256': seal, 'summary': summary, 'packets': result})
    print(summary)


if __name__ == '__main__':
    main()
