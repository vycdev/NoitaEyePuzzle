"""Output-only X bounds and passage-conditioned bounded Q optimizer."""
from common698 import *
from ortools.sat.python import cp_model
from functools import lru_cache
import math
SIZES=(24,24,24,11)
CP_WALL=.40
CP_DET=.075
REPORT_WALL=.12
REPORT_DET=.020
Q_PROPOSALS=24000

def components(N,H,selected):
    par=list(range(N))
    def root(a):
        while a!=par[a]:par[a]=par[par[a]];a=par[a]
        return a
    for i in selected:
        for a,b in H[i]['arrows']:
            a,b=root(a),root(b)
            if a!=b:par[b]=a
    groups={}
    for a in range(N):groups.setdefault(root(a),[]).append(a)
    return sorted(groups.values(),key=lambda x:(-len(x),x[0]))

def pack(groups,sizes,exact=True):
    weights=[len(x) for x in groups];n=len(weights)
    # Unit components always fill any remaining integer capacity. This avoids
    # enumerating assignments of interchangeable isolated labels.
    nonunit=next((i for i,w in enumerate(weights) if w==1),n)
    @lru_cache(None)
    def visit(i,remaining):
        if i==nonunit:return () if sum(remaining)>=n-nonunit else None
        used=set()
        for j,r in enumerate(remaining):
            if r<weights[i] or r in used:continue
            used.add(r);rr=list(remaining);rr[j]-=weights[i]
            tail=visit(i+1,tuple(rr))
            if tail is not None:return (j,)+tail
        return None
    choice=visit(0,tuple(sizes))
    if choice is None:return None
    rem=list(sizes);bins=[]
    for i,j in enumerate(choice):rem[j]-=weights[i];bins.append(j)
    for i in range(nonunit,n):
        j=next(j for j,r in enumerate(rem) if r);rem[j]-=1;bins.append(j)
    if exact:assert sum(rem)==0
    result=[-1]*sum(weights)
    for group,j in zip(groups,bins):
        for x in group:result[x]=j
    return result

def compatible(H,partition):return [i for i,h in enumerate(H) if all(partition[a]==partition[b] for a,b in h['arrows'])]
def score(H,selected):return sum(H[i]['length'] for i in selected)

def solve_x(H,N=83,sizes=SIZES,cap=CP_WALL,det=CP_DET,exact_sizes=True):
    start=time.perf_counter();best=pack(components(N,H,[]),sizes,exact_sizes);chosen=compatible(H,best)
    for order in (sorted(range(len(H)),key=lambda i:(-H[i]['length'],i)),sorted(range(len(H)),key=lambda i:(-H[i].get('strength',0),-H[i]['length'],i))):
        selected=[];part=best
        for h in order:
            p=pack(components(N,H,selected+[h]),sizes,exact_sizes)
            if p is not None:selected.append(h);part=p
        sel=compatible(H,part)
        if score(H,sel)>score(H,chosen):best,chosen=part,sel
    model=cp_model.CpModel();k=len(sizes)
    c=[model.NewIntVar(0,k-1,f'c{a}') for a in range(N)]
    b=[[model.NewBoolVar(f'b{a}_{j}') for j in range(k)] for a in range(N)]
    for a in range(N):
        model.AddExactlyOne(b[a])
        for j in range(k):model.Add(c[a]==j).OnlyEnforceIf(b[a][j])
    for j,s in enumerate(sizes):
        if exact_sizes:model.Add(sum(b[a][j] for a in range(N))==s)
        else:model.Add(sum(b[a][j] for a in range(N))<=s)
    keep=[model.NewBoolVar(f'h{i}') for i in range(len(H))]
    for i,h in enumerate(H):
        for a,z in h['arrows']:
            if a!=z:model.Add(c[a]==c[z]).OnlyEnforceIf(keep[i])
    model.Maximize(sum(h['length']*v for h,v in zip(H,keep)))
    for a in range(N):
        model.AddHint(c[a],best[a])
        for j in range(k):model.AddHint(b[a][j],int(best[a]==j))
    for i in range(len(H)):model.AddHint(keep[i],int(i in chosen))
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=cap;solver.parameters.max_deterministic_time=det
    solver.parameters.random_seed=698;solver.parameters.log_search_progress=False
    status=solver.Solve(model)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        p=[solver.Value(z) for z in c];s=compatible(H,p)
        if score(H,s)>score(H,chosen):best,chosen=p,s
        upper=max(score(H,chosen),int(math.floor(solver.BestObjectiveBound()+1e-6)))
    else:upper=score(H,range(len(H)))
    lower=score(H,chosen)
    return dict(lower=lower,upper=upper,exact=lower==upper,partition=best,selected=chosen,status=solver.StatusName(status),seconds=time.perf_counter()-start,cp_seconds=solver.WallTime())

def adjacency(S,N=83):
    W=[[0]*N for _ in range(N)]
    for s in S:
        for a,b in zip(s,s[1:]):W[a][b]+=1
    return W

def mutual_information(W,p):
    k=max(p)+1;tab=[[0]*k for _ in range(k)]
    for a,row in enumerate(W):
        for b,v in enumerate(row):tab[p[a]][p[b]]+=v
    N=sum(map(sum,tab));r=list(map(sum,tab));c=[sum(row[j] for row in tab) for j in range(k)]
    return sum(v/N*math.log2(v*N/(r[i]*c[j])) for i,row in enumerate(tab) for j,v in enumerate(row) if v) if N else 0.

def q_search(S,H,x):
    N=len(x['partition']);W=adjacency(S,N);cases=[];gs=[components(N,H,x['selected']),[[a] for a in range(N)]]
    seed=int(digest(S)[:15],16)
    for groups in gs:
        where={a:j for j,g in enumerate(groups) for a in g};m=len(groups);CW=[[0]*m for _ in range(m)]
        for a,row in enumerate(W):
            for b,v in enumerate(row):CW[where[a]][where[b]]+=v
        initial=[x['partition'][g[0]] for g in groups]
        cases.append(' '.join(map(str,[m,Q_PROPOSALS,seed,*map(len,groups),*initial,*sum(CW,[])])))
    inp='2\n'+'\n'.join(cases)+'\n'
    result=subprocess.run([str(G/'q698')],input=inp,text=True,capture_output=True,check=True).stdout.splitlines()
    out=[]
    for groups,line in zip(gs,result):
        bits=line.split();part=[-1]*N
        for g,c in zip(groups,map(int,bits[4:])):
            for a in g:part[a]=c
        value=float(bits[0]);assert abs(mutual_information(W,part)-value)<1e-10
        out.append(dict(value=value,initial=float(bits[1]),evaluated=int(bits[2]),accepted=int(bits[3]),partition=part,proposals=Q_PROPOSALS,global_upper=2.0))
    return dict(restricted=out[0],unrestricted=out[1],restriction_certified_x_optimal=x['exact'])

def ari(a,b):
    from collections import Counter
    choose=lambda x:x*(x-1)//2
    joint=sum(choose(n) for n in Counter(zip(a,b)).values());aa=sum(choose(n) for n in Counter(a).values());bb=sum(choose(n) for n in Counter(b).values());den=choose(len(a));expect=aa*bb/den
    return (joint-expect)/((aa+bb)/2-expect) if (aa+bb)/2!=expect else 1.
