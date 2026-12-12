from base import *
from time import perf_counter
import subprocess
start=perf_counter()
rows=json.loads((O/'free.json').read_text())['rows']
with (D/'free.in').open() as f:
    run=subprocess.Popen([D/'omit'],stdin=f,stdout=subprocess.PIPE,text=True)
    stats=[]
    for line in run.stdout:
        z,b,c,*v=map(int,line.split())
        assert len(v)==50 and z==len(stats)*2
        assert v[::2]==[t[0] for t in rows[z]['triples']]
        print(z,b,c,sum(v[::2]),sum(v[1::2]),flush=True)
        stats.append(dict(index=z,cumulativeBranches=[b,c],starts=v[::2],hits=v[1::2]))
    assert run.wait()==0 and len(stats)==8
save('omit.json',dict(stats=stats,seconds=perf_counter()-start))
