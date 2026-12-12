"""Recompute every sign-flip tail from compact block sums without chunk tables."""
from pathlib import Path
import random
import time
import hashlib
import json
from itertools import accumulate
from packets import OUT, save


def replay(key,stats):
    blocks = json.loads((OUT/(key+'.json')).read_text())
    assert len(blocks)==6000
    d = []
    accepted = [0,0]
    values = [0,0]
    for n,x,u,m,y,v in blocks:
        d.append(x-y)
        accepted[0] += n
        accepted[1] += m
        values[0] += x
        values[1] += y
    assert accepted==stats['accepted']
    for n,x,t in zip(accepted,values,stats['trace']):
        assert abs(.0025-x/(10**12*n)-t)<1e-14
    assert abs(sum(d)/(54000*10**12)-stats['delta'])<1e-15
    # A sign assignment is >= observed iff the sum of the negated entries is <=0.
    count = 1
    for i in range(9999):
        seed = int(hashlib.sha256(('W534|%s-flips|%d'%(key,i)).encode()).hexdigest(),16)
        mask = format(random.Random(seed).getrandbits(len(d)),'06000b')[::-1]
        count += sum(x for bit,x in zip(mask,d) if bit=='0')<=0
    assert count/10000==stats['p']
    return count


def main():
    start = time.perf_counter()
    a = json.loads((OUT/'association.json').read_text())
    counts = {k:replay(k,v) for k,v in a.items()}
    ranked = sorted(counts,key=counts.get)
    running = list(accumulate([(len(a)-i)*counts[k] for i,k in enumerate(ranked)],max))
    for k,m in zip(ranked,running):
        assert abs(a[k]['holm']-min(1,m/10000))<1e-12
    save('check_flips',dict(numerators=counts,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
