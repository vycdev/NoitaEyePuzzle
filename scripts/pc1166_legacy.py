"""Owned exact1143known-bank consumer. Pure definitions copied with AST pins."""
from pc1166_common import *
@lru_cache(None)
def bank(recipe,n=83,A=27):
    # Five explicit arithmetic orderings. Retain the first A distinct sites;
    # tie-break by site. These are public recipes, never paid key entropy.
    def score(x):
        j=recipe+1
        if recipe%5==0:return ((x*x+j*x+7*(x%5))%n,(x*j)%n,x)
        if recipe%5==1:return ((x*x*x+j*x*x+11*(x%7))%n,x)
        if recipe%5==2:return (((x^(x>>1))*(j+2)+x*x)%n,x)
        if recipe%5==3:return ((x*x+3*j*(x//3)+5*(x%3)**2)%n,x)
        return ((sum(x%d for d in [2,3,5,7])*(j+1)+x*x*x)%n,x)
    return tuple(sorted(range(n),key=score)[:A])

@lru_cache(None)
def chart(b,n=83):
    if b==0:return tuple(range(n))
    e=next(x for x in range(2*b+1,4*n) if math.gcd(x,n-1)==1)
    p=tuple((pow((x+3*b)%n,e,n)+b*b)%n for x in range(n))
    assert len(set(p))==n
    return p

def key_draw(d,seed,n=83):
    rng=random.Random(seed)
    return [rng.randrange(n) for _ in range(d['period'])]

@lru_cache(None)
def offset_domains(recipe,n=83,A=27):
    B=bank(recipe,n,A)
    return tuple(frozenset((z-x)%n for x in B) for z in range(n))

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


def opening_unsat(d,ct,n=83,A=27):
    domains=[set(range(n)) for _ in range(d['period'])];D=offset_domains(d['bank_recipe'],n,A)
    for row in ct:
        for t,g in enumerate(row):
            domains[t%d['period']]&=D[g]
            if not domains[t%d['period']]:return True
    return False
DESIGNS=[dict(id='P_ECHO',index=24,period=49,bank_recipe=20,source='P',mode=1),dict(id='P_PAIR',index=30,period=49,bank_recipe=26,source='P',mode=3)]

def solve_power(d,ct,n=83,A=27,seconds=9,all_keys=False):
    if d['source']!='P':return solve(d,ct,n,A,seconds=seconds,all_keys=all_keys)
    # Necessary exact opening constraint, independent of later text clocks.
    prefix=[row[:d.get('opening',49)] for row in ct]
    if opening_unsat(d,prefix,n,A):
        return dict(status='UNSAT',complete=True,key_count=0,seconds=0.0,proof='Independent paid opening dial intersection empty; later feedback cannot repair an earlier emission.')
    from ortools.sat.python import cp_model as cp
    tick=time.monotonic();m,keys,aa,gg,pos=cp_model(d,ct,n,A);s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=seconds;s.parameters.random_seed=1143;s.parameters.search_branching=cp.AUTOMATIC_SEARCH
    found=[]
    class Capture(cp.CpSolverSolutionCallback):
        def on_solution_callback(self):found.append([self.Value(k) for k in keys])
    if all_keys:s.parameters.enumerate_all_solutions=True;st=s.Solve(m,Capture())
    else:st=s.Solve(m)
    if st==cp.INFEASIBLE:return dict(status='UNSAT',complete=True,key_count=0,seconds=time.monotonic()-tick)
    if st not in [cp.FEASIBLE,cp.OPTIMAL]:return dict(status='UNKNOWN_TIME',complete=False,seconds=time.monotonic()-tick)
    o=dict(status='SAT',complete=True,key_count=None,key=[s.Value(k) for k in keys],plaintext=[[s.Value(a) for a in row] for row in aa],unique=False,seconds=time.monotonic()-tick,selection='CP-SAT automatic search, seed1143,oneworker,firstlegalkey,noLMscore.')
    if all_keys:o.update(keys=sorted(found),enumeration_complete=st==cp.OPTIMAL)
    return o
