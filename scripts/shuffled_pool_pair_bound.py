"""Necessary pair constraints for disjoint homophone pools reshuffled after exhaustion."""
from datetime import datetime, timezone
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys

import cyclic_pool_pair_bound as certificate

ROOT = Path(__file__).resolve().parents[1]
INPUT = 'scratch/luna_first_eight_input_v1.json'
BRIEF = 'scratch/luna_breadth_brief_v3.md'
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS = [98,102,117,101,136,123,118,119]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(out, name, value):
    with (out / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def sources():
    return {str(Path(p).resolve().relative_to(ROOT)).replace('\\','/'): sha(Path(p).read_bytes())
            for p in [__file__, certificate.__file__]}


def pair_conflict(bodies, a, b):
    """Both possible AB/BA block phases must fail in the same body to reject a pair."""
    for bi, row in enumerate(bodies):
        projection = [(i, x) for i, x in enumerate(row) if x in (a, b)]
        violations = {}
        for rank, ((left, x), (right, y)) in enumerate(zip(projection, projection[1:])):
            if x == y and rank % 2 not in violations:
                violations[rank % 2] = {'projected_left_rank': rank, 'left': left,
                                       'right': right, 'repeated': x}
        if len(violations) == 2:
            return {'body': bi, 'phase_violations': [violations[0], violations[1]]}
    return None


def analyze(bodies, labels):
    neighbors = {x: set() for x in labels}
    conflicts = []
    for a, b in itertools.combinations(labels, 2):
        w = pair_conflict(bodies, a, b)
        if w is None:
            neighbors[a].add(b)
            neighbors[b].add(a)
        else:
            conflicts.append({'pair': [a, b], **w})
    chosen = certificate.independent_certificate(neighbors)
    picked = set(chosen)
    selected = [w for w in conflicts if set(w['pair']) <= picked]
    assert len(selected) == len(chosen) * (len(chosen)-1) // 2
    for w in selected:
        row = bodies[w['body']]
        projection = [(i, x) for i, x in enumerate(row) if x in w['pair']]
        for phase, v in enumerate(w['phase_violations']):
            rank = v['projected_left_rank']
            assert rank % 2 == phase
            assert projection[rank] == (v['left'], v['repeated'])
            assert projection[rank+1] == (v['right'], v['repeated'])
    return {'labels': list(labels), 'pair_count': len(labels)*(len(labels)-1)//2,
            'compatible_edges': sum(map(len,neighbors.values()))//2,
            'adjacency': {str(k): sorted(v) for k,v in neighbors.items()},
            'incompatible_pairs': conflicts, 'independent_set': chosen,
            'required_pools_at_least': len(chosen), 'selected_pair_witnesses': selected,
            'optimality_claimed': False}


def controls(out):
    out.mkdir(exist_ok=False)
    seed = 2026100651
    write(out, 'STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'sources': sources(), 'seed': seed, 'binary_max_length': 10,
        'oracle': 'Enumerate every concatenation of six AB/BA blocks; collect all contiguous substrings of lengths 0..10.',
        'plant': {'labels':83,'pools':27,'pool_sizes':[4,4]+[3]*25,'lengths':LENGTHS},
        'scope': 'Synthetic only; no actual, public-corpus or private inputs.'})
    language = {()}
    for blocks in itertools.product(((0,1),(1,0)), repeat=6):
        word = tuple(itertools.chain.from_iterable(blocks))
        for n in range(1,11):
            language.update(word[i:i+n] for i in range(len(word)-n+1))
    checked = 0
    accepted = 0
    for n in range(11):
        for word in itertools.product((0,1), repeat=n):
            got = pair_conflict([word],0,1) is None
            assert got == (word in language)
            assert got == (pair_conflict([word[::-1]],0,1) is None)
            walk = [0]
            for x in word:
                walk.append(walk[-1] + (1 if x==0 else -1))
            assert got == (max(walk)-min(walk)<=2)
            checked += 1
            accepted += got
    assert pair_conflict([[0,1,1,0]],0,1) is None
    assert certificate.pair_witness([[0,1,1,0]],0,1) is not None
    assert pair_conflict([[0,0,0,1]],0,1) is not None
    rng = random.Random(seed)
    labels = list(range(83))
    rng.shuffle(labels)
    pools = []
    at = 0
    for size in [4,4]+[3]*25:
        pools.append(labels[at:at+size]); at += size
    bodies, plains, traces = [], [], []
    for bi, n in enumerate(LENGTHS):
        plain = ([c for c,p in enumerate(pools) for _ in p] + [rng.randrange(27) for _ in range(n-83)]
                 if bi==0 else [rng.randrange(27) for _ in range(n)])
        bags = [p[:] for p in pools]
        for bag in bags:
            rng.shuffle(bag)
        offsets = [0 if bi==0 else rng.randrange(len(p)) for p in pools]
        cursor = offsets[:]
        trace = {'initial_bags':[p[:] for p in bags], 'initial_offsets':offsets, 'refills':[]}
        row = []
        for event, c in enumerate(plain):
            if cursor[c] == len(bags[c]):
                bags[c] = pools[c][:]; rng.shuffle(bags[c]); cursor[c] = 0
                trace['refills'].append({'event':event,'class':c,'bag':bags[c][:]})
            row.append(bags[c][cursor[c]])
            cursor[c] += 1
        bodies.append(row); plains.append(plain); traces.append(trace)
    assert set(itertools.chain.from_iterable(bodies)) == set(range(83))
    r = analyze(bodies,list(range(83)))
    assert r['required_pools_at_least'] <= 27
    assert all(b in r['adjacency'][str(a)] for p in pools for a,b in itertools.combinations(p,2))
    assert analyze([r[::-1] for r in bodies],list(range(83)))['adjacency'] == r['adjacency']
    write(out,'plant.json',{'pools':pools,'plaintext_classes':plains,'encoder_traces':traces,'bodies':bodies})
    result = {'status':'PASS_SYNTHETIC','binary_cases':checked,'binary_accepted':accepted,
              'language_oracle':'PASS','reversal':'PASS','prefix_range_equivalence_tiny':'PASS',
              'full_plant_labels':83,'full_plant_events':914,'full_plant_pools':27,
              'all_87_true_pool_pairs_compatible':True,'full_plant_bound':r['required_pools_at_least'],
              'scope':'Known-key physical shuffled-pool encoding, not language recovery.'}
    write(out,'result.json',result)
    write(out,'COMPLETION.json',{'status':'PASS','result_sha256':sha((out/'result.json').read_bytes()),'actual_input_access':False})
    print(json.dumps(result))


def freeze(out):
    text = (ROOT/BRIEF).read_text(encoding='utf-8-sig')
    matches = re.findall(r'^SHA256:\s*([a-f0-9]{64})\s*$',text,re.M)
    assert len(matches)==1
    control = ROOT/'results/shuffled_pool_pair_controls_v1/COMPLETION.json'
    assert json.loads(control.read_bytes())['status']=='PASS'
    out.mkdir(exist_ok=False)
    write(out,'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
        'sources':sources(),'input_path':INPUT,'input_sha256_from_brief':matches[0],
        'control_receipt_sha256':sha(control.read_bytes()),'names':NAMES,'lengths':LENGTHS,
        'model':'Disjoint fixed-membership homophone pools. Every class occurrence consumes one pool member; each member appears exactly once per bag, then an arbitrary new permutation starts. Arbitrary partial initial bag, phase and per-bag order in each body. No internal premature refill or skipped outputs.',
        'test':'Every pair projects within each body to AB/BA blocks with optional one-symbol partial ends. Enumerate all3403pairs; compatible-graph independent set lower-bounds pool count.',
        'certificate':'Frozen cyclic_pool_pair_bound independent_certificate: deterministic minimum-degree greedy, every forced first vertex, ascending/descending ties. No optimum claim.',
        'directions':'Whole-body reversal preserves the predicate, independently per body.',
        'scope':'Reused isolated first8,914events,83labels,markers omitted. No ninth/private/raw/corpus. No guessed plaintext equality or language prior.'})
    print('FROZEN before actual input access')


def actual(out):
    protocol = json.loads((out/'STARTED.json').read_bytes())
    assert protocol['sources']==sources()
    assert protocol['input_path']==INPUT and protocol['names']==NAMES and protocol['lengths']==LENGTHS
    write(out,'EXECUTION_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
        'protocol_sha256':sha((out/'STARTED.json').read_bytes())})
    raw=(ROOT/INPUT).read_bytes()
    assert sha(raw)==protocol['input_sha256_from_brief']
    rows=json.loads(raw.decode('utf-8-sig'))['body_rows']
    assert [name for name,_ in rows]==NAMES and [len(row) for _,row in rows]==LENGTHS
    bodies=[row for _,row in rows]
    assert all(type(x) is int and 0<=x<83 for row in bodies for x in row)
    assert set(itertools.chain.from_iterable(bodies))==set(range(83))
    result=analyze(bodies,list(range(83)))
    result.update(status='COMPLETE_NECESSARY_BOUND',input_sha256=sha(raw),body_names=NAMES,
                  body_lengths=LENGTHS,scope=protocol['scope'])
    write(out,'result.json',result)
    write(out,'COMPLETION.json',{'status':'COMPLETE','result_sha256':sha((out/'result.json').read_bytes()),
        'required_pools_at_least':result['required_pools_at_least'],
        'compatible_edges':result['compatible_edges'],'optimality_claimed':False,'key_or_plaintext':False})
    print(json.dumps({k:result[k] for k in ['status','required_pools_at_least','compatible_edges','independent_set']}))


if __name__=='__main__':
    assert sys.flags.optimize==0, 'Assertions must remain enabled'
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['controls','freeze','actual']);parser.add_argument('--out',required=True)
    args=parser.parse_args();out=(ROOT/args.out).resolve()
    assert out.is_relative_to(ROOT/'results')
    {'controls':controls,'freeze':freeze,'actual':actual}[args.mode](out)
