from common import eyes,OUT,TMP,PANELS
from parse import grammar
from itertools import combinations
from collections import defaultdict, Counter
import json,subprocess
rows,_=eyes()
cs=list(map(Counter,rows))
def panels(m):
    return [PANELS[i] for i in range(9) if m>>i&1]

def tests(m):
    js=[i for i in range(9) if m>>i&1]
    groups=defaultdict(list)
    for x in range(83): groups[tuple(cs[i][x] for i in js)].append(x)
    pairs=[]
    for v,lst in groups.items():
        if not any(v): continue
        for a,b in combinations(lst,2):
            for x,y in [(a,b),(b,a)]:
                if all(grammar(rows[i],(x,y),(-1,-2)) for i in js):
                    pairs.append((x,y,sum(bool(k) for k in v)))
    hits=[[],[]]
    for (a,b,u),(c,d,v) in combinations(sorted(pairs),2):
        if len({a,b,c,d})<4 or not all(cs[i][a]+cs[i][c] for i in js): continue
        states=[grammar(rows[i],(a,b),(c,d)) for i in js]
        if all(states) and max(states)==2:
            hits[0].append((a,b,c,d))
            if min(u,v)>=3: hits[1].append((a,b,c,d))
    return hits,len(groups)

packet=' '.join(str(x) for r in rows for x in (len(r),*r))
replay=list(map(int,subprocess.check_output([TMP/'subsets'],input=packet,text=True).split()))
by_mask={}
cert=[]
for m in range(1,512):
    h,n=tests(m)
    assert [len(z) for z in h]==[replay[m],replay[512+m]]
    by_mask[m]=h
    if n==83: cert.append(m)
out={}
for i in range(2):
    sizes=Counter()
    for m,h in by_mask.items():
        if h[i]: sizes[len(panels(m))]+=len(h[i])
    top=max(sizes,default=0)
    out[str(1+2*i)]=dict(counts=sizes,subsets=Counter(len(panels(m)) for m,h in by_mask.items() if h[i]),
      best={','.join(panels(m)):h[i] for m,h in by_mask.items() if len(panels(m))==top and h[i]})
k=min(len(panels(m)) for m in cert)
out['certificate']=[panels(m) for m in cert if len(panels(m))==k]
out['vectors']={x:[c[x] for c in cs] for x in range(83)}
print(out['1']['counts'],out['3'],len(out['certificate']),out['certificate'][0])
(OUT/'subsets.json').write_text(json.dumps(out)+'\n')
