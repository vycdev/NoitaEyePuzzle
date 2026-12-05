"""Run opaque oracle dialogues, seal an independent replay, and then grade."""

import argparse
from collections import Counter
import json
from statistics import median
from subprocess import PIPE, Popen
import sys
from time import process_time

from settings418 import (BULK, CANDIDATES, CHARTS, CPU, DEPTH, FIT, KINDS, P, PHASES,
                         REFERENCES, RESERVE, RESULTS, ROOT, CpuCap, cpu_cap, pin, read_json,
                         repair_cells, write_json)
from policy import PairReplies, fit, run_ticket
from probe335 import ChartHistogram
from replay418 import ForwardRanks, chart_tables, fit_again, replay_ticket
from w317_replay import literal
from w352_replay import independent_grid, repair_sequences


def phase_inputs(phase):
    summary = read_json(BULK / 'enrollment.json')
    for source in summary['sources']:
        assert source == pin(ROOT / source['path'])
    commit = summary['batches'][phase]
    path = BULK / phase
    return path, commit, read_json(path / 'public.json', commit['public'])


def policy_names(phase):
    if phase == 'development':
        return (*REFERENCES, *CANDIDATES)
    selected = read_json(RESULTS / 'development.json')['development_choice']
    return (*REFERENCES, selected['arm'])


def serve(phase):
    path, commit, groups = phase_inputs(phase)
    permitted_arms = policy_names(phase)
    grids = {name: bytes.fromhex(word) for name, word in read_json(path / 'oracle.json', commit['oracle']).items()}
    seen = {(row['id'], arm): set() for group in groups for row in group for arm in permitted_arms}
    spent = dict.fromkeys(grids, 0.0)
    for line in sys.stdin:
        start = process_time()
        name, arm, point = json.loads(line)
        asked = seen[name, arm]
        assert 0 <= point < P*P and grids[name][point] < P and point not in asked and len(asked) < DEPTH
        asked.add(point)
        print(grids[name][point], flush=True)
        spent[name] += process_time()-start
    write_json(path / 'oracle_cpu.json', spent)


def solve(phase):
    path, commit, groups = phase_inputs(phase)
    assert not (path / 'dialogue_seal.json').exists()
    arms = policy_names(phase)
    hist = ChartHistogram(P)
    ranking = PairReplies(hist)
    records = []
    with Popen([sys.executable, '-B', __file__, 'serve', phase], stdin=PIPE, stdout=PIPE, text=True) as server:
        def request(name, arm, point):
            server.stdin.write(json.dumps([name, arm, point])+'\n')
            server.stdin.flush()
            return int(server.stdout.readline())

        for i, packets in enumerate(groups):
            begin = process_time()
            record = {'tickets': {}}
            try:
                with cpu_cap(CPU):
                    seen = {}
                    for packet in packets:
                        key = tuple(packet['labels'])
                        if key not in seen:
                            seen[key] = fit(packet, hist)
                        record['tickets'][packet['id']] = run_ticket(packet, arms, request, hist, ranking, seen[key])
            except CpuCap:
                record['capped'] = True
            record['cpu_seconds'] = process_time()-begin
            records.append(record)
            print(phase, 'solved', i+1, 'of', len(groups), round(record['cpu_seconds'], 3), flush=True)
        server.stdin.close()
        assert server.wait() == 0
    digest = write_json(path / 'dialogue.json', {'public': commit['public'], 'answer': commit['answer'],
                                                 'oracle_cpu': pin(path / 'oracle_cpu.json'),
                                                 'arms': arms, 'groups': records})
    write_json(path / 'dialogue_seal.json', {'sha256': digest})
    print('Dialogue sealed', digest, flush=True)


def sealed(phase):
    path, commit, groups = phase_inputs(phase)
    digest = read_json(path / 'dialogue_seal.json')['sha256']
    run = read_json(path / 'dialogue.json', digest)
    assert run['public'] == commit['public'] and run['answer'] == commit['answer']
    assert run['arms'] == list(policy_names(phase))
    spent = read_json(path / 'oracle_cpu.json', run['oracle_cpu']['sha256'])
    return path, commit, groups, digest, run, spent


def audit(phase):
    path, _, groups, digest, run, oracle_cpu = sealed(phase)
    assert not (path / 'replay_seal.json').exists()
    maps, buckets = chart_tables(P, CHARTS)
    ranking = ForwardRanks(P, CHARTS, maps)
    replays = []
    for i, (packets, original) in enumerate(zip(groups, run['groups'])):
        used = original['cpu_seconds'] + sum(oracle_cpu[packet['id']] for packet in packets)
        begin = process_time()
        record = {'totals': {}}
        try:
            if used >= CPU or original.get('capped'):
                raise CpuCap()
            with cpu_cap(CPU-used):
                cache = {}
                for packet in packets:
                    name = packet['id']
                    ticket = original['tickets'][name]
                    key = tuple(packet['labels'])
                    if key not in cache:
                        cache[key] = fit_again(packet, ticket['fit'], maps, buckets)
                    record['totals'][name] = replay_ticket(ticket, cache[key], ranking, buckets)
        except CpuCap:
            record['capped'] = True
        record['cpu_seconds'] = process_time()-begin
        replays.append(record)
        print(phase, 'replayed', i+1, 'of', len(groups), round(record['cpu_seconds'], 3), flush=True)
    audit_sha = write_json(path / 'replay.json', {'dialogue': digest, 'groups': replays})
    write_json(path / 'replay_seal.json', {'sha256': audit_sha})
    print('Replay sealed', audit_sha, flush=True)


def grade_ticket(packet, answer, record, oracle, maps):
    axes = packet['axes']
    cells = tuple(map(tuple, packet['cells']))
    pair = answer['pair']
    kind = answer['kind']
    chart = CHARTS.index(tuple(answer['chart']))
    table = independent_grid(axes, answer['law'], pair)
    image = maps[chart]
    charted = bytes(image[z] for row in table for z in row)
    alphabet = set(range(P))
    assert all(set(line) == alphabet for line in (*table, *zip(*table)))
    repaired = tuple(repair_sequences(cells))[answer['repair']]
    assert repaired == repair_cells(cells, answer['repair'], P)
    assert [charted[x*P+y] for x, y in repaired] == packet['labels']
    assert [charted[x*P+y] for x, y in RESERVE] == answer['reserves']
    forbidden = set(cells) | set(FIT) | set(RESERVE)
    assert oracle == bytes(z if divmod(i, P) not in forbidden else 255 for i, z in enumerate(charted))
    outside = alphabet-{x for repaired in repair_sequences(cells) for x, _ in repaired}
    if pair:
        parent = independent_grid(axes, 'linear_sum', None)
        assert {x: sum(a != b for a, b in zip(parent[x], table[x])) for x in range(P)} == {
            x: P if x in pair else 0 for x in range(P)}
        if kind == 'invisible':
            assert set(pair) <= outside
        else:
            nominal_rows = {x for x, _ in FIT}
            assert repaired == FIT and set(pair) <= nominal_rows
            assert record['fit']['seed'] is not None
            assert any(q == pair and int(mask, 16) & (1 << chart) for q, mask in record['fit']['seed']['hard'])
    out = {'kind': kind, 'outside_rows': len(outside), 'arms': {}}
    forms = record['fit']['tables']
    planted_forms = [i for i, (form, groups) in enumerate(forms)
                     if all(literal(form, x, y) == table[x][y] for x in range(P) for y in range(P))]
    if kind in ('affine', 'strict'):
        assert len(planted_forms) == 1
        assert chart in dict(forms[planted_forms[0]][1])[answer['repair']]
    if record['fit']['seed']:
        out['seed_widths'] = list(map(len, record['fit']['seed']['subsets']))
        out['initial_rows'] = record['fit']['row']['tables']
        out['initial_charts'] = record['fit']['cubic']['worlds']
    for arm, path in record['arms'].items():
        steps = path['dialogue']
        points = [step['point'] for step in steps]
        assert [charted[point] for point in points] == [step['reply'] for step in steps]
        final = steps[-1]
        domains = final['domains']
        right = sum(domain == [z] for domain, z in zip(domains, answer['reserves']))
        wrong = sum(len(domain) == 1 and domain != [z] for domain, z in zip(domains, answer['reserves']))
        true_kept = any(int(path['live_cubic'][i], 16) & (1 << chart) for i in planted_forms)
        true_form_kept = any(int(path['live_cubic'][i], 16) for i in planted_forms)
        contact = next((i for i, point in enumerate(points, 1) if pair and point//P in pair), None)
        outside_miss = len(outside-{point//P for point in points})
        certificate_floor = outside_miss*(outside_miss-1)//2 if final['cubic']['tables'] and kind == 'affine' else None
        if certificate_floor is not None:
            assert final['row']['tables'] >= certificate_floor
        out['arms'][arm] = {'true_kept': true_kept, 'true_form_kept': true_form_kept,
                            'cubic_rejected': not final['cubic']['tables'], 'right': right, 'wrong': wrong,
                            'final_pairs': final['row']['tables'], 'final_worlds': final['row']['worlds'],
                            'first_contact': contact, 'rejection_at': next((i for i, step in enumerate(steps, 1)
                                                                         if not step['cubic']['tables']), None),
                            'outside_unprobed': outside_miss, 'blind_pair_floor': certificate_floor,
                            'final_pair_digest': final['row']['digest']}
    return out


def totals(rows, arms):
    totals = {}
    for arm in arms:
        by_kind = {}
        for kind in KINDS:
            values = [ticket['arms'][arm] for group in rows for ticket in group['tickets'] if ticket['kind'] == kind]
            by_kind[kind] = {'cases': len(values), 'true_kept': sum(x['true_kept'] for x in values),
                             'eight_correct': sum(x['right'] >= 8 for x in values),
                             'correct_singletons': sum(x['right'] for x in values),
                             'incorrect_singletons': sum(x['wrong'] for x in values),
                             'cubic_rejected': sum(x['cubic_rejected'] for x in values),
                             'contact': sum(x['first_contact'] is not None for x in values),
                             'median_pairs': median(x['final_pairs'] for x in values) if values else None}
        totals[arm] = by_kind
    return totals


def score(rows, arms, phase):
    complete = not any(group.get('capped') for group in rows)
    counts = totals(rows, arms)
    legal = ('affine', 'strict')
    threshold = 22 if phase == 'holdout' else 12
    eligible = {arm: complete and all(counts[arm][kind]['true_kept'] == PHASES[phase]
                                     and counts[arm][kind]['eight_correct'] >= threshold
                                     and not counts[arm][kind]['incorrect_singletons'] for kind in legal)
                for arm in arms}
    result = {'complete': complete, 'counts': counts, 'eligible': eligible}
    if phase == 'development':
        options = [arm for arm in CANDIDATES if eligible[arm]]
        choice = min(options, key=lambda arm: (counts[arm]['affine']['median_pairs'],
                                               PHASES[phase]-counts[arm]['hard']['cubic_rejected'],
                                               arm != 'reserve_hard')) if options else 'reserve_hard'
        result['development_choice'] = {'arm': choice, 'eligible': bool(options)}
    elif complete:
        selected = arms[-1]
        reference = min(REFERENCES, key=lambda arm: counts[arm]['affine']['median_pairs'])
        observed, baseline = (counts[arm]['affine']['median_pairs'] for arm in (selected, reference))
        result['effect'] = {'selected': selected, 'better_reference': reference, 'baseline': baseline,
                            'chosen_median': observed, 'reduction': (baseline-observed)/baseline if baseline else 0.0}
        dev = read_json(RESULTS / 'development.json')['development_choice']['eligible']
        result['pass'] = dev and eligible[selected] and observed < baseline and 4*observed <= 3*baseline
    return result


def reveal(phase):
    assert not (RESULTS / f'{phase}.json').exists()
    path, commit, groups, digest, run, oracle_cpu = sealed(phase)
    audit_sha = read_json(path / 'replay_seal.json')['sha256']
    audited = read_json(path / 'replay.json', audit_sha)
    assert audited['dialogue'] == digest
    answers = read_json(path / 'answer.json', commit['answer'])
    oracle = read_json(path / 'oracle.json', commit['oracle'])
    maps, _ = chart_tables(P, CHARTS)
    records = []
    for packets, original, check in zip(groups, run['groups'], audited['groups']):
        names = [row['id'] for row in packets]
        used = original['cpu_seconds'] + check['cpu_seconds'] + sum(oracle_cpu[name] for name in names)
        begin = process_time()
        record = {'tickets': []}
        try:
            if used >= CPU or original.get('capped') or check.get('capped'):
                raise CpuCap()
            assert len({answers[name]['role'] for name in names}) == 1
            assert {answers[name]['kind'] for name in names} == set(KINDS)
            group = {answers[packet['id']]['kind']: packet for packet in packets}
            assert all(group['hard'][key] == group['affine'][key] == group['invisible'][key]
                       for key in ('axes', 'cells', 'labels'))
            with cpu_cap(CPU-used):
                for packet in packets:
                    name = packet['id']
                    answer, decision = answers[name], original['tickets'][name]
                    assert check['totals'][name]['steps'] == DEPTH*len(run['arms'])
                    ticket = grade_ticket(packet, answer, decision, bytes.fromhex(oracle[name]), maps)
                    record['tickets'].append({'id': name, **ticket})
                tickets = {item['kind']: item for item in record['tickets']}
                paths = {kind: original['tickets'][group[kind]['id']]['arms'] for kind in ('affine', 'invisible')}
                for arm in run['arms']:
                    left = paths['affine'][arm]['dialogue']
                    right = paths['invisible'][arm]['dialogue']
                    contact = tickets['invisible']['arms'][arm]['first_contact']
                    if contact is None:
                        assert left == right
                    else:
                        assert left[:contact-1] == right[:contact-1]
                        assert left[contact-1]['point'] == right[contact-1]['point']
                        assert left[contact-1]['reply'] != right[contact-1]['reply']
        except CpuCap:
            record = {'tickets': [], 'capped': True}
        record.update({'audit': check['totals'], 'solve_cpu': original['cpu_seconds'],
                       'replay_cpu': check['cpu_seconds'], 'grade_cpu': process_time()-begin,
                       'oracle_cpu': sum(oracle_cpu[name] for name in names), 'role': answers[names[0]]['role'],
                       'normalized_word': answers[names[0]]['raw_normalized']})
        records.append(record)
    assert Counter(row['role'] for row in records) == {1: PHASES[phase]//2, 2: PHASES[phase]//2}
    data = {'commit': commit, 'enrollment': pin(BULK / 'enrollment.json'), 'dialogue': digest, 'replay': audit_sha,
            'protocol': pin(BULK / 'protocol_frozen.md'), 'groups': records, **score(records, run['arms'], phase)}
    print('Graded', phase, write_json(RESULTS / f'{phase}.json', data), data.get('pass', data.get('development_choice')),
          'complete', data['complete'], flush=True)


if __name__ == '__main__':
    actions = {'serve': serve, 'solve': solve, 'audit': audit, 'reveal': reveal}
    ap = argparse.ArgumentParser()
    ap.add_argument('stage', choices=actions)
    ap.add_argument('phase', choices=PHASES)
    args = ap.parse_args()
    actions[args.stage](args.phase)
