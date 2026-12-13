"""Conservative selector bounds. Count nonletters, permit arbitrary block entries."""
from draws import *
import math,time,subprocess
start=time.process_time()
books,counts,replay=sources()
cases=generate(books,'development',False)
feed='\n'.join(' '.join(map(str,[len(b)-1,*b[1:]])) for c in cases for b in c['plain'])
lines=subprocess.check_output([str(BULK/'margin')],input=feed,text=True).splitlines()
cpu=float(lines.pop())
assert len(lines)==4*4032
it=iter(lines)
res=[]
for c in cases:
    lang=c['language']
    size,_,contexts=replay[lang]
    # One extra micro-nat for rounding.
    base=1+math.ceil(-1e9*audit.score(c['plain'],replay[lang]))
    increase=4*(1+math.ceil(1e6*math.log(size+max(contexts.values()))))
    rows=[]
    for a in range(64):
        rivals=[(b,list(map(int,next(it).split()))) for b in range(64) if b!=a]
        assert all(len(v)==31 for b,v in rivals)
        worst=[min((v[t],b) for b,v in rivals) for t in range(31)]
        margins=[v*20723265-base-t*increase for t,(v,b) in enumerate(worst)]
        radius=max(t for t,x in enumerate(margins) if x>10000)
        rows.append([radius,margins[20],*worst[20],margins[radius]])
    print(lang,base,increase,min(rows),max(rows),sum(r[0]>=20 for r in rows),flush=True)
    res.append(dict(base=base,increase=increase,keys=rows))
write(OUT/'margin.json',dict(records=res,cpu=[time.process_time()-start,cpu]))
