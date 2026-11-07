"""Exact free glyph naming for the two step1158 puzzle alphabets.

The source grammar and language score do not constrain this physical consumer.
Two encodings share only the literal catalogue and final physical replay.
"""
from af1161_models import *


def naming_draw(seed,n=83):
    z=list(range(n));random.Random(seed^0x1161AFF).shuffle(z);return z


def named_encode(name,key,naming,pt):
    return [[naming[x] for x in row] for row in encode(name,key,pt)]


def physical_check(spec,result):
    if result.get('status')!='SAT':return result
    n=spec.get('n',83);bank=tuple(spec.get('bank',B));P=spec.get('period',DESIGNS[spec['name']]['period'])
    N=result['naming'];key=result['key'];pt=result['plaintext']
    assert sorted(N)==list(range(n)) and len(key)==P
    poles=[-1]+([x for x in range(n) if x not in bank] if DESIGNS[spec['name']]['projective'] else [])
    assert all(p in poles and 1<=u<n and 0<=v<n for p,u,v in key)
    for b,row in enumerate(spec['ciphertext']):
        for t,g in enumerate(row):
            a=pt[b][t];assert 0<=a<len(bank)
            j=(t if t<49 else t-ALIGN[b])%P
            z=transform(key[j],bank[a],n)
            if t>=49:z=chart(b,n)[z]
            assert N[z]==g
            a0=spec.get('crib',[])
            if b<len(a0) and t<len(a0[b]) and a0[b][t] is not None:assert a==a0[b][t]
    result['exact_reencryption']=True;return result


def records(spec):
    n=spec.get('n',83);P=spec.get('period',DESIGNS[spec['name']]['period']);out=[];crib=spec.get('crib',[])
    for b,row in enumerate(spec['ciphertext']):
        for t,g in enumerate(row):
            j=(t if t<49 else t-ALIGN[b])%P
            c=b if t>=49 else 0
            a=crib[b][t] if b<len(crib) and t<len(crib[b]) else None
            out.append((j,c,g,a))
    return list(dict.fromkeys(out))


def cp_decode(spec):
    from ortools.sat.python import cp_model as cp
    n=spec.get('n',83);bank=tuple(spec.get('bank',B));P=spec.get('period',DESIGNS[spec['name']]['period']);A=len(bank)
    m=cp.CpModel();X=[m.NewIntVar(0,n-1,f'X{g}') for g in range(n)]
    if not spec.get('injectivity_mutant'):m.AddAllDifferent(X)
    if 'naming' in spec:
        for x,g in enumerate(spec['naming']):m.Add(X[g]==x)
    us=[m.NewIntVar(1,n-1,f'u{j}') for j in range(P)];vs=[m.NewIntVar(0,n-1,f'v{j}') for j in range(P)]
    poles=[-1]+([x for x in range(n) if x not in bank] if DESIGNS[spec['name']]['projective'] else [])
    ps=[m.NewIntVar(0,len(poles)-1,f'p{j}') for j in range(P)]
    table=[(a,k,fvalue(p,x,n)) for a,x in enumerate(bank) for k,p in enumerate(poles)]
    cached={};av={}
    for idx,(j,c,g,known) in enumerate(records(spec)):
        if (c,g) not in cached:
            inv=[0]*n
            for x,y in enumerate(chart(c,n)):inv[y]=x
            z=m.NewIntVar(0,n-1,f'z{c}_{g}');m.AddElement(X[g],inv,z);cached[c,g]=z
        z=cached[c,g];a=m.NewIntVar(0,A-1,f'a{idx}');av[j,c,g,known]=a
        if known is not None:m.Add(a==known)
        f=m.NewIntVar(0,n-1,f'f{idx}');m.AddAllowedAssignments([a,ps[j],f],table)
        prod=m.NewIntVar(0,(n-1)**2,f'prod{idx}');m.AddMultiplicationEquality(prod,[us[j],f]);m.AddModuloEquality(z,prod+vs[j],n)
    s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=spec.get('seconds',600);s.parameters.random_seed=1161
    status=s.Solve(m)
    if status==cp.INFEASIBLE:return dict(status='UNSAT',encoding='CP',complete=True)
    if status not in (cp.FEASIBLE,cp.OPTIMAL):return dict(status='CAPPED',encoding='CP',complete=False)
    N=[0]*n
    for g,x in enumerate(X):N[s.Value(x)]=g
    keys=[[poles[s.Value(ps[j])],s.Value(us[j]),s.Value(vs[j])] for j in range(P)]
    # A noninjective mutant supplies a constraint witness only, never a legal key.
    if spec.get('injectivity_mutant'):return dict(status='SAT_MUTANT',coordinates=[s.Value(x) for x in X],encoding='CP',complete=True)
    pt=[];crib=spec.get('crib',[])
    for b,row in enumerate(spec['ciphertext']):
        rr=[]
        for t,g in enumerate(row):
            j=(t if t<49 else t-ALIGN[b])%P;c=b if t>=49 else 0;k=crib[b][t] if b<len(crib) and t<len(crib[b]) else None
            rr.append(s.Value(av[j,c,g,k]))
        pt.append(rr)
    return physical_check(spec,dict(status='SAT',encoding='CP',complete=True,key=keys,naming=N,plaintext=pt))


class SearchCap(Exception):pass

def bitset_decode(spec):
    """Exact GAC on phase-catalogue/image pairs and injective naming domains."""
    n=spec.get('n',83);bank=tuple(spec.get('bank',B));P=spec.get('period',DESIGNS[spec['name']]['period']);start=time.monotonic();deadline=start+spec.get('seconds',600)
    keys,iv,masks=build_catalog(spec['name'],n,bank);K=len(keys);recs=records(spec);cache={};edges=[]
    def bits(a):return int.from_bytes(np.packbits(a,bitorder='little').tobytes(),'little')
    for j,c,g,a in recs:
        if (c,a) not in cache:
            inv=[0]*n
            for x,y in enumerate(chart(c,n)):inv[y]=x
            cache[c,a]=[masks[inv[x]] if a is None else bits(iv[:,inv[x]]==a) for x in range(n)]
        edges.append((j,g,cache[c,a]))
    def members(d):
        while d:
            z=d&-d;yield z.bit_length()-1;d-=z
    def propagate(xd,kd):
        change=True
        while change:
            if time.monotonic()>deadline:raise SearchCap
            change=False
            if not spec.get('injectivity_mutant'):
                fixed=[d for d in xd if d.bit_count()==1]
                if len(set(fixed))!=len(fixed):return False
                taken=0
                for d in fixed:taken|=d
                for g,d in enumerate(xd):
                    if d.bit_count()>1:
                        z=d&~taken
                        if not z:return False
                        if z!=d:xd[g]=z;change=True
            for j,g,allow in edges:
                dx=0;dk=0
                for x in members(xd[g]):
                    part=allow[x]&kd[j]
                    if part:dx|=1<<x;dk|=part
                if not dx or not dk:return False
                if dx!=xd[g]:xd[g]=dx;change=True
                if dk!=kd[j]:kd[j]=dk;change=True
        return True
    nodes=0
    def search(xd,kd):
        nonlocal nodes
        nodes+=1
        if not propagate(xd,kd):return None
        active={g for _,g,_ in edges};choices=[(xd[g].bit_count(),0,g) for g in active if xd[g].bit_count()>1]
        choices += [(d.bit_count(),1,j) for j,d in enumerate(kd) if d.bit_count()>1]
        if not choices:return xd,kd
        _,kind,j=min(choices);d=xd[j] if kind==0 else kd[j]
        for z in members(d):
            xx=xd.copy();kk=kd.copy()
            if kind==0:xx[j]=1<<z
            else:kk[j]=1<<z
            found=search(xx,kk)
            if found is not None:return found
        return None
    xd=[(1<<n)-1]*n;kd=[(1<<K)-1]*P
    if 'naming' in spec:
        for x,g in enumerate(spec['naming']):xd[g]=1<<x
    try:found=search(xd,kd)
    except (SearchCap,RecursionError):return dict(status='CAPPED',encoding='BITSET',nodes=nodes,complete=False)
    if found is None:return dict(status='UNSAT',encoding='BITSET',nodes=nodes,complete=True)
    xd,kd=found;coords=[None]*n;used=set()
    for g,d in enumerate(xd):
        if d.bit_count()==1:coords[g]=d.bit_length()-1;used.add(coords[g])
    for g in range(n):
        if coords[g] is None:
            coords[g]=next(x for x in members(xd[g]) if x not in used);used.add(coords[g])
    if spec.get('injectivity_mutant'):return dict(status='SAT_MUTANT',coordinates=coords,encoding='BITSET',complete=True)
    N=[None]*n
    for g,x in enumerate(coords):N[x]=g
    ids=[(d&-d).bit_length()-1 for d in kd];key=[list(map(int,keys[j])) for j in ids];pt=[]
    for b,row in enumerate(spec['ciphertext']):
        inv={y:x for x,y in enumerate(chart(b,n))};pt.append([int(iv[ids[(t if t<49 else t-ALIGN[b])%P],coords[g] if t<49 else inv[coords[g]]]) for t,g in enumerate(row)])
    return physical_check(spec,dict(status='SAT',encoding='BITSET',nodes=nodes,complete=True,key=key,naming=N,plaintext=pt))


def main():
    spec=read(sys.argv[1]);tick=time.monotonic();fn=cp_decode if spec.get('encoding','CP')=='CP' else bitset_decode
    o=fn(spec)
    if o['status']=='UNSAT' and spec.get('first_death'):
        # The same call budget covers full legality and exact prefix search.
        total=sum(map(len,spec['ciphertext']));lo=0;hi=total;settled=True
        while hi-lo>1:
            remaining=spec.get('seconds',600)-(time.monotonic()-tick)
            if remaining<=0:settled=False;break
            mid=(lo+hi)//2;sub=dict(spec);sub['seconds']=remaining;sub['first_death']=False;sub['ciphertext']=[];left=mid
            for row in spec['ciphertext']:
                count=min(left,len(row));sub['ciphertext'].append(row[:count]);left-=count
            z=fn(sub)
            if z['status']=='UNSAT':hi=mid
            elif z['status']=='SAT':lo=mid
            else:settled=False;break
        o['first_death']=hi if settled else None;o['first_death_certified']=settled
    o['seconds']=time.monotonic()-tick;write(sys.argv[2],o)
if __name__=='__main__':main()
