"""Injectivity limits without a chosen chart."""
import json
import time
from itertools import combinations
from collections import Counter, defaultdict
from screen import OUT, ORDERS, inputs, key, replay, verse, encode

SIZES=(30,45,54)


def summary(packet,word,ranks):
    groups=defaultdict(Counter)
    for row in packet:
        for t,x in enumerate(row):
            groups[word[t%83]][x]+=1
    counts=[sorted(h.values(),reverse=True) for h in groups.values()]
    floor=[sum(sum(c[m:]) for c in counts) for m in SIZES]
    # Count distinct labels at each multiplicity threshold instead.
    layers=[0]*3
    maximum=0
    for r in sorted(set(ranks)):
        data=[x for phase,a in enumerate(ranks) if a==r for row in packet for x in row[phase::83]]
        hist=Counter(data)
        maximum=max(maximum,len(hist))
        for level in range(1,max(hist.values(),default=0)+1):
            width=sum(v>=level for v in hist.values())
            for i,n in enumerate(SIZES):
                layers[i]+=max(width-n,0)
    assert layers==floor and maximum==max(map(len,counts))
    return floor+[maximum]


def main():
    start=time.perf_counter()
    keys=[]
    for order in ORDERS:
        picks,word=key(order)
        ranks=replay(order,picks)
        keys.append((word,ranks))
        for s in (1,-1):
            plant=[[(37*x+11)%83 for x in encode(txt,ranks,s)] for txt in verse()]
            assert summary(plant,word,ranks)[0]==0
        assert summary([[i] for i in range(31)],word,ranks)==[1,0,0,31]
    packet=[s[2:] for s in inputs()]
    out=[]
    for size in (9,3,1):
        pool=[]
        for indices in combinations(range(9),size):
            rows=[packet[i] for i in indices]
            vals=[summary(rows,*k) for k in keys]
            out.append(dict(indices=indices,n=sum(map(len,rows)),values=vals))
            pool.extend(vals)
        print(size, [min(v) for v in zip(*pool)], [max(v) for v in zip(*pool)],pool[:2])
    secs=time.perf_counter()-start
    print(secs)
    (OUT/'groups.json').write_text(json.dumps(dict(subsets=out,seconds=secs))+'\n')


if __name__=='__main__':
    main()
