"""Alias census. One partition by direct execution, one by congruences."""
import time
from collections import Counter, defaultdict
from math import gcd
from draws import OUT,write,running,audit

def partition(keys):
    d=defaultdict(list)
    for i,k in enumerate(keys):
        d[k].append(i)
    return sorted(d.values())

def summarize(x,y):
    # one reset followed by 16 full periods
    row=[x,y]*16
    traces=[]
    outputs=[]
    for a,b in running.PAIRS:
        trace=tuple(running.U[(a*p+b)%40] for p in [0,x,y])
        z=running.mix(row,(a,b))
        assert z==audit.scan(row,a,b,False)==z[:1]+(z[1:3]*16)[:31]
        traces.append(trace)
        outputs.append(bytes(z))
    for mode,signatures in [('trace',traces),('wire',outputs)]:
        active=[p for p,v in [(0,x),(x,y),(y,x)] if mode=='trace' or v%41]
        # compare values at the first active p and slope modulo period
        anchor=active[0] if active else 0
        period=40//gcd(40,*(p-anchor for p in active))
        predicted=partition([((a*anchor+b)%40 if active else 0,a%period)
                             for a,b in running.PAIRS])
        groups=partition(signatures)
        assert groups==predicted
        sizes=Counter(map(len,groups))
        yield mode,','.join(f'{v}x{k}' for k,v in sorted(sizes.items())),groups

def main():
    start=time.process_time()
    counts=defaultdict(Counter)
    examples={}
    for x in range(82):
        for y in range(82):
            kind='constant' if x==y else 'alternating'
            for mode,name,g in summarize(x,y):
                label=kind+'_'+mode
                counts[label][name]+=1
                examples.setdefault(label+'_'+name,[x,y,g])
    print(dict(counts))
    write(OUT/'traces.json',dict(counts=counts,examples=examples,cpu=time.process_time()-start))

if __name__=='__main__':
    main()
