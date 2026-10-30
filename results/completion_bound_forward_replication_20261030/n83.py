#!/Users/vycdev/eyeloop/venv/bin/python
import collections, itertools, json, math, pathlib, sys, time, hashlib
from fractions import Fraction as F
from machinery import protected,base,feasible,count,bins,boundB
from boundary import literal
sys.set_int_max_str_digits(0)

def compact(x):
    s=str(x)
    return s if len(s)<=240 else {'exact_rational_sha256':hashlib.sha256(s.encode()).hexdigest(),'exact_rational_bytes':len(s),'display_approx':float(x)}

def build(spec):
    B,A,U=protected(spec); U=sorted(U); N=spec['N']; M=spec['M']
    domains=[]
    for u in U:
        supports=[set(spec['S'][i]) for i,b in enumerate(B) if any(spec['S'][i][t]==u and t>spec['OPEN'][i] for t in b)]
        domain=set.intersection(*supports) if supports else set(range(N))
        if u in A: domain &= {u}
        domains.append(sorted(domain))
    positions=[]
    for vals in itertools.product(*domains):
        if len(set(vals))!=len(vals): continue
        if any(u not in U and u in vals for u in A): continue
        q=dict(zip(U,vals)); rows=base(spec,q,B)
        if not feasible(spec,rows): continue
        values=[]
        for s,r in zip(spec['S'],rows):
            K,D,u,ell,m=count(s,r,M)
            orders,legal=literal(s,r)
            assert (len(orders),len(legal))==(D,K)
            values.append((K,D,u,ell,m))
        # Injective partial mapping extends by pairing remaining domains/images.
        assert len(set(vals))==len(U) and len(set(range(N))-set(U))==len(set(range(N))-set(vals))
        positions.append((vals,rows,values))
    assert positions
    tracked=U[0] if len(U)==1 else None
    alt=sum(vals[0]!=tracked for vals,_,_ in positions) if tracked is not None else 0
    w=bins(N,M); e=min(F(1),2*alt*w[tracked]*max(w)) if tracked is not None else F(1)
    ei=min(F(1),F(2*alt,N*N)) if tracked is not None else F(1)
    comparisons=[]
    for h in spec['h']:
      for C in spec['C']:
        product=lambda values,j:math.prod((1-(1-v[j])**C for v in values),start=F(1))
        floor_min=min(product(v,3) for _,_,v in positions)
        ideal_min=min(product(v,2) for _,_,v in positions)
        ident=[v for vals,_,v in positions if all(x==y for x,y in zip(vals,U))]
        assert ident
        sub_floor=(1-e)**h*min(product(v,3) for v in ident) if tracked is not None else F(0)
        sub_ideal=(1-ei)**h*min(product(v,2) for v in ident) if tracked is not None else F(0)
        fa=max(floor_min,sub_floor); ia=max(ideal_min,sub_ideal); alpha=min(fa,ia)
        bb=boundB(spec,h,C); upper=min(F(1),bb/alpha) if alpha else F(1)
        old=F(1,N**h)
        for _,_,_,_,m in positions[0][2]:
            for n in range(2,m+1): old*=F(M//n,M)
        comparisons.append({'old_alpha':old,'h':h,'C':C,'B':bb,'all_placement_floor_min':floor_min,'identity_subset_floor_alpha':sub_floor,'certified_floor_alpha':fa,'certified_ideal_alpha':ia,'certified_common_alpha':alpha,'certified_conditional_upper':upper})
    return {'name':spec['name'],'U':U,'positions':positions,'escape_floor':e,'escape_ideal':ei,'comparisons':comparisons}

def main():
    root=pathlib.Path(__file__).parent; specs=json.loads((root/'SPECIFICATIONS.json').read_text())['N83']; t=time.monotonic()
    producer=json.loads(pathlib.Path('results/finite_cap_completion_success_bound_20261030/N83_PANEL.json').read_text())
    reports=[]; expanded=[]
    for s,p in zip(specs,producer['panels']):
        x=build(s); assert len(x['positions'])==p['feasible_injections']
        assert sum(any(v[0]==0 for v in vals) for _,_,vals in x['positions'])==p['zero_completion_placements']
        assert str(x['escape_floor'])==p['identity_subset_escape_floor'] and str(x['escape_ideal'])==p['identity_subset_escape_ideal']
        for own,old in zip(x['comparisons'],p['comparisons']):
            for k,v in own.items():
                if k in ('h','C'): assert v==old[k]
                else: assert compact(v)==old[k],(x['name'],k,own['h'],own['C'],compact(v),old[k])
        expanded.append({'name':x['name'],'cells':[{k:str(v) if isinstance(v,F) else v for k,v in c.items()} for c in x['comparisons']]})
        reports.append({'name':x['name'],'U':x['U'],'placements':len(x['positions']),'zero':p['zero_completion_placements'],'informative':sum(v['certified_conditional_upper']<1 for v in x['comparisons']),'cells':[ {k:compact(v) if isinstance(v,F) else v for k,v in c.items()} for c in x['comparisons']]})
    print(json.dumps({'seconds':time.monotonic()-t,'panels':[(r['name'],r['placements'],r['zero'],r['informative']) for r in reports]}),flush=True)
    (root/'generated'/'n83_own.json').write_text(json.dumps(reports,indent=2)+'\n')
    (root/'generated'/'n83_expanded.json').write_text(json.dumps(expanded,indent=2)+'\n')
if __name__=='__main__': main()
