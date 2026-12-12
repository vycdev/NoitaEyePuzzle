"""Reconstruct packets, expand the inverse operator and retally all runs."""
import hashlib
import json
import random
import time
from history import A, carrier
from pathlib import Path

OUT = Path('results/work/W488')
ARMS = [(k,s,b) for k in ['SANGUINARIUM','SANGUISEXSANGUIS']
        for s in [1,-1] for b in ['M','P','C']]


def expand(row,k,s,b):
    m = len(k)
    inputs = []
    out = []
    for t,v in enumerate(row):
        if t<m:
            v -= ord(k[t])-65
        elif b=='M':
            v -= row[t-1]
        elif b=='C':
            v -= row[t-m]
        inputs.append(v)
        val = v if b=='C' else sum((-s)**j*inputs[t-j*m] for j in range(1+t//m))
        out.append(A[s*val%83])
    return ''.join(out)


def runs(texts):
    best = (0,0,0)
    for i,text in enumerate(texts):
        n = 0
        for t,x in enumerate(text):
            n = n+1 if x.isalpha() or x==' ' else 0
            if n>best[0]:
                best = (n,i,t+1-n)
    return best


def fisher(x,rng):
    a = x.copy()
    for i in range(len(x)-1,0,-1):
        j = rng.randrange(i+1)
        a[i],a[j] = a[j],a[i]
    return a


def draw(packet,marker,law,index):
    rng = random.Random(int(hashlib.sha256(('W488|%s|%d'%(law,index)).encode()).hexdigest(),16))
    if law=='labels':
        ids = [x for x in range(83) if x!=marker]
        table = dict(zip(ids,fisher(ids,rng)))
        table[marker] = marker
        assert sorted(table.values())==list(range(83))
        return [[table[v] for v in row] for row in packet]
    sample = []
    for row in packet:
        while True:
            x = fisher(row,rng)
            y = [marker]+x
            if all(y[t]!=y[t-1] for t in range(1,len(y))):
                sample.append(x)
                break
    return sample


def main():
    start = time.perf_counter()
    raw,chart = carrier()
    packet = [[chart.index(v) for v in row[2:]] for row in raw]
    orig = json.loads((OUT/'screen.json').read_text())
    for law,total in [('N',99),('labels',999)]:
        best = None
        values = []
        for i in range(total+1):
            sample = draw(packet,chart.index(66),law,i) if i else packet
            scores = []
            for j,arm in enumerate(ARMS):
                text = [expand(row,*arm) for row in sample]
                n,p,t = runs(text)
                item = dict(text=text,arm=list(arm),run=n,panel=p,start=t)
                if i==0:
                    assert item==orig['actual'][j]
                elif best is None or n>best['run']:
                    best = dict(item,case=i)
                scores.append(n)
            if i:
                values.append(scores)
            else:
                obs = max(scores)
        if law=='N':
            assert best==orig['best'] and values==orig['null']
        else:
            (OUT/'labels.json').write_text(json.dumps(dict(best=best,null=values),ensure_ascii=False)+'\n')
            print(best['arm'],best['case'],*best['text'],sep='\n')
        print(law,obs,sum(max(r)>=obs for r in values),best['run'],time.perf_counter()-start)


if __name__=='__main__':
    main()
