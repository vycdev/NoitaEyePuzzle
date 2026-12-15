"""One process, proof checker in memory. Zero means checked contradiction."""
import subprocess
from contextlib import contextmanager
from model import D,GEN

@contextmanager
def process(exe='rows'):
    with subprocess.Popen([str(GEN/exe)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        try:
            yield p
        finally:
            p.stdin.close()
            assert p.wait()==0


def decide(p,m,edges,rev,limit=(5,10),extra=()):
    assert all(0<=mask<1<<m for mask in edges.values())
    assert edges=={e:D.bits(s) for e,s in rev.items()}
    if not all(edges.values()):
        return dict(F='edge',a=0,b=0),None
    n = max((v for a,v in edges),default=-1)+1
    data = [f'{m} {n} {len(edges)} {limit[0]} {limit[1]}']
    data.extend(f'{u} {v} {mask}' for (u,v),mask in edges.items())
    data.extend(f'{u} {v} {sum(1<<d for d in s)}' for (u,v),s in rev.items())
    data.extend(extra)
    p.stdin.write('\n'.join(data)+'\n')
    p.stdin.flush()
    status,ns,nc,a,b,components,*values = p.stdout.readline().split()
    out = dict(F={'-1':'UNKNOWN','1':'yes','0':'proof'}[status],nodes=int(ns),checked=int(nc),
               a=float(a),b=float(b),components=int(components))
    if status=='0':
        assert ns==nc
    if status!='1':
        return out,None
    assert len(values)==n
    sol = dict(enumerate(map(int,values)))
    D.verify(m,rev,sol,None)
    return out,sol
