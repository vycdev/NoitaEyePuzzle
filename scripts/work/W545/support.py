"""Finite cut enumeration, replay of the Monte Carlo, and frame checks."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
from math import prod
from time import perf_counter
from screen import OUT, PANELS, MASK, START, load, rotations, read, TAG, rng, scan


def cuts(x):
    ring=x[1:]
    return [(x[:1]+ring[j:]+ring[:j]) for j,v in enumerate(ring)
            if v!=x[0] and (j==0 or ring[0]!=ring[-1])]


def words(x,d,p):
    y=read(x,d)
    return {y[j-1:j+7] for j in START[p]}


def match(a,b):
    return any(a.endswith(TAG[:k]) and b.startswith(TAG[k:]) for k in range(1,5))


def exact(w):
    opts=list(map(cuts,w))
    assert opts==list(map(rotations,w))
    tables=[]
    results=[]
    for i in range(0,8,2):
        table={}
        for d in (0,1):
            aa=[(read(x,d),words(x,d,i)) for x in opts[i]]
            bb=[(read(x,d),words(x,d,i+1)) for x in opts[i+1]]
            for (j,(a,u)),(k,(b,v)) in product(enumerate(aa),enumerate(bb)):
                m=not u.isdisjoint(v)
                f,r=match(a,b),match(b,a)
                row=table.setdefault((j,k),set())
                for key,val in zip(('m','f','r','mf','mr'),(m,f,r,m and f,m and r)):
                    if val:
                        row.update((key,key+str(d)))
        counts=Counter(key for row in table.values() for key in row)
        results.append(dict(pair=i//2+1,total=len(table),events=counts))
        tables.append(table)
    pr=1-prod(Fraction(r['total']-r['events']['m'],r['total']) for r in results)
    random=rng('eye-cuts',0)
    hist=Counter()
    for _ in range(999):
        j=[random.randrange(len(x)) for x in opts]
        events=[t[tuple(j[2*i:2*i+2])] for i,t in enumerate(tables)]
        for field in ('m','f','mf','mr'):
            hist[field]+=any(field in event for event in events)
    return results, [str(pr),float(pr)],hist


def tags(w):
    sets=[set() for _ in range(4)]
    for d,_,m,edges in scan(w,True):
        for o,words_ in enumerate(edges):
            for word in words_:
                if len(set(word))==5:
                    sets[o].add(word)
                    if m:
                        sets[o+2].add(word)
    random=rng('eye-tags',0)
    hist=Counter()
    for _ in range(999):
        word=bytes(random.sample(range(83),5))
        for key,s in zip(('f','r','mf','mr'),sets):
            hist[key]+=word in s
    return dict(support=list(map(len,sets)),denominator=prod(range(79,84))),hist


def allowed(i,level,n):
    if level==3:
        return set(range(1,n))
    return set(range(9 if level==2 else 24,n-8))-(MASK[i] if level==0 else set())


def diagonal(a,b,u,v):
    hits=[]
    longest=0
    for shift in range(1-len(a),len(b)):
        run=0
        for s in range(max(1,1-shift),min(len(a),len(b)-shift)+1):
            t=s+shift
            if s in u and t in v and a[s-1]==b[t-1]:
                run+=1
                longest=max(run,longest)
                if run>=8:
                    hits.append((s-7,t-7))
            else:
                run=0
    return sorted(hits),longest


def lookup(a,b,u,v):
    def starts(t,x,n):
        return [(t[j-1:j-1+n],j) for j in sorted(x) if x.issuperset(range(j,j+n))]
    def common(n):
        pos={}
        for word,k in starts(b,v,n):
            pos.setdefault(word,[]).append(k)
        return [(j,k) for word,j in starts(a,u,n) for k in pos.get(word,[])]
    hi,lo=min(len(u),len(v))+1,0
    while hi-lo>1:
        mid=(hi+lo)//2
        if common(mid):
            lo=mid
        else:
            hi=mid
    return common(8),lo


def frames(w):
    rows=[]
    for i,j in combinations(range(9),2):
        for d in (0,1):
            a,b=read(w[i],d),read(w[j],d)
            seams=[(o,k) for o,(x,y) in enumerate(((a,b),(b,a))) for k in range(1,5)
                   if x[-k:]+y[:5-k]==TAG]
            levels=[]
            for l in range(4):
                u=allowed(i,l,len(w[i]))
                v=allowed(j,l,len(w[j]))
                hits,longest=diagonal(a,b,u,v)
                assert (hits,longest)==lookup(a,b,u,v)
                joint=[]
                for o,k in seams:
                    for s,t in hits:
                        if o:
                            s,t=t,s
                        if s+8<=len((a,b)[o])+1-k and t>=6-k:
                            joint.append([o,k,s,t])
                levels.append([len(hits),longest,joint])
            rows.append(dict(pair=PANELS[i]+PANELS[j],reader=d,native=j==i+1 and i%2==0,
                             seams=seams,levels=levels))
    return rows


if __name__=='__main__':
    start=perf_counter()
    w=load(True)
    cuts_result,prob,h1=exact(w[:8])
    tag_result,h2=tags(w[:8])
    prior=json.loads((OUT/'screen.json').read_text())
    for h,old in zip((h1,h2),prior['components']):
        assert h['f']==old['any_forward_tag'] and h['mr']==old['reverse_positive']
        assert h['mf']==0
    assert h1['m']==prior['components'][0]['any_motif']
    assert not prior['components'][1]['any_motif']
    rows=frames(w)
    print(cuts_result,prob,h1,tag_result,h2)
    print('seams',sum(len(r['seams']) for r in rows))
    for native,d in product([True,False],[0,1]):
        group=[r for r in rows if (not native or r['native']) and r['reader']==d]
        print(native,d,[(sum(r['levels'][l][0] for r in group),
                         max(r['levels'][l][1] for r in group)) for l in range(4)])
    obj=dict(cuts=cuts_result,probability=prob,tag=tag_result,cut_replay=h1,tag_replay=h2,
             frames=rows,seconds=perf_counter()-start)
    print(obj['seconds'])
    (OUT/'support.json').write_text(json.dumps(obj,indent=1)+'\n')
