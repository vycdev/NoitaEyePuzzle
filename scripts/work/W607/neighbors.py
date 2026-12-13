from trial import src,rng,OUT
from audit import book,wire
import time,subprocess,json
from collections import Counter
import re
def plant(i,k):
    g=rng('neighbor'+str(k),i)
    labels=g.sample(range(83),83)
    allowed=set(labels[4:4+4*k]+labels[80:])
    edges=Counter()
    for n in src.lens:
        prev=None
        for j in range(n):
            x=g.randint(1,22)
            if prev in allowed and g.random()<0.5: x=0
            r=labels[x*4+g.randrange(4)] if x<20 else labels[x+60]
            if prev is not None and r in labels[:4]: edges[prev]+=1
            prev=r
    assert edges and set(edges)<=allowed and len(edges)<=4*k+3
tic=time.perf_counter()
for k in range(1,5):
    for i in range(1,25): plant(i,k)
rows=dict(src.books())['FI']
bad=[(j+1,i) for j,t in enumerate(rows) for i,c in enumerate(t) if c=='G' and (not i or t[i-1]!='N')]
alt=[(j+1,m.start()) for j,t in enumerate(book(False)) for m in re.finditer('(?<!N)G',''.join(filter(str.isalpha,t)))]
assert bad==alt
print(bad,flush=True)
Y=wire()[1]
s=[x for y in Y for x in [len(y)]+y]
lines=subprocess.check_output(['generated/work_W607/neighbors'],input=' '.join(map(str,s)),text=True)
v=[list(map(int,l.split())) for l in lines.splitlines()]
print([r[:2] for r in v],time.perf_counter()-tic)
assert v[1][0]==json.loads((OUT/'rare.json').read_text())['extra'][1]
(OUT/'neighbors.json').write_text(json.dumps(dict(bad=bad,results=v)))
