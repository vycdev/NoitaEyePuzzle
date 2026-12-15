"""Batch 47 return statistic, stratified by source, activity and edit length."""
import time
from collections import Counter
import common as c


def run():
    start = time.monotonic()
    rows = []
    for lang,(text,alphabet) in c.W.TEXT.items():
        for act in (50,100):
            for k in range(1,5):
                h = Counter()
                rand = c.rng('X4',lang,act,k)
                rejected = 0
                for i in range(2000):
                    j = i%12
                    B,head = c.base(j),c.W.EYES[0][:c.CELLS[j][2]]
                    a,b = c.V.make_pair(rand,text,k)
                    while True:
                        K = c.key(rand,len(alphabet),act/100)
                        if c.reset(B,head)[K[0][a[0]]]!=head[-1]:
                            break
                        rejected += 1
                    x,y = [c.encode(tx,B,head,K,c.fixed(j//2))[len(head):] for tx in (a,b)]
                    assert x[:20]==y[:20] and x[20]!=y[20]
                    assert not c.V.has_double(x) and not c.V.has_double(y)
                    diff = [u!=v for u,v in zip(x[20:],y[20:])]
                    r = c.V.xq(diff,4) or 41
                    assert r==next((j for j in range(1,41) if x[20+j:24+j]==y[20+j:24+j]),41)
                    h[r] += 1
                seq = sorted(h.elements())
                rows.append([lang,act,k,rejected,(seq[999]+seq[1000])/2,sum(h[i] for i in range(1,5)),h[41]]
                            +[h[i] for i in range(1,41)])
                print(rows[-1][:7],flush=True)
    c.m.table('forks.tsv',['language','activity','k','redraws','median','le4','censored']+list(range(1,41)),rows)
    print('elapsed',time.monotonic()-start)


if __name__=='__main__':
    run()
