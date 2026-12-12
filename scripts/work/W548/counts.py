"""Fixed-count timing controls for the rotating W548 test."""
from rotate import *
from itertools import permutations

def race(counts,order,g):
    # The time until the next unseen class is independent of its identity.
    # Condition on that identity, then let all residual copies race freely.
    remaining=sum(counts[v] for v in order)
    t=0.0
    events=[]
    for v in order:
        t+=g.expovariate(remaining)
        remaining-=counts[v]
        events.append((t,v))
        events.extend((t+g.expovariate(1),v) for _ in range(counts[v]-1))
    for v,k in counts.items():
        if v not in order:
            events.extend((g.expovariate(1),v) for _ in range(k))
    assert len(set(t for t,v in events))==len(events)
    return [v for _,v in sorted(events)]

def condition(w,free,order,reverse,g):
    counts=Counter(w[j] for j in free)
    y=w.copy()
    for attempt in range(1,100001):
        p=race(counts,order,g)
        if reverse: p.reverse()
        for i,v in zip(free,p): y[i]=v
        if all(a!=b for a,b in zip(y,y[1:])):
            assert Counter(y)==Counter(w)
            actual=list(dict.fromkeys(v for v in (reversed(y) if reverse else y) if v in order))
            assert actual==order
            return y,attempt
    raise OverflowError('rejection cap')

def exact_race(counts,order):
    # Independently integrate interleavings. At a given event the unread
    # mass is split among already launched copies and a single unseen clock.
    out={}
    def rec(prefix,live,unseen,p):
        if not live and not unseen:
            out[prefix]=p
            return
        rate=sum(counts[v] for v in unseen)
        total=rate+sum(live.values())
        for v,m in live.items():
            left=live.copy()
            left[v]-=1
            if left[v]==0: del left[v]
            rec(prefix+(v,),left,unseen,p*Fraction(m,total))
        if unseen:
            v=unseen[0]
            nxt=live.copy()
            if counts[v]>1: nxt[v]=counts[v]-1
            rec(prefix+(v,),nxt,unseen[1:],p*Fraction(rate,total))
    rec((),{v:c for v,c in counts.items() if v not in order},order,Fraction(1))
    return out

def toys():
    out=[]
    for k,(w,free,order,reverse) in enumerate([
        ([9,1,1,2,2,3,3,9],list(range(1,7)),[1,2,3],False),
        ([9,1,1,9,2,2,3,9,3],[1,2,4,5,6,7,8],[2,1],True),
        ([0,1,1,1,2,0,3,0],list(range(1,7)),[3,1,2],False)]):
        counts=Counter(w[j] for j in free)
        exact=exact_race(counts,order)
        expected={p for p in permutations(counts.elements())
                  if list(dict.fromkeys(v for v in p if v in order))==order}
        assert set(exact)==expected and set(exact.values())=={Fraction(1,len(expected))}
        legal=set()
        for p in expected:
            y=w.copy()
            for j,v in zip(free,reversed(p) if reverse else p): y[j]=v
            if all(a!=b for a,b in zip(y,y[1:])): legal.add(tuple(y))
        assert len(legal)>=2
        g=rng('count-toy',k)
        hist=Counter(tuple(condition(w,free,order,reverse,g)[0]) for _ in range(20000))
        assert set(hist)<=legal
        mu=20000/len(legal)
        dev=max(abs(hist[y]-mu) for y in legal)
        assert dev<=6*(mu*(1-1/len(legal)))**.5+1
        out.append(dict(total=len(expected),legal=len(legal),max_abs_error=dev))
    return out

def run():
    t=time.monotonic()
    out=dict(toys=toys())
    print(out,flush=True)
    x,fixed=load()
    sets=list(map(set,eligible(x,fixed)))
    idx=index(sets)
    for arm in ['common','independent','last']:
        cases=[]
        for i in range(24):
            g=rng('count-'+arm,i)
            common=g.sample(range(83),83)
            y=[]
            attempts=[]
            for (w,free),s,m in zip(setup(x,fixed),sets,fixed):
                priority=g.sample(range(83),83) if arm=='independent' else common
                order=[v for v in priority if v in s]
                if arm=='last': order.reverse()
                b,k=condition(w,free,order,arm=='last',g)
                assert all(b[j]==w[j] for j in m)
                y.append(b)
                attempts.append(k)
            result=trial(y,fixed,sets,idx,f'count-{arm}-{i}',199)
            result['attempts']=attempts
            cases.append(result)
        out[arm]=cases
        print(arm,sum(c['call'] for c in cases),flush=True)
    out['seconds']=time.monotonic()-t
    (OUT/'counts.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['seconds'])

if __name__=='__main__': run()
