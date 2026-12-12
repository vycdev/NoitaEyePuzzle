"""Exact deterministic wrong-seed margins and full-support witnesses."""
from collections import Counter
import random
from running import clock, emit, LENGTHS, ROOT, ranks, census
import replay497 as audit
from model import write, packet_shape

def study(width):
    # delta = true schedule minus alternative schedule.
    weights = [sum(n>i for n in LENGTHS) for i in range(1,136)]
    choices = [[x for x in range(width) if (x+d)%82 < 29] for d in range(82)]
    forced = [not c for c in choices]
    assert forced == [29<=d<=82-width for d in range(82)]
    vals,dist = {},Counter()
    for i in range(1,6724):
        k = divmod(i,82)
        s = clock(*k)
        assert s == audit.shift(k)
        margin = sum(w for w,t in zip(weights,s) if forced[t])
        bad = {j for j,t in enumerate(s,1) if 29<=t<=82-width}
        assert margin == sum(sum(j<n for j in bad) for n in audit.LENS)
        vals[k] = margin
        dist[sum(w for w,t in zip(weights,s) if t)] += 1
    m = min(vals.values())
    keys = [k for k in vals if vals[k]==m]
    rng = random.Random(497+width)
    for attempt in range(1,257):
        k = keys[0]
        u,v = rng.randrange(82),rng.randrange(82)
        true = [u,v,0]
        rival = [(u-k[0])%82,(v-k[1])%82,0]
        s = clock(*k)
        text = [[0]+[rng.choice(choices[d] or range(width)) for d in s[:n-1]]
                for n in LENGTHS]
        wire = emit(text,true)
        if len(set(sum(wire,[])))==83:
            break
    packet_shape(wire)
    assert audit.forward(text,true) == wire
    y = audit.invert(wire,rival)
    assert audit.forward(y,rival)==wire and sum(x>=29 for b in y for x in b)==m
    costs = census(ranks(wire))
    assert costs == audit.other_counts(wire) and sorted(costs)[:2]==[0,m]
    return dict(width=width,margin=m, minimizers=keys, margins=sorted(Counter(vals.values()).items()),
                distance=sorted(dist.items()), rank_radius=(m-1)//2, wire_radius=(m-1)//4,
                witness=dict(proposal=attempt,key=true,rival=rival,plain=text))

if __name__=='__main__':
    data = [study(n) for n in (26,29)]
    for row in data:
        print(row['width'],row['margin'],len(row['minimizers']),row['minimizers'][:5],
              row['distance'][:4],row['witness']['proposal'])
    write(ROOT/'results/work/W497/margin.json',data)
