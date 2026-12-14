"""Complement singleton count by weighted packing of mutually compatible pools."""
from common import *
import subprocess
def pools(cons,n):
    triples=[(b,y,t) for b in sorted(cons) for y,t in cons[b]]
    T=max(t for b,y,t in triples)+1
    inp=f'{n} {T} {len(triples)}\n'+''.join('%d %d %d\n'%row for row in triples)
    r=subprocess.run([GEN/'pools'],input=inp,text=True,capture_output=True,check=True)
    return [tuple(map(int,line.split())) for line in r.stdout.splitlines()],int(r.stderr)

def pack(cons,n,q,s,budget=60):
    triples=[(b,y,t) for b in sorted(cons) for y,t in cons[b]]
    T=max(t for b,y,t in triples)+1
    inp=f'{n} {T} {len(triples)} {len(q)} {int(s=="R")} {budget}\n'+''.join('%d %d %d\n'%row for row in triples)
    inp+=''.join(' '.join(map(str,(len(g),)+g))+'\n' for g in q)
    r=subprocess.run([GEN/'pack'],input=inp,text=True,capture_output=True,check=True)
    stats,best=r.stdout.splitlines()
    chosen=[q[int(i)] for i in best.split()]
    ms,nodes,edges,cap,prep,cpu=stats.split()
    assert sum(len(g)-1 for g in chosen)==int(ms)
    return dict(saving=int(ms),nodes=int(nodes),edges=int(edges),cap=int(cap),prepare=float(prep),cpu=float(cpu)),chosen
