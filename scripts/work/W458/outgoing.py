"""Variable-width crossing test with a shared left band in both controls."""
from collections import Counter,defaultdict
from itertools import product
from random import Random
import json
from replay import OUT,SRC


def pattern(w):
    # Previous-occurrence distances with 0 for first occurrence.
    prev={}
    key=[]
    for j,c in enumerate(w):
        key.append(j-prev.get(c,j))
        prev[c]=j
    return bytes(key)


def library(panels):
    data=defaultdict(list)
    for name,w in panels.items():
        for i in range(len(w)):
            for j in range(i+2,min(len(w),i+52)+1):
                data[pattern(w[i:j])].append((name,i))
    return data


def matches(l,r,db):
    # Trim until the outermost positions take part in cross-cut equalities.
    # This preserves the score and any full-window donor witness.
    left={c:i+1 for i,c in reversed(list(enumerate(l[::-1])))}
    right={c:i+1 for i,c in reversed(list(enumerate(r)))}
    common=left.keys()&right.keys()
    hits=[]
    for a in common:
        i=left[a]
        for b in common:
            j=right[b]
            if left[b]>i or right[a]>j: continue
            k=sum(left[c]<=i and right[c]<=j for c in common)
            p=pattern(l[-i:]+r[:j])
            if p in db: hits.append((k,i,j,db[p]))
    return sorted(hits)


def score(l,r,db):
    return max((h[0] for h in matches(l,r,db)),default=0)


def brute(l,r,db):
    out=[]
    for i in range(1,len(l)+1):
        for j in range(1,len(r)+1):
            t=l[-i:]+r[:j]
            k=len(set(l[-i:])&set(r[:j]))
            key=tuple(t.index(c) for c in t)
            if k and key in db: out.append((k,i,j,db[key]))
    return sorted(out)


def rotate(w):
    return [w[i:]+w[:i] for i in range(len(w))]


def main():
    seq=json.loads((SRC/'seq.json').read_text())
    e=seq.pop('east-3')
    db=library(seq)
    alt=defaultdict(list)
    for n,w in seq.items():
        for i in range(len(w)):
            for size in range(2,min(len(w)-i,52)+1):
                t=w[i:i+size]
                alt[tuple(t.index(c) for c in t)].append((n,i))
    assert sum(map(len,db.values()))==sum(map(len,alt.values()))
    plant=library({'toy':[7,1,6,2,4,6,3,7]})
    assert score([0,5,4],[8,2,4,1,0],plant)==2
    assert score([0,5,4],[8,2,4,1,9],plant)<2
    assert score(e[78:104],e[104:130],db)>=2
    bands={b:e[26*(b-1):26*b] for b in (2,3,5,6)}
    routes=(6,3,2)
    real={}
    for b in routes:
        l,r=bands[5],bands[b]
        tight=matches(l,r,db)
        all_hits=brute(l,r,alt)
        assert all(m in all_hits for m in tight)
        assert score(l,r,db)==max([0]+[m[0] for m in all_hits])
        real[b]=dict(tight=tight,window_counts=Counter(m[0] for m in all_hits),score=score(l,r,db))
    obs=max(s['score'] for s in real.values())
    joint=Counter()
    for l in rotate(bands[5]):
        by_route=[[score(l,r,db) for r in rotate(bands[b])] for b in routes]
        for record in product(*by_route):
            joint[max(record)]+=1
    assert sum(joint.values())==26**3*7
    perm=Counter()
    rng=Random(458)
    for _ in range(4095):
        shuffled={}
        for b,w in bands.items():
            p=rng.sample(range(83),83)
            shuffled[b]=[p[i] for i in w]
        perm[max(score(shuffled[5],shuffled[b],db) for b in routes)]+=1
    result=dict(real=real,rotations=joint,permutations=perm,observed=obs,
                donor_windows=sum(map(len,db.values())),donor_shapes=len(db),
                rotation_tail=sum(v for k,v in joint.items() if k>=obs),
                permutation_tail=1+sum(v for k,v in perm.items() if k>=obs))
    print(result)
    (OUT/'outgoing.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__': main()
