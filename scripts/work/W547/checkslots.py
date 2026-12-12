from base import *
from replay import windows,parse
from free import joined
from time import perf_counter
import subprocess
t=perf_counter()
stats=json.loads((O/'capacity.json').read_text())['stats']
with (D/'capacity.in').open() as f:
    run=subprocess.run([D/'slots'],stdin=f,text=True,capture_output=True,check=True)
replay=run.stdout.splitlines()
assert len(replay)==len(stats)==100
for name,row in zip(stats,replay):
    assert list(map(int,row.split()))==[stats[name].get(field,0) for field in ('n','classes','feasible','suffix2')]
for i in ('0','1'):
    for l in LANG:
        print(i,l,[sum(v.get(k,0) for key,v in stats.items() if key.startswith(i+' '+l)) for k in ('n','classes','feasible','suffix2')])
# Replay strict interior failure on every weak hit using sorted occurrence lists.
def signature(rows):
    where=defaultdict(list)
    for i,row in enumerate(rows):
        for v in row:where[v].append(i)
    return sorted(where.values())
cases=list(windows())
source=[parse(),joined()]
weak=[]
for line in run.stderr.splitlines():
    z,r,w,s=map(int,line.split())
    p,j,shape,y=cases[w]
    runo=source[z//2][LANG[z%2]][r-1]
    cuts=list(accumulate(map(len,runo),initial=0))
    mid=[i for i in range(len(runo)) if s<cuts[i] and cuts[i+1]<s+len(y)]
    assert mid
    target=signature([y[cuts[i]-s:cuts[i+1]-s] for i in mid])
    for k in [1,2]:assert target!=signature([codes(runo[i],k) for i in mid])
    weak.append([z,r,w,s])
assert len(weak)==sum(d['feasible'] for d in stats.values())
save('checkslots.json',dict(records=len(replay),weak=weak,seconds=perf_counter()-t))
