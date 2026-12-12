"""Finite enumeration and independent constraints on arbitrary position tags."""
from collections import Counter
import json
import time
from .screen import OUT
from .replay import source, tokens, physical, windows, pattern, relation


def partitions(n):
    if n==0:
        yield ()
        return
    for p in partitions(n-1):
        for v in range(max(p,default=-1)+2):
            yield p+(v,)


def requirements(t,w,exact):
    same, diff = set(),set()
    for j,(b,y) in enumerate(t):
        for i,(a,x) in enumerate(t[:j]):
            if a!=b:
                if exact and w[i]==w[j]:
                    return None
            elif w[i]!=w[j]:
                diff.add(tuple(sorted((x,y))))
            elif exact:
                same.add(tuple(sorted((x,y))))
    return tuple(sorted(same)),tuple(sorted(diff))


def hist(req,parts):
    if req is None:
        return Counter()
    same,diff = req
    return Counter(max(p)+1 for p in parts if all(p[x]!=p[y] for x,y in diff)
                   and all(p[x]==p[y] for x,y in same))


def count(text,side,bodies,parts):
    t = [(a[0],int(a[1:])) for a in tokens(text,side,m=9)[0]]
    forced = [(i,j) for j in range(len(t)) for i in range(j) if t[i]==t[j]]
    # Independent catalog of all equality patterns, indexed by earliest position.
    catalog = Counter()
    for p in parts:
        s = [(c,p[k]) for c,k in t]
        catalog[tuple(pattern(s)),1+max(p)] += 1
    cache,exact,forward = {},Counter(),Counter()
    n,fe,ff = 0,0,0
    mods = [[0,0] for _ in range(9)]
    tags = [tokens(text,side,m=m)[0] for m in range(1,10)]
    compatible = 0
    def check(w):
        result = []
        for strict in [True,False]:
            req = requirements(t,w,strict)
            if req not in cache:
                cache[req] = hist(req,parts)
            result.append(cache[req])
        ce,cf = result
        pw = tuple(pattern(w))
        assert ce==Counter({i:catalog[pw,i] for i in range(1,10) if catalog[pw,i]})
        assert bool(cf)==all(w[i]==w[j] for i,j in forced)
        return ce,cf
    for _,w in windows(bodies,35):
        n += 1
        ce,cf = check(w)
        exact.update(ce)
        forward.update(cf)
        fe += bool(ce)
        ff += bool(cf)
        for k,s in enumerate(tags):
            e,f,b = relation(s,w)
            mods[k][0]+=e
            mods[k][1]+=f
            if k==2:
                compatible += b
    x = pattern(tags[2])
    assert check(x)[0][3]
    if forced:
        i,j = forced[0]
        x[j] = 82
        assert not check(x)[1]
    return dict(forced=forced,windows=n,any_exact=fe,any_forward=ff,
                exact=exact,forward=forward,mods=mods,backward3=compatible)


if __name__=='__main__':
    start = time.perf_counter()
    parts = list(partitions(9))
    assert len(set(parts))==len(parts)==21147
    bodies,_ = physical()
    out = {}
    for d in [1,-1]:
        for side in 'LR':
            key = str(d)+side
            out[key] = count(' '.join(source()[::d]),side,bodies,parts)
            print(key,out[key],flush=True)
    (OUT/'tags.json').write_text(json.dumps(out)+'\n')
    print(time.perf_counter()-start)
