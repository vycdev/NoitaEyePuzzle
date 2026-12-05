"""Independent full-coordinate replay of the two fit-contact selectors."""

from time import process_time

from w335 import CPU_CAP, FIT, P, RESULTS, eligibility, flat, popcount, read_edits, write_json
from audit335 import chart_masks, lit_fit_trades
from common import CpuCap, cpu_cap
from cover335 import ordered_worlds
from follow335 import ROOT_BULK
from pairs335 import fit_source
from rank335 import chart_partitions, grid

CONTACT = ('contact_worlds', 'contact_shifts')


def rank_step(cubic_masks, grids, trade, parent, patches, eligible, matches, count_shifts):
    if not any(cubic_masks):
        return 0, 0, eligible[0]
    signatures = {at: tuple(values[at] for values in grids) for at in eligible}
    candidates = chart_partitions(cubic_masks, grids, set(signatures.values()))
    groups = [(mask, patches[shift]) for shift, mask in trade.items()]
    orders = []
    for cell in eligible:
        cubic_counts, ambiguity, _ = candidates[signatures[cell]]
        score = 0
        if groups:
            plain = parent[cell]
            possible = [(mask, matches[patch.get(cell, plain)]) for mask, patch in groups]
            for reply, count in cubic_counts:
                if count_shifts:
                    score = max(score, sum(bool(mask & row[reply]) for mask, row in possible))
                else:
                    compatible = sum(popcount(mask & row[reply]) for mask, row in possible)
                    score = max(score, min(count, compatible))
        orders.append((score, ambiguity, cell))
    return min(orders)


def replay(packet, original, edits, relation):
    if original.get('capped'):
        return {'capped': 'primary fit'}
    reported = tuple(map(tuple, packet['cells']))
    parent, patches, trade_masks, digest = lit_fit_trades(packet['axes'], reported, tuple(packet['labels']), edits, P)
    assert digest == original['fit_trade_repairs']
    nominal = {flat(at) for at in FIT}
    contact = {i: mask for i, (mask, patch) in enumerate(zip(trade_masks, patches))
               if mask and nominal.intersection(patch)}
    grouped = {}
    for form, chart in ordered_worlds(original['fit_cubics']):
        grouped[form] = grouped.get(form, 0) | 1 << chart
    grids = [grid(form) for form in grouped]
    report = {}
    for arm in CONTACT:
        if original[arm].get('capped'):
            report[arm] = {'capped': 'primary arm'}
            continue
        eligible = eligibility(reported)
        cm, tm = tuple(grouped.values()), contact
        cells = coexist = 0
        for row in original[arm]['dialogue']:
            at, raw = row['probe'], row['answer']
            score = rank_step(cm, grids, tm, parent, patches, eligible, relation, arm == CONTACT[1])
            assert score == (*row['score'], at)
            cells += len(eligible)
            coexist += bool(tm) and any(cm)
            eligible.remove(at)
            cm = tuple(mask & relation[values[at]][raw] for mask, values in zip(cm, grids))
            next_trade = {}
            for i, active in tm.items():
                remaining = active & relation[patches[i].get(at, parent[at])][raw]
                if remaining:
                    next_trade[i] = remaining
            tm = next_trade
        report[arm] = {'cells': cells, 'both': coexist, 'steps': len(original[arm]['dialogue'])}
    return report


def main():
    _, public, fitted, seal = fit_source(ROOT_BULK, True)
    relation = chart_masks(P)
    edits = read_edits()
    result = {}
    for packet in public['packets']:
        ticket = packet['id']
        start = process_time()
        try:
            with cpu_cap(CPU_CAP):
                result[ticket] = replay(packet, fitted[ticket], edits, relation)
        except CpuCap:
            result[ticket] = {'capped': 'full ranking'}
        result[ticket]['cpu_seconds'] = round(process_time()-start, 6)
        print(f'{ticket} independent ranking {result[ticket]["cpu_seconds"]:.2f}s', flush=True)
    summary = {}
    for arm in CONTACT:
        complete = [p[arm] for p in result.values() if not p.get('capped') and not p[arm].get('capped')]
        summary[arm] = {'packets': len(complete), **{k: sum(q[k] for q in complete) for k in ('cells', 'both', 'steps')}}
    write_json(RESULTS / 'follow_rank.json', {'seal_sha256': seal, 'summary': summary, 'packets': result})
    print(summary)


if __name__ == '__main__':
    main()
