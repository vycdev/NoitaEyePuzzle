"""Existence of a subsequence satisfying all repeated-token ties."""
import json
import time
from itertools import combinations
from collections import Counter
from .screen import OUT,rng,eyes,encode,locate
from .replay import source,tokens,physical,pattern
from .gaps import bits


def domains(s,w):
    out = []
    for t,count in Counter(s).items():
        if count==1:
            continue
        ix = [i for i,v in enumerate(s) if v==t]
        choices = []
        for y,c in Counter(w).items():
            if c>=count:
                for pos in combinations([i for i,v in enumerate(w) if v==y],count):
                    gaps = [p-i for p,i in zip(pos,ix)]
                    if 0<=gaps[0] and gaps[-1]<=len(w)-len(s) and gaps==sorted(gaps):
                        choices.append(list(zip(ix,pos)))
        out.append(choices)
    return sorted(out,key=len)


def extend(s,w,pairs):
    fixed = dict(pairs)
    used = {w[v] for v in fixed.values()}
    if len(used)!=len({s[i] for i in fixed}):
        return False
    def fill(i,a):
        if i==len(s):
            return True
        if i in fixed:
            return fixed[i]>=a and fill(i+1,fixed[i]+1)
        end = min([v-j+i for j,v in fixed.items() if j>i]+[len(w)-len(s)+i])
        for p in range(a,end+1):
            if w[p] not in used:
                used.add(w[p])
                if fill(i+1,p+1):
                    return True
                used.remove(w[p])
        return False
    return fill(0,0)


def solve(s,w):
    ds = domains(s,w)
    if any(not a for a in ds):
        return 0,False
    def compat(a,b):
        return all((y-x)*(j-i)>0 and abs(y-x)>=abs(j-i) for i,x in a for j,y in b)
    adj = {(i,j):[sum(1<<l for l,b in enumerate(ds[j]) if compat(a,b)) for a in ds[i]]
           for i,j in combinations(range(len(ds)),2)}
    count,exact = 0,False
    def walk(masks,pairs):
        nonlocal count,exact
        if not masks:
            count+=1
            if not exact:
                exact = extend(s,w,pairs)
            return
        i = len(ds)-len(masks)
        for k in bits(masks[0]):
            nxt = [x&adj[i,j][k] for j,x in enumerate(masks[1:],i+1)]
            if all(nxt):
                walk(nxt,pairs+ds[i][k])
    walk([(1<<len(q))-1 for q in ds],[])
    return count,exact


def recursive(t,x):
    # Independently assign source positions in intervals between previous choices.
    groups = [tuple(j for j,v in enumerate(t) if v==c) for c in dict.fromkeys(t) if t.count(c)>1]
    groups.sort(key=lambda z:(-len(z),-z[-1]+z[0]))
    def visit(k,placed):
        if k==len(groups):
            return 1
        g = groups[k]
        def add(i,p,acc):
            if i==len(g):
                return visit(k+1,placed+acc)
            a = g[i]
            low = max(b+a-h for h,b in placed+acc if h<a)
            high = min(b+a-h for h,b in placed if h>a)
            return sum(add(i+1,z,acc+[(a,z)]) for z in range(low,high+1)
                       if not i or x[z]==x[p])
        return add(0,None,[])
    return visit(0,[(-1,-1),(len(t),len(x))])


def controls():
    for k in 'LR':
        t = tokens(' '.join(source()),k)[0]
        x = pattern(t)
        y = [66]+sum(([v,36+i] for i,v in enumerate(x)),[])
        assert solve(t,y)==(1,True) and recursive(t,y)==1
        j = next(i for i,v in enumerate(x) if i!=v)
        y[1+2*j]=82
        assert solve(t,y)==(0,False) and recursive(t,y)==0
    for i in range(160):
        r = rng('tiny',i)
        s,w = r.choices(range(4),k=6),r.choices(range(6),k=10)
        keep = [j for j,z in enumerate(s) if s.count(z)>1]
        ok = set()
        exact = False
        for p in combinations(range(10),6):
            y = [w[j] for j in p]
            if len(set(zip(s,y)))==len(set(s)):
                ok.add(tuple(p[j] for j in keep))
                exact |= pattern(s)==pattern(y)
        assert solve(s,w)==(len(ok),exact) and recursive(s,w)==len(ok)


def main():
    controls()
    b,_ = eyes()
    x,_ = physical()
    lines, = locate()[1]['quotation']
    out = {}
    for d in (1,-1):
        for k in 'LR':
            t = tokens(' '.join(source()[::d]),k)[0]
            s = encode(lines[::d],k=='R')
            res = {}
            for n,w in b.items():
                for step in (1,-1):
                    count,exact = solve(s,w[::step])
                    assert count==recursive(t,x[n][::step])
                    res[n+'/'+str(step)] = [count,exact]
            out[str(d)+k] = res
            print(d,k,Counter(map(tuple,res.values())),flush=True)
    (OUT/'interleave.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    start = time.perf_counter()
    main()
    print(time.perf_counter()-start)
