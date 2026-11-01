"""Frozen production serialization, reporting, parsing and separate consumer."""
import hashlib
import json
from collections import Counter

STATS = {'physical_phase_checks': 0, 'physical_label_checks': 0,
         'rejection_certificate_checks': 0, 'transport_examples': 0}


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True)+'\n').encode()


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def physical(row):
    n, w = row['n'], row['word']
    assert len(row['phases']) == n
    for s, p in enumerate(row['phases']):
        STATS['physical_phase_checks'] += 1
        assert p['s'] == s
        c = p['certificate']
        if p['ok']:
            assert c['kind'] == 'extension'
            chain = c['left']+c['core']+c['right']
            STATS['physical_label_checks'] += len(chain)
            assert len(c['left']) == len(c['right']) == n
            assert len(c['core']) % n == 0 and len(c['core']) >= n
            assert c['core'][s:s+len(w)] == w
            for i in range(0, len(chain), n):
                assert sorted(chain[i:i+n]) == list(range(n))
            assert all(x != y for x, y in zip(chain, chain[1:]))
        else:
            STATS['rejection_certificate_checks'] += 1
            i, j = c['sites']
            assert 0 <= i < j < len(w) and w[i] == w[j]
            if c['kind'] == 'adjacent':
                assert j == i+1
            else:
                assert c['kind'] == 'same_frame' and (s+i)//n == (s+j)//n
    assert row['feasible'] == [p['s'] for p in row['phases'] if p['ok']]


def catalogue(cases, module):
    rows = []
    for case in cases:
        row = dict(case)
        row['status'] = 'KNOWN'
        row['phases'] = [module.phase(case['word'], case['n'], s) for s in range(case['n'])]
        row['feasible'] = [p['s'] for p in row['phases'] if p['ok']]
        physical(row)
        rows.append(row)
    return rows


def transport(recipes, module):
    result = []
    for name, n, ra, rb, p, q, reverse, kind in recipes:
        STATS['transport_examples'] += 1
        a, b = module.encode(ra, n, p), module.encode(rb, n, q)
        da, db = module.decode(a, n, p), module.decode(b, n, q)
        assert da == ra and db == rb
        assert module.encode(da, n, p) == a and module.encode(db, n, q) == b
        assert all(x != y for x, y in zip([p]+a, a))
        assert all(x != y for x, y in zip([q]+b, b))
        naming = list(reversed(range(n))) if reverse else list(range(n))
        aa, bb = [naming[x] for x in a], [naming[x] for x in b]
        mapping = module.relabelling(aa, bb, n)
        k = ((n-1)*__import__('math').factorial(n-1)).bit_length()-1
        ba = ''.join(format(r, f'0{k}b') for r in ra)
        bitb = ''.join(format(r, f'0{k}b') for r in rb)
        shared = None
        if kind == 'unaligned':
            assert ba[1:k+1] == bitb[1:k+1] == '0'*k
            assert ba[1:2*k-1] == bitb[1:2*k-1]
            shared = {'start': 1, 'stop': k+1, 'bits': ba[1:k+1]}
        if kind == 'aligned_same':
            assert mapping is not None
            expected = [None]*n
            for x in range(n):
                expected[naming[x]] = naming[(x+q-p) % n]
            assert mapping == expected
        if kind == 'unaligned':
            assert mapping is None
        result.append({'id': name, 'n': n, 'ranks_a': ra, 'ranks_b': rb,
                       'entering': [p, q], 'naming': naming, 'kind': kind, 'k': k,
                       'out_a': aa, 'out_b': bb, 'decoded_a': da, 'decoded_b': db,
                       'mapping': mapping, 'shared_bits': shared, 'reencrypt': True})
    return result


def finalizer(obj):
    rows, trans = obj['rows'], obj['transport']
    known = all(r['status'] == 'KNOWN' for r in rows)
    counts = {}
    for n in sorted({r['n'] for r in rows}):
        rs = [r for r in rows if r['n'] == n]
        counts[str(n)] = {'words': len(rs), 'phases': sum(len(r['phases']) for r in rs),
                          'accepted_phases': sum(len(r['feasible']) for r in rs),
                          'feasible_words': sum(bool(r['feasible']) for r in rs),
                          'mask_histogram': dict(sorted(Counter(len(r['feasible']) for r in rs).items()))}
    return {'status': 'PHASE_CRITERION_COMPLETE' if known else 'UNKNOWN',
            'oracle_status': 'BOUNDED_ORACLE_VALIDATED' if known else 'UNKNOWN',
            'transport_scope': 'SOURCE_FRAME_TRANSPORT_ONLY', 'counts': counts,
            'rows': len(rows), 'phase_checks': sum(len(r['phases']) for r in rows),
            'transport_rows': len(trans), 'missing_or_capped': sum(r['status'] != 'KNOWN' for r in rows),
            'case_list': [[r['id'], digest(r)] for r in rows],
            'transport_list': [[r['id'], digest(r)] for r in trans]}


PREFIX = '# Bounded frame completion — production report\n\n```json\n'
SUFFIX = '```\n'


def render(decision):
    return PREFIX.encode()+canonical(decision)+SUFFIX.encode()


def parse(report):
    assert report.startswith(PREFIX.encode()) and report.endswith(SUFFIX.encode())
    data = report[len(PREFIX.encode()):-len(SUFFIX.encode())]
    obj = json.loads(data)
    assert canonical(obj) == data
    return obj


def write_chain(directory, obj):
    directory.mkdir(parents=True, exist_ok=False)
    decision = finalizer(obj)
    for name, data in (('SEMANTIC.json', canonical(obj)), ('DECISION.json', canonical(decision)),
                       ('REPORT.md', render(decision))):
        (directory/name).write_bytes(data)
    seal = {p.name: {'size': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in sorted(directory.iterdir())}
    (directory/'SEALED.json').write_bytes(canonical(seal))
    return decision


def reseal(directory):
    seal = {name: {'size': (directory/name).stat().st_size,
            'sha256': hashlib.sha256((directory/name).read_bytes()).hexdigest()}
            for name in ('SEMANTIC.json', 'DECISION.json', 'REPORT.md')}
    (directory/'SEALED.json').write_bytes(canonical(seal))


def consume(directory, independent):
    """Does not invoke finalizer/renderer; verifies full cases and its own counts."""
    obj = json.loads((directory/'SEMANTIC.json').read_bytes())
    seal = json.loads((directory/'SEALED.json').read_bytes())
    assert set(seal) == {'SEMANTIC.json', 'DECISION.json', 'REPORT.md'}
    for name, pin in seal.items():
        data = (directory/name).read_bytes()
        assert pin == {'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()}, 'seal_disagreement'
    decision = json.loads((directory/'DECISION.json').read_bytes())
    report = parse((directory/'REPORT.md').read_bytes())
    assert obj == independent, 'semantic_disagreement'
    assert len({r['id'] for r in independent['rows']}) == len(independent['rows']), 'duplicate_recipe'
    for row in independent['rows']:
        physical(row)
    assert report == decision, 'report_decision_disagreement'
    assert decision['case_list'] == [[r['id'], digest(r)] for r in independent['rows']]
    assert decision['transport_list'] == [[r['id'], digest(r)] for r in independent['transport']]
    assert decision['rows'] == len(independent['rows'])
    assert decision['phase_checks'] == sum(r['n'] for r in independent['rows'])
    assert decision['transport_rows'] == len(independent['transport'])
    assert decision['missing_or_capped'] == 0 and decision['status'] == 'PHASE_CRITERION_COMPLETE'
    assert decision['transport_scope'] == 'SOURCE_FRAME_TRANSPORT_ONLY'
    assert decision['oracle_status'] == 'BOUNDED_ORACLE_VALIDATED'
    assert set(decision['counts']) == {str(r['n']) for r in independent['rows']}
    for ns, c in decision['counts'].items():
        group = [r for r in independent['rows'] if r['n'] == int(ns)]
        histogram = {}
        for r in group:
            amount = sum(p['ok'] for p in r['phases'])
            histogram[str(amount)] = histogram.get(str(amount), 0)+1
        assert c == {'words': len(group), 'phases': int(ns)*len(group),
                     'accepted_phases': sum(p['ok'] for r in group for p in r['phases']),
                     'feasible_words': sum(any(p['ok'] for p in r['phases']) for r in group),
                     'mask_histogram': histogram}
    return {'status': 'PASS', 'rows': len(obj['rows']), 'phase_checks': decision['phase_checks'],
            'transport_rows': len(obj['transport'])}
