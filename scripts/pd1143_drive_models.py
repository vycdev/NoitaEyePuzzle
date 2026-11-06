"""Twelve text-clock puzzle rules, without published copy-start coordinates.

49 paid opening dials are retained as an explicit opening-prefix prior. The
post-opening clock reads only the earlier normalized glyphs or source letters.
The source screen will expose whether these clocks merely freeze on no-repeat
plants; that conditional collapse is not evidence of a new broad cipher family.
"""
from pd1143_models import bank,chart,offset_domains,key_draw
from pd1143_common import *
NAMES=['C_ADJ','P_ADJ','E_ADJ','C_ECHO','P_ECHO','E_ECHO','C_RUN','P_RUN','E_RUN','C_PAIR','P_PAIR','E_PAIR']
DESIGNS=[dict(id=name,index=20+i,period=49,bank_recipe=16+i,source=name[0],mode=i//3,new_complete_rule=True) for i,name in enumerate(NAMES)]

def raw(g,b,t,n=83,start=49):
    return g if t<start else chart(b,n).index(g)

def driven_phase(d,b,t,history):
    start=d.get('opening',49)
    if t<start:return t%d['period']
    h=history[start:t];m=d['mode'];P=d['period']
    if d['source']=='P':
        if m in [0,2]:return (h[-1] if m==0 else 3*h[-1]+1)%P if h else 0
        return ((h[-1]+2*h[-2]) if m==1 else (h[-1]^h[-2]))%P if len(h)>=2 else 0
    def trigger(v):
        if m==0:return int(len(v)>=2 and v[-1]==v[-2])
        if m==1:return 2*int(len(v)>=3 and v[-1]==v[-3])
        if m==2:return 3*int(len(v)>=3 and v[-1]==v[-2]==v[-3])
        return int(len(v)>=2 and v[-1]==v[-2])+2*int(len(v)>=3 and v[-2]==v[-3])
    if d['source']=='E':return sum(trigger(h[max(0,i-3):i]) for i in range(1,len(h)+1))%P
    return trigger(h)%P

def encode(d,key,pt,n=83,A=27):
    start=d.get('opening',49)
    B=bank(d['bank_recipe'],n,A);out=[]
    for b,row in enumerate(pt):
        history=[];cy=[]
        for t,a in enumerate(row):
            p=driven_phase(d,b,t,row if d['source']=='P' else history)
            z=(B[a]+key[p])%n;cy.append(z if t<start else chart(b,n)[z]);history.append(z)
        out.append(cy)
    return out

def literal(d,key,pt,n=83,A=27):
    start=d.get('opening',49)
    """Separate forward wheel implementation and explicit finite clock state."""
    out=[];B=list(bank(d['bank_recipe'],n,A))
    for b,row in enumerate(pt):
        letters=[];raws=[];cy=[];counter=0
        for t,a in enumerate(row):
            if t<start:p=t%d['period']
            else:
                hs=(letters if d['source']=='P' else raws)[start:]
                m=d['mode'];v=0
                if d['source']=='P':
                    if m in [0,2]:v=(hs[-1] if m==0 else 3*hs[-1]+1)%d['period'] if hs else 0
                    else:v=((hs[-1]+2*hs[-2]) if m==1 else (hs[-1]^hs[-2]))%d['period'] if len(hs)>=2 else 0
                elif m==0 and len(hs)>=2:v=int(hs[-1]==hs[-2])
                elif m==1 and len(hs)>=3:v=2*int(hs[-1]==hs[-3])
                elif m==2 and len(hs)>=3:v=3*int(hs[-1]==hs[-2]==hs[-3])
                elif m==3:v=int(len(hs)>=2 and hs[-1]==hs[-2])+2*int(len(hs)>=3 and hs[-2]==hs[-3])
                if d['source']=='E':counter=(counter+v)%d['period'];p=counter
                else:p=v%d['period']
            wheel=list(range(n));wheel=wheel[key[p]:]+wheel[:key[p]];z=wheel[B[a]]
            cy.append(z if t<start else chart(b,n)[z]);raws.append(z);letters.append(a)
        out.append(cy)
    return out

def constraints(d,ct,n=83,A=27):
    start=d.get('opening',49)
    assert d['source']!='P'
    rows=[];D=offset_domains(d['bank_recipe'],n,A)
    for b,row in enumerate(ct):
        history=[];counter=0
        for t,g in enumerate(row):
            if d['source']=='E' and t>=start:
                counter=(counter+driven_phase(d|dict(source='C'),b,t,history))%d['period'];p=counter
            else:p=driven_phase(d,b,t,history)
            z=raw(g,b,t,n,start);rows.append((p,D[z],dict(body=b,clock=t,glyph=g)));history.append(z)
    return rows

def solve(d,ct,n=83,A=27,seconds=10,all_keys=False):
    start=d.get('opening',49)
    if d['source']=='P':return cp_solve(d,ct,n,A,seconds=seconds,all_keys=all_keys)
    dom=[set(range(n)) for _ in range(d['period'])]
    for p,D,cell in constraints(d,ct,n,A):
        dom[p]&=D
        if not dom[p]:return dict(status='UNSAT',complete=True,key_count=0)
    key=[min(x) for x in dom];lookup={x:a for a,x in enumerate(bank(d['bank_recipe'],n,A))};pt=[]
    for b,row in enumerate(ct):
        hist=[];out=[]
        for t,g in enumerate(row):
            p=driven_phase(d,b,t,hist);z=raw(g,b,t,n,start);out.append(lookup[(z-key[p])%n]);hist.append(z)
        pt.append(out)
    ans=dict(status='SAT',complete=True,key_count=math.prod(map(len,dom)),key=key,plaintext=pt,domains=[sorted(x) for x in dom],unique=all(len(x)==1 for x in dom))
    if all_keys:ans['keys']=[list(k) for k in itertools.product(*ans['domains'])]
    return ans

def cp_model(d,ct,n=83,A=27,observed=None):
    start=d.get('opening',49)
    from ortools.sat.python import cp_model as cp
    model=cp.CpModel();keys=[model.NewIntVar(0,n-1,f'k{j}') for j in range(d['period'])];B=bank(d['bank_recipe'],n,A);sources=[];glyphs=[];ass=[];positions={}
    def eq(x,y,name):
        q=model.NewBoolVar(name);model.Add(x==y).OnlyEnforceIf(q);model.Add(x!=y).OnlyEnforceIf(q.Not());return q
    def both(x,y,name):
        q=model.NewBoolVar(name);model.AddBoolAnd([x,y]).OnlyEnforceIf(q);model.AddBoolOr([x.Not(),y.Not()]).OnlyEnforceIf(q.Not());return q
    for b,row in enumerate(ct):
        aa=[model.NewIntVar(0,A-1,f'a{b}_{t}') for t in range(len(row))];zz=[model.NewIntVar(0,n-1,f'z{b}_{t}') for t in range(len(row))];gg=[];counters=[]
        for t,g in enumerate(row):
            gv=model.NewIntVar(0,n-1,f'g{b}_{t}');gg.append(gv)
            if t<start:model.Add(gv==zz[t])
            else:model.AddAllowedAssignments([zz[t],gv],list(enumerate(chart(b,n))))
            if observed is None:model.Add(gv==g)
            elif (b,t) in observed:
                if d.get('direct_observed',False):model.Add(gv==g)
                else:
                    q=model.NewBoolVar(f'obs{b}_{t}');model.Add(gv==g).OnlyEnforceIf(q);model.AddAssumption(q);ass.append(q);positions[q.Index()]=(b,t,g)
            if t<start:p=t%d['period']
            else:
                hs=aa if d['source']=='P' else zz;m=d['mode'];v=0
                if d['source']=='P':
                    if m in [0,2] and t>=(start+1):
                        pv=model.NewIntVar(0,d['period']-1,f'pa{b}_{t}');model.AddModuloEquality(pv,(aa[t-1] if m==0 else 3*aa[t-1]+1),d['period']);v=pv
                    elif m in [1,3] and t>=(start+2):
                        pv=model.NewIntVar(0,d['period']-1,f'pb{b}_{t}')
                        model.AddAllowedAssignments([aa[t-1],aa[t-2],pv],[(x,y,((x+2*y) if m==1 else (x^y))%d['period']) for x in range(A) for y in range(A)]);v=pv
                elif m==0 and t>=(start+2):v=eq(hs[t-1],hs[t-2],f'adj{b}_{t}')
                elif m==1 and t>=(start+3):v=2*eq(hs[t-1],hs[t-3],f'echo{b}_{t}')
                elif m==2 and t>=(start+3):v=3*both(eq(hs[t-1],hs[t-2],f'x{b}_{t}'),eq(hs[t-2],hs[t-3],f'y{b}_{t}'),f'run{b}_{t}')
                elif m==3:
                    v=(eq(hs[t-1],hs[t-2],f'pairx{b}_{t}') if t>=(start+2) else 0)+ (2*eq(hs[t-2],hs[t-3],f'pairy{b}_{t}') if t>=(start+3) else 0)
                if d['source']=='E':
                    pvar=model.NewIntVar(0,d['period']-1,f'p{b}_{t}');model.AddModuloEquality(pvar,(counters[-1] if counters else 0)+v,d['period']);counters.append(pvar);p=pvar
                else:p=v
            if isinstance(p,int):selected=keys[p]
            else:
                selected=model.NewIntVar(0,n-1,f'sel{b}_{t}');model.AddElement(p,keys,selected)
            if observed is None:
                z=raw(g,b,t,n,start);model.AddAllowedAssignments([aa[t],selected],[(a,(z-B[a])%n) for a in range(A)])
            else:
                base=model.NewIntVar(0,n-1,f'base{b}_{t}');model.AddElement(aa[t],list(B),base)
                model.AddModuloEquality(zz[t],base+selected,n)
        sources.append(aa);glyphs.append(gg)
    model.AddDecisionStrategy(keys,cp.CHOOSE_FIRST,cp.SELECT_MIN_VALUE)
    return model,keys,sources,glyphs,positions

def cp_solve(d,ct,n=83,A=27,seconds=10,all_keys=False,observed=None):
    from ortools.sat.python import cp_model as cp
    tick=time.monotonic();m,keys,aa,gg,pos=cp_model(d,ct,n,A,observed);s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=seconds;s.parameters.random_seed=1143
    s.parameters.search_branching=cp.AUTOMATIC_SEARCH if d.get('sparse_automatic',False) else cp.FIXED_SEARCH
    found=[]
    class Capture(cp.CpSolverSolutionCallback):
        def on_solution_callback(self):found.append([self.Value(k) for k in keys])
    if all_keys:s.parameters.enumerate_all_solutions=True;status=s.Solve(m,Capture())
    else:status=s.Solve(m)
    if status==cp.INFEASIBLE:
        return dict(status='UNSAT',complete=True,key_count=0,seconds=time.monotonic()-tick,assumption_core=[pos[x] for x in s.SufficientAssumptionsForInfeasibility()] if observed is not None else None)
    if status not in [cp.OPTIMAL,cp.FEASIBLE]:return dict(status='UNKNOWN_TIME',complete=False,seconds=time.monotonic()-tick)
    out=dict(status='SAT',complete=True,key_count=None,key=[s.Value(k) for k in keys],plaintext=[[s.Value(a) for a in r] for r in aa],completed_ciphertext=[[s.Value(g) for g in r] for r in gg],unique=False,seconds=time.monotonic()-tick,selection='CP-SAT fixed search, one worker, seed1143; first legal key; no language score.')
    if all_keys:out.update(keys=sorted(found),enumeration_complete=status==cp.OPTIMAL)
    return out

def first_death(d,row,n=83,A=27):
    if d['source']!='P':
        dom=[set(range(n)) for _ in range(d['period'])]
        for i,(p,D,c) in enumerate(constraints(d,[row],n,A)):
            dom[p]&=D
            if not dom[p]:return i+1
        return None
    # Short prefixes are checked exactly, increasing from the universal49.
    for h in range(min(49,len(row))+1,len(row)+1):
        o=solve(d,[row[:h]],n,A,seconds=10)
        if o['status']=='UNSAT':return h
        if not o['complete']:return None
    return None

def shortest_death(d,ct):
    if d['source']!='P':
        dom=[set(range(83)) for _ in range(d['period'])]
        for i,(p,D,c) in enumerate(constraints(d,ct)):
            dom[p]&=D
            if not dom[p]:return i+1
        return None
    def prefix(H):
        out=[]
        for row in ct:
            if H<=0:break
            out.append(row[:H]);H-=len(out[-1])
        return out
    started=time.monotonic();lo,hi=0,sum(map(len,ct))
    if solve(d,ct,seconds=9)['status']!='UNSAT':return None
    while hi-lo>1:
        remain=10-(time.monotonic()-started)
        if remain<=0:return None
        mid=(hi+lo)//2;o=solve(d,prefix(mid),seconds=min(9,remain))
        if not o['complete']:return None
        if o['status']=='UNSAT':hi=mid
        else:lo=mid
    return hi
