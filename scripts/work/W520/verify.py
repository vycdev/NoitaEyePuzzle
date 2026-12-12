"""Cross-check compact results by independent DP, placements and physical masks."""
from collections import Counter,defaultdict
from itertools import product,permutations,combinations
from fractions import Fraction
from functools import lru_cache
import json,time,sys
import screen as s
import replay as r
import deletion


def read(name):
    return json.loads((s.OUT/(name+'.json')).read_text())


def groups(cfg,b):
    # Precompute per-cell ternary masks from core offsets.
    masks=defaultdict(list)
    for k,(legs,x,y) in cfg.items():
        for (p,ids),m in zip(legs,(x,y)):
            for i in ids: masks[p,i].append((k,m))
    out=defaultdict(list)
    for (p,i),ds in masks.items():
        sig=tuple((k,b[p][i] in m) for k,m in ds)
        if any(v for k,v in sig): out[p,sig].append(i)
    return {(p,i):(p,tuple(sorted(ids))) for (p,sig),ids in out.items() for i in ids}


def controls():
    b=r.rebuild()
    free,cfg=r.geometry(b,20)
    _,sides,dup=s.design(b)
    unique={k:v for k,v in cfg.items() if k not in dup}
    assert set(groups(unique,b).values())=={(p,tuple(ix)) for p,ix in read('screen')['groups']}
    count=0
    for file in ['controls','stress','deletion']:
        for arm,rows in read(file).items():
            if arm=='exact': continue
            for i,row in enumerate(rows):
                if file=='deletion':
                    z=deletion.place(b,sides,arm,i)
                else:
                    if arm=='random' and file=='stress': i+=24
                    chosen={'P04R':8,'P08R':8} if arm.startswith('light') else {'P04R':14,'P08R':13,'P10R':9}
                    z=s.plant(b,free,sides,chosen,arm,i)
                    if arm!='background':
                        for k,n in chosen.items():
                            x,y=r.tokens(z,cfg[k])
                            u=[v for j,v in x if j<cfg[k][0][0][1][0]+n-(n+2)//4]
                            v=[v for j,v in y if j<cfg[k][0][1][1][0]+n-n//4]
                            assert len(u)==len(set(u)) and len(v)==len(set(v))
                            assert len(set(u)&set(v))==(n+1)//2
                            if not arm.endswith('random'):
                                assert r.dp(u,v)==((n+1)//2,1)
                gains=r.replay_total(z,cfg)
                assert gains==row['gains'] and sum(gains.values())==row['obs']
                panels=[{p for p,ids in cfg[k][0]} for k,v in gains.items() if v]
                rep=any(a.isdisjoint(d) for a,d in combinations(panels,2))
                assert all(sum(h.values())==999 for h in row['hist'].values())
                tails=[(1000-sum(v for i,v in h.items() if int(i)<row['obs']))/1000 for h in row['hist'].values()]
                assert rep==row['rep'] and tails==row['tails']
                assert row['hit']==(rep and max(tails)<=.05 and min(tails)<=.025)
                count+=1
    print('verified controls',count,flush=True)


def resolution():
    for m,row in read('resolution')['rows'].items():
        n=int(m)
        for t,h in enumerate(row['hist']):
            c=Counter()
            for y in permutations(range(n+t)):
                for pos in range(n+1):
                    x=list(range(n))
                    x.insert(pos,-1)
                    a,d=r.dp(x,y)
                    c[str(a-d)]+=1
            assert c==h
        print('verified resolution',n,flush=True)


@lru_cache(None)
def strings(blocks,blank):
    # Fill all remaining slots, including leading and internal private cells.
    idx=sorted(j for ix,v in blocks for j in ix)
    options=[]
    for ix,vs in blocks:
        opts=set(permutations(ix,len(vs)))
        options.append(set(tuple(sorted(zip(choice,vs))) for choice in opts))
    c=Counter()
    for assignment in product(*options):
        w=[blank]*(max(idx)+1)
        for block in assignment:
            for j,v in block: w[j]=v
        # Drop redundant spacers only.
        seq=tuple(a for j,a in enumerate(w) if a!=blank or j and w[j-1]!=blank)
        if seq[-1]==blank: seq=seq[:-1]
        c[seq]+=1
    return c


@lru_cache(None)
def peak(x,y):
    hist=Counter()
    for a,n in strings(x,-1).items():
        for b,m in strings(y,-2).items():
            l,d=r.dp(a,b)
            hist[l-d]+=n*m
    return max(hist),Fraction(hist[max(hist)],sum(hist.values()))


def capacity():
    b=r.rebuild()
    free,cfg=r.geometry(b,20)
    capable={k:c for k,c in cfg.items() if all(len(idx)>=3 for p,idx in c[0])}
    h=Counter()
    for i in range(50000):
        z=s.shuffle_N(b,free,s.rng('opportunity',i))
        keep={}
        for k,c in capable.items():
            x,y=r.tokens(z,c)
            if min(len(x),len(y))<3: continue
            shared=Counter(v for j,v in x)&Counter(v for j,v in y)
            if sum(shared.values())>=2: keep[k]=(x,y,sorted(shared))
        if len(keep)<2 or 'P08R' not in keep: continue
        grp=groups(cfg,z)
        used=set()
        tail=Fraction(1)
        possible=[]
        for k,(x,y,vs) in keep.items():
            configs=[]
            for (p,idx),seq in zip(cfg[k][0],(x,y)):
                by=defaultdict(list)
                for j,(i,v) in enumerate(seq): by[grp[p,i]].append(j)
                assert used.isdisjoint(by)
                used.update(by)
                blocks=[]
                for js in by.values():
                    labels=tuple(sorted(vs.index(seq[j][1]) for j in js if seq[j][1] in vs))
                    if labels: blocks.append((tuple(js),labels))
                configs.append(tuple(blocks))
            g,p=peak(*configs)
            if g: possible.append(k)
            tail*=p
        assert 'P08R' in possible and len(possible)>=2
        h[str(tail)]+=1
    assert h==read('ceiling')['probs']
    print('verified ceiling',sum(h.values()),peak.cache_info())


if __name__=='__main__':
    start=time.monotonic()
    if 'capacity' in sys.argv: capacity()
    else:
        controls()
        resolution()
    print(time.monotonic()-start)
