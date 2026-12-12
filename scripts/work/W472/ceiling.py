"""Minimum attainable first-return cost at fixed letter positions and inventories."""
from inventory import m,generate,LABELS,split,seed,table,BARS
from verify import read
from collections import Counter,defaultdict
from functools import lru_cache
import itertools,time


def best(sites,counts):
    # State lists (unused count, distance at next site, capped at 7).
    # All aliases in a state with the same pair are interchangeable.
    if max(counts.values())==1 or all(b-a>6 for a,b in zip(sites,sites[1:])):
        order=list(counts.elements())
        if sites[0]==0 and order[0]==66:
            for i,x in enumerate(order):
                if x!=66:
                    order[0],order[i]=x,66
                    break
            else:
                return 100000,None
        return 0,order

    def step(state,t,chosen):
        jump=sites[t+1]-sites[t] if t+1<len(sites) else 7
        return tuple(sorted((n-(k==chosen),min(7,jump+(0 if k==chosen else d)))
                            for k,(n,d) in enumerate(state) if n>(k==chosen)))

    @lru_cache(None)
    def opt(t,state):
        if not state:
            return 0
        ans=100000
        for k,entry in enumerate(state):
            n,d=entry
            if d==1 or (k and entry==state[k-1]):
                continue
            cost=7-d if sites[t]-d>=24 else 0
            ans=min(ans,cost+opt(t+1,step(state,t,k)))
            if ans==0:
                break
        return ans

    left=counts.copy()
    last={66:-1}
    order=[]
    for t,i in enumerate(sites):
        entries=sorted((n,min(7,i-last.get(x,-10)),x) for x,n in left.items() if n)
        state=tuple(x[:2] for x in entries)
        val=opt(t,state)
        if val==100000:
            return val,None
        if t==0:
            limit=val
        for k,(n,d,x) in enumerate(entries):
            if d==1:
                continue
            cost=7-d if i-d>=24 else 0
            if val==cost+opt(t+1,step(state,t,k)):
                last[x]=i
                left[x]-=1
                order.append(x)
                break
        else:
            raise AssertionError
    return limit,order


def brute():
    rng=m.stream('brute',0)
    for trial in range(600):
        sites=sorted(rng.sample(range(0 if trial%3==0 else 21,35),rng.randint(2,8)))
        counts=Counter(rng.choices([66,2,3],k=len(sites)))
        low=100000
        for order in set(itertools.permutations(counts.elements())):
            if sites[0]==0 and order[0]==66:
                continue
            occ=defaultdict(list)
            for x,i in zip(order,sites):
                occ[x].append(i)
            gaps=[(a,b) for row in occ.values() for a,b in zip(row,row[1:])]
            if any(b-a==1 for a,b in gaps):
                continue
            low=min(low,sum(max(0,7+a-b) for a,b in gaps if a>=24))
        assert low==best(sites,counts)[0]


def optimum(raw,parent):
    rows=split(raw)
    total=0
    for row in rows:
        sites=defaultdict(list)
        for i,x in enumerate(row):
            sites[parent[x]].append(i)
        for positions in sites.values():
            counts=Counter(row[i] for i in positions)
            cost,order=best(positions,counts)
            assert Counter(order)==counts and len(positions)==len(order)
            for i,x in zip(positions,order):
                assert parent[row[i]]==parent[x]
                row[i]=x
            total+=cost
        assert m.legal([66]+row)
    obs=m.replay(rows)
    assert total==sum(w*x for w,x in zip(m.W*2,obs))
    return obs[:10]


def measure(buf,obs,bar,own):
    def weight(x):
        return sum(w*n for w,n in zip(m.W,x))
    vals=[weight(obs[j:j+5]) for j in [0,5]]
    null=[[weight(buf[k+j:k+j+5]) for j in (0,5)] for k in range(20,len(buf),20)]
    halves=[sum(r)-99*x for r,x in zip(zip(*null),vals)]
    rank=1+sum(sum(r)<=sum(vals) for r in null)
    S=sum(halves)
    return dict(cost=sum(vals),hits=int(S>bar),own=int(S>own),S99=S,
                joint=int(S>max(v['full'] for v in BARS.values()) and min(halves)>0 and rank<=5))


def run():
    start=time.perf_counter()
    brute()
    report={}
    for lang in BARS:
        meta,src=m.plants.source(lang)
        phase='inv'+lang+'fresh'
        stored=read(phase)['rows']
        summary=read('inventory')[lang]
        log=Counter()
        for law in LABELS:
            report[lang+law]={mode:Counter() for mode in ('V','opt','zero')}
        for i in range(256):
            parents={}
            data=generate(phase,i,src,meta['top'],log,parents)
            for law in LABELS:
                name=law+'panelV'
                raw=data[name]
                buf,_=table(raw,seed(phase+'N'+name,i),0)
                obs=optimum(raw,parents[name])
                rec=report[lang+law]
                for mode,v in [('V',buf[:10]),('opt',obs),('zero',[0]*10)]:
                    result=measure(buf,v,BARS[lang]['full'],summary[law+'panel']['bars'][0])
                    rec[mode].update(result)
                    if mode=='V':
                        assert result['S99']==stored[i][name][0]
                    if mode=='opt':
                        assert result['S99']>=stored[i][name][0]
        print(lang,report,time.perf_counter()-start,flush=True)
    m.save('ceiling',report)


if __name__=='__main__':
    run()
