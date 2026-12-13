"""Stationary lift on alternating ranks, with explicit exceptions at the start."""
from draws import *
import time
from collections import Counter,defaultdict

def main():
    start=time.process_time()
    ranks=set(range(83))
    supported=set()
    counts=Counter()
    hole=Counter()
    for v in range(82):
        for w in range(82):
            r=[(17*t+(v if t%2==0 else w))%82 for t in range(2,84)]
            cycle=set()
            for i,x in enumerate(r):
                if x!=r[i-1]:bit=x>r[i-1]
                else:
                    assert r[i-2]!=x
                    bit=x<r[i-2]
                cycle.add(x+bit)
            missing=ranks-cycle
            hole[len(missing)]+=1
            indices=(r*2)[:134]
            for u in range(82):
                one=(17+u)%82
                y=one+(one>=66)
                two=r[0]+(r[0]>=y)
                three=r[1]+(r[1]>=two)
                predicted=cycle|{66,y,two,three}
                seen={66}
                z=66
                for t,x in enumerate([one]+indices,1):
                    z=audit.CHART[z][x]
                    seen.add(z)
                    if t>=97 and t+1 in LENGTHS:assert seen==predicted
                if len(seen)==83:
                    supported.add(bytes([u,v,w]))
                    counts[str((w-v)%82)]+=1
    cross={}
    for n in [26,29,82]:
        groups=defaultdict(list)
        for k,(a,b) in enumerate(running.PAIRS):
            for x in range(n):
                for y in range(n):
                    code=bytes(audit.scan([x,y,x],a,b,False))
                    if code in supported:groups[code].append((k,x,y))
        target=read(OUT/'blind.json')['data'][str(n)]['either']['counts']
        assert len(groups)==target['supported_classes']
        assert sum(map(len,groups.values()))==target['supported_settings']
        aliases=[[list(s),g] for s,g in sorted(groups.items()) if len({(x,y) for k,x,y in g})>1]
        assert len(aliases)==target['supported_text_alias_classes']
        cross[str(n)]=aliases
        print(n,len(aliases),aliases[:3],flush=True)
    print(len(supported),counts,hole)
    write(OUT/'period.json',dict(supported=len(supported),offsets=counts,holes=hole,aliases=cross,cpu=time.process_time()-start))
if __name__=='__main__':main()
