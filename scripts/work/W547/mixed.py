from base import *
from time import perf_counter
import subprocess
start=perf_counter()
_,_,wins=inputs()
stats={}
with (D/'capacity.in').open() as f:
    run=subprocess.Popen([D/'mixed'],stdin=f,stdout=subprocess.PIPE,text=True)
    for i,line in enumerate(run.stdout):
        z,k,v,w=i//100,i//50%2,i//25%2,i%25
        p,j,_,shape,scopes=wins[w]
        stats[f'{z//2} {LANG[z%2]} {k+1} {v} {N[p]} {j}']=list(map(int,line.split()))
        if w==24:print(i,[sum(q[h] for q in list(stats.values())[-25:]) for h in range(3)],flush=True)
    assert run.wait()==0 and len(stats)==400
save('mixed.json',dict(stats=stats,seconds=perf_counter()-start))
