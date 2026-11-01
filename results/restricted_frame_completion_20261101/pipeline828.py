"""Complete report route; consumer does not call decision/renderer."""
import json
from pathlib import Path
from itertools import permutations
from collections import Counter
from common828 import canonical, digest, constants, pair
import oracle828


def literal_tables():
    tables = {}
    for n in (3,4,5):
        admissible = [list(p) for p in permutations(range(n)) if p[0] != 0]
        assert len(admissible) == constants(n)[0]
        tables[n] = admissible
    return tables


def literal_count(q, table):
    n, t = q['n'], constants(q['n'])[1]
    count = 0
    for r, p in enumerate(table):
        physical = [q['names'][(q['enter']+v) % n] for v in p]
        if physical[q['start']:q['start']+len(q['crop'])] != q['crop']:
            continue
        if q['anchor'] is not None and physical[-1] != q['anchor']:
            continue
        if r < t:
            count += 1
    return count


def evaluate(queries, module):
    tables = literal_tables()
    rows = []
    for q in queries:
        kind = 'tiny' if q['id'].startswith('T') else 'pair' if 'frames' in q else (
            'invalid' if q['id'].startswith('I') else 'native')
        r = pair(q, module.solve) if kind == 'pair' else module.solve(q)
        if kind == 'tiny':
            assert int(r['count']) == literal_count(q, tables[q['n']]), ('TINY_ENUM', q)
        rows.append({'id': q['id'], 'kind': kind, 'input': q, 'result': r})
    assert len({r['id'] for r in rows}) == len(rows)
    return {'schema': 'PF_RESTRICTED_828_V1', 'rows': rows}


def decision(obj):
    groups = {}
    for row in obj['rows']:
        key = f"N{row['input'].get('n',83)}_{row['kind']}"
        g = groups.setdefault(key, {'rows': 0, 'supported': 0, 'zero': 0, 'count_sum': 0})
        g['rows'] += 1
        g['supported' if int(row['result']['count']) else 'zero'] += 1
        g['count_sum'] += int(row['result']['count'])
    for g in groups.values():
        g['count_sum'] = str(g['count_sum'])
    return {'status': 'RESTRICTED_FRAME_COMPLETION_COMPLETE', 'rows': len(obj['rows']),
            'groups': groups, 'cases': [[r['id'], digest(canonical(r))] for r in obj['rows']]}


def render(d):
    return b'PF_RESTRICTED_REPORT_828\n'+canonical(d)


def parse(data):
    first, tail = data.split(b'\n', 1)
    assert first == b'PF_RESTRICTED_REPORT_828'
    d = json.loads(tail)
    assert canonical(d) == tail
    assert set(d) == {'status','rows','groups','cases'}
    return d


def reseal(root):
    obj = {name: {'bytes': (root/name).stat().st_size, 'sha256': digest((root/name).read_bytes())}
           for name in ('SEMANTIC.json','DECISION.json','REPORT.txt')}
    (root/'SEAL.json').write_bytes(canonical(obj))


def write(root, obj):
    root.mkdir(parents=True, exist_ok=False)
    (root/'SEMANTIC.json').write_bytes(canonical(obj))
    d = decision(obj)
    (root/'DECISION.json').write_bytes(canonical(d))
    (root/'REPORT.txt').write_bytes(render(d))
    reseal(root)


def physical_check(q, r):
    count = int(r['count'])
    assert count >= 0 and r['status'] == ('SUPPORTED' if count else 'ZERO')
    if not count:
        assert r['witness'] is None
        if r['minimum'] is not None:
            assert oracle828.rank(r['minimum']) == int(r['minimum_rank']) >= constants(q['n'])[1]
        return 0
    n, t = q['n'], constants(q['n'])[1]
    w = r['witness']
    assert len(w) == n and sorted(w) == sorted(q['names'])
    inv = {v: i for i,v in enumerate(q['names'])}
    relative = [(inv[v]-q['enter']) % n for v in w]
    assert relative[0] != 0
    rank = oracle828.rank(relative)
    assert 0 <= rank < t and rank == int(r['minimum_rank'])
    replay = [q['names'][(q['enter']+x) % n] for x in oracle828.unrank(n, rank)]
    assert replay == w
    assert w[q['start']:q['start']+len(q['crop'])] == q['crop']
    assert q['anchor'] is None or w[-1] == q['anchor']
    assert relative == r['minimum']
    return 1


def consume(root, expected):
    root = Path(root)
    seals = json.loads((root/'SEAL.json').read_bytes())
    for name, seal in seals.items():
        raw = (root/name).read_bytes()
        assert len(raw) == seal['bytes'] and digest(raw) == seal['sha256']
    obj = json.loads((root/'SEMANTIC.json').read_bytes())
    assert obj == expected, 'SEMANTIC_DISCREPANCY'
    # Independent construction of the expected report, without calling decision/render.
    by_group = {}
    hashes = []
    witnesses = 0
    for row in expected['rows']:
        q, r = row['input'], row['result']
        key = 'N'+str(q.get('n',83))+'_'+row['kind']
        a = by_group.setdefault(key, [0,0,0,0])
        a[0] += 1
        a[1+int(int(r['count']) == 0)] += 1
        a[3] += int(r['count'])
        hashes.append([row['id'], digest(canonical(row))])
        if 'frames' in q:
            f, g = q['frames']
            effective = dict(f, anchor=g['names'][g['enter']])
            witnesses += physical_check(effective, r['parts'][0])
            witnesses += physical_check(g, r['parts'][1])
            if int(r['count']):
                assert not r['anchor_conflict']
                assert r['parts'][0]['witness'][-1] == g['names'][g['enter']]
                assert r['parts'][0]['witness'][-1] != r['parts'][1]['witness'][0]
        else:
            witnesses += physical_check(q, r)
    wanted = {'status': 'RESTRICTED_FRAME_COMPLETION_COMPLETE', 'rows': len(expected['rows']),
              'cases': hashes, 'groups': {k: dict(rows=v[0], supported=v[1], zero=v[2], count_sum=str(v[3]))
                                         for k,v in by_group.items()}}
    assert json.loads((root/'DECISION.json').read_bytes()) == wanted, 'DECISION_DISCREPANCY'
    assert parse((root/'REPORT.txt').read_bytes()) == wanted, 'REPORT_DISCREPANCANCY'
    return {'status': 'PASS', 'rows': len(expected['rows']), 'checked_witnesses': witnesses,
            'tiny_counts': sum(r['kind']=='tiny' for r in expected['rows'])}
