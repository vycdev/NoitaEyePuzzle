"""Exact adaptive row-pair minimax with a W384 outside-row seed schedule."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
from time import process_time

from settings418 import CHARTS, DEPTH, FIT, FIT_ROWS, PAIRS, P, RESERVE
from audit335 import explicit_projections
from catalogue384 import make_word
from chart_bound384 import discrepancies, star_graph
from model import RowCatalogue, possible_fit
from outside384 import joint
from probe335 import fit_cubic
from replay384 import legal_places
from solve384 import plans
from w335 import iter_bits, proof


class PairReplies:
    """Add packed support indicators, with one indicator per support and reply."""

    def __init__(self, histogram):
        self.hist = histogram
        self.p = histogram.p
        self.width = len(tuple(combinations(range(self.p), 2))).bit_length()
        self.digit = (1 << self.width)-1
        self.units = tuple(1 << (z*self.width) for z in range(self.p))
        self.profile = lru_cache(maxsize=512)(self.profile)

    def profile(self, mask):
        if not mask:
            return (0,)*self.p
        values = [self.units[z] if mask & self.hist.replies[z][z] else 0 for z in range(self.p)]
        for i in iter_bits(mask & ~1):
            a, b = self.hist.menu[i]
            values[a] += self.units[b]
            values[b] += self.units[a]
        return tuple(values)

    def winner(self, available, grid, pairs, masks, affine_mask):
        counts = Counter(mask for mask in masks if mask)
        profiles = {mask: self.profile(mask) for mask in counts}
        p = self.p
        base = [sum(count*profiles[mask][z] for mask, count in counts.items()) for z in range(p)]
        incident = [[] for _ in range(p)]
        for (a, b), mask in zip(pairs, masks):
            if mask:
                profile = profiles[mask]
                incident[a].append((b*p, profile))
                incident[b].append((a*p, profile))
        legal = [[r*self.width for r, reply_mask in enumerate(self.hist.replies[z]) if affine_mask & reply_mask]
                 for z in range(p)]
        best = len(pairs)+1, -1
        for point in available:
            row, col = divmod(point, p)
            z = grid[point]
            packed = base[z] + sum(profile[grid[other+col]]-profile[z] for other, profile in incident[row])
            worst = max((packed >> shift) & self.digit for shift in legal[z])
            if worst < best[0]:
                best = worst, point
        assert best[1] >= 0
        return best


def shortest_subsets(names, target, affine_mask, hard_charts, histogram):
    incident = [histogram.full ^ histogram.replies[z][z] for z in range(histogram.p)]
    observed = [incident[z] for z in names]
    feasible = [0, 0]
    shortest = [None, None]
    for size in range(len(names)+1):
        for subset in combinations(range(len(names)), size):
            removed = 0
            for i in subset:
                removed |= observed[i]
            remaining = affine_mask & ~removed
            if sum(bool(remaining & incident[z]) for z in target) > 1:
                continue
            feasible[0] += 1
            if shortest[0] is None:
                shortest[0] = subset
            if hard_charts & ~removed:
                continue
            feasible[1] += 1
            if shortest[1] is None:
                shortest[1] = subset
    return shortest, feasible


def seed_plan(cells, labels, parent, affine_mask, row_masks, hist):
    grid = tuple(parent[i:i+P] for i in range(0, P*P, P))
    assert affine_mask & 1
    site, = discrepancies(tuple(grid[x][y] for x, y in cells), labels)
    inset = {x for x, _ in possible_fit(cells)}
    outside = sorted(set(range(P))-inset)
    unseen, star = star_graph(labels, tuple(CHARTS[j] for j in iter_bits(affine_mask)), range(P), labels[site])
    target = tuple(grid[x][y] for x, y in RESERVE)
    projection = explicit_projections(labels, P)
    hard = {pair: mask for pair, fit_mask in zip(PAIRS, row_masks) if set(pair) <= set(FIT_ROWS)
            if (mask := projection.get(tuple(make_word(grid, FIT, pair)), 0) & ~affine_mask)}
    assert hard and all(mask & row_masks[PAIRS.index(pair)] == mask for pair, mask in hard.items())
    hard_union = 0
    for mask in hard.values():
        hard_union |= mask
    hard_edges = {CHARTS[i] for i in iter_bits(hard_union)}
    names = joint(target, unseen, star, hard_edges)
    assert 0 < len(names) <= DEPTH
    all_names = (*names, *([min(names)]*(DEPTH-len(names))))
    points = tuple(x*P+grid[x].index(z) for x, z in zip(outside, all_names))
    assert set(points) <= set(legal_places(cells))
    subsets, feasible = shortest_subsets(all_names, target, affine_mask, hard_union, hist)
    assert all(subset is not None for subset in subsets)
    return {'points': points, 'names': names, 'subsets': subsets, 'feasible': feasible,
            'hard': [(pair, hex(mask)) for pair, mask in hard.items()], 'outside': outside}


def fit(packet, histogram):
    cells = tuple(map(tuple, packet['cells']))
    labels = tuple(packet['labels'])
    cubic, initial, tables = fit_cubic(cells, labels, RESERVE, histogram)
    reference = plans(packet, cubic, initial, {'fit_cubics': tables}, histogram)
    (a, b), (c, d), (e, f) = packet['axes']
    parent = bytes((e*(a*x+b+c*y+d)+f) % P for x in range(P) for y in range(P))
    rows = RowCatalogue(parent, histogram)
    row_masks, row_digest = rows.fit(cells, labels)
    seed = None
    if reference['status'] == 'affine_cubic':
        seed = seed_plan(cells, labels, parent, initial[0], row_masks, histogram)
        assert reference['row_repairs'] == row_digest
    info = {'tables': tables, 'cubic': proof(initial), 'row': proof(row_masks),
            'row_repairs': row_digest, 'reference': reference, 'seed': seed,
            'domains': cubic.domains(initial)}
    return info, cubic, initial, rows, row_masks, legal_places(cells)


def run_ticket(packet, arms, request, histogram, ranking, fitted):
    info, cubic, initial, rows, row_masks, available = fitted
    result = {'fit': info, 'arms': {}}
    for arm in arms:
        live, swaps = initial, row_masks
        seed = info['seed']
        if arm in info['reference']['points']:
            prefix = info['reference']['points'][arm]
        elif seed is None:
            prefix = info['reference']['points']['mixed']
        else:
            indices = seed['subsets'][arm == 'reserve_hard']
            prefix = tuple(seed['points'][i] for i in indices)
        used = set()
        dialogue = []
        for i in range(DEPTH):
            score = None
            if i < len(prefix):
                point = prefix[i]
            elif any(live):
                score, point = ranking.winner([pt for pt in available if pt not in used],
                                               rows.parents, rows.pairs, swaps, live[0])
            else:
                point = next(pt for pt in available if pt not in used)
            assert point not in used
            used.add(point)
            reply = request(packet['id'], arm, point)
            live = cubic.update(live, point, reply)
            swaps = rows.update(swaps, point, reply)
            counts = proof(swaps)
            assert score is None or not any(live) or counts['tables'] <= score
            dialogue.append({'point': point, 'reply': reply, 'minimax': score, 'cubic': proof(live),
                             'row': counts, 'domains': cubic.domains(live)})
        result['arms'][arm] = {'dialogue': dialogue, 'live_cubic': [hex(mask) for mask in live]}
    return result
