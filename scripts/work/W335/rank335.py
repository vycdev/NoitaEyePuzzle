"""Full-grid shadow ranking by literal chart partitions and bounded edit deltas."""

from collections import Counter, defaultdict
from functools import lru_cache
from time import process_time

from w335 import (ARMS, BULK, CPU_CAP, P, RESERVE, RESULTS, charts, coordinates,
                  eligibility, iter_bits, popcount, read_edits, read_json, write_json)
from audit335 import chart_masks, lit_fit_trades
from common import CpuCap, cpu_cap
from w317_replay import literal

NAME_MAPS = tuple(tuple((swap[1-swap.index(z)] if z in swap else z) for z in range(P)) for swap in charts(P))


@lru_cache(maxsize=256)
def grid(form):
    return bytes(literal(form, x, y) for x, y in coordinates())


def chart_partitions(cube_masks, grids, signatures):
    held = tuple(x*P+y for x, y in RESERVE)
    forecasts = []
    for mask, values in zip(cube_masks, grids):
        reports = []
        for i in iter_bits(mask):
            mapping = NAME_MAPS[i]
            reports.append((mapping, tuple(mapping[values[cell]] for cell in held)))
        forecasts.append(reports)
    result = {}
    for names in signatures:
        branches = defaultdict(list)
        for z, reports in zip(names, forecasts):
            for mapping, labels in reports:
                branches[mapping[z]].append(labels)
        counts = tuple(sorted(((reply, len(worlds)) for reply, worlds in branches.items()), key=lambda pair: -pair[1]))
        excess = max((sum(len(set(column))-1 for column in zip(*worlds)) for worlds in branches.values()), default=0)
        result[names] = counts, excess, sum(1 << r for r in branches)
    return result


@lru_cache(maxsize=384)
def raw_hist(mask):
    rows = [[0]*P for _ in range(P)]
    for chart in iter_bits(mask):
        for z, reply in enumerate(NAME_MAPS[chart]):
            rows[z][reply] += 1
    return tuple(tuple(row) for row in rows)


def clip_with_bound(counts, base, slack, patches, histograms, original):
    low = max((min(n, max(0, base[r]-slack)) for r, n in counts), default=0)
    high = max((min(n, base[r]+slack) for r, n in counts), default=0)
    if low == high:
        return low, False
    exact = low
    for r, n in counts:
        if min(n, base[r]+slack) <= exact:
            continue
        delta = sum(histograms[group][new][r]-histograms[group][original][r] for group, new in patches)
        exact = max(exact, min(n, base[r]+delta))
    return exact, True


def all_scores_and_opportunities(cube_masks, grids, trade_masks, parent, changing, points):
    if not any(cube_masks):
        return [(0, 0, at, 0) for at in points], 0, 0
    signatures = {at: tuple(values[at] for values in grids) for at in points}
    cubes = chart_partitions(cube_masks, grids, set(signatures.values()))
    if not any(trade_masks):
        return [(0, cubes[signatures[at]][1], at, 0) for at in points], 0, 0
    groups = Counter(trade_masks)
    distinct = tuple(groups)
    group_id = {mask: i for i, mask in enumerate(distinct)}
    some = [group_id[mask] for mask in trade_masks]
    hists = [raw_hist(mask) for mask in distinct]
    weights = tuple(groups[mask] for mask in distinct)
    base = tuple(tuple(sum(n*hist[z][r] for n, hist in zip(weights, hists))
                       for r in range(P)) for z in range(P))
    slack = len(changing[0])*max(map(popcount, distinct))
    presence = tuple(tuple(sum((1 << r) for r, count in enumerate(hist[z]) if count) for hist in hists) for z in range(P))

    @lru_cache(maxsize=None)
    def detect(cubic_replies):
        flags = tuple(tuple(bool(row & ~cubic_replies) for row in by_group) for by_group in presence)
        unedited = tuple(sum(n for flag, n in zip(row, weights) if flag) for row in flags)
        return flags, unedited

    records = []
    bounded = direct = 0
    for at in points:
        old = parent[at]
        cc, ambiguity, support = cubes[signatures[at]]
        changes = tuple((some[shift], new) for shift, new in changing[at])
        overlap, expanded = clip_with_bound(cc, base[old], slack, changes, hists, old)
        direct += expanded
        bounded += not expanded
        flags, unedited = detect(support)
        before = flags[old]
        opportunities = unedited[old] + sum(flags[new][group]-before[group] for group, new in changes)
        records.append((overlap, ambiguity, at, opportunities))
    return records, bounded, direct


def replay_packet(packet, sealed, edits, relation):
    cells = tuple(map(tuple, packet['cells']))
    parent, patches, fit_trades, repair_hash = lit_fit_trades(packet['axes'], cells, tuple(packet['labels']), edits, P)
    assert repair_hash == sealed['fit_trade_repairs']
    changing = [[] for _ in parent]
    for shift, patch in enumerate(patches):
        for cell, label in patch.items():
            changing[cell].append((shift, label))
    assert all(len(group) == len(edits) for group in changing)
    forms = tuple(tuple(form) for form, _ in sealed['fit_cubics'])
    grids = tuple(grid(form) for form in forms)
    fits = tuple(sum(1 << chart for chart in {i for _, ids in repairs for i in ids}) for _, repairs in sealed['fit_cubics'])
    result = {}
    for arm in ARMS:
        if sealed[arm].get('capped'):
            result[arm] = {'capped': 'primary'}
            continue
        usable = eligibility(cells)
        cube_masks, trades = fits, fit_trades
        report = []
        for step in sealed[arm]['dialogue']:
            cell, reply = step['probe'], step['answer']
            both = any(cube_masks) and any(trades)
            if arm == 'adaptive' or both:
                scores, bounded, direct = all_scores_and_opportunities(cube_masks, grids, trades, parent, changing, usable)
                winner = min(scores)
                recorded = next(item for item in scores if item[2] == cell)
                assert recorded[:2] == tuple(step['score'])
                if arm == 'adaptive':
                    assert recorded == winner
                report.append({'both': both, 'eligible': len(scores), 'overlap': recorded[0],
                               'tie_count': sum(row[:2] == winner[:2] for row in scores),
                               'zero_overlap': sum(not row[0] for row in scores),
                               'bounded_cells': bounded, 'literal_cells': direct,
                               'opportunity_cells': sum(bool(row[3]) for row in scores),
                               'selected_opportunity': recorded[3], 'max_opportunity': max(row[3] for row in scores)})
            else:
                report.append({'both': both})
            usable.remove(cell)
            cube_masks = tuple(mask & relation[values[cell]][reply] for mask, values in zip(cube_masks, grids))
            trades = [mask & relation[patch.get(cell, parent[cell])][reply] for mask, patch in zip(trades, patches)]
        result[arm] = report
    return result


def main():
    commitment = read_json(BULK / 'commitment.json')
    digest = read_json(BULK / 'sealed_commitment.json')['sha256']
    sealed = read_json(BULK / 'sealed.json', digest)
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    assert sealed['input_sha256'] == commitment['input_sha256']
    relation = chart_masks(P)
    edits = read_edits()
    results = {}
    for packet in public['packets']:
        ticket = packet['id']
        start = process_time()
        original = sealed['packets'][ticket]
        try:
            if original.get('capped'):
                results[ticket] = {'capped': 'primary fit'}
            else:
                with cpu_cap(CPU_CAP):
                    results[ticket] = replay_packet(packet, original, edits, relation)
        except CpuCap:
            results[ticket] = {'capped': 'ranking replay'}
        results[ticket]['cpu_seconds'] = round(process_time()-start, 6)
        print(f'{ticket} ranking replay {results[ticket]["cpu_seconds"]:.3f}s', flush=True)
    counts = {}
    for arm in ARMS:
        complete = [packet[arm] for packet in results.values() if not packet.get('capped') and isinstance(packet[arm], list)]
        steps = [step for packet in complete for step in packet]
        coexist = [step for step in steps if step['both']]
        ranked = [step for step in steps if 'eligible' in step]
        counts[arm] = {'complete': len(complete), 'ranked_steps': len(ranked), 'both_family_steps': len(coexist),
                       'eligible_cell_checks': sum(s['eligible'] for s in ranked),
                       'both_family_bound_only': sum(s['bounded_cells'] for s in coexist),
                       'both_family_literal_cases': sum(s['literal_cells'] for s in coexist),
                       'opportunity_exists': sum(bool(s['max_opportunity']) for s in coexist),
                       'opportunity_chosen': sum(bool(s['selected_opportunity']) for s in coexist),
                       'max_opportunity_chosen': sum(bool(s['max_opportunity']) and s['max_opportunity'] == s['selected_opportunity'] for s in coexist),
                       'no_zero_overlap': sum(not s['zero_overlap'] for s in coexist),
                       'all_cells_tied': sum(s['tie_count'] == s['eligible'] for s in coexist)}
    report = {'sealed_sha256': digest, 'summary': counts, 'packets': results}
    write_json(RESULTS / 'rank_audit.json', report)
    print(counts)


if __name__ == '__main__':
    main()
