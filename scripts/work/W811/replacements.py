"""Count distinct ordered edits both as word-pair sequences and as substrings."""
from collections import Counter
import itertools
import json
import math
import sys
import time
import numpy as np
from shared import B, OUT, rng
from words import Paths, Lexicon
from practice import Source
from main import SIZES


def spelling(plan):
    return np.array([list(w)+[-1]*(33-len(w)) for w in plan.lex.words],np.int64)


def group(plan,letters,edges,lo,hi,total):
    # Project an entire transition onto an ordered pair of letter strings.
    # Return the whole-pair support as well, to allow intersections across splits.
    ids,sub,wt=[],[],[]
    base=len(plan.lex.alpha)
    unit=len(letters)
    den=0
    for i,j,tab in edges:
        factor=plan.prefix[i]*plan.suffix[j]
        code=letters[:,lo-i:hi-i] @ (base**np.arange(hi-lo))
        ids.append(tab.a.astype(np.int64)*unit+tab.b)
        sub.append(code[tab.a]*base**(hi-lo)+code[tab.b])
        weights=plan.lex.counts[tab.a]*plan.lex.counts[tab.b]
        den+=factor*tab.mass
        wt.append(weights*(factor/total))
    assert den==total
    keys,index=np.unique(np.concatenate(sub),return_inverse=True)
    p=np.bincount(index,weights=np.concatenate(wt))
    assert abs(p.sum()-1)<1e-10
    return np.unique(np.concatenate(ids)),len(keys),float(p@p),np.sort(p)[-10:]


def count(plan,letters,c,w):
    stop=c+w
    edges=[(i,j,tab) for i,opts in plan.edges.items() if plan.prefix[i] for j,tab in opts]
    z=plan.suffix[plan.lo]
    pieces=[]
    whole=distinct=mass=0
    collision=0.
    best=[]
    together=[e for e in edges if e[0]<=c and e[1]>stop]
    if together:
        mass=sum(plan.prefix[i]*plan.suffix[j]*t.mass for i,j,t in together)
        ids,distinct,eff,tops=group(plan,letters,together,c,stop,mass)
        whole=len(ids)
        collision=eff*(mass/z)**2
        best.extend(tops*(mass/z))
    unsplit=whole
    splits=[]
    for gap in range(c+1,stop-1):
        m=plan.prefix[gap+1]*plan.suffix[gap+1]
        if not m:
            continue
        a=[e for e in edges if e[0]<=c and e[1]==gap+1]
        b=[e for e in edges if e[0]==gap+1 and e[1]>stop]
        left,n1,p1,t1=group(plan,letters,a,c,gap,m)
        right,n2,p2,t2=group(plan,letters,b,gap+1,stop,m)
        pieces.append((left,right))
        splits.append(dict(space=gap,prob=m/z,distinct=n1*n2,sequences=len(left)*len(right)))
        whole+=len(left)*len(right)
        distinct+=n1*n2
        collision+=p1*p2*(m/z)**2
        best.extend(np.outer(t1,t2).ravel()*(m/z))
        mass+=m
    assert mass==z and len(pieces)<=2
    overlap=0
    if len(pieces)==2:
        overlap=math.prod(len(np.intersect1d(a,b,assume_unique=True)) for a,b in zip(*pieces))
    return dict(word_sequences=whole-overlap,unsplit=unsplit,duplicate_sequences=overlap,
                splits=splits,substring_pairs=distinct,collision=collision,effective=1/collision,
                top10=sum(sorted(best)[-10:]))


def tiny():
    counts={'A':2,'B':3,'AA':1,'AB':2,'BA':1,'BB':4,'ABA':2,'BAB':3,'AABA':1,'BAAB':2}
    lex=Lexicon(counts,'AB ')
    checks=0
    for n in range(5,9):
        groups={}
        for size in range(1,n//2+1):
            for seq in itertools.product(counts,repeat=size):
                if sum(map(len,seq))+size==n:
                    groups.setdefault(tuple(map(len,seq)),[]).append(
                        (seq,' '.join(seq)+' ',math.prod(counts[w] for w in seq)))
        for w in range(1,5):
            for c in range(1,n-w+1):
                lo,hi=c-1,c-1+w
                spans=Counter()
                pairs=set()
                for rows in groups.values():
                    for (left,a,x),(right,b,y) in itertools.product(rows,repeat=2):
                        if a[:lo]!=b[:lo] or a[hi:]!=b[hi:] or a[lo]==b[lo] or a[hi-1]==b[hi-1]:
                            continue
                        spans[a[lo:hi],b[lo:hi]]+=x*y
                        l=a[:lo].count(' ')
                        r=a[:hi].count(' ')+1
                        pairs.add((left[l:r],right[l:r]))
                plan=Paths(lex,1,n,[(c,w)])
                assert plan.suffix[1]==spans.total()
                if not spans:
                    continue
                r=count(plan,spelling(plan),c,w)
                assert r['word_sequences']==len(pairs) and r['substring_pairs']==len(spans)
                assert math.isclose(r['collision'],sum(v*v for v in spans.values())/spans.total()**2)
                assert math.isclose(r['top10'],sum(sorted(spans.values())[-10:])/spans.total())
                checks+=1
    return checks


def run(lang):
    t=time.perf_counter()
    toy=tiny()
    source=Source(lang,'word')
    out={}
    for plan in source.windows:
        chars=spelling(plan)
        for c,w in plan.edits:
            out[c]=count(plan,chars,c,w)
    seen={c:Counter() for c in out}
    for depth in B.DEPTH:
        for role,n in SIZES.items():
            g=rng('primary','word',lang,depth,role,'text')
            for _ in range(n):
                rows=source.packet(g,record=True)
                for p,q,c,w in B.EDITS:
                    seen[c][rows[p][c-1:c+w-1],rows[q][c-1:c+w-1]]+=1
    ref=json.loads((OUT/('word_'+lang+'.json')).read_text())
    assert json.loads(json.dumps(source.usage()))==ref['usage']
    for c,h in seen.items():
        n=h.total()
        assert len(h)<=out[c]['substring_pairs'] and n==61497
        out[c].update(n=n,seen=len(h),sample_top10=sum(v for _,v in h.most_common(10))/n,
                      sample_collision=sum(v*(v-1) for v in h.values())/(n*(n-1)))
        print(lang,c,[out[c][k] for k in ('word_sequences','substring_pairs','effective','seen','top10','sample_top10','collision','sample_collision')])
    B.dump('replacements_'+lang,dict(rows=out,toys=toy,seconds=time.perf_counter()-t))


if __name__=='__main__':
    run(sys.argv[1])
