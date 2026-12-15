"""Batch 47 return times with independent physical checks on a fixed subsample."""
from collections import Counter
import statistics
import time
import core as c

tic = time.monotonic()
rows = []
for j in range(3):
    B,S = c.BASE[j!=0], c.MOVES[j]
    for d in range(6):
        label = c.STOPS[j]+'.'+c.SIGNS[d]
        for lang,act in c.STRATA:
            book,alphabet = c.W.TEXT[lang]
            bank = c.m.banks(tuple(S),len(alphabet))
            for k in range(1,5):
                rand = c.rng('X4',label,lang,act,k)
                counts = Counter()
                same = quick = 0
                for i in range(2000):
                    a,b = c.V.make_pair(rand,book,k)
                    key = c.key(rand,S,bank,act)
                    x,fx,hx = c.encode(a,B,d,key,True)
                    y,fy,hy = c.encode(b,B,d,key,True)
                    assert x[:20]==y[:20] and x[20]!=y[20]
                    assert not c.V.has_double(x) and not c.V.has_double(y)
                    r = c.V.xq([g!=h for g,h in zip(x[20:],y[20:])],4) or 41
                    assert r == next((u for u in range(1,41) if x[20+u:24+u]==y[20+u:24+u]),41)
                    if hx[20+k]==hy[20+k]:
                        same += 1
                        quick += r<=4
                    if i%100==0:
                        assert (x,fx)==c.physical(a,B,d,S,key)
                        assert (y,fy)==c.physical(b,B,d,S,key)
                    counts[r]+=1
                med = statistics.median(counts.elements())
                rows.append([label,lang,act,k,med if med<=40 else '>40',
                             sum(counts[v] for v in range(1,5)),same,quick,counts[41]]+
                            [counts[v] for v in range(1,41)])
        print(label,len(rows),round(time.monotonic()-tic,2),flush=True)
c.m.table('forks.tsv',['move','lang','act','k','median','le4','h_equal','h_equal_le4','censored']+
          list(range(1,41)),rows)
