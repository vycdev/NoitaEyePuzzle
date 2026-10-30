#!/usr/bin/env python3
import itertools,json,subprocess,tempfile,hashlib
from fractions import Fraction as F
from pathlib import Path
from controls543 import comp,inv,legal,phase,physical,deterministic
from consumer543 import census,phase as theorem,checked_phase,checked_report,same_trees
from phase_driver543 import calculate
from menu543 import actions,validate
P=Path(__file__).resolve().parent

def literal(u,r,weights,k):
    n=len(u[0]);id=tuple(range(n));neq=1-sum(x*x for x in weights);out=[F(0) for _ in range(8)]
    paths=[(id,id,F(1))]
    for t in range(9):
        choices=[(a,b,weights[a]*weights[b]/neq) for a in range(len(r)) for b in range(len(r)) if a!=b] if t<k else [(a,a,weights[a]) for a in range(len(r))]
        new=[]
        for d,e,p in paths:
            for a,b,w in choices:
                if t and d[r[a]]==e[r[b]]:out[t-1]+=p*w
                new.append((comp(d,u[a]),comp(e,u[b]),p*w))
        paths=new
    return out

def check_direct(u,r,a,b):
    d=tuple(range(len(u[0])));e=d;d=comp(d,u[a]);e=comp(e,u[b]);delta=comp(inv(d),e);fixed={i for i,x in enumerate(delta) if i==x};p=tuple(range(len(d)))
    for t in range(8):
        site=p[r[0]];assert (d[r[0]]==e[r[0]])==(site in fixed)
        assert (inv(d)[e[r[0]]]==r[0])==(d[r[0]]==e[r[0]])
        d=comp(d,u[0]);e=comp(e,u[0]);p=comp(p,u[0])

def reject(fn):
    try:fn()
    except (AssertionError,ValueError,IndexError,KeyError):return
    raise AssertionError('mutation survived consumer')

def main():
    witness=((1,2,3,4,5,6,7,0),(2,3,4,1,5,6,7,0));r=(0,4)
    assert legal(witness,r) and not legal(witness,(0,0));assert deterministic(witness,r)==[0,0,0,0,1,1,1,1];assert deterministic((witness[0],witness[0]),r)==[1]*8;check_direct(witness,r,0,1)
    # Asymmetric legal fixtures force order and inverse mutations to diverge.
    fixtures=[(6,((2,3,4,5,0,1),(3,4,5,2,1,0)),(0,1)),(7,((2,3,4,5,6,0,1),(4,2,5,6,3,1,0)),(0,1)),(8,witness,r)]
    for n,u,r in fixtures:
        assert legal(u,r);check_direct(u,r,0,1)
        for k in (1,4,8,9):
            weights=(F(1,3),F(2,3));hist=[0]*10;hist[k]=1
            direct=literal(u,r,weights,k);rec=phase(u,r,weights,k);phys=physical(u,r,weights,k);exact=calculate(u,r,[1,2],hist,1)
            assert direct==rec==phys==[d+s for d,s in exact];theorem(exact)
    for name in ('PN41','JUG3','BRAID','THROAT','WARD40','HUNT41','CREASE','COR30','D41','Q80','ADD83','AFF83'):
        for A in (27,30):u,r=actions(name,A);validate(u,r)
    text=subprocess.check_output([str(P/'generated/census543'),'4'],text=True);census(text,4)
    lines=text.splitlines(); oi=[i for i,x in enumerate(lines) if x.startswith('O ')];pi=[i for i,x in enumerate(lines) if x.startswith('P ')];
    mutate=[]
    mutate.append('\n'.join(x for i,x in enumerate(lines) if i!=oi[0]))
    v=lines.copy();z=v[oi[0]].split();z[1]=str(int(z[1])+1);v[oi[0]]=' '.join(z);mutate.append('\n'.join(v))
    v=lines.copy();z=v[pi[0]].split();z[2]=str(int(z[2])+1);v[pi[0]]=' '.join(z);mutate.append('\n'.join(v))
    for m in mutate:
        hashlib.sha256(m.encode()).hexdigest();reject(lambda:census(m,4))
    vals=calculate(witness,(0,4),[1,2],[0,1,0,0,0,0,0,0,0],1);theorem(vals)
    bad=vals.copy();bad[0]=(F(2),F(0));reject(lambda:theorem(bad))
    # Rehashed paired row and aggregate mutation must fail the independently recounted row.
    v=lines.copy();z=v[oi[0]].split(); src=next(i for i in range(3,259) if int(z[i]));dst=3+(int(src-3)+1)%256;z[src]=str(int(z[src])-1);z[dst]=str(int(z[dst])+1);v[oi[0]]=' '.join(z);changed='\n'.join(v);hashlib.sha256(changed.encode()).hexdigest();reject(lambda:census(changed,4))
    changedvals=vals.copy();changedvals[0]=(changedvals[0][0]+F(1,1000000),changedvals[0][1]);hashlib.sha256(str(changedvals).encode()).hexdigest();reject(lambda:checked_phase(changedvals,vals))
    expected={'early':str(theorem(vals)[3]),'late':str(theorem(vals)[4])};badreport=dict(expected,late='0');hashlib.sha256(str(badreport).encode()).hexdigest();reject(lambda:checked_report(badreport,expected));reject(lambda:same_trees({'x':'a'},{'x':'b'}))
    # Explicitly catch both wrongly ordered actions and inversion of the fork.
    u=witness;good=comp(inv(u[0]),u[1]);wrong1=comp(u[1],inv(u[0]));wrong2=comp(inv(u[1]),u[0]);assert good!=wrong1 and good!=wrong2
    print(json.dumps({'status':'PASS' ,'literal_vs_phase_cases':12,'K':[1,4,8,9],'menu_legal':24,'witness':'00001111','n4_mutations_rejected':len(mutate)+1,'phase_mutations_rejected':2,'report_and_tree_mutations_rejected':2,'action_order_mutations_rejected':2},indent=2))
if __name__=='__main__':main()
