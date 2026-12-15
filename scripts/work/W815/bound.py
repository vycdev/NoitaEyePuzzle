"""Pure Python replay of the exact 39/40 boundary with W780 direct pair tests."""
from collections import Counter
from itertools import combinations
from data815 import L, CORE
from charts import materialize,complete,certificate,minimum,endpoints,tester
from search import direct_pair,cap
from run import save, Timer


def allowed(rows):
    n=len(rows[0])
    opts=range(-1,n)
    # Index pair choices from the last role towards the first.
    tabs={}
    for i,j in combinations(range(4),2):
        x,y=rows[j],rows[i]
        test=tester(x,y,0,n-1)
        tabs[j,i]={u:{v for v in opts if direct_pair(x,y,u,v,test)==2} for u in opts}
    for d in opts:
        for c in tabs[3,2][d]:
            for b in tabs[3,1][d] & tabs[2,1][c]:
                for a in tabs[3,0][d] & tabs[2,0][c] & tabs[1,0][b]:
                    yield a,b,c,d


def easy(state):
    charts,ineq,_=state
    lower=[]
    for a,b in zip(charts[::2],charts[1::2]):
        cost=minimum(a.items(),b.items())
        paths=list(endpoints(a,b))
        single=0
        for z,t in paths:
            if (z,t) in ineq or (t,z) in ineq:
                continue
            if any(z in m and t in m for m in charts):
                continue
            single+=1
        lower.append(cost-(len(paths)+single)//2)
    return tuple(lower)


def run():
    t=Timer()
    results={}
    for n in (40,39):
        stats=Counter()
        examples=[]
        first=None
        for left in range(n-27):
            starts=[c-left for _,c in CORE]
            assert min(starts)>=50
            rows=tuple(tuple(L.EYES[p][s:s+n]) for (p,c),s in zip(CORE,starts))
            assert all(len(r)==n for r in rows)
            for cuts in allowed(rows):
                stats['pair']+=1
                status,state=materialize(rows,cuts)
                if status<4:
                    stats[['','equality','injection','rank'][status]]+=1
                    continue
                stats['joint']+=1
                lower=easy(state)
                stats['simple_reject']+=max(lower)>2
                part=complete(state)
                if part is None:
                    continue
                assert max(lower)<=2
                cert=certificate(rows,cuts,state,part)
                assert all(x<=y for x,y in zip(lower,cert['costs']))
                examples.append((starts,cuts,cert['costs']))
                stats['full']+=1
                if first is None or sum(first['certificate']['costs'])>sum(cert['costs']):
                    first=dict(starts=starts,cuts=cuts,certificate=cert)
        assert [stats[x] for x in ('pair','joint','full')]==(
            [1373,1270,0] if n==40 else [13096,12623,78])
        results[n]=dict(counts=stats,examples=sorted(examples),witness=first)
        print(n,stats,t.end(),flush=True)
    save('boundary',dict(cases=results,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
