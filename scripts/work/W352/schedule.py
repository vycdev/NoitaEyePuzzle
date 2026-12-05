"""Fit-visible maximum row coverage and a chart-independent separation schedule."""

import argparse
from itertools import combinations
from math import comb
from pathlib import Path
from time import process_time

from model import (BULK, DEPTH, FIT, P, RESERVE, RESULTS, CpuCap, cpu_cap, pin,
                   read_json, write_json)
from audit335 import direct_domains
from geometry import affine_reader, possible_report_points, traded_row
from w317_replay import literal, rename
from w335 import charts, iter_bits, popcount
from w352_replay import fit_rows_literal, permitted

LIMIT = 400
PER_CASE = 10


def choose_frontier(size, inside, edges, budget):
    inside = tuple(sorted(inside))
    outside = tuple(x for x in range(size) if x not in inside)
    bits = {x: 1 << i for i, x in enumerate(inside)}
    full = (1 << len(inside))-1
    internal = []
    neighbors = dict.fromkeys(outside, 0)
    for x, y in edges:
        if x in bits and y in bits:
            internal.append(bits[x] | bits[y])
        elif x in bits:
            neighbors[y] |= bits[x]
        else:
            neighbors[x] |= bits[y]
    sizes = [popcount(mask) for mask in range(full+1)]
    frontier = {}
    for mask, a in enumerate(sizes):
        b = budget-a
        if not 0 <= b <= len(outside):
            continue
        leftover = full ^ mask
        misses_inside = sum(leftover & edge == edge for edge in internal)
        outside_degrees = [(sizes[leftover & neighbors[x]], x) for x in outside]
        strongest = sorted(outside_degrees, key=lambda degree: (-degree[0], degree[1]))[:b]
        residual = misses_inside + sum(d for d, _ in outside_degrees) - sum(d for d, _ in strongest)
        chosen = tuple(sorted([x for x in inside if mask & bits[x]]+[x for _, x in strongest]))
        value = residual, chosen
        if b not in frontier or value < frontier[b]:
            frontier[b] = value
    return {b: {'covered': len(edges)-residual, 'rows': list(chosen)}
            for b, (residual, chosen) in sorted(frontier.items())}


def complement_check(size, inside, edges, budget):
    """Recount the optimum from edge masks and inside combinations."""
    outside = sorted(set(range(size))-set(inside))
    touched = {row: sum(1 << i for i, pair in enumerate(edges) if row in pair) for row in range(size)}
    outside_has_edge = [touched[x] for x in outside if touched[x]]
    full = (1 << len(edges))-1
    best = {}
    for a in range(min(budget, len(inside))+1):
        b = budget-a
        if b > len(outside):
            continue
        optimum = 0
        for selected in combinations(inside, a):
            hit = 0
            for row in selected:
                hit |= touched[row]
            remaining = full ^ hit
            degrees = (popcount(remaining & group) for group in outside_has_edge)
            coverage = popcount(hit)+sum(sorted(degrees, reverse=True)[:b])
            optimum = max(optimum, coverage)
        best[b] = optimum
    return best


def tiny_optima():
    inside = (0, 1)
    possible = tuple(pair for pair in combinations(range(5), 2) if set(inside).intersection(pair))
    count = 0
    for mask in range(1 << len(possible)):
        graph = [edge for i, edge in enumerate(possible) if mask & (1 << i)]
        for depth in range(6):
            literal_optima = {}
            for chosen in combinations(range(5), depth):
                overlap = sum(bool(set(chosen).intersection(edge)) for edge in graph)
                b = len(set(chosen)-set(inside))
                if b not in literal_optima or (-overlap, chosen) < literal_optima[b]:
                    literal_optima[b] = -overlap, chosen
            expected = {b: {'covered': -overlap, 'rows': list(rows)}
                        for b, (overlap, rows) in literal_optima.items()}
            assert choose_frontier(5, inside, graph, depth) == expected
            assert complement_check(5, inside, graph, depth) == {
                b: row['covered'] for b, row in expected.items()}
            count += 1
    return count


def shape(packet, sealed):
    parent = affine_reader(packet['axes'])
    if 'fit_cubics' not in sealed:
        return 'fit_unverified', None, None
    forms = sealed['fit_cubics']
    if not forms:
        return 'empty_cubic', None, None
    if len(forms) != 1:
        return 'multiple_cubics', None, None
    form, groups = forms[0]
    grid = tuple(parent(x, y) for x in range(P) for y in range(P))
    if any(literal(form, x, y) != grid[x*P+y] for x in range(P) for y in range(P)):
        return 'nonaffine_cubic', None, None
    mask = sum(1 << i for i in {i for _, ids in groups for i in ids})
    return 'affine_cubic', grid, (tuple(form), mask)


def candidate_graph(grid, cells, raw, expected, interior):
    _, masks, check = fit_rows_literal(grid, cells, raw, P)
    assert check == expected
    pairs = tuple(combinations(range(P), 2))
    edges = [pair for pair, mask in zip(pairs, masks) if mask and interior.intersection(pair)]
    return edges, dict(zip(pairs, masks))


def common_name(grid, rows, available, form, charts_mask):
    alphabet = charts(P)
    choice = None
    for z in range(P):
        cells = [x*P+grid[x*P:(x+1)*P].index(z) for x in rows]
        if any(cell not in available for cell in cells):
            continue
        branches = {}
        for i in iter_bits(charts_mask):
            reply = rename(alphabet[i], z)
            branches[reply] = branches.get(reply, 0) | 1 << i
        uncertainty = max(sum(max(0, len(domain)-1)
                              for domain in direct_domains((form,), (subset,)))
                          for subset in branches.values())
        score = uncertainty, z, cells
        if choice is None or score < choice:
            choice = score
    assert choice is not None
    return choice


def plan_one(packet, sealed):
    status, grid, cubic = shape(packet, sealed)
    if status != 'affine_cubic':
        return {'status': status}
    cells = tuple(map(tuple, packet['cells']))
    fit_rows = {x for x, _ in possible_report_points(cells)}
    edges, masks = candidate_graph(grid, cells, packet['labels'], sealed['row_repairs'], fit_rows)
    form, chart_mask = cubic
    # All unseen row pairs have exactly the affine parent's fit chart mask.
    assert all(mask == chart_mask for pair, mask in masks.items() if not fit_rows.intersection(pair))
    frontier = choose_frontier(P, fit_rows, edges, DEPTH)
    chosen_b, choice = min(frontier.items(), key=lambda item: (-item[1]['covered'], -item[0], item[1]['rows']))
    ambiguity, name, probes = common_name(grid, choice['rows'], set(permitted(cells)), form, chart_mask)
    residual_invisible = comb(P-len(fit_rows)-chosen_b, 2)
    return {'status': status, 'visible_edges': len(edges), 'known_rows': sorted(fit_rows),
            'chosen_outside': chosen_b, 'chosen_visible_covered': choice['covered'],
            'residual_invisible': residual_invisible, 'probes': probes, 'name': name,
            'worst_ambiguity': ambiguity, 'frontier': frontier}


def audit_one(packet, sealed, planned):
    status, values, cube = shape(packet, sealed)
    assert planned['status'] == status
    if status != 'affine_cubic':
        return
    fit_points = tuple(map(tuple, packet['cells']))
    inside = {x for x, _ in possible_report_points(fit_points)}
    edges, masks = candidate_graph(values, fit_points, packet['labels'], sealed['row_repairs'], inside)
    assert len(edges) == planned['visible_edges']
    assert complement_check(P, inside, edges, DEPTH) == {
        int(b): row['covered'] for b, row in planned['frontier'].items()}
    for b, option in planned['frontier'].items():
        rows = set(option['rows'])
        assert len(rows) == DEPTH and len(rows-inside) == int(b)
        assert sum(bool(rows.intersection(edge)) for edge in edges) == option['covered']
    chosen = [divmod(point, P) for point in planned['probes']]
    chosen_rows = {x for x, _ in chosen}
    assert len(chosen_rows) == DEPTH and set(planned['probes']) <= set(permitted(fit_points))
    assert chosen_rows == set(planned['frontier'][str(planned['chosen_outside'])]['rows'])
    form, chart_mask = cube
    name = planned['name']
    assert all(literal(form, x, y) == name for x, y in chosen)
    alphabet = charts(P)
    for image in alphabet:
        assert len({rename(image, z) for z in range(P)}) == P
    constants = {rename(alphabet[i], name) for i in iter_bits(chart_mask)}
    missed_visible = missed_invisible = 0
    for pair, available_charts in masks.items():
        literal_word = tuple(values[traded_row(x, pair)*P+y] for x, y in chosen)
        geometrically_touched = bool(chosen_rows.intersection(pair))
        assert (len(set(literal_word)) > 1) == geometrically_touched
        # A bijection preserves the exact equality partition of a raw word.
        if available_charts and not geometrically_touched:
            assert literal_word == (name,)*DEPTH
            co_reply = any(rename(alphabet[j], name) in constants for j in iter_bits(available_charts))
            if inside.intersection(pair):
                missed_visible += 1
            else:
                assert co_reply
                missed_invisible += 1
    assert missed_visible == len(edges)-planned['chosen_visible_covered']
    assert missed_invisible == planned['residual_invisible']


def inputs():
    commitment = read_json(BULK / 'commitment.json')
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    sealed_hash = read_json(BULK / 'sealed_commitment.json')['sha256']
    sealed = read_json(BULK / 'sealed.json', sealed_hash)
    assert sealed['input_sha256'] == commitment['input_sha256']
    return commitment, public, sealed_hash, sealed['records']


def plan():
    _, public, seal_hash, sealed = inputs()
    start = process_time()
    tiny = tiny_optima()
    output = {}
    for packet in public:
        name = packet['id']
        remaining = min(PER_CASE-0.05, LIMIT-(process_time()-start))
        case_open = process_time()
        try:
            if remaining <= 0:
                raise CpuCap()
            with cpu_cap(remaining):
                entry = plan_one(packet, sealed[name])
        except CpuCap:
            entry = {'status': 'plan_cap'}
        output[name] = {**entry, 'plan_cpu_seconds': process_time()-case_open}
    result = {'sealed_sha256': seal_hash, 'plans': output, 'tiny_graph_optima': tiny,
              'cpu_seconds': process_time()-start, 'script': pin(Path(__file__).resolve())}
    digest = write_json(BULK / 'schedule_sealed.json', result)
    write_json(BULK / 'schedule_commitment.json', {'sha256': digest})
    print('Same-name schedules sealed at', digest, 'in', result['cpu_seconds'], 'CPU s')


def audit():
    _, public, seal_hash, sealed = inputs()
    commitment = read_json(BULK / 'schedule_commitment.json')
    planned = read_json(BULK / 'schedule_sealed.json', commitment['sha256'])
    assert seal_hash == planned['sealed_sha256']
    start = process_time()
    entries = {}
    for packet in public:
        name = packet['id']
        entry = planned['plans'][name]
        remaining = min(PER_CASE-entry['plan_cpu_seconds'], LIMIT-planned['cpu_seconds']-(process_time()-start))
        case_open = process_time()
        try:
            if remaining <= 0 or entry['status'] == 'plan_cap':
                raise CpuCap()
            with cpu_cap(remaining):
                audit_one(packet, sealed[name], entry)
        except CpuCap:
            status = 'unverified'
        else:
            status = 'verified'
        entries[name] = {'status': status, 'cpu_seconds': process_time()-case_open}
    data = {'plan_sha256': commitment['sha256'], 'entries': entries,
            'audit_cpu_seconds': process_time()-start}
    digest = write_json(BULK / 'schedule_audit.json', data)
    write_json(BULK / 'schedule_audit_commitment.json', {'sha256': digest})
    print('Same-name schedules replayed at', digest, 'in', data['audit_cpu_seconds'], 'CPU s')


def reveal():
    commitment, public, seal_hash, sealed = inputs()
    plan_hash = read_json(BULK / 'schedule_commitment.json')['sha256']
    planned = read_json(BULK / 'schedule_sealed.json', plan_hash)
    audit_hash = read_json(BULK / 'schedule_audit_commitment.json')['sha256']
    audited = read_json(BULK / 'schedule_audit.json', audit_hash)
    assert audited['plan_sha256'] == plan_hash and seal_hash == planned['sealed_sha256']
    answers = read_json(BULK / 'answers.json', commitment['answers_sha256'])
    oracle = read_json(BULK / 'oracle.json', commitment['oracle_sha256'])
    rows = []
    for packet in public:
        name = packet['id']
        entry = planned['plans'][name]
        truth = answers[name]
        verified = audited['entries'][name]['status'] == 'verified'
        data = {'id': name, 'stratum': truth['kind'], 'status': entry['status'], 'verified': verified,
                'plan_cpu_seconds': entry['plan_cpu_seconds'],
                'audit_cpu_seconds': audited['entries'][name]['cpu_seconds']}
        if verified and entry['status'] == 'affine_cubic':
            replies = [oracle[name][point] for point in entry['probes']]
            assert None not in replies
            any_contact = bool(set(truth['row_pair'] or []).intersection(point//P for point in entry['probes']))
            assert any_contact == (len(set(replies)) != 1)
            form, groups = sealed[name]['fit_cubics'][0]
            chart_menu = {j for _, ids in groups for j in ids}
            charts_after = [charts(P)[j] for j in chart_menu if [
                rename(charts(P)[j], entry['name'])]*DEPTH == replies]
            rejected = not charts_after
            assert not any_contact or rejected
            forecasts = [sorted({rename(chart, literal(form, x, y)) for chart in charts_after})
                         for x, y in RESERVE]
            data.update(entry, contact=any_contact, reply_word=replies, rejected=rejected,
                        chart_only_rejection=rejected and not any_contact,
                        complete_visible_certificate=entry['chosen_visible_covered'] == entry['visible_edges'],
                        correct_singletons=sum(d == [z] for d, z in zip(forecasts, truth['reserve'])),
                        wrong_singletons=sum(len(d) == 1 and d != [z] for d, z in zip(forecasts, truth['reserve'])))
        elif verified and entry['status'] == 'empty_cubic':
            data.update(rejected=True, complete_visible_certificate=True)
        rows.append(data)
    result = {'plan_sha256': plan_hash, 'audit_sha256': audit_hash, 'tickets': rows,
              'tiny_graph_optima': planned['tiny_graph_optima'],
              'total_cpu_seconds': planned['cpu_seconds']+audited['audit_cpu_seconds']}
    print('Schedule receipt', write_json(RESULTS / 'schedule.json', result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('plan', 'audit', 'reveal'))
    {'plan': plan, 'audit': audit, 'reveal': reveal}[parser.parse_args().stage]()
