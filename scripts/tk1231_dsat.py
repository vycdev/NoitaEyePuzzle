"""Exact incremental SAT completion of common dihedral puzzle charts.

Binary coordinates and modular addition circuits avoid a large one-hot
integer chart. This is a static public-window law, not a TC plaintext key.
"""
from tk1231_closure import *
import z3

def static_sat(obs,pool,cap=3,known=None,n=83,lower0=0,cores=(),decision6=False):
    tick=time.monotonic();end=tick+cap;pool=set(map(tuple,pool));upper=None;best=None;key=None;lower=lower0;decisions=[]
    def valid(k,V):
        inv={g:i for i,g in enumerate(k['names'])};V=set(map(tuple,V))
        return all(c in V or inv[h]==(k['sign'][j]*inv[g]+k['q'][j])%n for j,row in enumerate(obs) for g,h,c in row)
    if known is not None:
        vv=set(map(tuple,known['V']));assert vv<=pool and valid(known['key'],vv);upper=len(vv);best=sorted(vv);key=known['key']
    if upper is None:
        vv=sorted({c for row in obs for g,h,c in row if g!=h});kk=dict(names=list(range(n)),lens=[n],q=[0]*len(obs),sign=[1]*len(obs))
        if set(vv)<=pool:assert valid(kk,vv);upper=len(vv);best=vv;key=kk
    if upper is not None and lower==upper:return dict(status='OPTIMAL',lower=lower,upper=upper,k_min=upper,V=best,key=key,seconds=time.monotonic()-tick,decisions=[],at_most6_refuted=lower>6,at_most6_feasible=upper<=6)
    ctx=z3.Context();s=z3.SolverFor('QF_BV',ctx=ctx);s.set(random_seed=1231)
    width=max(2,(2*n-1).bit_length());const=lambda v:z3.BitVecVal(v,width,ctx)
    active=sorted({g for row in obs for g,h,c in row}|{h for row in obs for g,h,c in row});x={g:z3.BitVec('x'+str(g),width,ctx) for g in active}
    for v in x.values():s.add(z3.ULT(v,const(n)))
    if x:s.add(z3.Distinct(list(x.values())));s.add(x[active[0]]==const(0))
    # For the prime n=3,5,83 used here, x'=a*x+b normalizes D_n.
    # Distinct first/second coordinates have invertible difference, so both
    # can be fixed to 0,1 without discarding any release-mask solution.
    if len(active)>1 and n in (3,5,83):s.add(x[active[1]]==const(1))
    cells=sorted({c for row in obs for g,h,c in row});v={c:z3.Bool('v_%d_%d'%c,ctx) for c in cells};qs=[];flips=[]
    for c in cells:
        if c not in pool:s.add(z3.Not(v[c]))
    for core in cores:s.add(z3.Or([v[c] for c in core if c in v]))
    for j,row in enumerate(obs):
        if time.monotonic()>=end:return dict(status='UNKNOWN',lower=lower,upper=upper,k_min=None,V=best,key=key,seconds=time.monotonic()-tick,decisions=decisions,at_most6_refuted=lower>6,at_most6_feasible=upper is not None and upper<=6)
        q=z3.BitVec('q'+str(j),width,ctx);f=z3.Bool('flip'+str(j),ctx);qs.append(q);flips.append(f);s.add(z3.ULT(q,const(n)))
        for g,h,c in row:
            rotation=z3.Or(x[g]+q==x[h],x[g]+q==x[h]+const(n));reflection=z3.Or(x[g]+x[h]==q,x[g]+x[h]==q+const(n));s.add(z3.Or(v[c],z3.If(f,reflection,rotation)))
    limit=6 if decision6 else lower
    while time.monotonic()<end:
        if upper is not None and lower==upper:break
        bound=z3.Bool('bound'+str(limit),ctx);pb=z3.PbLe([(v[c],1) for c in cells],limit) if cells else z3.BoolVal(True,ctx);s.add(z3.Implies(bound,pb));s.set(timeout=max(1,int(1000*(end-time.monotonic()))));status=s.check(bound);decisions.append(dict(bound=limit,status=str(status),seconds=time.monotonic()-tick))
        if status==z3.unknown:break
        if status==z3.unsat:
            lower=max(lower,limit+1)
            if decision6:break
            if lower>len(pool):return dict(status='INFEASIBLE_POOL',lower=None,upper=None,k_min=None,V=None,key=None,seconds=time.monotonic()-tick,decisions=decisions,at_most6_refuted=True,at_most6_feasible=False)
            limit=lower;continue
        model=s.model();coords={g:model.eval(a,model_completion=True).as_long() for g,a in x.items()};free=iter(sorted(set(range(n))-set(coords.values())))
        for g in range(n):
            if g not in coords:coords[g]=next(free)
        names=[None]*n
        for g,a in coords.items():names[a]=g
        kk=dict(names=names,lens=[n],q=[model.eval(a,model_completion=True).as_long() for a in qs],sign=[-1 if z3.is_true(model.eval(a,model_completion=True)) else 1 for a in flips]);vv=sorted(c for c,a in v.items() if z3.is_true(model.eval(a,model_completion=True)));assert set(vv)<=pool and valid(kk,vv)
        if upper is None or len(vv)<upper:upper=len(vv);best=vv;key=kk
        break
    return dict(status='OPTIMAL' if upper is not None and lower==upper else 'UNKNOWN',lower=lower,upper=upper,k_min=upper if upper is not None and lower==upper else None,V=best,key=key,seconds=time.monotonic()-tick,decisions=decisions,at_most6_refuted=lower>6,at_most6_feasible=upper is not None and upper<=6,backend='Z3_QF_BV_incremental_SAT')

def oracle(receipt='D83_SAT_ORACLE1231'):
    clock('D83_SAT_oracle',True);rows=[]
    for i in range(12):
        rng=random.Random(4231709000+i);n=3 if i<6 else 5;obs=[[(rng.randrange(n),rng.randrange(n),(1,t)) for t in range(3)],[(rng.randrange(n),rng.randrange(n),(1,t+1)) for t in range(2)]]
        if i==6:obs=[[(0,1,(1,0)),(1,2,(1,1)),(2,0,(1,2))]]
        if i==7:obs=[[(0,0,(1,0)),(1,1,(1,1)),(2,3,(1,2))]]
        pool=sorted({c for row in obs for g,h,c in row})
        def legal(V):
            for names in itertools.permutations(range(n)):
                inv={g:k for k,g in enumerate(names)}
                if all(any(all(c in V or inv[h]==(sign*inv[g]+q)%n for g,h,c in row) for sign in [-1,1] for q in range(n)) for row in obs):return True
            return False
        expected=next(k for k in range(len(pool)+1) if any(legal(set(V)) for V in itertools.combinations(pool,k)));rr=static_sat(obs,pool,10,n=n);assert rr['k_min']==expected,(i,expected,rr);rows.append(dict(case=i,n=n,minimum=expected,seconds=rr['seconds']))
    dump(receipt,dict(status='PASS',code=pin(ROOT/'scripts/tk1231_dsat.py'),gauge='For primen, affine renaming x->a*x+b preserves the common D_ngroup. Choose b and nonzeroa to send two distinct active coordinates to0and1. Release feasibility and cost stay unchanged.',cases=len(rows),rows=rows,method='Independent literal enumeration of all3!or5!common namings, all6or10dihedral actions perwindow, and every actual release mask; includes forbidden3cycle and two-fixed-plus-moved D5cases.'))
if __name__=='__main__':oracle()
