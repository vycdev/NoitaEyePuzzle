"""Audit maximum finite delays by literal lookup tables."""
from draws import *
import subprocess,time
from collections import Counter
start=time.process_time()
lines=subprocess.check_output([str(BULK/'runs')],text=True).splitlines()
cpu=float(lines.pop())
assert len(lines)==64*9
out=[]
for i,l in enumerate(lines):
    a,b=running.PAIRS[i//9]
    x,y,*hist=map(int,l.split())
    n=29 if i%9<4 else 82
    d={k:v for k,v in enumerate(hist) if v}
    finite=[t for t in d if t<81]
    if finite:
        if i%9==8:z=w=x
        else:z,w=audit.scan([y,x,y],a,b,False)[1:]
        states=list(range(n))
        def labels():return {(p*a+b)%40 for p in states}
        t=0
        while len(labels())>1:
            states=[audit.TABLES[(p*a+b)%40].index(z if t%2==0 else w) for p in states]
            t+=1
            assert t<=80
        assert t==max(finite)
    out.append([[x,y],{str(k):v for k,v in d.items()}])
for i in range(9):
    c=Counter()
    for _,h in out[i::9]:c.update(h)
    print(i,sum(c.values()),c['81'],max([int(k) for k in c if k!='81'],default=None))
write(OUT/'runs.json',dict(data=out,cpu=[cpu,time.process_time()-start]))
