"""Structure-matched uniform PM controls for recorder coverage. No real clock access."""
import collections
import hashlib
import json
import random
import time
from recording import lift,halves,schrage,A,P,S,G,R,save


def buckets(s,window,double):
    lo,hi=window
    inv=s*pow(A,-2,P)%P
    bits=0
    for bit,(v,d) in enumerate([(s,0),(s,1),(inv,0),(inv,1)]):
        for arg in ((v,v-P,v-2*P) if v==P-1 else (v,v-P)):
            roots=lift(arg,d,32)
            if double:
                assert roots==halves(arg,d,32)
            for t in roots:
                if lo<=t and t+d<hi:
                    a=(t*(t+d)+(1<<31))%(1<<32)-(1<<31)
                    assert a==arg
                    assert schrage(a)==schrage(v)
                    if bit>=2:
                        assert schrage(schrage(a))==s
                    bits|=1<<bit
    return bits


def main():
    window=json.loads((R/'recording.json').read_text())['window']
    rng=random.Random(712)
    starts=[rng.randrange(1,P) for _ in range(100000)]
    results=bytes(buckets(s,window,k<128) for k,s in enumerate(starts))
    assert buckets(S,window,True)==10
    table=collections.Counter(results)
    out=dict(random_seed=712,n=len(starts),checked_by_halves=128,counts=sorted(table.items()),
             per_bucket=[sum((x>>k)&1 for x in results) for k in range(4)],
             either_adjacent=sum(bool(x&10) for x in results),both_adjacent=sum(x&10==10 for x in results),
             either_same=sum(bool(x&5) for x in results),any_hit=sum(x!=0 for x in results),
             sha256=hashlib.sha256(results).hexdigest())
    print(out)
    save(R/'coverage.json',out)


if __name__=='__main__':
    start=time.monotonic()
    main()
    print('elapsed',time.monotonic()-start)
