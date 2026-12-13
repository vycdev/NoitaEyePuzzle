"""Small direct interior checks, including lack of suffix closure under reset."""
from draws import *
import subprocess, time
start=time.process_time()
def longest(a,b,row,mode):
    # Directly try actual incoming pairs for tick one and follow fixed emissions.
    left=running.PAIRS[a]
    right=running.PAIRS[b]
    x=row[0]
    shared=running.mix(row,left)[1:]
    def value(p,q):
        z=running.mix([p,x],left)[1]
        r=running.mix([q],right)[0]
        y=audit.scan([r,z]+shared,*right,True)[1:]
        return next((i for i,t in enumerate(y) if t>=29 or (mode=='same' and t!=row[i])),len(row))
    if mode=='free':
        return max(next((i for i,t in enumerate(audit.scan([z]+shared,*right,True)) if t>=29),len(row)) for z in range(82))
    if mode=='reset':return value(0,0)
    return max(value(p,q) for p in range(29) for q in range(29))

example=None
for a in range(64):
    for b in range(64):
        if a==b:continue
        for x in range(1,29):
            row=[1,x]
            if longest(a,b,row,'reset')==2 and longest(a,b,[x],'reset')==0:
                example=[a,b,x]
                break
        if example:break
    if example:break
assert example
rng=rng_for('W614','tiny')
rows=[[rng.randrange(29) for _ in range(55)] for i in range(9)]
# Plant repeated strings admitting both short and long histories.
rows[0][7:45]=[0]*38
rows[1][11:41]=[0,1]*15
feed='\n'.join(' '.join(map(str,[len(t),*t])) for t in rows*2)
lines=subprocess.check_output([str(BULK/'interior')],input=feed,text=True).splitlines()
assert lines[:6]==lines[6:12]
records=[]
for j,mode in enumerate(['reset','same','interior','free']):
    rec=list(map(int,lines[j].split()))
    best,_,_,_,a,b,r,s=rec
    row=rows[r-17]
    assert longest(a,b,row[s:],mode)==best
    records.append(rec)
write(OUT/'tiny.json',dict(example=example,records=records,cpu=[time.process_time()-start,float(lines[-1])]))
print(example,records)
