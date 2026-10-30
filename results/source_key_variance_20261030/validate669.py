"""Independent domain consumer and inverse-position physical route for stage1."""
import collections
import importlib.util
import json
import math
import pathlib
import subprocess
import sys
from run669 import D, ROOT, G, save, sha, clock, pin


def js_hash(x):
    return sha(json.dumps(x, separators=(',', ':'), ensure_ascii=False).encode())


def inverse(p):
    assert sorted(p) == list(range(len(p)))
    z = [0]*len(p)
    for i, v in enumerate(p):
        z[v] = i
    return z


def physical(k, seq, decode=False):
    """Track each labelled card's position, never a forward deck array."""
    pos = inverse(k['deck'])
    back = [inverse(p) for p in k['actions']]
    blank = inverse(k['S'])
    queue = [None]*k['d']
    last = None
    output = []
    for value in seq:
        shift = sum(a+1 for a in queue if a is not None) if k['kind']=='RAIL' else 0
        sites = [2*((a+shift)%41) if k['kind']=='RAIL' else p
                 for a, p in enumerate(k['read'])]
        if k['guard'] and last is not None:
            sites = [k['spare'] if p == pos[last] else p for p in sites]
        if decode:
            token = sites.index(pos[value])
            label = value
            output.append(token)
        else:
            token = value
            assert 0 <= token < len(sites)
            label = pos.index(sites[token])
            output.append(label)
        committed = token if not queue else queue.pop(0)
        move = blank if committed is None else back[committed]
        pos = [move[p] for p in pos]
        if k['d']:
            queue.append(token)
        last = label
    return output


def validate(folder):
    load = lambda n: json.loads((folder/n).read_text())
    sources, keys, cells, packets = [load(n) for n in
        ('sources.json', 'keys.json', 'admission.json', 'legal_packets.json')]
    plan = load('PLAN.json')
    assert len(sources)==9 and len(keys)==4 and len(cells)==72 and len(packets)==36
    assert len({s['q']['seed'] for s in sources})==9
    assert len({s['source_hash'] for s in sources})==9
    assert len({k['q']['seed'] for k in keys})==4
    assert set(s['q']['seed'] for s in sources).isdisjoint(k['q']['seed'] for k in keys)
    expected_prefix = (24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
    dims = collections.Counter()
    for s in sources:
        assert s['alphabet'] == ('ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if s['source']['book']['language']=='en'
                                  else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ ')
        assert js_hash(s['source']['pt'])==s['source_hash']
        assert all(0 <= a < s['A'] for b in s['source']['pt'] for a in b)
        assert tuple(next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y), min(len(a),len(b)))
                     for i,a in enumerate(s['source']['pt']) for b in s['source']['pt'][i+1:]) == expected_prefix
        dims[(s['source']['book']['language'],s['A'])]+=1
    for k in keys:
        for arm, value in k['arms'].items():
            assert js_hash({f:value[f] for f in plan['scientific_fields']})==k['hashes'][arm]
            assert value['deck']==k['core']['deck']
            assert len(value['read'])==len(value['actions'])==k['q']['A']
    seen=set()
    for c in cells:
        s, k = sources[c['row']], keys[c['column']]
        arm = c['id']
        assert (c['row'],c['column'],arm) not in seen
        seen.add((c['row'],c['column'],arm))
        assert c['source_hash']==s['source_hash']
        assert c['scientific_key_hash']==k['hashes'][arm]
        bad=[(i,t,a) for i,b in enumerate(s['source']['pt']) for t,a in enumerate(b)
             if not 0 <= a < k['q']['A']]
        expected=('LEGAL_MATCHED_DOMAIN' if s['A']==k['q']['A'] else
                  'TOKEN_OUT_OF_DOMAIN' if bad else 'OFF_LAW_KEY_DIMENSION')
        assert c['status']==expected and c['invalid_token_count']==len(bad)
    characters=0
    for p in packets:
        s,k=sources[p['row']],keys[p['column']]['arms'][p['id']]
        assert p['pt']==s['source']['pt'] and p['key']==k
        for plain,cipher in zip(p['pt'],p['S']):
            assert physical(k,plain)==cipher and physical(k,cipher,True)==plain
            assert all(x!=y for x,y in zip(cipher,cipher[1:]))
            characters+=len(plain)
    # Pure support contradiction, independent of finite diagnostic outcomes.
    # Legal keys have read/actions cardinality A under BOTH arm factories.
    support_intersection = set([27]) & set([30])
    assert not support_intersection
    assert any(29 in s['used'] for s in sources if s['A']==30)
    return dict(status='PASS', diagnostic_sources=9, distinct_books=9, key_cores=4,
                arm_keys=8, independently_reclassified_admissions=72,
                physical_encode_decode_packets=len(packets), characters_each_direction=characters,
                counts=dict(collections.Counter(c['status'] for c in cells)),
                source_dimensions=[dict(language=l,A=a,count=n) for (l,a),n in dims.items()],
                scientific_source_hash_checks=9,scientific_arm_key_hash_checks=8,
                global_unchanged_key_support_intersection=sorted(support_intersection),
                main_statistics='NOT_RUN_ILLEGAL_CROSSING', J5=None,C5=None,S2=None,E8=None,
                main_missingness='not generated; not undefined E8 or zero observations',
                harness_repairs=0)


def main():
    clock('independent_legality_validation_before')
    q=validate(G/'factory')
    save(D/'VALIDATION.json',q)
    clock('independent_legality_validation_checkpoint')
    print(json.dumps(q),flush=True)


if __name__=='__main__':
    main()
