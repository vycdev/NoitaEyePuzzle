from base import *
from time import perf_counter
import subprocess
start=perf_counter()
with (D/'capacity.in').open() as f:
    lines=subprocess.check_output([D/'incidence'],stdin=f,text=True).splitlines()
assert len(lines)==200
_,_,win=inputs()
prior=json.loads((O/'capacity.json').read_text())['stats']
out={}
for i,line in enumerate(lines):
    z,w,k=i//50,i//2%25,i%2
    p,j,a,shape,s=win[w]
    key=f'{z//2} {LANG[z%2]} {N[p]} {j}'
    expected=prior[key]
    v=list(map(int,line.split()))
    assert v[0]==expected['n'] and v[3]<=expected.get(('feasible','suffix2')[k],0)
    out[key+' '+str(k+1)]=v
for z in range(4):
    print(z,[sum(row[i] for row in list(out.values())[50*z:50*z+50]) for i in range(7)])
save('incidence.json',dict(stats=out,seconds=perf_counter()-start))
