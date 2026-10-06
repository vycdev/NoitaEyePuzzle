"""Unconditional pool-count bound for per-class cyclic homophones.

Disjoint pools partition observed labels. Each occurrence of a class emits
the next member of its cyclic ordering, advancing exactly once. Pool order
and phase may differ between bodies; no plaintext equalities are assumed.
Every pair in a pool must alternate when other labels are deleted.
"""
from datetime import datetime, timezone
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import re

ROOT=Path(__file__).resolve().parents[1]
INPUT='scratch/luna_first_eight_input_v1.json'
INPUT_SHA='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS=[98,102,117,101,136,123,118,119]


def sha(raw): return hashlib.sha256(raw).hexdigest()


def save(out,name,obj):
    with (out/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2)
        f.write('\n')


def pair_witness(bodies,a,b):
    for bi,row in enumerate(bodies):
        previous=None
        for index,label in enumerate(row):
            if label not in (a,b): continue
            if previous is not None and previous[1]==label:
                return {'body':bi,'left':previous[0],'right':index,
                        'repeated':label,'absent':b if label==a else a}
            previous=(index,label)
    return None


def graph(bodies,labels):
    neighbors={x:set() for x in labels}
    conflicts=[]
    for a,b in itertools.combinations(labels,2):
        witness=pair_witness(bodies,a,b)
        if witness is None:
            neighbors[a].add(b); neighbors[b].add(a)
        else:
            conflicts.append({'pair':[a,b],**witness})
    return neighbors,conflicts


def independent_certificate(neighbors):
    labels=sorted(neighbors)
    candidates=[]
    for descending in (False,True):
        for first in [None]+labels:
            available=set(labels)
            chosen=[]
            if first is not None:
                chosen.append(first)
                available.discard(first)
                available.difference_update(neighbors[first])
            while available:
                v=min(available,key=lambda x:(len(neighbors[x]&available),-x if descending else x))
                chosen.append(v)
                available.discard(v)
                available.difference_update(neighbors[v])
            candidates.append(sorted(chosen))
    answer=min(candidates,key=lambda x:(-len(x),x))
    assert all(b not in neighbors[a] for a,b in itertools.combinations(answer,2))
    return answer


def analyze(bodies,labels):
    adjacency,conflicts=graph(bodies,labels)
    certificate=independent_certificate(adjacency)
    selected=set(certificate)
    witnesses=[w for w in conflicts if set(w['pair'])<=selected]
    assert len(witnesses)==len(certificate)*(len(certificate)-1)//2
    for w in witnesses:
        row=bodies[w['body']]
        assert row[w['left']]==row[w['right']]==w['repeated']
        assert w['absent'] not in row[w['left']+1:w['right']]
    return {'labels':list(labels),'compatible_edges':sum(map(len,adjacency.values()))//2,
            'adjacency':{str(k):sorted(v) for k,v in adjacency.items()},
            'incompatible_pairs':conflicts,'independent_set':certificate,
            'required_pools_at_least':len(certificate),'selected_pair_witnesses':witnesses,
            'optimality_claimed':False}


def controls(out):
    out.mkdir(exist_ok=False)
    seed=2026100641
    save(out,'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
        'driver_sha256':sha(Path(__file__).read_bytes()),'seed':seed,'tiny_cases':100,
        'full_plant':{'labels':83,'pools':27,'pool_sizes':[4,4]+[3]*25,'lengths':LENGTHS},
        'scope':'Synthetic only. Check projection criterion, exact small independent-set oracle, reversal invariance and physical cyclic-pool plant; no actual/public/private corpus.'})
    rng=random.Random(seed)
    assert pair_witness([[0,2,0,1]],0,1)=={'body':0,'left':0,'right':2,'repeated':0,'absent':1}
    assert pair_witness([[0,2,1,2,0]],0,1) is None
    tiny=[]
    for ci in range(100):
        n=3+ci%6
        bodies=[[rng.randrange(n) for _ in range(rng.randrange(1,22))] for _ in range(3)]
        adj,conflicts=graph(bodies,list(range(n)))
        for a,b in itertools.combinations(range(n),2):
            oracle=True
            for row in bodies:
                p=[x for x in row if x in (a,b)]
                oracle &= all(p[i]!=p[i-1] for i in range(1,len(p)))
            assert oracle == (b in adj[a])
        got=independent_certificate(adj)
        exact=max(len(s) for count in range(n+1) for s in itertools.combinations(range(n),count)
                  if all(b not in adj[a] for a,b in itertools.combinations(s,2)))
        assert len(got)<=exact
        assert graph([r[::-1] for r in bodies],list(range(n)))[0]==adj
        tiny.append({'case':ci,'greedy':len(got),'exact':exact})
    labels=list(range(83));rng.shuffle(labels)
    sizes=[4,4]+[3]*25
    pools=[];at=0
    for size in sizes:pools.append(labels[at:at+size]);at+=size
    bodies=[];keys=[];plains=[]
    for bi,n in enumerate(LENGTHS):
        orders=[p[:] for p in pools]
        for order in orders:rng.shuffle(order)
        phases=[rng.randrange(len(p)) for p in orders]
        counters=phases[:]
        plain=([i%27 for i in range(n)] if bi==0 else [rng.randrange(27) for _ in range(n)])
        row=[]
        for letter in plain:
            row.append(orders[letter][counters[letter]])
            counters[letter]=(counters[letter]+1)%len(orders[letter])
        bodies.append(row);plains.append(plain);keys.append({'orders':orders,'initial_phases':phases})
    assert set(sum(bodies,[]))==set(range(83))
    result=analyze(bodies,list(range(83)))
    assert result['required_pools_at_least']<=27
    assert all(str(a) in result['adjacency'] and b in result['adjacency'][str(a)]
               for p in pools for a,b in itertools.combinations(p,2))
    save(out,'plant.json',{'pools':pools,'keys':keys,'plaintext_classes':plains,'bodies':bodies})
    save(out,'result.json',{'status':'PASS_SYNTHETIC','tiny':tiny,'full_plant_bound':result['required_pools_at_least'],
        'full_plant_events':sum(map(len,bodies)),'full_plant_labels':83,'full_plant_pools':27,
        'all_true_pool_pairs_compatible':True,'reversal_controls':100})
    save(out,'COMPLETION.json',{'status':'PASS','result_sha256':sha((out/'result.json').read_bytes()),'actual_input_access':False})
    print(json.dumps({'status':'PASS_SYNTHETIC','tiny':100,'plant_bound':result['required_pools_at_least'],'true_pools':27}))


def freeze(out):
    text=(ROOT/'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    assert INPUT_SHA in re.findall(r'\b[a-fA-F0-9]{64}\b',text)
    control=ROOT/'results/cyclic_pool_pair_controls_v1/COMPLETION.json'
    assert json.loads(control.read_bytes())['status']=='PASS'
    out.mkdir(exist_ok=False)
    save(out,'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
        'driver_sha256':sha(Path(__file__).read_bytes()),'control_sha256':sha(control.read_bytes()),
        'input_path':INPUT,'input_sha256_from_brief':INPUT_SHA,'names':NAMES,'lengths':LENGTHS,
        'model':'Disjoint observed-label pools; each plaintext class uses one pool, emits its next cyclic member and advances exactly once per occurrence. The cyclic order and starting phase may differ by body. No plaintext motif equalities or language prior.',
        'test':'All3321unorderedlabelpairs must alternate on projection to share a pool. Independentset in compatible-pair graph certifies that many distinct plaintext pools. Deterministic min-degree greedy with each forced initial vertex and ascending/descending tie order; no optimality claim.',
        'direction':'Pair alternation invariant under reversing any body; no separate reverse search needed.',
        'scope':'Reused isolatedfirsteight914events, canonical83labels, initialmarkersomitted. No ninth or privatefixture. Bound applies only exact cyclic-pool advancement, not randomhomophones/skips/internalresets/overlappingpools/changingmaps.'})
    print('FROZEN before actual input access')


def actual(out):
    p=json.loads((out/'STARTED.json').read_bytes())
    assert p['driver_sha256']==sha(Path(__file__).read_bytes())
    save(out,'EXECUTION_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'protocol_sha256':sha((out/'STARTED.json').read_bytes())})
    raw=(ROOT/INPUT).read_bytes()
    assert sha(raw)==p['input_sha256_from_brief']==INPUT_SHA
    rows=json.loads(raw.decode('utf-8-sig'))['body_rows']
    assert [name for name,_ in rows]==NAMES and [len(row) for _,row in rows]==LENGTHS
    bodies=[row for _,row in rows]
    assert all(type(x) is int and 0<=x<83 for row in bodies for x in row)
    assert set(sum(bodies,[]))==set(range(83))
    r=analyze(bodies,list(range(83)))
    r.update(status='COMPLETE_NECESSARY_BOUND',input_sha256=sha(raw),body_names=NAMES,body_lengths=LENGTHS,scope=p['scope'])
    save(out,'result.json',r)
    save(out,'COMPLETION.json',{'status':'COMPLETE','result_sha256':sha((out/'result.json').read_bytes()),
        'required_pools_at_least':r['required_pools_at_least'],'compatible_edges':r['compatible_edges'],
        'no_plaintext_or_key':True,'optimality_claimed':False})
    print(json.dumps({k:r[k] for k in ['status','required_pools_at_least','compatible_edges','independent_set']}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['controls','freeze','actual']);parser.add_argument('--out',required=True)
    args=parser.parse_args();out=(ROOT/args.out).resolve()
    assert out.is_relative_to(ROOT/'results')
    {'controls':controls,'freeze':freeze,'actual':actual}[args.mode](out)
