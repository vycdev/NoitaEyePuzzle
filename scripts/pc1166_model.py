"""Paid letter-bank puzzle model. Alphabet rank is public in every rung."""
from pc1166_common import *
from pc1166_legacy import bank,chart,raw,driven_phase,DESIGNS,solve_power

def draw(d,rung,seed,n=83,A=27):
    rr=random.Random(seed);K=[rr.randrange(n) for _ in range(d['period'])];B=list(bank(d['bank_recipe'],n,A))
    if rung=='R1':rr.shuffle(B)
    if rung=='R2':B=rr.sample(range(n),A)
    return dict(dials=K,bank=B)

def encode(d,key,pt,n=83,A=27):
    B=key['bank'];K=key['dials'];start=d.get('opening',49);out=[]
    for b,row in enumerate(pt):
        cy=[]
        for t,a in enumerate(row):
            p=driven_phase(d,b,t,row);z=(B[a]+K[p])%n;cy.append(z if t<start else chart(b,n)[z])
        out.append(cy)
    return out

def literal(d,key,pt,n=83,A=27):
    # Independent two-letter memory and physical wheel; no production phase call.
    B=key['bank'];K=key['dials'];start=d.get('opening',49);out=[]
    for b,row in enumerate(pt):
        cy=[];memory=[]
        for t,a in enumerate(row):
            if t<start:p=t%d['period']
            elif len(memory)<2:p=0
            elif d['mode']==1:p=(memory[-1]+2*memory[-2])%d['period']
            else:p=(memory[-1]^memory[-2])%d['period']
            wheel=list(range(n));wheel=wheel[K[p]:]+wheel[:K[p]];z=wheel[B[a]];cy.append(z if t<start else chart(b,n)[z])
            if t>=start:memory.append(a)
        out.append(cy)
    return out

def legal_key(d,rung,key,n=83,A=27,injective=True):
    B=key['bank'];K=key['dials']
    return len(B)==A and len(K)==d['period'] and all(0<=v<n for v in B+K) and (not injective or len(set(B))==A) and (rung=='R2' or ((set(B)==set(bank(d['bank_recipe'],n,A)) if injective else set(B)<=set(bank(d['bank_recipe'],n,A))) if rung=='R1' else B==list(bank(d['bank_recipe'],n,A))))

def build(d,rung,ct,n=83,A=27,injective=True,fixed_key=None,fixed_pt=None,all_keys=False):
    from ortools.sat.python import cp_model as cp
    m=cp.CpModel();P=d['period'];start=d.get('opening',49);public=list(bank(d['bank_recipe'],n,A))
    K=[m.NewIntVar(0,n-1,f'k{j}') for j in range(P)]
    if rung=='R0':B=[m.NewIntVar(v,v,f'b{a}') for a,v in enumerate(public)]
    elif rung=='R1':B=[m.NewIntVarFromDomain(cp.Domain.FromValues(public),f'b{a}') for a in range(A)]
    else:B=[m.NewIntVar(0,n-1,f'b{a}') for a in range(A)]
    if injective:m.AddAllDifferent(B)
    # R2 translations are exact named-plaintext aliases. Gauge only when not
    # enumerating every raw key and not testing a supplied original key.
    if rung=='R2' and not all_keys and fixed_key is None:m.Add(B[0]==0)
    if fixed_key:
        for v,k in zip(B,fixed_key['bank']):m.Add(v==k)
        for v,k in zip(K,fixed_key['dials']):m.Add(v==k)
    opening_domains=[set(range(n)) for _ in range(P)]
    if rung in ['R0','R1']:
        for row in ct:
            for t,g in enumerate(row[:start]):opening_domains[t%P]&={(g-v)%n for v in public}
        for j,D in enumerate(opening_domains):
            if D:m.AddLinearExpressionInDomain(K[j],cp.Domain.FromValues(sorted(D)))
            else:m.AddBoolOr([])
    AA=[]
    phase_table=[(a,b,((a+2*b) if d['mode']==1 else (a^b))%P) for a in range(A) for b in range(A)]
    for b,row in enumerate(ct):
        aa=[m.NewIntVar(0,A-1,f'a{b}_{t}') for t in range(len(row))];AA.append(aa)
        inv={g:z for z,g in enumerate(chart(b,n))}
        for t,g in enumerate(row):
            z=g if t<start else inv[g]
            if t<start:p=t%P
            elif t<start+2:p=0
            else:
                p=m.NewIntVar(0,P-1,f'p{b}_{t}')
                if d['mode']==1:m.AddModuloEquality(p,aa[t-1]+2*aa[t-2],P)
                else:m.AddAllowedAssignments([aa[t-1],aa[t-2],p],phase_table)
            if isinstance(p,int):selected=K[p]
            else:
                selected=m.NewIntVar(0,n-1,f'kpick{b}_{t}');m.AddElement(p,K,selected)
            base=m.NewIntVar(0,n-1,f'base{b}_{t}');m.AddElement(aa[t],B,base)
            # z is fixed; base+selected is z or z+n (or z=0 at0).
            carry=m.NewBoolVar(f'carry{b}_{t}');m.Add(base+selected==z+n*carry)
            if fixed_pt is not None:m.Add(aa[t]==fixed_pt[b][t])
    m.AddDecisionStrategy(K,cp.CHOOSE_FIRST,cp.SELECT_MIN_VALUE);m.AddDecisionStrategy(B,cp.CHOOSE_FIRST,cp.SELECT_MIN_VALUE)
    return m,K,B,AA

def solve(d,rung,ct,n=83,A=27,seconds=30,injective=True,fixed_key=None,fixed_pt=None,all_keys=False,r0_legacy=False):
    tick=time.monotonic()
    if r0_legacy and rung=='R0' and fixed_key is None and not all_keys:
        o=solve_power(d,ct,n,A,seconds=seconds)
        if o['status']=='SAT':o['key']=dict(dials=o['key'],bank=list(bank(d['bank_recipe'],n,A)))
        return o
    if rung in ['R0','R1'] and fixed_key is None:
        from pc1166_legacy import opening_unsat
        if opening_unsat(d,[r[:d.get('opening',49)] for r in ct],n,A):return dict(status='UNSAT',complete=True,seconds=time.monotonic()-tick,proof='Knownsite-setopeningintersectionempty;independentofletterorder.')
    from ortools.sat.python import cp_model as cp
    m,K,B,AA=build(d,rung,ct,n,A,injective,fixed_key,fixed_pt,all_keys);s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=seconds;s.parameters.random_seed=1147;s.parameters.search_branching=cp.AUTOMATIC_SEARCH
    found={}
    class Capture(cp.CpSolverSolutionCallback):
        def on_solution_callback(self):
            key=(tuple(self.Value(x) for x in B),tuple(self.Value(x) for x in K));found[key]=[[self.Value(a) for a in row] for row in AA]
    if all_keys:s.parameters.enumerate_all_solutions=True;st=s.Solve(m,Capture())
    else:st=s.Solve(m)
    info=dict(seconds=time.monotonic()-tick,solver_seconds=s.WallTime(),branches=s.NumBranches(),conflicts=s.NumConflicts(),cp_status=s.StatusName(st),complete=st in [cp.OPTIMAL,cp.FEASIBLE,cp.INFEASIBLE])
    if st==cp.INFEASIBLE:return dict(status='UNSAT',**info)
    if st not in [cp.OPTIMAL,cp.FEASIBLE]:return dict(status='WALL',**info)
    key=dict(bank=[s.Value(x) for x in B],dials=[s.Value(x) for x in K]);pt=[[s.Value(x) for x in row] for row in AA]
    assert legal_key(d,rung,key,n,A,injective) and literal(d,key,pt,n,A)==ct
    o=dict(status='SAT',key=key,plaintext=pt,**info)
    if all_keys:o.update(keys=[dict(bank=list(b),dials=list(k)) for b,k in sorted(found)],enumeration_complete=st==cp.OPTIMAL)
    return o

def random_packet(seed,conditioned=False):
    rr=random.Random(seed);ct=[[rr.randrange(83) for _ in range(n)] for n in L]
    if conditioned:
        for b in range(1,9):
            same=max(fork(i,b) for i in range(b));ref=next(i for i in range(b) if fork(i,b)==same);ct[b][:same]=ct[ref][:same]
        for t,equal in enumerate(MASK):
            if equal:ct[1][t]=ct[0][t]
            elif ct[1][t]==ct[0][t]:ct[1][t]=(ct[1][t]+1)%83
    return ct

def death(d,rung,ct,call_cap=45,total_cap=90):
    tick=time.monotonic();lo=0;hi=sum(map(len,ct))+1;calls=[];wall=False
    # Binary search with only proved SAT/UNSAT endpoint updates. A wall returns
    # certified interval and never a manufactured first-death estimate.
    targets=[sum(map(len,ct))]
    while targets or hi-lo>1:
        H=targets.pop(0) if targets else (lo+hi)//2
        remain=total_cap-(time.monotonic()-tick)
        if remain<=0:wall=True;break
        o=solve(d,rung,prefix(ct,H),seconds=min(call_cap,remain),r0_legacy=(rung=='R0'))
        calls.append(dict(H=H,status=o['status'],seconds=o['seconds']))
        if o['status']=='SAT':
            lo=max(lo,H)
            if H==sum(map(len,ct)) and hi==H+1:break
        elif o['status']=='UNSAT':hi=min(hi,H)
        else:wall=True;break
    exact=hi if hi-lo==1 and hi<=sum(map(len,ct)) else None
    return dict(first_death=exact,lower_SAT=lo,upper_UNSAT=hi if hi<=sum(map(len,ct)) else None,status='EXACT' if exact else 'WALL' if wall else 'SURVIVES',calls=calls,seconds=time.monotonic()-tick)
