"""Map-reading necessary relaxations; no key inference, text or scores."""
import math, itertools, collections
from functools import lru_cache
from pysat.solvers import Solver
import run910 as R

IDS=['U6_LOCAL','U3_CUT']
@lru_cache(None)
def passages():
    return tuple(tuple(h[k] for k in ['i','j','start','end','other_start','other_end'])
                 for h in R.read(R.ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages'])
@lru_cache(None)
def windows():
    groups=collections.defaultdict(list)
    for i,j,s,e,u,v in passages(): groups[i,j,u-s].append((s,e))
    out=[]
    for (i,j,d),spans in sorted(groups.items()):
        merged=[]
        for s,e in sorted(spans):
            if merged and s<merged[-1][1]: merged[-1][1]=max(e,merged[-1][1])
            else: merged.append([s,e])
        out.extend((i,j,s,e,s+d,e+d) for s,e in merged)
    assert len(out)==12
    return tuple(out)
def isomorphic(a,b):
    f={}; g={}
    for x,y in zip(a,b):
        if (x in f and f[x]!=y) or (y in g and g[y]!=x): return False
        f[x]=y; g[y]=x
    return True
def guarded_chart(a,b):
    """Exact existence of a partial injection satisfying every guard clause.

    Arrays include the predecessor (k=2). k>=3 clauses contain three possible
    edges, corresponding to equal guard branches, left-only, right-only.
    An unused partial injection extends to a permutation of the N faces.
    """
    assert len(a)==len(b) and len(a)>=2
    clauses=[[(a[t],b[t]),(a[t-1],b[t]),(a[t],b[t-1])] for t in range(1,len(a))]
    edges=sorted(set(itertools.chain.from_iterable(clauses)))
    index={edge:n+1 for n,edge in enumerate(edges)}
    cnf=[[index[e] for e in c] for c in clauses]
    for axis in [0,1]:
        groups=collections.defaultdict(list)
        for edge,v in index.items(): groups[edge[axis]].append(v)
        for group in groups.values():
            cnf.extend([-x,-y] for x,y in itertools.combinations(group,2))
    with Solver(name='g3',bootstrap_with=cnf) as solver:
        return solver.solve()
def chart_check(S,machine,ws=None):
    receipts=[]
    for i,j,s,e,u,v in windows() if ws is None else ws:
        if machine=='I_ARC':
            ok=isomorphic(S[i][s+3:e],S[j][u+3:v])
        else:
            ok=guarded_chart(S[i][s+2:e],S[j][u+2:v])
        receipts.append(dict(window=[i,j,s,e,u,v],passed=ok))
        if not ok: return False,receipts
    return True,receipts
def map_sites(ws=None):
    spans=windows() if ws is None else ws
    return sorted({(b,t) for i,j,s,e,u,v in spans
                   for b,lo,hi in [(i,s,e),(j,u,v)] for t in range(lo,hi)})
def selection(S,machine,A,N=83,H=None,ws=None,fixed=None):
    h=(111-2*A if machine=='I_ARC' else 56) if H is None else H
    fixed=set(R.C1.signed_requirements(S,machine)) if fixed is None else set(fixed)
    inspected=map_sites(ws); hits=collections.defaultdict(list)
    for b,t in inspected:
        if h+t<N and S[b][t] not in fixed: hits[S[b][t]].append([b,t])
    selected=[dict(face=c,hits=ps,bad_site_ceiling=N-h-min(t for b,t in ps)) for c,ps in sorted(hits.items())]
    return dict(H=h,fixed_faces=sorted(fixed),inspected=inspected,selected=selected)
def bound(C0,N,m,selected):
    if not selected: return C0,C0
    den=N-m; assert den>0
    bad=sum(x['bad_site_ceiling'] for x in selected)
    return (C0*max(0,den-bad)+den-1)//den,C0
def count(S,machine,A,which=IDS):
    base=R.C1.count(S,machine,A,['C1'])
    C0=int(base['survivors_upper']); assert C0==int(base['survivors_lower'])
    lo=hi=C0
    r=dict(machine=machine,A=A,constraints=list(which),baseline_C1=str(C0),survivors_lower=str(C0),
           survivors_upper=str(C0),zero=not C0,exact=True,increment_bits=None if not C0 else [0.,0.],
           structural_failure=base['structural_failure'],tuple_SAT_projection_size=1,sampled_count=False)
    if not C0: return r
    if 'U6_LOCAL' in which:
        ok,receipt=chart_check(S,machine); r['charts']=receipt
        if not ok: lo=hi=0; r['structural_failure']='map_chart'
    if 'U3_CUT' in which and hi:
        sel=selection(S,machine,A); r['position_receipt']=sel
        lo,hi=bound(hi,83,len(sel['fixed_faces']),sel['selected'])
    r.update(survivors_lower=str(lo),survivors_upper=str(hi),zero=not hi,exact=lo==hi)
    if hi:
        r['increment_bits']=[math.log2(C0)-math.log2(hi),None if not lo else math.log2(C0)-math.log2(lo)]
    else: r['increment_bits']=None
    return r
def true_retained(q,which=IDS):
    S=q['S']; key=q['key']; machine=q['machine']; A=q['A']
    if not R.OLD.true_survives(S,key) or not R.C1.true_retained(S,key,['C1']): return False
    if 'U6_LOCAL' in which and not chart_check(S,machine)[0]: return False
    if 'U3_CUT' in which:
        sel=selection(S,machine,A); H=sel['H']; loc={c:p for p,c in enumerate(key['deck'])}; bank=set(key['read'])
        if any(U[p]!=(p+1)%83 for U in key['actions'] for p in range(H,83)): return False
        for x in sel['selected']:
            for b,t in x['hits']:
                if loc[x['face']]>=H+t and loc[x['face']]-t not in bank: return False
    return True
def summary(rows):
    good=[r for r in rows if not r['zero']]
    return dict(n=len(rows),zero=sum(r['zero'] for r in rows),zero_fraction=sum(r['zero'] for r in rows)/len(rows),
                exact=sum(r['exact'] for r in rows),median_increment_bits=[statistics_median([r['increment_bits'][i] for r in good]) for i in [0,1]] if good else None)
def statistics_median(v):
    v=sorted(v); return (v[(len(v)-1)//2]+v[len(v)//2])/2
def decide(rows,expected):
    if len(rows)!=expected: return 'INCOMPLETE'
    if any(r['zero'] or r.get('true_retained') is False for r in rows): return 'FAILED_CONTROL'
    lo,hi=summary(rows)['median_increment_bits']
    if lo>=20: return 'MAP_PAYS'
    if hi<=1: return 'MAP_NOTHING'
    if lo>1 and hi<20: return 'MAP_WEAK'
    return 'UNPOWERED'
