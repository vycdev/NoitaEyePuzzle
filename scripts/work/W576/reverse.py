"""Independent backwards replay of the observed signs. Count projections exactly."""
from shape import *

def backwards(s,e):
    incoming=defaultdict(Counter)
    for a,b in zip(s,s[1:]):incoming[b][a]+=1
    ok={a for a in set(s) if s.count(a)==2 and a!=e}
    pattern=role(s,e,False)
    stack=[]
    live=set()
    def recurse(v,l):
        if v in ok:
            closing=v in live
            if pattern[l-1]!=(1 if closing else -1):return
            live.symmetric_difference_update([v])
            l-=1
        stack.append(v)
        if len(stack)==len(s):
            assert v==s[0] and not l
            t=stack[::-1]
            assert role(t,e,False)==pattern
            yield t
        else:
            for a,m in incoming[v].items():
                if m:
                    incoming[v][a]-=1
                    yield from recurse(a,l)
                    incoming[v][a]+=1
        stack.pop()
        if v in ok:live.symmetric_difference_update([v])
    yield from recurse(s[-1],len(pattern))

def projected(paths):
    # Work with a multiset of eligible words, directly grouping by next rank.
    def walk(words,live,r):
        if not words[0]:
            return Counter({r:Fraction(1)})
        options=defaultdict(list)
        for t in words:options[t[0]].append(t[1:])
        if words[0][0] in live:
            assert all(a in live for a in options)
            a=next(v for v in reversed(live) if v in options)
            return walk(options[a],[v for v in live if v!=a],r+live.index(a))
        out=Counter()
        for a,w in options.items():
            for n,p in walk(w,live+[a],r).items():
                out[n]+=p*Fraction(len(w),len(words))
        return out
    return walk(paths,[],0)

def main():
    start=time.monotonic()
    out=[]
    graphs=json.loads((OUT/'shape.json').read_text())['graphs']
    for i,(s,e) in enumerate(rows()):
        h=Counter()
        fixed=Counter()
        ok={v for v in set(s) if s.count(v)==2 and v!=e}
        base=tuple(dict.fromkeys(v for v in s if v in ok))
        paths=[]
        for t in backwards(s,e):
            word=tuple(v for v in t if v in ok)
            paths.append(word)
            rc=quadruples(t,e)
            h[rc]+=1
            if tuple(dict.fromkeys(word))==base:fixed[rc]+=1
        assert len(paths)==graphs[0]['free']['log'][i]['mass']
        dist=projected(paths)
        assert sum(dist.values())==1
        out.append(dict(h=support.histogram(h),fixed=support.histogram(fixed),n=len(set(paths)),
                        greedy={k:str(v) for k,v in sorted(dist.items())}))
        print(i,len(paths),len(set(paths)),sum(fixed.values()),time.monotonic()-start,flush=True)
    def combined(key):
        return convolve([Counter({(r,c):n for r,c,n in z[key]}) for z in out])
    full=combined('h')
    assert full==hist(graphs[0]['free'])
    top=max(full,key=ratio)
    small=json.loads((OUT/'smaller.json').read_text())
    w3=hist(json.loads((OUT/'w3_0.json').read_text()))+hist(json.loads((OUT/'w3_1.json').read_text()))
    h=convolve([hist(row) for row in small])
    p=tail(h,w3,top)/(sum(h.values())*sum(w3.values()))
    hit=math.fsum(math.comb(999,i)*p**i*(1-p)**(999-i) for i in range(50))
    summary=dict(top=top,p=p,upper999=hit,fixed=describe(combined('fixed'),(139,152)))
    print(summary)
    save('backwards',dict(rows=out,summary=summary,seconds=time.monotonic()-start))

if __name__=='__main__':main()
