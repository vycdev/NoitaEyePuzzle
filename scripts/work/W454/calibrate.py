"""Fresh joint null calibration. Pack 27 signed score fields per split."""
import csv
import json
import random
from collections import Counter
from functools import lru_cache
from time import perf_counter
from screen import E, OUT, PROBES, SPLITS, read, common, fixture
from power import canonical
from subsets import SIZES, counts

FULL=511
MASKS=[sum(1<<j for j in s) for s in SPLITS]
BITS=[bin(i).count('1') for i in range(512)]
M=SPLITS.index(E)
# Each field receives 297 terms of magnitude <= 240.
# Subtract bias after summation. No field can carry or borrow.
WIDTH=18
BIAS=256
FIELD=(1<<WIDTH)-1


@lru_cache(None)
def pack(sig):
    e=[i for i,(n,m) in enumerate(sig) for _ in range(n)]
    w=[i for i,(n,m) in enumerate(sig) for _ in range(m)]
    pair=single=0
    for side,other in [(e,w),(w,e)]:
        for i,v in enumerate(side):
            a=set(side[:i]+side[i+1:])
            if not a&set(other):
                single+=(v in a)-(v in other)
    for i,v in enumerate(e):
        a=set(e[:i]+e[i+1:])
        for j,u in enumerate(w):
            b=set(w[:j]+w[j+1:])
            if not a&b:
                pair+=(v in a and u in b)-(v in b and u in a)
    fields=[single,pair,0]
    for k in SIZES:
        eh,em,_,wh,wm,_=counts(sig)[k]
        fields.extend((eh-em,wh-wm))
    assert all(abs(n)<=240 for n in fields)
    return sum((n+BIAS)<<(i*WIDTH) for i,n in enumerate(fields))


@lru_cache(None)
def table(x):
    groups=[sum(1<<j for j,v in enumerate(x) if v==u) for u in set(x)]
    vectors=[]
    for east in MASKS:
        west=FULL^east
        signature=tuple(sorted((BITS[east&g],BITS[west&g]) for g in groups))
        t=0
        for hold in (7,56,448):
            active=FULL^hold
            val=0
            for g in groups:
                if g&active&east and g&active&west:
                    val=0
                    break
                if g&hold:
                    val+=((BITS[g&hold&east]-BITS[g&hold&west])*
                          (bool(g&active&east)-bool(g&active&west)))
            t+=val
        vectors.append(pack(signature)+(t<<(WIDTH*2)))
    return vectors


def ranks(vals):
    # Last position in a descending group counts ties inclusively.
    rank={v:i for i,v in enumerate(sorted(vals,reverse=True),1)}
    return [rank[v] for v in vals]


def evaluate(cells):
    totals=[0]*126
    peaks=[-999]*126
    for r in range(8):
        vec=[table(canonical(x)) for (u,c),x in cells.items() if u==r]
        row=[sum(z) for z in zip(*vec)]
        peaks=[max(v,(t&FIELD)-BIAS*len(vec)) for t,v in zip(row,peaks)]
        totals=[a+b for a,b in zip(totals,row)]
    fields=[[(v>>(WIDTH*i)&FIELD)-BIAS*len(cells) for v in totals] for i in range(27)]
    primary,pair,triple=fields[:3]
    block=[peaks,pair,triple]
    br=list(zip(*(ranks(v) for v in block)))
    sizes=[]
    ok=[]
    for j,(a,b) in enumerate(SIZES):
        sides=list(zip(*fields[3+2*j:5+2*j]))
        sizes.append(ranks([(4-b)*e+(5-a)*w for e,w in sides]))
        ok.append([e>0 and w>0 for e,w in sides])
    best=list(map(min,zip(*sizes)))
    minrank=ranks([-v for v in best])
    flags=Counter()
    physical={}
    for i,rank in enumerate(ranks(primary)):
        rejected=set()
        for j,k in enumerate(sorted(range(3),key=br[i].__getitem__)):
            if (3-j)*br[i][k]>6:
                break
            if block[k][i]>0:
                rejected.add(k)
        sub=minrank[i]<=6 and any(sizes[j][i]==best[i] and ok[j][i] for j in range(12))
        row=dict(primary_rank=rank<=6,blocked=bool(rejected),triple=2 in rejected,subset=sub,
                 triple_subset=sub and 2 in rejected,blocked_subset=sub and bool(rejected))
        flags.update(row)
        if i==M:
            physical=row.copy()
            own=[False,False]
            both=True
            for p,x in cells.items():
                a,b=set(x[::2]),set(x[1::2])
                clean=not a&b
                if clean:
                    own[0]|=len(a)<5
                    own[1]|=len(b)<4
                if p in PROBES:
                    both &= clean and x[8] in x[:8:2]
            physical['primary_full']=rank<=6 and both and all(own)
    assert max(flags.values())<=6
    diagnostics=dict(score=primary[M],peak=peaks[M],pair=pair[M],triple=triple[M],
                     subset_tail=minrank[M],subset_best=best[M],ranks=br[M])
    return physical,flags,diagnostics


if __name__=='__main__':
    start=perf_counter()
    boards=read()
    checks=json.loads((OUT/'blocks.json').read_text())
    mr=json.loads((OUT/'minrank.json').read_text())
    for tag in ('shared','separate'):
        ph,c,d=evaluate(common(fixture(boards,tag=='separate')))
        assert all(d[k]==checks[tag]['physical'][k] for k in ('score','peak','pair','triple'))
        assert list(d['ranks'])==[checks[tag]['tails'][k][0] for k in ('peak','pair','triple')]
        assert d['subset_tail']==mr[tag]['tail'] and c['subset']==mr[tag]['flags_over_126']
        assert ph['primary_full']==(tag=='separate')
        print(tag,ph,c,d,flush=True)
    total=Counter()
    conditional=Counter()
    rng=random.Random(45405)
    with (OUT/'calibrate.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        for rep in range(512):
            data=common([{p:rng.randrange(5) for p in sorted(b)} for b in boards])
            ph,c,d=evaluate(data)
            if rep==0:
                writer.writerow(['trial',*ph,*['all_'+key for key in c]])
            writer.writerow([rep,*map(int,ph.values()),*c.values()])
            total.update(ph)
            conditional.update(c)
    out=dict(physical=total,conditional=conditional,elapsed=perf_counter()-start,
             n=512,patterns=table.cache_info().currsize,signatures=pack.cache_info().currsize)
    print(out)
    (OUT/'calibrate.json').write_text(json.dumps(out,indent=2)+'\n')
