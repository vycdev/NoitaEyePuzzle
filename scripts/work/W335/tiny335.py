"""Exhaustive F5 checks of repairs, score ordering, partitions and updates."""

from collections import Counter, defaultdict
from itertools import product
from time import process_time

from w335 import DIRECTIONS, RESULTS, charts, eligibility, flat, iter_bits, popcount, write_json
from audit335 import lit_fit_trades
from probe335 import ChartHistogram, CubicCatalogue, TradeCatalogue, choose, score
from tiny import normalized_tables

P = 5
GRID = tuple(product(range(P), repeat=2))
AXES = ((1, 0),)*3
FIT = ((1, 1), (2, 3), (3, 2))
HOLDOUT = ((0, 0), (0, 1), (4, 4))


def name(z, chart):
    swap = charts(P)[chart]
    if len(swap) == 2:
        a, b = swap
        if z == a:
            return b
        if z == b:
            return a
    return z


def build_case():
    baseline = {(x, y): (x+y) % P for x, y in GRID}
    for table in normalized_tables():
        edits = {cell: table[cell[0]][cell[1]] for cell, old in baseline.items() if table[cell[0]][cell[1]] != old}
        if edits and all({((x+dx) % P, (y+dy) % P) for x, y in edits} != edits for dx, dy in GRID[1:]):
            break
    else:
        raise AssertionError('no asymmetric tiny trade')
    trades = []
    for dx, dy in GRID:
        result = dict(baseline)
        for (x, y), z in edits.items():
            result[(x+dx) % P, (y+dy) % P] = (z+dx+dy) % P
        assert all(len({result[x, y] for x in range(P)}) == P for y in range(P))
        assert all(len({result[x, y] for y in range(P)}) == P for x in range(P))
        trades.append(bytes(result[cell] for cell in GRID))
    assert len(set(trades)) == P*P
    cubic = [bytes(baseline[cell] for cell in GRID), bytes((x**3+y) % P for x, y in GRID),
             bytes((x+y)**3 % P for x, y in GRID)]
    return edits, trades, cubic


def direct_fit(raw, reported, grids):
    candidates = [list(reported)]
    for i, (x, y) in enumerate(reported):
        for dx, dy in DIRECTIONS:
            repaired = list(reported)
            repaired[i] = ((x+dx) % P, (y+dy) % P)
            candidates.append(repaired)
    observed = [tuple(flat(cell, P) for cell in cells) for cells in candidates]
    rows = []
    for table in grids:
        active = 0
        for chart in range(len(charts(P))):
            if any(tuple(name(table[at], chart) for at in cells) == raw for cells in observed):
                active += 1 << chart
        rows.append(active)
    return rows


def profiles(grids, masks, cells):
    counts = {}
    for cell in cells:
        partition = defaultdict(list)
        for i, (table, mask) in enumerate(zip(grids, masks)):
            for chart in iter_bits(mask):
                partition[name(table[cell], chart)].append((i, chart))
        counts[cell] = partition
    return counts


def direct_cost(cubic, cubic_partition, trade_partition):
    counts = Counter({reply: len(worlds) for reply, worlds in trade_partition.items()})
    overlap = max((min(len(worlds), counts[reply]) for reply, worlds in cubic_partition.items()), default=0)
    ambiguity = 0
    for worlds in cubic_partition.values():
        ambiguity = max(ambiguity, sum(len({name(cubic[i][flat(cell, P)], chart) for i, chart in worlds})-1
                                       for cell in HOLDOUT))
    return overlap, ambiguity


def check_state(catalogue, masks, trade, trade_masks, cubic_grids, cube_profile, trade_profile, cells):
    hist = catalogue.histogram
    packed = trade.counts_all(trade_masks)
    scores = {}
    for cell in cells:
        cubic_here, trade_here = cube_profile[cell], trade_profile[cell]
        expected = direct_cost(cubic_grids, cubic_here, trade_here)
        counts, ambiguity = catalogue.options(masks, catalogue.labels(cell))
        assert dict(counts) == {reply: len(worlds) for reply, worlds in cubic_here.items()}
        assert [hist.count(packed[cell], reply) for reply in range(P)] == [len(trade_here.get(r, ())) for r in range(P)]
        assert score(hist, counts, packed[cell], ambiguity) == expected
        scores[cell] = expected
    selected, actual = choose(catalogue, masks, trade, trade_masks, cells)
    expected = min(cells, key=lambda cell: (scores[cell], cell))
    assert (selected, actual) == (expected, scores[expected])
    return selected


def run():
    start = process_time()
    edits, grids, cubics = build_case()
    hist = ChartHistogram(P)
    trade = TradeCatalogue(AXES, edits, hist)
    controls = []
    for i in range(12):
        legal = i % 2 == 0
        chart, site, direction = i % len(charts(P)), i % len(FIT), i % len(DIRECTIONS)
        truth = cubics[i // 2 % len(cubics)] if legal else grids[i]
        raw = tuple(name(truth[flat(cell, P)], chart) for cell in FIT)
        x, y = FIT[site]
        dx, dy = DIRECTIONS[direction]
        reported = list(FIT)
        reported[site] = ((x+dx) % P, (y+dy) % P)
        reported = tuple(reported)
        masks, repair_hash = trade.fit(reported, raw)
        _, _, lit_masks, lit_hash = lit_fit_trades(AXES, reported, raw, edits, P)
        assert masks == lit_masks == direct_fit(raw, reported, grids)
        assert repair_hash == lit_hash
        cube_masks = tuple(direct_fit(raw, reported, cubics))
        catalogue = CubicCatalogue(cubics, HOLDOUT, hist)
        cells = eligibility(reported, P, FIT, HOLDOUT)
        chosen = 0
        for _ in range(4):
            cp = profiles(cubics, cube_masks, cells)
            tp = profiles(grids, masks, cells)
            chosen = check_state(catalogue, cube_masks, trade, masks, cubics, cp, tp, cells)
            for reply in range(P):
                for got, branch, n in ((catalogue.update(cube_masks, chosen, reply), cp[chosen], len(cubics)),
                                       (trade.update(masks, chosen, reply), tp[chosen], len(grids))):
                    want = [0]*n
                    for j, k in branch.get(reply, ()):
                        want[j] |= 1 << k
                    assert list(got) == want
            reply = name(truth[chosen], chart)
            cube_masks = catalogue.update(cube_masks, chosen, reply)
            masks = trade.update(masks, chosen, reply)
            cells.remove(chosen)
        controls.append({'id': i, 'legal': legal, 'cubics': sum(map(popcount, cube_masks)),
                         'trades': sum(map(popcount, masks)), 'last_probe': chosen})
    catalogue = CubicCatalogue(cubics[:1], HOLDOUT, hist)
    cells = eligibility(FIT, P, FIT, HOLDOUT)
    full_trades = [hist.full]*len(grids)
    empty_trades = [0]*len(grids)
    full_profile = profiles(grids, full_trades, cells)
    empty_profile = profiles(grids, empty_trades, cells)
    for mask in range(1, hist.full+1):
        cp = profiles(cubics[:1], (mask,), cells)
        check_state(catalogue, (mask,), trade, full_trades, cubics[:1], cp, full_profile, cells)
        check_state(catalogue, (mask,), trade, empty_trades, cubics[:1], cp, empty_profile, cells)
    result = {'field': P, 'trade_edits': len(edits), 'translations': len(grids), 'charts': len(charts(P)),
              'tiny_transcripts': controls, 'verified_transcript_steps': 48,
              'exhaustive_masks': hist.full, 'exhaustive_masks_empty_trade': hist.full,
              'exhaustive_cells_per_mask_each': len(cells), 'cpu_seconds': round(process_time()-start, 6)}
    write_json(RESULTS / 'tiny.json', result)
    print(result)


if __name__ == '__main__':
    run()
