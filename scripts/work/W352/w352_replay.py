"""Replay fits, minimax ranking, oracle paths and forecasts without primary fit code."""

import argparse
from collections import Counter, defaultdict
from functools import cached_property, lru_cache
from itertools import combinations
import json
from pathlib import Path
from time import process_time

from model import (ARMS, BULK, CASE_CPU, DEPTH, DIRECTIONS, FIT, LAWS, P, RESERVE,
                   RESULTS, STRATA, TOTAL_CPU, CpuCap, cpu_cap, pin, read_edits,
                   read_json, repair_digest, write_json)
from audit335 import chart_masks, direct_domains, explicit_projections, lit_fit_trades
from w317_replay import independent_census, literal, rename
from w335 import charts, iter_bits, popcount, proof

DIGIT_BITS = 16
DIGIT_MASK = (1 << DIGIT_BITS)-1
PAIRS = tuple(combinations(range(P), 2))
CHARTS = charts(P)


def repair_sequences(cells, p=P):
    yield cells
    for i, (x, y) in enumerate(cells):
        for dx, dy in DIRECTIONS:
            yield cells[:i] + (((x+dx) % p, (y+dy) % p),) + cells[i+1:]


def fit_rows_literal(parent, cells, raw, p):
    projections = explicit_projections(raw, p)
    alternatives = list(repair_sequences(cells, p))
    pairs = tuple(combinations(range(p), 2))
    parent_rows = tuple(parent[x:x+p] for x in range(0, p*p, p))
    masks, patches, matrix = [], [], []
    for x, y in pairs:
        table = list(parent_rows)
        table[x], table[y] = table[y], table[x]
        patch = {p*r+c: z for r in (x, y) for c, z in enumerate(table[r])}
        assert all(parent[point] != z for point, z in patch.items())
        masks_by_repair = tuple(projections.get(tuple(table[r][c] for r, c in seq), 0)
                                for seq in alternatives)
        union = 0
        for mask in masks_by_repair:
            union |= mask
        masks.append(union)
        patches.append(patch)
        matrix.append(masks_by_repair)
    return patches, masks, repair_digest(matrix, p)


class LiteralTrade:
    """Audit by accumulating literal forward patches around the affine baseline."""

    def __init__(self, parent, patches, relation, packed_profile):
        self.parent = parent
        self.patches = patches
        self.relation = relation
        self.packed_profile = packed_profile

    @cached_property
    def changes_per_label(self):
        histogram = bytearray(P**3)
        for patch in self.patches:
            for point, replacement in patch.items():
                difference = (replacement-self.parent[point]) % P
                assert difference != 0
                histogram[point*P+difference] += 1
        pattern = histogram[:P]
        assert all(histogram[point*P:(point+1)*P] == pattern for point in range(P*P))
        return tuple((delta, count) for delta, count in enumerate(pattern) if count)

    def all_counts(self, masks):
        profile = self.packed_profile
        used = Counter(masks)
        mode = used.most_common(1)[0][0]
        dominant = profile(mode)
        if mode:
            changes = self.changes_per_label
            rest = len(masks)-sum(count for _, count in changes)
            baseline = [rest*dominant[z]+sum(count*dominant[(z+d) % P] for d, count in changes)
                        for z in range(P)]
        else:
            baseline = [0]*P
        correction = {}
        for mask, multiplier in used.items():
            if mask == mode:
                continue
            adjustment = tuple(current-initial for current, initial in zip(profile(mask), dominant))
            correction[mask] = adjustment
            baseline = [total+multiplier*delta for total, delta in zip(baseline, adjustment)]
        parent = self.parent
        result = [baseline[z] for z in parent]
        for patch, mask in zip(self.patches, masks):
            if mask != mode:
                way = correction[mask]
                for point, new in patch.items():
                    result[point] += way[new]-way[parent[point]]
        return result

    def at(self, masks, point, reply):
        parent_z = self.parent[point]
        histogram = [0]*P
        next_masks = []
        grouping = Counter()
        for patch, mask in zip(self.patches, masks):
            if not mask:
                next_masks.append(0)
                continue
            z = patch.get(point, parent_z)
            grouping[mask, z] += 1
            next_masks.append(mask & self.relation[z][reply])
        for (mask, z), weight in grouping.items():
            for label, relation in enumerate(self.relation[z]):
                if mask & relation:
                    histogram[label] += weight
        return histogram, next_masks

    def update(self, masks, point, reply):
        fixed = self.parent[point]
        allowed = [row[reply] for row in self.relation]
        return [mask & allowed[patch.get(point, fixed)] if mask else 0
                for patch, mask in zip(self.patches, masks)]


def relation_profile(relation):
    @lru_cache(maxsize=1024)
    def packed(mask):
        return tuple(sum(1 << (i*DIGIT_BITS) for i, allowed in enumerate(row) if mask & allowed)
                     for row in relation)
    return packed


def snapshot(forms, cubes, sparse, rows):
    return {'cubics': proof(cubes), 'sparse': proof(sparse),
            'rows': proof(rows), 'domains': direct_domains(forms, cubes)}


def permitted(cells):
    avoid = set(cells) | set(FIT) | set(RESERVE)
    return [x*P+y for x in range(P) for y in range(P) if (x, y) not in avoid]


def cube_branches(forms, masks, labels):
    branches = {}
    for i, (mask, normalized) in enumerate(zip(masks, labels)):
        for chart in iter_bits(mask):
            colour = rename(CHARTS[chart], normalized)
            branches.setdefault(colour, [0]*len(forms))[i] |= 1 << chart
    ambiguity = max((sum(max(0, len(domain)-1) for domain in direct_domains(forms, masks_here))
                     for masks_here in branches.values()), default=0)
    return branches, ambiguity


def winner(arm, available, cubes, branches_for, sparse, sparse_masks, rows, row_masks):
    if arm == 'row_major' or not any(cubes):
        return available[0], 0
    sparse_counts = sparse.all_counts(sparse_masks)
    row_counts = rows.all_counts(row_masks) if arm == 'joint' else None
    best = None
    for point in available:
        branches, ambiguity = branches_for(point)
        combined = sparse_counts[point]
        if row_counts is not None:
            combined += row_counts[point]
        maximum = max((combined >> (z*DIGIT_BITS) & DIGIT_MASK for z in branches), default=0)
        score = maximum, ambiguity, point
        if best is None or score < best:
            best = score
    return best[2], len(available)


def audit_ticket(packet, record, oracle_seconds, relation, profile, edits):
    begin = process_time()
    result = {}
    remaining = CASE_CPU-record['cpu_seconds']-oracle_seconds-0.25
    if 'initial' not in record or remaining <= 0:
        return {'capped': 'fit', 'cpu_seconds': 0.0}
    stage = 'fit'
    try:
        with cpu_cap(remaining):
            cells = tuple(map(tuple, packet['cells']))
            raw = tuple(packet['labels'])
            fit = independent_census(cells, raw, RESERVE)
            assert json.loads(json.dumps(fit['tables'])) == record['fit_cubics']
            forms = tuple(tuple(form) for form, _ in fit['tables'])
            cube_masks = tuple(sum(1 << c for c in {i for _, ids in groups for i in ids})
                               for _, groups in fit['tables'])
            grids = tuple(bytes(literal(form, x, y) for x in range(P) for y in range(P))
                          for form in forms)
            parent, sparse_patches, sparse_masks, sparse_hash = lit_fit_trades(packet['axes'], cells, raw,
                                                                              edits, P)
            assert sparse_hash == record['sparse_repairs']
            row_patches, row_masks, row_hash = fit_rows_literal(parent, cells, raw, P)
            assert row_hash == record['row_repairs']
            assert snapshot(forms, cube_masks, sparse_masks, row_masks) == record['initial']
            sparse = LiteralTrade(parent, sparse_patches, relation, profile)
            rows = LiteralTrade(parent, row_patches, relation, profile)
            result['fit_cpu_seconds'] = process_time()-begin
            for arm in ARMS:
                if arm not in record:
                    continue
                stage = arm
                arm_start = process_time()
                left = permitted(cells)
                cb, sp, rt = cube_masks, sparse_masks, row_masks
                trace = record[arm]['dialogue']
                assert len(trace) == DEPTH
                for step in trace:
                    point, reply = step['probe'], step['reply']
                    if arm == 'row_major' or not any(cb):
                        assert point == left[0]
                    left.remove(point)
                    branches, ambiguity = cube_branches(forms, cb, tuple(grid[point] for grid in grids))
                    assert dict(step['cubic_split']) == {
                        label: sum(popcount(mask) for mask in masks) for label, masks in branches.items()}
                    sparse_counts, sp = sparse.at(sp, point, reply)
                    row_counts, rt = rows.at(rt, point, reply)
                    assert sparse_counts == step['sparse_split']
                    assert row_counts == step['row_split']
                    overlap = max((sparse_counts[z] + (row_counts[z] if arm != 'w335' else 0)
                                   for z in branches), default=0)
                    assert step['cost'] == [overlap, ambiguity]
                    cb = branches.get(reply, [0]*len(forms))
                    assert step['state'] == snapshot(forms, cb, sp, rt)
                assert record[arm]['charts'] == [list(iter_bits(mask)) for mask in cb]
                result[arm] = {'steps': len(trace), 'coordinate_scores': 0, 'reranked_steps': 0,
                               'cpu_seconds': process_time()-arm_start}
                # The reveal checks membership of the actual row placement/chart.
                clusters = defaultdict(list)
                for i, mask in enumerate(rt):
                    if mask:
                        clusters[mask].append(i)
                result[arm]['row_clusters'] = {hex(mask): placements for mask, placements in clusters.items()}
            for arm in ('w335', 'joint'):
                if arm not in result:
                    continue
                stage = 'rerank_'+arm
                left = permitted(cells)
                cb, sp, rt = cube_masks, sparse_masks, row_masks
                for step in record[arm]['dialogue']:
                    cache = {}

                    def branches_for(point):
                        labels = tuple(grid[point] for grid in grids)
                        if labels not in cache:
                            cache[labels] = cube_branches(forms, cb, labels)
                        return cache[labels]

                    point, reply = step['probe'], step['reply']
                    expected, reviewed = winner(arm, left, cb, branches_for, sparse, sp, rows, rt)
                    assert expected == point, (packet['id'], arm, expected, point)
                    result[arm]['coordinate_scores'] += reviewed
                    result[arm]['reranked_steps'] += 1
                    left.remove(point)
                    cb = branches_for(point)[0].get(reply, [0]*len(forms))
                    sp = sparse.update(sp, point, reply)
                    rt = rows.update(rt, point, reply)
    except CpuCap:
        result['capped'] = stage
    result['cpu_seconds'] = process_time()-begin
    return result


def audit():
    commitment = read_json(BULK / 'commitment.json')
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    digest = read_json(BULK / 'sealed_commitment.json')['sha256']
    sealed = read_json(BULK / 'sealed.json', digest)
    oracle = read_json(BULK / 'oracle_cpu.json', sealed['oracle_cpu']['sha256'])
    assert sealed['input_sha256'] == commitment['input_sha256']
    relation = chart_masks(P)
    profile = relation_profile(relation)
    edits = read_edits()
    records = {}
    for i, packet in enumerate(public, 1):
        name = packet['id']
        records[name] = audit_ticket(packet, sealed['records'][name], oracle[name], relation, profile, edits)
        if i % 8 == 0:
            spent = sum(row['cpu_seconds'] for row in records.values())
            print(f'Replayed {i}/{len(public)}, {spent:.3f} CPU s', flush=True)
    digest = write_json(BULK / 'audit.json',
                        {'sealed_sha256': digest, 'records': records, 'source': pin(Path(__file__).resolve())})
    write_json(BULK / 'audit_commitment.json', {'sha256': digest})
    print('Independent replay sealed at', digest)


def independent_grid(axes, law, pair):
    (a, b), (c, d), (e, f) = axes
    rows = list(range(P))
    if pair:
        r, s = pair
        rows[r], rows[s] = s, r
    table = []
    for x in rows:
        u = a*x+b
        row = []
        for y in range(P):
            v = c*y+d
            if law == 'sum_cube':
                value = (u+v)**3
            elif law == 'cube_sum':
                value = u**3+v**3
            elif law == 'cube_linear':
                value = u**3+v
            else:
                assert law == 'linear_sum'
                value = u+v
            row.append((e*value+f) % P)
        table.append(row)
    alphabet = set(range(P))
    assert all(set(line) == alphabet for line in (*table, *zip(*table)))
    return table


def verify_ticket(packet, answer, record, replay, oracle_values):
    chart = tuple(answer['swap'])
    pair = answer['row_pair']
    axes = packet['axes']
    kind = answer['kind']
    table = independent_grid(axes, answer['law'], pair)
    def observed(x, y):
        return rename(chart, table[x][y])

    cells = tuple(map(tuple, packet['cells']))
    assert list(repair_sequences(cells))[answer['true_repair']] == FIT
    assert [observed(x, y) for x, y in FIT] == packet['labels']
    assert [observed(x, y) for x, y in RESERVE] == answer['reserve']
    allowed = set(permitted(cells))
    assert oracle_values == [observed(*divmod(i, P)) if i in allowed else None for i in range(P*P)]
    contact = []
    if pair:
        parent = independent_grid(axes, 'linear_sum', None)
        change = {(x, y) for x in range(P) for y in range(P) if parent[x][y] != table[x][y]}
        assert change == {(x, y) for x in pair for y in range(P)}
        contact = sorted(set(FIT).intersection(change))
        assert bool(change.intersection(set().union(*list(repair_sequences(cells))))) == (kind == 'visible')
    packet_result = {'id': packet['id'], 'group': answer['group'], 'kind': kind, 'fit_contact': contact,
                     'row_pair': pair, 'law': answer['law'], 'primary_cap': record.get('capped'),
                     'audit_cap': replay.get('capped'), 'fit_cpu_seconds': record.get('fit_cpu_seconds'),
                     'audit_fit_cpu_seconds': replay.get('fit_cpu_seconds')}
    if 'initial' not in record:
        return packet_result
    packet_result['initial'] = record['initial']
    chart_id = CHARTS.index(chart)
    planted_cube = None
    if not pair:
        for i, (form, groups) in enumerate(record['fit_cubics']):
            if all(literal(form, x, y) == table[x][y] for x in range(P) for y in range(P)):
                assert chart_id in dict(groups)[answer['true_repair']]
                planted_cube = i
                break
    for arm in ARMS:
        if arm not in record or arm not in replay:
            continue
        trace = record[arm]['dialogue']
        assert all(observed(*divmod(step['probe'], P)) == step['reply'] for step in trace)
        state = trace[-1]['state']
        if pair:
            pair_id = PAIRS.index(tuple(pair))
            assert any(pair_id in placements and int(mask, 16) & (1 << chart_id)
                       for mask, placements in replay[arm]['row_clusters'].items())
        if record['initial']['cubics']['worlds']:
            first_empty = next((i for i, step in enumerate(trace, 1) if not step['state']['cubics']['worlds']), None)
        else:
            first_empty = 0
        domains = state['domains']
        packet_result[arm] = {
            'kept_truth': planted_cube is not None and chart_id in record[arm]['charts'][planted_cube],
            'accepted': bool(state['cubics']['worlds']),
            'first_rejection': first_empty,
            'correct': sum(domain == [z] for domain, z in zip(domains, answer['reserve'])),
            'wrong': sum(len(domain) == 1 and domain != [z] for domain, z in zip(domains, answer['reserve'])),
            'probes': [[step['probe'], step['reply']] for step in trace],
            'cpu_seconds': record[arm]['cpu_seconds'],
            'audit_cpu_seconds': replay[arm]['cpu_seconds'],
            'coordinate_scores': replay[arm]['coordinate_scores'],
            'reranked_steps': replay[arm]['reranked_steps'],
            'domains': domains,
        }
    return packet_result


def identical_paths(packets, rows, answers):
    public = {row['id']: row for row in packets}
    matching = {}
    for group in range(1, 25):
        by_kind = {row['kind']: row for row in rows if row['group'] == group}
        affine, invisible = by_kind['affine'], by_kind['invisible']
        a, t = affine['id'], invisible['id']
        for key in ('axes', 'labels', 'cells'):
            assert public[a][key] == public[t][key]
        for key in ('swap', 'site', 'reporting_shift', 'true_repair', 'reserve'):
            assert answers[a][key] == answers[t][key]
        swapped = set(answers[t]['row_pair'])
        pair = {'affine': a, 'invisible': t, 'swapped_rows': sorted(swapped)}
        for arm in ARMS:
            if arm not in affine or arm not in invisible:
                continue
            a_trace, t_trace = affine[arm]['probes'], invisible[arm]['probes']
            hit = next((i for i, (cell, _) in enumerate(a_trace, 1) if cell//P in swapped), None)
            prefix = len(a_trace) if hit is None else hit-1
            assert a_trace[:prefix] == t_trace[:prefix]
            if hit is None:
                assert affine[arm]['domains'] == invisible[arm]['domains']
                assert affine[arm]['accepted'] == invisible[arm]['accepted']
            else:
                (x, parent), (y, other) = a_trace[prefix], t_trace[prefix]
                assert x == y and parent != other
            pair[arm] = {'common_replies': prefix, 'first_contact': hit,
                         'coordinate': None if hit is None else divmod(a_trace[prefix][0], P)}
        matching[group] = pair
    return matching


def summarize(rows, arm):
    result = {}
    for kind in STRATA:
        cohort = [row for row in rows if row['kind'] == kind]
        completed = [row[arm] for row in cohort if arm in row]
        result[kind] = {'completed': len(completed), 'capped': len(cohort)-len(completed),
                        'initial_accepted': sum(bool(row.get('initial', {}).get('cubics', {}).get('worlds'))
                                                for row in cohort),
                        'accepted': sum(row['accepted'] for row in completed),
                        'truth_retained': sum(row['kept_truth'] for row in completed),
                        'eight_correct': sum(row['correct'] >= 8 for row in completed),
                        'correct': sum(row['correct'] for row in completed),
                        'wrong': sum(row['wrong'] for row in completed),
                        'rejection_depths': Counter(str(row['first_rejection']) for row in completed)}
    return result


def reveal():
    commitment = read_json(BULK / 'commitment.json')
    sealed_hash = read_json(BULK / 'sealed_commitment.json')['sha256']
    audit_hash = read_json(BULK / 'audit_commitment.json')['sha256']
    sealed = read_json(BULK / 'sealed.json', sealed_hash)
    audited = read_json(BULK / 'audit.json', audit_hash)
    assert audited['sealed_sha256'] == sealed_hash
    assert sealed['input_sha256'] == commitment['input_sha256']
    assert sealed['answers_sha256'] == commitment['answers_sha256']
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    oracle_timing = read_json(BULK / 'oracle_cpu.json', sealed['oracle_cpu']['sha256'])
    # This is the first evaluation stage that reads pair identities or reserves.
    answers = read_json(BULK / 'answers.json', commitment['answers_sha256'])
    oracle = read_json(BULK / 'oracle.json', commitment['oracle_sha256'])
    rows = []
    cpu_total = 0.0
    for packet in public:
        key = packet['id']
        answer = answers[key]
        record, replay = sealed['records'][key], audited['records'][key]
        used = record['cpu_seconds']+replay['cpu_seconds']+oracle_timing[key]
        start = process_time()
        remaining = CASE_CPU-used
        try:
            if remaining <= 0:
                raise CpuCap()
            with cpu_cap(remaining):
                result = verify_ticket(packet, answer, record, replay, oracle[key])
        except CpuCap:
            result = {'id': key, 'group': answer['group'], 'kind': answer['kind'], 'reveal_cap': True}
        result['cpu_seconds'] = used+process_time()-start
        cpu_total += result['cpu_seconds']
        rows.append(result)
    assert cpu_total < TOTAL_CPU
    paths = identical_paths(public, rows, answers)
    summary = {arm: summarize(rows, arm) for arm in ARMS}
    for arm, metrics in summary.items():
        metrics['invisible_first_contact'] = Counter(str(pair[arm]['first_contact']) for pair in paths.values()
                                                    if arm in pair)
        ts, fa, vt = (metrics[k] for k in ('strict', 'affine', 'visible'))
        metrics['qualified'] = (ts['truth_retained'] == fa['truth_retained'] == 24 and ts['eight_correct'] >= 18
                                and vt['accepted']+vt['capped'] <= 2 and ts['wrong'] == fa['wrong'] == 0)
    result = {'summary': summary, 'packets': rows, 'paired_paths': paths,
              'commitment': commitment, 'sealed_sha256': sealed_hash, 'audit_sha256': audit_hash,
              'cpu_seconds': cpu_total, 'maximum_case_cpu_seconds': max(row['cpu_seconds'] for row in rows),
              'metadata': {'source': pin(BULK / 'commitment.json'), 'strict_laws': LAWS,
                           'audit_source': audited['source']}}
    print('Comparison receipt', write_json(RESULTS / 'comparison.json', result))
    print(json.dumps({'cpu_seconds': cpu_total, 'summary': summary}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('audit', 'reveal'))
    {'audit': audit, 'reveal': reveal}[parser.parse_args().stage]()
