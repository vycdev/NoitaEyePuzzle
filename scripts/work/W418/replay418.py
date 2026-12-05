"""Independent forward-chart and divided-difference replay of the sealed decisions."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations

from settings418 import CANDIDATES, CHARTS, DEPTH, FIT, FIT_ROWS, PAIRS, P, RESERVE
from audit335 import explicit_projections
from w317_replay import independent_census, literal, rename
from w335 import iter_bits, proof
from w352_replay import fit_rows_literal, repair_sequences


def chart_tables(p, menu):
    permutations = [bytes(rename(pair, z) for z in range(p)) for pair in menu]
    buckets = [[0]*p for _ in range(p)]
    for i, image in enumerate(permutations):
        for z, reply in enumerate(image):
            buckets[z][reply] |= 1 << i
    return permutations, buckets


class ForwardRanks:
    """Count forward reply sets and use an incident-pair upper bound on each branch."""

    def __init__(self, p, menu, maps):
        self.p = p
        self.menu = menu
        self.maps = maps
        self.replies = lru_cache(maxsize=512)(self.replies)

    def replies(self, mask):
        p = self.p
        rows = [set() for _ in range(p)]
        charts = list(iter_bits(mask))
        for i in charts:
            if self.menu[i]:
                x, y = self.menu[i]
                rows[x].add(self.maps[i][x])
                rows[y].add(self.maps[i][y])
        for z in range(p):
            if len(rows[z]) < len(charts):
                rows[z].add(z)
        return rows

    def winner(self, available, grid, pairs, masks, affine_mask):
        p = self.p
        counts = Counter(mask for mask in masks if mask)
        outcomes = {mask: self.replies(mask) for mask in counts}
        local = [[] for _ in range(p)]
        for (x, y), mask in zip(pairs, masks):
            if mask:
                local[x].append((y*p, outcomes[mask]))
                local[y].append((x*p, outcomes[mask]))
        legal = self.replies(affine_mask)
        baseline = []
        for z in range(p):
            totals = [0]*p
            for mask, count in counts.items():
                for reply in outcomes[mask][z]:
                    totals[reply] += count
            baseline.append(sorted(((totals[reply], reply) for reply in legal[z]), reverse=True))
        best, chosen = len(pairs)+1, -1
        for point in available:
            row, col = divmod(point, p)
            z = grid[point]
            edits = local[row]
            worst = -1
            for initial, reply in baseline[z]:
                if initial+len(edits) <= worst:
                    break
                value = initial + sum((reply in profile[grid[other+col]]) - (reply in profile[z])
                                      for other, profile in edits)
                worst = max(worst, value)
                if worst >= best:
                    break
            if worst < best:
                best, chosen = worst, point
        assert chosen != -1
        return best, chosen


def check_subsets(points, parent, affine_mask, hard_mask, maps):
    names = tuple(parent[pos] for pos in points)
    reserves = tuple(parent[x*P+y] for x, y in RESERVE)
    hard = tuple(iter_bits(hard_mask))
    affine = tuple(iter_bits(affine_mask))
    assert 0 in affine
    allowed = [0, 0]
    shortest = [None, None]
    cache = {}
    for depth in range(len(points)+1):
        for ii in combinations(range(len(points)), depth):
            seen = frozenset(names[i] for i in ii)
            if seen not in cache:
                # Any changed reply identifies the one transposition by its endpoints.
                # Thus only the unchanged word need be tested for ambiguity.
                unchanged = [i for i in affine if all(maps[i][z] == z for z in seen)]
                enough = sum(any(maps[i][z] != z for i in unchanged) for z in reserves) <= 1
                separates = enough and all(any(maps[i][z] != z for z in seen) for i in hard)
                cache[seen] = enough, separates
            for k, valid in enumerate(cache[seen]):
                if valid:
                    allowed[k] += 1
                    if shortest[k] is None:
                        shortest[k] = list(ii)
    return shortest, allowed


def held_domains(grids, masks, buckets):
    return [[reply for reply in range(P)
             if any(mask & buckets[grid[x*P+y]][reply] for grid, mask in zip(grids, masks))]
            for x, y in RESERVE]


def fit_again(packet, info, maps, buckets):
    cells = tuple(map(tuple, packet['cells']))
    raw = tuple(packet['labels'])
    independent = independent_census(cells, raw, RESERVE)
    forms = independent['tables']
    assert [[list(form), [[i, list(cs)] for i, cs in groups]] for form, groups in forms] == info['tables']
    grids = [bytes(literal(form, x, y) for x in range(P) for y in range(P)) for form, _ in forms]
    live = [sum(1 << i for i in {j for _, ids in groups for j in ids}) for _, groups in forms]
    assert proof(live) == info['cubic']
    assert held_domains(grids, live, buckets) == independent['forecasts'] == info['domains']
    (a, b), (c, d), (e, f) = packet['axes']
    parent = bytes((e*((a*x+b) % P+(c*y+d) % P)+f) % P for x in range(P) for y in range(P))
    patches, swaps, repair_digest = fit_rows_literal(parent, cells, raw, P)
    assert repair_digest == info['row_repairs'] and proof(swaps) == info['row']
    forbidden = set(cells) | set(FIT) | set(RESERVE)
    available = [point for point in range(P*P) if divmod(point, P) not in forbidden]
    if info['seed'] is None:
        assert len(grids) != 1 or grids[0] != parent
    else:
        assert len(grids) == 1 and grids[0] == parent
        seed = info['seed']
        projection = explicit_projections(raw, P)
        nominal = tuple(x*P+y for x, y in FIT)
        hard = []
        hard_union = 0
        for pair, mask, patch in zip(PAIRS, swaps, patches):
            if all(row in FIT_ROWS for row in pair):
                word = tuple(patch.get(point, parent[point]) for point in nominal)
                trial = projection.get(word, 0) & ~live[0]
                if trial:
                    assert trial & mask == trial
                    hard.append([list(pair), hex(trial)])
                    hard_union |= trial
        assert hard == seed['hard']
        outside = sorted(set(range(P))-{x for repaired in repair_sequences(cells) for x, _ in repaired})
        assert outside == seed['outside']
        assert [point//P for point in seed['points']] == outside[:DEPTH]
        assert set(seed['points']) <= set(available)
        assert check_subsets(seed['points'], parent, live[0], hard_union, maps) == (seed['subsets'], seed['feasible'])
    return parent, patches, swaps, grids, live, available


def replay_ticket(record, fitted, ranker, buckets):
    parent, patches, start_swaps, grids, start_live, available = fitted
    info = record['fit']
    counts = Counter()
    for arm, path in record['arms'].items():
        swaps, live = start_swaps, start_live
        seed = info['seed']
        if arm in CANDIDATES and seed is not None:
            prefix = [seed['points'][i] for i in seed['subsets'][arm == 'reserve_hard']]
        else:
            prefix = info['reference']['points'].get(arm, info['reference']['points']['mixed'])
        used = set()
        for i, step in enumerate(path['dialogue']):
            point, reply = step['point'], step['reply']
            assert point in available and point not in used
            if i < len(prefix):
                assert point == prefix[i] and step['minimax'] is None
            elif not any(live):
                assert point == next(pt for pt in available if pt not in used) and step['minimax'] is None
            else:
                assert ranker.winner((pt for pt in available if pt not in used), parent, PAIRS, swaps, live[0]) == (
                    step['minimax'], point)
                counts['ranks'] += 1
            used.add(point)
            live = [mask & buckets[grid[point]][reply] for grid, mask in zip(grids, live)]
            swaps = [mask & buckets[patch.get(point, parent[point])][reply]
                     for mask, patch in zip(swaps, patches)]
            assert proof(live) == step['cubic'] and proof(swaps) == step['row']
            assert held_domains(grids, live, buckets) == step['domains']
            counts['steps'] += 1
        assert [hex(mask) for mask in live] == path['live_cubic']
        assert len(used) == DEPTH
    return counts
