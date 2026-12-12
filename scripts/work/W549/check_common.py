"""Independent replay using only the more significant coordinate."""
from collections import Counter
from functools import lru_cache
import itertools
import time
import audit
import trial
import count

pop = int.bit_count if hasattr(int,'bit_count') else lambda b:bin(b).count('1')


def check(domain,q,inverse,needed,budget):
    n=domain
    # Inverse image of every high-row cell, including loops for coverage.
    rows=[0]*n
    supply=[Counter() for _ in range(n)]
    for y,x in enumerate(inverse):
        a,b=divmod(x,n)
        i,j=divmod(y,n)
        rows[a]|=1<<i
        if i!=j:
            supply[i][1<<a]|=1<<b
    # Visit adjacent pairs of decision variables in exchanged order.
    order=sorted(range(n),key=lambda j:j^1)
    suffix=[0]*(n+1)
    for i in reversed(range(n)):
        suffix[i]=rows[order[i]]|suffix[i+1]

    def reduce_state(i,want,allow):
        outside=want&~suffix[i]
        return want^outside,allow-pop(outside)

    @lru_cache(None)
    def minimum(i,want,allow):
        if allow<0:
            return n+1
        if pop(want)<=allow:
            return 0
        use=want&~rows[order[i]]
        return min(minimum(i+1,*reduce_state(i+1,want,allow)),
                   1+minimum(i+1,*reduce_state(i+1,use,allow)))

    def children(i,want,allow,slots):
        j=order[i]
        for use in (True,False):
            if 0<=slots-use<=n-i-1:
                rest=want&~rows[j] if use else want
                yield (1<<j if use else 0),(i+1,*reduce_state(i+1,rest,allow),slots-use)

    @lru_cache(None)
    def feasible(i,want,allow,slots):
        if minimum(i,want,allow)>slots:
            return 0,0
        if not slots:
            return 1,0
        total=union=0
        for bit,state in children(i,want,allow,slots):
            ways,other=feasible(*state)
            if ways:
                total+=ways
                union|=bit|other
        return total,union

    demand=sorted(needed)
    holes=demand.count(0)
    root=(0,(1<<n)-1,holes,q)
    total,union=feasible(*root)
    branches=killed=passed=0
    deficits=Counter()
    stack=[(0,root)] if total else []
    while stack and branches<budget:
        chosen,state=stack.pop()
        size,union=feasible(*state)
        subset=union|chosen
        branches+=1
        degrees=sorted(sum(pop(subset&mask) for high,mask in col.items() if high&subset)
                       for col in supply)
        deficit=sum(max(0,a-b) for a,b in zip(demand,degrees))
        if deficit:
            killed+=size
            deficits[deficit]+=1
        elif size==1:
            passed+=1
        else:
            for bit,child in children(*state):
                if feasible(*child)[0]:
                    stack.append((chosen|bit,child))
    assert stack or killed+passed==total
    result=dict(minimum=minimum(*root[:3]),count=total,branches=branches,pruned=sum(deficits.values()),
                deficits=deficits,excluded=killed,passed=passed,unfinished=total-killed-passed)
    minimum.cache_clear()
    feasible.cache_clear()
    return result


def tiny():
    runs=0
    for n in range(3,8):
        for k in range(n*n):
            inverse=[(k-y)%(n*n) for y in range(n*n)]
            for q in range(1,n+1):
                for holes in range(2):
                    demand=[0]*holes+[1+(j+k)%2 for j in range(n-holes)]
                    summary=check(n,q,inverse,demand,10000)
                    accepted=valid=0
                    for group in itertools.combinations(range(n),q):
                        cells=[divmod((k-x*n-y)%(n*n),n) for x in group for y in group]
                        if len({((k-x*n-y)%(n*n))//n for x in group for y in range(n)})<n-holes:
                            continue
                        accepted+=1
                        degrees=Counter(a for a,b in cells if a!=b)
                        valid+=all(x<=y for x,y in zip(sorted(demand),sorted(degrees[t] for t in range(n))))
                    assert (accepted,valid,0)==(summary['count'],summary['passed'],summary['unfinished']),(n,k,q,holes,accepted,valid,summary)
                    runs+=1
    return runs


def main():
    start=time.perf_counter()
    result=dict(tiny=tiny())
    packet=[r[2:] for r in audit.carriers()]
    expected=count.totals()
    for forward in expected:
        inverse=[audit.direct(y,-forward,True,6889)[0] for y in range(6889)]
        for parity in (0,1):
            pairs={((a,b) if parity==0 else (b,a)) for row in packet for a,b in zip(row[::2],row[1::2])}
            need=[sum(a==i for a,b in pairs) for i in range(83)]
            assert need.count(0)==1-parity
            summary=check(83,30,inverse,need,2000000)
            assert summary['count']==sum(expected[forward][:2-parity])
            label=str(forward)+'NR'[parity]
            result[label]=summary
            print(label,{k:v for k,v in summary.items() if k!='deficits'},flush=True)
    result['seconds']=time.perf_counter()-start
    trial.save(trial.OUT/'check_common.json',result)
    print(result['seconds'])


if __name__=='__main__':
    main()
