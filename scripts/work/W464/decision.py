"""End-to-end calibration of the original decision on the 48 exact plants."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
from math import comb, factorial
import random, json, time
from screen import OUT, BOOKS, plant, replay
from replay import independent

def gaps(x):
    last={}
    a=bytearray()
    for i,c in enumerate(x):
        a.append(i-last.get(c,i))
        last[c]=i
    return bytes(a)

def no_hit(n,pairs):
    # The compatibility graph for a fixed bijective pattern is a union of
    # complete bipartite components. Count nonattacking rook placements.
    left=defaultdict(set)
    for i,j in pairs: left[i].add(j)
    components=Counter(frozenset(v) for v in left.values())
    assert sum(map(len,components))==len(set(j for _,j in pairs))
    poly=[1]
    for rights,a in components.items():
        b=len(rights)
        nxt=[0]*(len(poly)+min(a,b))
        for k,r in enumerate(poly):
            for m in range(1+min(a,b)):
                nxt[k+m]+=r*comb(a,m)*comb(b,m)*factorial(m)
        poly=nxt
    return sum(Fraction((-1)**k*r,comb(n,k)*factorial(k)) for k,r in enumerate(poly))

def run():
    start=time.monotonic()
    toy={(0,2),(1,3),(1,4),(3,3),(3,4)}
    assert no_hit(5,toy)==Fraction(sum(not any(p[i]==j for i,j in toy)
        for p in permutations(range(5))),120)
    original=json.loads((OUT/'screen.json').read_text())['plants']
    gen=random.Random(464)
    noise=random.Random(464410)
    windows={}
    pools={}
    needed=[set(),set()]
    data=[]
    for lang in BOOKS:
        runes=list(independent(lang))
        for cut in (0,1): pools[lang,cut]=[]
        for ri,(s,cuts,_) in enumerate(runes,1):
            windows[lang,ri-1]=s
            for i in range(len(s)-45):
                pools[lang,cuts[i+28]].append(65536*(ri-1)+i)
        def win(z):
            ri,i=divmod(z,65536)
            return windows[lang,ri][i:i+46]
        for split in (False,True):
            for case in range(12):
                cut=case%2
                z,w=gen.sample(pools[lang,cut],2)
                if not split: w=z
                ref=original[len(data)]
                for tag,offset in [('left',z),('right',w)]:
                    r=ref[tag]
                    assert (r['runo']-1,r['start'])==divmod(offset,65536)
                x=win(z)[:28]+win(w)[28:]
                packet=plant(x,gen)
                a,b=gaps(packet[1][0]),gaps(packet[2][0])
                needed[0].add(a)
                needed[1].add(b)
                data.append((packet,a,b,ref))
    index=defaultdict(list)
    for key,pool in pools.items():
        for z in pool:
            s=windows[key[0],z//65536]
            i=z%65536
            for side,x in enumerate((s[i:i+28],s[i+28:i+46])):
                code=gaps(x)
                if code in needed[side]: index[key,side,code].append((z,x))
    rows=[]
    for packet,a,b,ref in data:
        blanks=Fraction(1)
        nleft=nright=matches=continuous=0
        banks=[0]*399
        target=gaps(packet[0])
        roots=[]
        for j,d in enumerate(target):
            roots.append(roots[j-d] if d else j)
        score=sum(r<28 for r in roots[28:])
        assert score==ref['predictions']
        for key,pool in pools.items():
            left=index[key,0,a]
            right=index[key,1,b]
            nleft+=len(left)
            nright+=len(right)
            valid=set()
            for z,x in left:
                for w,y in right:
                    ok=gaps(x+y)==target
                    assert replay(x+y,packet)==ok
                    if ok:
                        valid.add((z,w))
                        continuous+=z==w
            matches+=len(valid)
            blanks*=no_hit(len(pool),valid)
            for k in range(399):
                for (z,_),w in zip(left,noise.sample(pool,len(left))):
                    if (z,w) in valid: banks[k]=score
        assert continuous==ref['continuous'] and matches>0
        obs=score if continuous else 0
        p=(1+sum(q>=obs for q in banks))/400
        rows.append(dict(left=nleft,right=nright,compatible=matches,continuous=continuous,
                      predictions=score,split=ref['split'],lang=ref['lang'],p=p,
                      exact_exchange=float(1-blanks),positive_banks=sum(v>0 for v in banks),
                      lead=bool(continuous and obs>=6 and p<=.05)))
    print(Counter((r['split'],r['lead']) for r in rows),max(r['exact_exchange'] for r in rows),
          sum(r['positive_banks'] for r in rows))
    (OUT/'decision.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start),indent=1)+'\n')
if __name__=='__main__': run()
