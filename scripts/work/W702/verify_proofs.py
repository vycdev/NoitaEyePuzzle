"""Standard-library-only verifier of the E and W672-profile upper certificates.

Does not invoke the greedy cover, the scoring library, or the simulation code.
Comparison IDs are zero-based in lexicographic panel-pair / start / start order.
"""
import csv
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import time

OUT=Path('results/work/W702')
NAMES='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def independent_positions(tag):
    pos=list(range(83))
    state=234899046
    for i in range(82,73 if tag=='D9' else 0,-1):
        state=state*16807%2147483647
        j,r=divmod(i*state,2147483647)
        j+=int(2*r>2147483647)
        pos=[j if t==i else i if t==j else t for t in pos]
    return pos


def geometry(tag,step):
    slots=independent_positions(tag)
    order=[k*step%83 for k in range(83)]
    raw={x:[] for x in NAMES}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            v=int(r['digits_base5'],5)
            if int(r['index'])>=26:
                raw[r['message']].append(order.index(slots[v]))
    # Represent a slot by a vertex. Adjacent pairs that must coincide are
    # represented by their clockwise target vertex. For each opposed pair,
    # walk both ways and choose the shorter forced path.
    def walk(i,j):
        return tuple((i+t)%83 for t in range(1,(j-i)%83+1))
    paths={(i,j):min(walk(i,j),walk(j,i),key=len) for i in range(83) for j in range(83)}
    windows=[[tuple(x) for x in zip(v,v[1:],v[2:])] for v in raw.values()]
    possible={}
    k=0
    for s,t in combinations(windows,2):
        for x in s:
            for y in t:
                arcs=[paths[i,j] for i,j in zip(x,y)]
                arc=max(arcs,key=len)
                if len(arc)<12:
                    possible[k]=(set().union(*arcs),arc)
                k+=1
    assert k==272588
    return possible


def has_run(targets,h):
    # A connected component of h+1 or more vertices cannot fit.
    return any(all((v+k)%83 in targets for k in range(1,h))
               for v in targets if (v-1)%83 not in targets)


def verify_cover(cliques,records,expected,h):
    assert sorted(j for c in cliques for j in c)==sorted(expected)
    pairs=0
    for c in cliques:
        assert c
        for i,j in combinations(c,2):
            assert has_run(records[i][0] | records[j][0],h)
            pairs+=1
    return pairs


def check_profile(tag,ids,records):
    local=read('profile_proof_'+tag)
    raw=[i for i in ids if not records[i][0]]
    assert len(raw)==15
    groups=[[] for _ in range(83)]
    for i in ids:
        links,arc=records[i]
        if arc:
            groups[(arc[0]-1)%83].append((i,(arc[0]-1)%83,links,arc))
    sizes={1:[0]*83}
    n=0
    for size in range(2,11):
        sizes[size]=[]
        for start in range(83):
            vertices={(start+j)%83 for j in range(size)}
            ends={start,(start+size)%83}
            # Price every possible assignment of the longest arc to this
            # actual group, except when the assignment demands crossing a cut.
            candidates=[i for v in vertices for i,u,links,arc in groups[v]
                        if u in vertices and set(arc)<=vertices and not links&ends]
            classes=local[f'{size},{start}']
            n+=verify_cover(classes,records,candidates,10)
            sizes[size].append(len(classes))
    result=read('charge_summary')
    values={}
    for a,lang in [(27,'english_pg5186'),(30,'finnish_pg7000')]:
        book=Path(f'data/reference_texts/kalevala_{lang}.txt').read_text().upper()
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if a==30 else '')+' '
        freq=Counter(ch for ch in book if ch in alphabet)
        total=sum(freq.values())
        m=[divmod(freq[c]*(83-a),total) for c in alphabet]
        seats=[q+1 for q,r in m]
        for j in sorted(range(a),key=lambda j:-m[j][1])[:83-sum(seats)]:
            seats[j]+=1
        stock=Counter(seats)
        assert stock=={int(k):v for k,v in result['profiles'][str(a)].items()}
        upper=len(raw)+sum(sum(sorted(sizes[k],reverse=True)[:num]) for k,num in stock.items())
        r=next(r for r in result['settings'] if r['b']==tag and r['profile'] and r['a']==a)
        assert r['final']==upper
        values[a]=upper
    return n,values


def verify(tag):
    data=read('width_proof_'+tag)
    info=read('width_'+tag)['settings']
    counts=0
    for step in (1,27,30):
        records=geometry(tag,step)
        for h in (4,6,8,10,12):
            ids={k for k,(links,arc) in records.items() if not has_run(links,h)}
            spec=info[str(step)][str(h)]
            c=data[f'{step},{h}']
            raw=json.dumps(c,separators=(',',':')).encode()
            assert hashlib.sha256(raw).hexdigest()==spec['cert_sha256']
            assert len(ids)==spec['simple'] and len(c)==spec['upper']
            count=verify_cover(c,records,ids,h)
            assert count==spec['paired_exclusions']
            counts+=count
            if step==1 and h==10:
                checked,profile=check_profile(tag,ids,records)
    return dict(width_exclusions=counts,profile_exclusions=checked,profile_upper=profile)


if __name__=='__main__':
    t=time.perf_counter()
    result={tag:verify(tag) for tag in ('D','D9')}
    result['seconds']=time.perf_counter()-t
    print(result)
    (OUT/'proof_check.json').write_text(json.dumps(result,indent=2)+'\n')
