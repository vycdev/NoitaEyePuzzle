"""Public decision interface: verified SAT, minimal UNSAT, or CAPPED.

The frozen pilot calls the lower-level sound solver to collect optimization
cuts. This wrapper additionally proves deletion minimality for any returned
UNSAT core. It does not alter the frozen pilot or its budgets.
"""
from af1282_solver import *
def canonical(phi,p):
    scale=pow((phi[1]-phi[0])%p,-1,p);return [(x-phi[0])*scale%p for x in phi]
def decide(maps,p=83,group='affine',cap=35,hint=None):
    start=time.monotonic();out=solve(maps,p,group,cap,hint)
    if out['status']=='SAT':
        out['phi']=canonical(out['phi'],p);out['parameters']=verify(maps,out['phi'],p,group);out['normalization']=[0,1];return out
    if out['status']=='CAPPED':return out
    core=list(out.get('certificate',{}).get('core',range(len(maps))));sat={};unknown=[]
    for i in list(core):
        remaining=[j for j in core if j!=i];left=cap-(time.monotonic()-start)
        if left<=0:unknown.append(i);continue
        z=solve([maps[j] for j in remaining],p,group,min(left,5))
        if z['status']=='UNSAT':core=remaining
        elif z['status']=='SAT':sat[i]=z['phi']
        else:unknown.append(i)
    proofs=[]
    for i in core:
        if i not in sat:
            return dict(status='CAPPED',joint_unsat_proved=True,unminimized_core=core,reason='deletion-minimality budget exhausted',seconds=time.monotonic()-start)
        phi=canonical(sat[i],p);remaining=[j for j in core if j!=i]
        proofs.append(dict(removed=i,remaining=remaining,phi=phi,parameters=verify([maps[j] for j in remaining],phi,p,group)))
    return dict(status='UNSAT',core=core,deletion_minimal=True,minimality=proofs,joint_proof=out,seconds=time.monotonic()-start)
def checks():
    clock('decision_interface_checks_before');rng=random.Random(1282029000000);rows=[]
    for i in range(60):
        p=(7,11,13)[i%3];maps=[]
        for j in range(3):
            xs=rng.sample(range(p),p-1);maps.append(list(zip(xs,rng.sample(range(p),len(xs)))))
        z=decide(maps,p,cap=2);assert z['status'] in ('SAT','UNSAT')
        if z['status']=='UNSAT':assert z['deletion_minimal'] and len(z['minimality'])==len(z['core'])
        else:assert z['phi'][:2]==[0,1]
        rows.append(dict(case=i,p=p,status=z['status'],core=z.get('core')))
    dump('DECISION_INTERFACE',dict(passed=True,cases=rows,code=pin(Path(__file__)),supplement='Core-minimizing interface only; frozen pilot science/decider cuts unchanged.'))
    clock('decision_interface_checks_complete',cases=60)
if __name__=='__main__':checks()
