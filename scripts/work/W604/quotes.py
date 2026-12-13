"""Fixed types, context-dependent direction, with exact witnesses."""
from collections import Counter
from itertools import combinations,product
from functools import lru_cache
import json
from common import OUT,TMP,PANELS,eyes,shuffled
from flexible import masks
from parse import stack

@lru_cache(maxsize=30000)
def paths(types,touch):
    # Opening = 1. Only a proposed immediate close needs a spacing check.
    out=[]
    def visit(i,s,word,nest):
        if len(s)>len(types)-i:return
        if i==len(types):
            out.append((word,nest))
            return
        t=types[i]
        if s and s[-1]==t and not (touch[i] and word[-1]):
            visit(i+1,s[:-1],word+(0,),nest)
        visit(i+1,s+(t,),word+(1,),nest or bool(s and s[-1]!=t))
    visit(0,(),(),False)
    return out

def analyze(rows,a,b,extra):
    ranks=a+b
    ts=[[(i,x) for i,x in enumerate(r) if x in ranks] for r in rows]
    if not all(ts):return
    if any(sum(any(x in g for i,x in t) for t in ts)<3 for g in (a,b)):return
    panels=[]
    for t in ts:
        types=tuple(int(x in b) for i,x in t)
        touch=tuple(j>0 and t[j-1][0]+1==p for j,(p,x) in enumerate(t))
        choices=dict(paths(types,touch))
        mask=masks([(i,1<<u) for (i,x),u in zip(t,types)])
        assert mask=={sum(1<<u for u in set(types))+4*n for n in choices.values()}
        if not choices:return
        panels.append(choices)
    if not any(any(c.values()) for c in panels):return
    def accept(seq):
        return all(s in c for s,c in zip(seq,panels)) and any(c[s] for s,c in zip(seq,panels))
    def alternate(key,phase):
        seq=[]
        for t in ts:
            counts=Counter()
            w=[]
            for _,x in t:
                z=key(x)
                w.append((phase[z]+counts[z])%2)
                counts[z]+=1
            seq.append(tuple(w))
        return seq
    toggle=accept(alternate(lambda x:int(x in b),[1,1]))
    phases=list(product((0,1),repeat=len(ranks)))
    starts=[p for p in phases if accept(alternate(ranks.index,p))]
    def opposed(p):
        return len(a)==len(b)==2 and p[0]!=p[1] and p[2]!=p[3]
    rotations=[{tuple(p[ranks.index(x)] for _,x in t) for p in phases if opposed(p)}&c.keys()
               for t,c in zip(ts,panels)]
    rev=all(rotations) and any(c[s] for opts,c in zip(rotations,panels) for s in opts)
    result=dict(flex=True,toggle=toggle,rank=bool(starts),reverse=rev)
    if not extra:return result
    def weight(p,t,w):return sum(p[ranks.index(x)]!=u for (_,x),u in zip(t,w))
    def optimum(p):
        d={False:(0,())}
        for t,opts in zip(ts,panels):
            nxt={}
            for n,(loss,words) in d.items():
                for w,z in opts.items():
                    nxt[n or z]=min(nxt.get(n or z,(10000,())),(loss+weight(p,t,w),words+(w,)))
            d=nxt
        return d[True]
    scored=[(*optimum(p),p) for p in phases]
    def report(entries):
        if not entries:return None
        loss,words,p=min(entries)
        return dict(cost=loss,phase=p,words=words)
    total=0
    best=best_opp=10000
    for seq in product(*panels):
        ok=accept(seq)
        states=[]
        for r,t,w in zip(rows,ts,seq):
            raw=[-1]*len(r)
            for (i,x),v in zip(t,w):raw[i]=2*(x in b)+1-v
            states.append(stack(raw,(0,1),(2,3)))
        assert ok==(all(states) and 2 in states)
        if ok:
            total+=1
            for p in phases:
                cost=sum(weight(p,t,w) for t,w in zip(ts,seq))
                best=min(best,cost)
                if opposed(p):best_opp=min(best_opp,cost)
    result.update(ranks=ranks,positions=dict(zip(PANELS,ts)),choices=list(map(len,panels)),total=total,
                  opposite=report([s for s in scored if opposed(s[2])]),free=report(scored))
    assert result['free']['cost']==best and result['opposite']['cost']==best_opp
    return result

def scan(rows,extra=False):
    cs=list(map(Counter,rows))
    v=[tuple(c[x]%2 for c in cs) for x in range(83)]
    even=[(x,) for x in range(83) if not any(v[x])]
    even.extend((a,b) for a,b in combinations(range(83),2) if v[a]==v[b])
    return [h for a,b in combinations(even,2) if not set(a)&set(b)
            if (h:=analyze(rows,a,b,extra))]

if __name__=='__main__':
    rows,_=eyes()
    eye=scan(rows,True)
    assert [h['ranks'] for h in eye]==[(13,33,27,80)]
    print(eye,flush=True)
    data={'eye':eye}
    for arm in ('N','pool'):
        draws=([shuffled(rows,i) for i in range(999)] if arm=='N' else
               [r for a,r in json.loads((TMP/'draws.json').read_text())])
        results=[scan(sample) for sample in draws]
        data[arm]={}
        for key in ('flex','toggle','rank','reverse'):
            hist=Counter(sum(h[key] for h in result) for result in results)
            obs=sum(h[key] for h in eye)
            data[arm][key]=dict(hist=hist,upper=(1+sum(v for k,v in hist.items() if k>=obs))/1000)
        print(arm,data[arm],flush=True)
    (OUT/'quotes.json').write_text(json.dumps(data)+'\n')
