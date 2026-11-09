"""Exact odd-prime dihedral assignment count with free common glyph names."""
from ck1225_transport import *
def dihedral_assignments(maps,p=83,cap_seconds=30):
    tick=time.monotonic();n=len(maps);forced={i for i,m in enumerate(maps)if involution_fault(m) or sum(g==h for g,h in m.items())>=2};amb=[i for i in range(n)if i not in forced];result=set();states=[]
    if len(amb)>16:raise RuntimeError('DIHEDRAL_SIGN_BUDGET')
    for flags in itertools.product([1,-1],repeat=len(amb)):
        signs=[1]*n
        for i,s in zip(amb,flags):signs[i]=s
        adj=[[]for _ in range(p)]
        for w,m in enumerate(maps):
            s=signs[w]
            for g,h in m.items():adj[g].append((h,w,s,1));adj[h].append((g,w,s,-s))
        seen=set();components=[];rows=[]
        for root in range(p):
            if root in seen or not adj[root]:continue
            coords={root:(1,(0,)*n)};todo=[root];seen.add(root);loops=[]
            while todo:
                g=todo.pop();sg,v=coords[g]
                for h,w,s,c in adj[g]:
                    ns=s*sg;nv=[s*a for a in v];nv[w]+=c;nv=tuple(nv)
                    if h not in seen:coords[h]=(ns,nv);seen.add(h);todo.append(h)
                    else:
                        hs,hv=coords[h];loops.append((ns-hs,tuple(a-b for a,b in zip(nv,hv))))
            odd=next(((a,v)for a,v in loops if a%p),None)
            for a,v in loops:
                rr=v if not a else tuple((z-a*b*pow(odd[0],-1,p))%p for z,b in zip(v,odd[1]))
                if any(z%p for z in rr):rows.append(tuple(z%p for z in rr))
            components.append((coords,odd))
        rows=tuple(sorted(set(rows)));vv=affine_solutions(rows,p,n=n);accepted=0
        for q in vv:
            if time.monotonic()-tick>cap_seconds:raise RuntimeError('DIHEDRAL_COUNT_TIME_BUDGET')
            choices=[];bad=False
            for coords,odd in components:
                roots=[-sum(a*b for a,b in zip(odd[1],q))*pow(odd[0],-1,p)%p]if odd else range(p)
                masks=set()
                for r in roots:
                    ss={(sg*r+sum(a*b for a,b in zip(v,q)))%p for sg,v in coords.values()}
                    if len(ss)==len(coords):masks.add(sum(1<<z for z in ss))
                if not masks:bad=True;break
                choices.append(sorted(masks))
            if bad:continue
            choices.sort(key=lambda c:(len(c),-c[0].bit_count()))
            def pack(i,mask):
                if i==len(choices):return True
                return any(not c&mask and pack(i+1,mask|c)for c in choices[i])
            if pack(0,0):result.add(tuple(signs)+q);accepted+=1
        states.append(dict(signs=signs,linear_candidates=len(vv),accepted=accepted))
    return result,dict(ambiguous_windows=amb,sign_cases=len(states),states=states,seconds=time.monotonic()-tick)
