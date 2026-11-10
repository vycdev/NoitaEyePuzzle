"""Exact common affine naming CSP, with independently checkable certificates."""
from af1282_common import *
from ortools.sat.python import cp_model

def multipliers(p,group):
    if group=='translations':return [1]
    if group=='dihedral':return [1,p-1]
    if group=='index2':return sorted({x*x%p for x in range(1,p)})
    assert group=='affine';return list(range(1,p))
def shape(arrows):
    f=dict(arrows)
    if len(f)!=len(arrows) or len(set(f.values()))!=len(f):return dict(invalid=True)
    fixed=[x for x,y in f.items() if x==y];seen=set(fixed);cycles=[];chains=[]
    for x in sorted(set(f)-set(f.values())):
        chain=[x]
        while chain[-1] in f:chain.append(f[chain[-1]])
        seen.update(chain);chains.append(chain)
    for x in sorted(set(f)-seen):
        if x in seen:continue
        cycle=[];y=x
        while y not in seen:cycle.append(y);seen.add(y);y=f[y]
        cycles.append(cycle)
    return dict(fixed=fixed,cycles=cycles,chains=chains,invalid=False)
def cheap(maps,p=83,group='affine'):
    """Sound single-map / equal-on-two and unequal-on-one certificates."""
    allowed=multipliers(p,group);orders={p}
    for a in allowed:
        z=a;k=1
        while z!=1:z=z*a%p;k+=1
        if a!=1:orders.add(k)
    for i,ar in enumerate(maps):
        s=shape(ar)
        if s['invalid']:return dict(kind='not_partial_bijection',core=[i])
        moved=[e for e in ar if e[0]!=e[1]]
        if len(s['fixed'])>=(1 if group=='translations' else 2) and moved:
            return dict(kind='too_many_fixed',core=[i],fixed=s['fixed'][:2],moved=moved[0])
        lengths={len(c) for c in s['cycles']}
        if lengths-set(orders) or len(lengths)>1:return dict(kind='cycle_shape',core=[i],cycles=s['cycles'])
        # Nonidentity translation has no fixed point. Other elements have one
        # fixed point and (p-1)/order equal cycles. Open paths must fit those.
        if moved:
            feasible=False
            for order in orders:
                if lengths and lengths!={order}:continue
                if s['fixed'] and order==p:continue
                slots=(p if order==p else p-1)//order-len(s['cycles'])
                sizes=sorted([len(c) for c in s['chains']],reverse=True)
                if sizes and max(sizes)>order:continue
                # Only a necessary capacity bound; exact packing is left to CSP.
                if sum(sizes)<=slots*order:feasible=True;break
            if not feasible:return dict(kind='cycle_capacity',core=[i],shape=s)
    fs=list(map(dict,maps))
    for i,j in itertools.combinations(range(len(maps)),2):
        common=fs[i].keys()&fs[j].keys();equal=[x for x in common if fs[i][x]==fs[j][x]];unequal=[x for x in common if fs[i][x]!=fs[j][x]]
        if len(equal)>=2 and unequal:
            x=unequal[0];return dict(kind='agree_two_disagree_one',core=[i,j],agreements=[[x,fs[i][x]] for x in equal[:2]],disagreement=[x,fs[i][x],fs[j][x]])
    return None
def verify(maps,phi,p=83,group='affine'):
    assert sorted(phi)==list(range(p)); params=[];allowed=multipliers(p,group)
    for ar in maps:
        if not ar:params.append([1,0]);continue
        x,y=ar[0]
        if len(ar)==1:
            a=allowed[0];b=(phi[y]-a*phi[x])%p
        else:
            u,v=next((e for e in ar if e[0]!=x),(x,y))
            if u==x:a=allowed[0]
            else:a=(phi[v]-phi[y])*pow((phi[u]-phi[x])%p,-1,p)%p
            b=(phi[y]-a*phi[x])%p
        assert a in allowed and all((a*phi[x]+b-phi[y])%p==0 for x,y in ar)
        params.append([a,b])
    return params
def constructive(ar,p,group):
    """Exact single-map completion by packing paths in affine cycles."""
    s=shape(ar)
    if s['invalid']:return None
    if not any(x!=y for x,y in ar):return list(range(p))
    for a in multipliers(p,group):
        for b in ([1] if a==1 else [0]):
            f=[(a*x+b)%p for x in range(p)];seen=set();cycles=[]
            for x in range(p):
                if x in seen:continue
                cyc=[];y=x
                while y not in seen:cyc.append(y);seen.add(y);y=f[y]
                cycles.append(cyc)
            phi=[-1]*p;free=cycles[:];ok=True
            for cyc in [[v] for v in s['fixed']]+s['cycles']:
                k=next((k for k,c in enumerate(free) if len(c)==len(cyc)),None)
                if k is None:ok=False;break
                target=free.pop(k)
                for x,y in zip(cyc,target):phi[x]=y
            if not ok:continue
            # Bin packing is complete, not first-fit: at most p vertices.
            paths=sorted(s['chains'],key=len,reverse=True);bins=[c[:] for c in free]
            def pack(k):
                if k==len(paths):return True
                path=paths[k];tried=set()
                for j,space in enumerate(bins):
                    if len(space)<len(path) or len(space) in tried:continue
                    tried.add(len(space));target=space[:len(path)];bins[j]=space[len(path):]
                    for x,y in zip(path,target):phi[x]=y
                    if pack(k+1):return True
                    bins[j]=space
                return False
            if not pack(0):continue
            unused=iter(sorted(set(range(p))-set(phi)))
            for x in range(p):
                if phi[x]<0:phi[x]=next(unused)
            verify([ar],phi,p,group);return phi
    return None
def solve(maps,p=83,group='affine',cap=10,hint=None,engine='native'):
    begin=time.monotonic();maps=[sorted(set(map(tuple,m))) for m in maps]
    cert=cheap(maps,p,group)
    if cert:return dict(status='UNSAT',certificate=cert,seconds=time.monotonic()-begin)
    if hint is not None:
        try:
            params=verify(maps,hint,p,group)
            return dict(status='SAT',phi=hint,parameters=params,method='verified_input_witness',seconds=time.monotonic()-begin)
        except AssertionError:pass
    active=[m for m in maps if any(x!=y for x,y in m)]
    if len(active)<=1:
        phi=constructive(active[0],p,group) if active else list(range(p))
        if phi is not None:return dict(status='SAT',phi=phi,parameters=verify(maps,phi,p,group),method='cycle_packing',seconds=time.monotonic()-begin)
        return dict(status='UNSAT',certificate=dict(kind='exact_single_map_packing',core=[maps.index(active[0])]),seconds=time.monotonic()-begin)
    if engine=='native':
        lib=ctypes.CDLL(str(G/'exact.dylib'));fn=lib.exact;P=ctypes.POINTER(ctypes.c_int)
        fn.argtypes=[ctypes.c_int,ctypes.c_int,P,P,ctypes.c_int,P,ctypes.c_double,P,ctypes.POINTER(ctypes.c_uint64)];fn.restype=ctypes.c_int
        arr=lambda xs:(ctypes.c_int*len(xs))(*xs)
        out=arr([0]*p);nn=ctypes.c_uint64();allowed=multipliers(p,group)
        status=fn(p,len(active),arr(list(map(len,active))),arr([v for m in active for e in m for v in e]),len(allowed),arr(allowed),max(.001,cap-(time.monotonic()-begin)),out,ctypes.byref(nn))
        result=dict(status={1:'SAT',0:'UNSAT',-1:'CAPPED'}[status],seconds=time.monotonic()-begin,nodes=nn.value,method='exhaustive_propagation')
        if status==1:result.update(phi=list(out),parameters=verify(maps,list(out),p,group))
        return result
    model=cp_model.CpModel();v=[model.new_int_var(0,p-1,f'x{i}') for i in range(p)];model.add_all_different(v)
    # A moved arrow is a legal two-point gauge. It strengthens the first row.
    x0,x1=next(e for m in sorted(active,key=len,reverse=True) for e in m if e[0]!=e[1]);model.add(v[x0]==0);model.add(v[x1]==1)
    for k,ar in enumerate(active):
        a=model.new_int_var_from_domain(cp_model.Domain.from_values(multipliers(p,group)),f'a{k}')
        b=model.new_int_var(0,p-1,f'b{k}')
        for x,y in ar:
            t=model.new_int_var(0,(p-1)**2,f't{k}_{x}');model.add_multiplication_equality(t,[a,v[x]])
            q=model.new_int_var(0,p-1,f'q{k}_{x}');model.add(t+b==v[y]+p*q)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-begin));solver.parameters.random_seed=1282
    status=solver.solve(model)
    out=dict(status='UNSAT' if status==cp_model.INFEASIBLE else 'SAT' if status in (cp_model.OPTIMAL,cp_model.FEASIBLE) else 'CAPPED',seconds=time.monotonic()-begin,cp_status=solver.status_name(status),branches=solver.num_branches)
    if out['status']=='SAT':out.update(phi=[solver.value(z) for z in v]);out['parameters']=verify(maps,out['phi'],p,group)
    return out
