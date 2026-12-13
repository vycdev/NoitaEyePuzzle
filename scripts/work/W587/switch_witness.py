from switch import *
from itertools import accumulate
from bisect import bisect_right

t=perf_counter()
y=eyes()[0][0]
ri,s=json.loads((OUT/'switch.json').read_text())['results']['FI-exact'][0]['examples'][0]
runs=book('FI')
abc=alphabet(runs)
words=runs[ri-1]
starts=[0]+list(accumulate(len(w)+1 for w in words))
i=bisect_right(starts,s)-1
j=bisect_right(starts,s+len(y)-1)
chosen=words[i:j]
sizes=tuple(map(len,chosen))
p=s-starts[i]
hits=[]
for orientations in product([0,1],repeat=j-i):
    x=spell(sizes,orientations)[p:p+len(y)]
    tags=[(v,y[h]) for h,v in enumerate(x) if v]
    if len(set(tags))!=len({v for v,b in tags}):continue
    if len({v for v,b in tags})!=len({b for v,b in tags}):continue
    if not {b for v,b in tags}.isdisjoint({y[h] for h,v in enumerate(x) if not v}):continue
    assert flags(x,y,127,range(len(y)))==15
    marked=b''.join(independent(w,'post' if o else 'pre',abc) for w,o in zip(chosen,orientations))[p:p+len(y)]
    assert match(marked,y)[0]<len(y)
    hits.append(dict(orientations=orientations,byLength=len(set(zip(sizes,orientations)))==len(set(sizes)),
                     markers=len(tags),prefix=match(marked,y)[0]))
assert hits
print(sizes,p,len(hits),sum(v['byLength'] for v in hits),hits[:1])
dump('switch_witness.json',dict(run=ri,start=s,lengths=sizes,offset=p,hits=hits,seconds=perf_counter()-t))
