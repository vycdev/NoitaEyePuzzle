"""Actual source -> rows -> finalizer -> production renderer -> parser -> consumer."""
import copy
import importlib
import json
from collections import Counter
from pathlib import Path
from common820 import (pf_specs, tc_cells, binary_words, rename, frame_observer,
                       pattern, digest, dump, summary)


def named_maps(maps, n, name):
    if name == 0:
        return maps
    return [[n-1-row[n-1-x] for x in range(n)] for row in maps]


def build(route, domain):
    engine = importlib.import_module('enc_' + route.lower() + '820')
    obj = {'schema': 'M44-v1', 'domain': domain, 'pf': [], 'tc': []}
    for spec in pf_specs(domain):
        arms = {}
        n, name = spec['n'], spec['name']
        for arm in ('PF', 'JP'):
            raw = engine.pf_encode(spec['source'], n, arm)
            out = rename(raw, n, name)
            decoded = engine.pf_decode(rename(out, n, name), n, arm, spec['k'])
            replay = rename(engine.pf_encode(decoded, n, arm), n, name)
            arms[arm] = frame_observer(out, n, decoded, replay)
        obj['pf'].append({'spec': spec, 'status': 'COMPLETE', 'arms': arms})
    for p, n in tc_cells(domain):
        raw = {arm: engine.tc_maps(p, n, arm) for arm in ('F', 'G')}
        for name in (0, 1):
            maps = {arm: named_maps(raw[arm][0], n, name) for arm in raw}
            hops = raw['F'][1] if name == 0 else [list(reversed(t)) for t in raw['F'][1]]
            pairs = []
            for b in range(1, p):
                for d in range(1, p):
                    pairs.append({'b': b, 'd': d,
                                  **{arm: engine.commutator(maps[arm][b-1], maps[arm][d-1]) for arm in raw}})
            collisions = {}
            for arm in raw:
                by_state = []
                for x in range(n):
                    dest = {}
                    for b in range(1, p):
                        dest.setdefault(maps[arm][b-1][x], []).append(b)
                    by_state.append([[y, bs] for y, bs in sorted(dest.items()) if len(bs) > 1])
                collisions[arm] = by_state
            packets = []
            for b in range(1, p):
                source = [1, 1, b, 1, 1, 1, 1, p-1]
                arms = {}
                for arm in raw:
                    out = rename(engine.tc_encode(source, raw[arm][0]), n, name)
                    arms[arm] = {'output': out, 'protected_pattern': pattern(out[3:7]),
                                 'no_double': all(v != w for v, w in zip(out, out[1:]))}
                packets.append({'source': source, 'reset': rename([0], n, name)[0],
                                'protected': [3, 7], 'arms': arms})
            binary = []
            for word in binary_words():
                source = [1 if bit == 0 else p-1 for bit in word]
                arms = {}
                for arm in raw:
                    out = rename(engine.tc_encode(source, raw[arm][0]), n, name)
                    decoded = engine.tc_decode(rename(out, n, name), raw[arm][0], p)
                    arms[arm] = {'output': out, 'decoded': decoded,
                                 'reencoded': rename(engine.tc_encode(decoded, raw[arm][0]), n, name)}
                binary.append({'bits': word, 'source': source, 'arms': arms})
            legal = all(sorted(t) == list(range(n)) and all(t[x] != x for x in range(n))
                        for arm in maps.values() for t in arm)
            matched = all(z['arms']['F']['protected_pattern'] == z['arms']['G']['protected_pattern'] == [0,1,2,3]
                          and z['arms']['F']['output'][:2] == z['arms']['G']['output'][:2]
                          and all(a['no_double'] for a in z['arms'].values()) for z in packets)
            binary_valid = all(a['decoded'] == z['source'] and a['reencoded'] == a['output']
                               and all(v != w for v, w in zip(a['output'], a['output'][1:]))
                               for z in binary for a in z['arms'].values())
            obj['tc'].append({'id': f'TC/{p}/{n}/{name}', 'p': p, 'n': n, 'name': name,
                              'status': 'COMPLETE', 'maps': maps, 'hops': hops, 'pairs': pairs,
                              'collisions': collisions, 'packets': packets, 'binary': binary,
                              'legal': legal, 'matched': matched, 'binary_valid': binary_valid})
    return obj


def screen_status(actual, expected, screen):
    a, e = actual.get(screen, []), expected[screen]
    if len(a) < len(e) or any(c.get('status') != 'COMPLETE' for c in a):
        return 'INCOMPLETE'
    ids = [(c.get('spec', {}).get('id') if screen == 'pf' else c.get('id')) for c in a]
    if len(a) != len(e) or len(set(ids)) != len(ids) or a != e:
        return 'FAILED_CONTROL'
    s = summary(actual)
    return 'COMPLETE' if all(c['pass'] for c in s[screen.upper() if screen == 'pf' else 'TC']) else 'INSTRUMENT_WEAK'


def finalize(obj, expected):
    statuses = {s.upper(): screen_status(obj, expected, s) for s in ('pf', 'tc')}
    if obj.get('schema') != 'M44-v1' or obj.get('domain') != expected['domain']:
        statuses = {'PF': 'FAILED_CONTROL', 'TC': 'FAILED_CONTROL'}
    values = list(statuses.values())
    overall = ('FAILED_CONTROL' if 'FAILED_CONTROL' in values else
               'INCOMPLETE' if 'INCOMPLETE' in values else
               'INSTRUMENT_WEAK' if 'INSTRUMENT_WEAK' in values else 'CONSTRUCTIVE_SCREEN_COMPLETE')
    # Semantic faults retain all supplied rows, but are not aggregated as valid science.
    stats = summary(obj) if all(s == 'COMPLETE' for s in values) else None
    return {'schema': 'M44-decision-v1', 'domain': expected['domain'], 'status': overall,
            'screens': statuses, 'object_sha256': digest(obj),
            'supplied_PF_cases': len(obj.get('pf', [])), 'supplied_TC_cells': len(obj.get('tc', [])),
            'summary': stats}


def render(decision):
    return ('# Marathon44 production report\n\n'
            + 'Status: ' + decision['status'] + '\n'
            + 'PF cases: ' + str(decision['supplied_PF_cases']) + '\n'
            + 'TC cells: ' + str(decision['supplied_TC_cells']) + '\n\n```json\n'
            + json.dumps(decision, sort_keys=True, separators=(',', ':')) + '\n```\n')


def parse_report(text):
    before, payload = text.split('\n```json\n')
    raw, after = payload.split('\n```\n')
    if after:
        raise ValueError('trailing report')
    decision = json.loads(raw)
    lines = before.splitlines()
    if lines != ['# Marathon44 production report', '', 'Status: '+decision['status'],
                 'PF cases: '+str(decision['supplied_PF_cases']),
                 'TC cells: '+str(decision['supplied_TC_cells'])]:
        raise ValueError('display fields disagree')
    return decision


def consume(obj, decision, report, reference):
    """Separate consumer: independently classify semantic equality/completeness.

    It does not call finalize/screen_status/render. It validates actual display,
    JSON decision, row domain and independent semantic oracle together.
    """
    parsed = parse_report(report)
    assert parsed == decision, 'report differs from decision'
    assert decision['object_sha256'] == digest(obj), 'wrong object digest'
    ss = {}
    for key, label in (('pf', 'PF'), ('tc', 'TC')):
        supplied = obj.get(key, [])
        truth = reference[key]
        if len(supplied) < len(truth) or not all(c.get('status') == 'COMPLETE' for c in supplied):
            ss[label] = 'INCOMPLETE'
        elif digest(supplied) != digest(truth):
            ss[label] = 'FAILED_CONTROL'
        else:
            ss[label] = 'COMPLETE' if all(row['pass'] for row in summary(reference)[label]) else 'INSTRUMENT_WEAK'
    if obj.get('schema') != 'M44-v1' or obj.get('domain') != reference['domain']:
        ss = {'PF': 'FAILED_CONTROL', 'TC': 'FAILED_CONTROL'}
    expected_status = 'CONSTRUCTIVE_SCREEN_COMPLETE'
    for bad in ('INSTRUMENT_WEAK', 'INCOMPLETE', 'FAILED_CONTROL'):
        if bad in ss.values():
            expected_status = bad
    assert decision['status'] == expected_status and decision['screens'] == ss
    assert decision['supplied_PF_cases'] == len(obj.get('pf', []))
    assert decision['supplied_TC_cells'] == len(obj.get('tc', []))
    assert decision['summary'] == (summary(reference) if expected_status == 'CONSTRUCTIVE_SCREEN_COMPLETE' else None)
    return {'accepted': True, 'status': expected_status}


def publish(obj, reference, directory, report_fault=None):
    directory.mkdir(parents=True, exist_ok=False)
    dump(directory/'OBJECT.json', obj)
    restored = json.loads((directory/'OBJECT.json').read_text())
    decision = finalize(restored, reference)
    dump(directory/'DECISION.json', decision)
    report = render(decision)
    if report_fault:
        report = report_fault(report)
    (directory/'REPORT.md').write_text(report)
    try:
        result = consume(restored, json.loads((directory/'DECISION.json').read_text()),
                         (directory/'REPORT.md').read_text(), reference)
    except (AssertionError, ValueError, KeyError, TypeError) as exc:
        result = {'accepted': False, 'error': type(exc).__name__ + ': ' + str(exc)}
    dump(directory/'CONSUMER.json', result)
    return decision, result


def controls(directory):
    a, b = build('A', 'fixture'), build('B', 'fixture')
    assert a == b, 'fixture physical disagreement'
    receipts = []
    decision, consumer = publish(a, b, directory/'valid')
    assert consumer['accepted'] and decision['status'] == 'CONSTRUCTIVE_SCREEN_COMPLETE'
    recipes = [
        ('PF_repeat', lambda x: x['pf'][0]['arms']['PF']['output'].__setitem__(1, x['pf'][0]['arms']['PF']['output'][0])),
        ('PF_wrong_source', lambda x: x['pf'][0]['spec']['source'].__setitem__(1, 1)),
        ('PF_reset', lambda x: x['pf'][0]['spec'].__setitem__('reset', 1)),
        ('PF_leading_bits', lambda x: x['pf'][0]['spec']['source_bits'][0].pop(0)),
        ('PF_copy_boundary', lambda x: x['pf'][0]['spec']['protected'].__setitem__(0, 7)),
        ('JP_jump', lambda x: x['pf'][0]['arms']['JP']['output'].__setitem__(1, 0)),
        ('PF_false_balance', lambda x: next(c for c in x['pf'] if c['arms']['JP']['distinct'][1] != c['spec']['n'])['arms']['JP']['distinct'].__setitem__(1, 4)),
        ('TC_first_return', lambda x: x['tc'][0]['maps']['F'][0].__setitem__(4, 1)),
        ('TC_modulus', lambda x: x['tc'][0].__setitem__('p', 8)),
        ('TC_false_commuting', lambda x: next(z for z in x['tc'][0]['pairs'] if z['F']['different']).__setitem__('F', {'different': 0, 'first': None})),
        ('TC_inverse', lambda x: x['tc'][0]['binary'][1]['arms']['F']['decoded'].__setitem__(0, 6)),
        ('missing_case', lambda x: x['pf'].pop()),
        ('duplicate_case', lambda x: x['pf'].__setitem__(-1, copy.deepcopy(x['pf'][0]))),
        ('cap_case', lambda x: x['pf'][0].__setitem__('status', 'CAPPED')),
        ('no_value_case', lambda x: x['tc'][0].__setitem__('status', 'NO_VALUE')),
    ]
    for name, mutate in recipes:
        obj = copy.deepcopy(a)
        mutate(obj)
        assert obj != a, 'ineffective fault: ' + name
        decision, consumer = publish(obj, b, directory/name)
        expected = 'INCOMPLETE' if name in ('missing_case', 'cap_case', 'no_value_case') else 'FAILED_CONTROL'
        assert decision['status'] == expected and consumer['accepted'], (name, decision, consumer)
        receipts.append({'fault': name, 'expected': expected, 'observed': decision['status'],
                         'consumer_accepted_correct_rejection': True, 'credit': 'semantic/report integrity, not observable power'})
    report_faults = [
        ('rendered_count', lambda s: s.replace('PF cases: 6', 'PF cases: 7')),
        ('rendered_decision', lambda s: s.replace('Status: CONSTRUCTIVE_SCREEN_COMPLETE', 'Status: INCOMPLETE')),
        ('report_truncation', lambda s: s[:-5]),
    ]
    for name, mutate in report_faults:
        assert mutate(render(finalize(a, b))) != render(finalize(a, b)), 'ineffective report fault'
        decision, consumer = publish(a, b, directory/name, mutate)
        assert not consumer['accepted'], (name, consumer)
        receipts.append({'fault': name, 'expected': 'CONSUMER_REJECT', 'observed': 'CONSUMER_REJECT',
                         'credit': 'production report/parser sensitivity'})
    # Legal no-change routes go through the very same producer and final report.
    d, c = publish(build('A', 'fixture'), b, directory/'legal_recomputation')
    assert c['accepted'] and d['status'] == 'CONSTRUCTIVE_SCREEN_COMPLETE'
    covariance = True
    originals = {c['spec']['r']: c for c in a['pf'] if c['spec']['name'] == 0}
    for c in a['pf']:
        if c['spec']['name'] == 1:
            for arm in ('PF', 'JP'):
                covariance = covariance and c['arms'][arm]['output'] == rename(originals[c['spec']['r']]['arms'][arm]['output'], 4, 1)
    for original, renamed in zip(a['tc'][::2], a['tc'][1::2]):
        for arm in ('F', 'G'):
            covariance = covariance and renamed['maps'][arm] == named_maps(original['maps'][arm], original['n'], 1)
    assert covariance and all(z['F']['different'] == z['G']['different'] == 0
                              for cell in a['tc'] for z in cell['pairs'] if z['b'] == z['d'])
    # Both names are already actual independently encoded/published rows, not a synthetic null.
    return {'faults': receipts, 'fault_count': len(receipts), 'late_controls': 0,
            'legal_companions': ['recomputation identical', 'global identity/reversal covariance', 'diagonal commutator zero'],
            'fixture_PF_cases': len(a['pf']), 'fixture_TC_pairs': sum(len(c['pairs']) for c in a['tc']),
            'all_routes_use_production_chain': True}


def compare(a, b):
    receipts = []
    for filename in ('OBJECT.json', 'DECISION.json', 'REPORT.md'):
        left, right = (a/filename).read_bytes(), (b/filename).read_bytes()
        assert left == right, filename + ' differs'
        receipts.append({'file': filename, 'bytes': len(left), 'sha256': __import__('hashlib').sha256(left).hexdigest()})
    for path in (a, b):
        assert json.loads((path/'CONSUMER.json').read_text())['accepted']
        assert json.loads((path/'DECISION.json').read_text())['status'] == 'CONSTRUCTIVE_SCREEN_COMPLETE'
    return {'complete_files': receipts, 'total_bytes': sum(r['bytes'] for r in receipts), 'equal': True}
