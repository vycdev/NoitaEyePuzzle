"""Exact certified query covers of cubic/trade world pairs."""

import argparse
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from time import process_time

from w335 import (BULK, CPU_CAP, DIRECTIONS, FIT, P, RESULTS, charts, coordinates,
                  eligibility, flat, iter_bits, popcount, read_edits, read_json, write_json)
from algebra import evaluate_table
from audit335 import lit_fit_trades
from common import CpuCap, cpu_cap
from follow335 import ROOT_BULK, restrict
from pairs335 import fit_source
from probe335 import ChartHistogram, TradeCatalogue
from tiny335 import FIT as SMALL_FIT, HOLDOUT as SMALL_HOLDOUT, P as SMALL, build_case, direct_fit, name
from w317_replay import literal, rename

TOTAL_CPU = 900
MAX_PROBES = 12


def compact_chart(mask):
    incident = [0]*P
    swapped = {}
    for i, chart in enumerate(iter_bits(mask)):
        swap = charts(P)[chart]
        if swap:
            a, b = swap
            bit = 1 << i
            incident[a] |= bit
            incident[b] |= bit
            swapped[a, b] = swapped[b, a] = bit
    all_bits = (1 << popcount(mask))-1

    def accepts(z, raw):
        return all_bits ^ incident[z] if z == raw else swapped.get((z, raw), 0)

    return accepts


def explicit_chart(mask):
    result = [[0]*P for _ in range(P)]
    for i, chart in enumerate(iter_bits(mask)):
        swap = charts(P)[chart]
        for z in range(P):
            result[z][rename(swap, z)] |= 1 << i
    return result


def ordered_worlds(tables):
    worlds = []
    for form, repair_groups in tables:
        authorized = sorted({chart for _, indices in repair_groups for chart in indices})
        worlds.extend((tuple(form), chart) for chart in authorized)
    return worlds


def menu_digest(entries, full):
    digest = sha256()
    width = max(1, (full.bit_length()+7)//8)
    for location, coverage in entries:
        digest.update(location.to_bytes(2, 'little'))
        digest.update(coverage.to_bytes(width, 'little'))
    return digest.hexdigest()


def sparse_menu(packet, sealed, edits, histogram):
    cells = tuple(map(tuple, packet['cells']))
    raw = tuple(packet['labels'])
    trade = TradeCatalogue(packet['axes'], edits, histogram)
    masks, digest = trade.fit(cells, raw)
    assert digest == sealed['fit_trade_repairs']
    active = restrict(trade, masks, FIT)
    worlds = ordered_worlds(sealed['fit_cubics'])
    if not any(active):
        return (), 0, len(worlds), 0
    accept = {mask: compact_chart(mask) for mask in set(active) if mask}
    offsets = {}
    width = 0
    for i, mask in enumerate(active):
        if mask:
            offsets[i] = width, accept[mask]
            width += popcount(mask)
    full = (1 << (width*len(worlds)))-1
    grids = {form: tuple(evaluate_table(form, x, y, P) for x, y in coordinates()) for form in {f for f, _ in worlds}}

    @lru_cache(maxsize=None)
    def baseline(z, reply):
        return sum(test(z, reply) << k for k, test in offsets.values())

    menu = []
    for at in eligibility(cells):
        default, changes = trade.values_at(at)
        changed = [(offsets[i], z) for i, z in changes.items() if i in offsets]
        names = [rename(charts(P)[chart], grids[form][at]) for form, chart in worlds]
        by_name = {r: baseline(default, r) ^ sum((test(default, r) ^ test(z, r)) << k
                                                for (k, test), z in changed) for r in set(names)}
        passed = sum(by_name[r] << (j*width) for j, r in enumerate(names))
        menu.append((at, full ^ passed))
    return menu, full, len(worlds), width


def forward_menu(packet, sealed, edits):
    cells = tuple(map(tuple, packet['cells']))
    parent, patches, masks, digest = lit_fit_trades(packet['axes'], cells, tuple(packet['labels']), edits, P)
    assert digest == sealed['fit_trade_repairs']
    fits = {flat(cell) for cell in FIT}
    active = [(i, mask) for i, mask in enumerate(masks) if mask and fits.intersection(patches[i])]
    world_list = ordered_worlds(sealed['fit_cubics'])
    if not active:
        return (), 0, len(world_list), 0, ()
    by_mask = {mask: explicit_chart(mask) for mask in {value for _, value in active}}
    width = sum(popcount(mask) for _, mask in active)
    full = (1 << (width*len(world_list)))-1
    blocks = []
    offset = 0
    for i, mask in active:
        blocks.append((offset, patches[i], by_mask[mask]))
        offset += popcount(mask)
    menu = []
    for at in eligibility(cells):
        x, y = divmod(at, P)
        exact = [rename(charts(P)[chart], literal(form, x, y)) for form, chart in world_list]
        relations = [(offset, group[patch.get(at, parent[at])]) for offset, patch, group in blocks]
        passed = {r: sum(row[r] << offset for offset, row in relations) for r in set(exact)}
        menu.append((at, full ^ sum(passed[r] << (j*width) for j, r in enumerate(exact))))
    return menu, full, len(world_list), width, (parent, patches, active, world_list)


def catalogue(menu):
    saved = {}
    for at, mask in menu:
        if mask and mask not in saved:
            saved[mask] = at
    return tuple((at, mask) for mask, at in saved.items())


def first_uncovered(mask):
    return mask & -mask


def pivot_solver(menu, pending, maximum):
    @lru_cache(maxsize=6000)
    def plan(rest, depth):
        if not rest:
            return ()
        if not depth:
            return None
        gains = []
        union = 0
        for at, mask in menu:
            effective = mask & rest
            if effective == rest:
                return (at,)
            if effective:
                union |= effective
                gains.append((popcount(effective), at, effective))
        if depth == 1 or union != rest:
            return None
        gains.sort(key=lambda pick: (-pick[0], pick[1]))
        if sum(item[0] for item in gains[:depth]) < popcount(rest):
            return None
        pivot_list = [first_uncovered(rest), 1 << (rest.bit_length()-1)]
        if popcount(rest) > 2:
            pivot_list.append(first_uncovered(rest ^ pivot_list[0]))
        pivot = min(pivot_list, key=lambda bit: sum(bool(s[2] & bit) for s in gains))
        seen = set()
        for _, at, effective in gains:
            if effective & pivot and effective not in seen:
                seen.add(effective)
                suffix = plan(rest ^ effective, depth-1)
                if suffix is not None:
                    return at, *suffix
        return None

    for cap in range(1, maximum+1):
        witness = plan(pending, cap)
        if witness is not None:
            return cap, witness
    return None, ()


def ordered_exists(menu, pending, cap):
    if not pending:
        return True
    if not cap:
        return False
    suffix = [0]*(len(menu)+1)
    for i in reversed(range(len(menu))):
        suffix[i] = suffix[i+1] | menu[i][1]

    @lru_cache(maxsize=6000)
    def subset(first, rest, slots):
        if not rest:
            return True
        if not slots or rest & ~suffix[first]:
            return False
        for i in range(first, len(menu)):
            reduced = rest & ~menu[i][1]
            if not reduced or (slots > 1 and reduced != rest and subset(i+1, reduced, slots-1)):
                return True
        return False

    return subset(0, pending, cap)


def check_words(context, positions):
    parent, patches, active, cubics = context
    cubic_words = {tuple(rename(charts(P)[chart], literal(form, *divmod(at, P))) for at in positions)
                   for form, chart in cubics}
    checked = 0
    for shift, mask in active:
        values = tuple(patches[shift].get(at, parent[at]) for at in positions)
        for chart in iter_bits(mask):
            assert tuple(rename(charts(P)[chart], z) for z in values) not in cubic_words
            checked += 1
    return checked


def primary_one(packet, original, edits, h):
    if original.get('capped') or not original.get('fit_cubics'):
        return {'closed': False, 'status': 'no completed coexistence fit'}
    menu, full, c, t = sparse_menu(packet, original, edits, h)
    if not full:
        return {'closed': False, 'status': 'contact trades empty'}
    reduced = catalogue(menu)
    opt, points = pivot_solver(reduced, full, MAX_PROBES)
    return {'status': 'coexisting', 'closed': True, 'minimum': opt, 'locations': [divmod(at, P) for at in points],
            'cubic_worlds': c, 'trade_worlds': t, 'world_pairs': c*t, 'eligible': len(menu),
            'unique_nonzero_masks': len(reduced), 'mask_sha256': menu_digest(menu, full)}


def replay_one(packet, original, earlier, edits):
    if not earlier.get('closed'):
        return {'audited': False, 'status': earlier['status']}
    menu, full, c, t, context = forward_menu(packet, original, edits)
    assert earlier['eligible'] == len(menu) and earlier['cubic_worlds'] == c and earlier['trade_worlds'] == t
    assert earlier['mask_sha256'] == menu_digest(menu, full)
    reduced = catalogue(menu)
    best = earlier['minimum']
    assert not ordered_exists(reduced, full, MAX_PROBES if best is None else best-1)
    verified = 0
    if best is not None:
        positions = [flat(at) for at in earlier['locations']]
        assert len(positions) == best and len(set(positions)) == best
        checked = dict(menu)
        remaining = full
        for at in positions:
            remaining &= ~checked[at]
        assert remaining == 0
        verified = check_words(context, positions)
        assert verified == t
    return {'audited': True, 'verified_trade_words': verified}


def loop(replay):
    start = process_time()
    edits = read_edits()
    hist = ChartHistogram(P)
    output = {}
    previous = read_json(BULK / 'cover_primary.json') if replay else None
    for name_, path in (('main', BULK), ('fresh', ROOT_BULK)):
        _, public, fitted, digest = fit_source(path, name_ == 'fresh')
        trials = {}
        if replay:
            assert previous[name_]['fit_seal_sha256'] == digest
        for packet in public['packets']:
            name = packet['id']
            local = process_time()
            left = TOTAL_CPU-(local-start)
            if left <= 0:
                trials[name] = {'capped': 'route', 'status': 'unknown'}
                continue
            try:
                with cpu_cap(min(CPU_CAP, left)):
                    if replay:
                        old = previous[name_]['packets'][name]
                        trials[name] = replay_one(packet, fitted[name], old, edits)
                    else:
                        trials[name] = primary_one(packet, fitted[name], edits, hist)
            except CpuCap:
                trials[name] = {'capped': 'packet', 'status': 'unknown'}
            trials[name]['cpu_seconds'] = round(process_time()-local, 6)
            print(f'{name_} {name} {trials[name].get("minimum", trials[name].get("status", "replayed"))}', flush=True)
        output[name_] = {'fit_seal_sha256': digest, 'packets': trials}
    if replay:
        report = {name_: {'fit_seal_sha256': output[name_]['fit_seal_sha256'],
                         'packets': {ticket: {'primary': old, 'replay': output[name_]['packets'][ticket]}
                                     for ticket, old in cohort['packets'].items()}}
                  for name_, cohort in previous.items()}
        write_json(RESULTS / 'exact_cover.json', report)
    else:
        write_json(BULK / 'cover_primary.json', output)


def brute_optimum(menu, full):
    for n in range(1, len(menu)+1):
        for selection in combinations(menu, n):
            rest = full
            for _, mask in selection:
                rest &= ~mask
            if not rest:
                return n
    return None


def tiny():
    _, trades, cubics = build_case()
    tests = []
    for i in range(12):
        truth = cubics[i//2 % len(cubics)] if i % 2 == 0 else trades[i]
        chart = i % len(charts(SMALL))
        labels = tuple(name(truth[flat(cell, SMALL)], chart) for cell in SMALL_FIT)
        cells = list(SMALL_FIT)
        site, direction = i % len(cells), i % len(DIRECTIONS)
        x, y = cells[site]
        dx, dy = DIRECTIONS[direction]
        cells[site] = ((x+dx) % SMALL, (y+dy) % SMALL)
        cells = tuple(cells)
        cm, tm = direct_fit(labels, cells, cubics), direct_fit(labels, cells, trades)
        cw = [(cube, chart) for cube, mask in zip(cubics, cm) for chart in iter_bits(mask)]
        tw = [(trade, chart) for trade, mask in zip(trades, tm) for chart in iter_bits(mask)]
        worlds = [(aa, ai, bb, bi) for aa, ai in cw for bb, bi in tw]
        usable = eligibility(cells, SMALL, SMALL_FIT, SMALL_HOLDOUT)
        menu = catalogue([(at, sum(1 << j for j, (a, aa, b, bb) in enumerate(worlds)
                                   if name(a[at], aa) != name(b[at], bb))) for at in usable])
        full = (1 << len(worlds))-1
        if full:
            best, _ = pivot_solver(menu, full, len(menu))
            expect = brute_optimum(menu, full)
            assert best == expect
            assert ordered_exists(menu, full, len(menu) if best is None else best-1) is False
        else:
            best = 0
        tests.append({'index': i, 'pairs': len(worlds), 'minimum': best})
    write_json(RESULTS / 'cover_tiny.json', {'cases': tests})
    print(tests)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('primary', 'audit', 'tiny'))
    args = parser.parse_args()
    if args.stage == 'tiny':
        tiny()
    else:
        loop(args.stage == 'audit')
