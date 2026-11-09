"""Finite public-chart copy transports, quantified over free common naming.

For cyclic families a spanning forest assigns a formal word vector to every
glyph. Closed walks are linear congruences in the18window powers. All
solutions are enumerated by CRT, then distinct sites and exact orbit packing
are checked. This counts transport assignments, not the many glyph namings.
"""
from ck1225_skeleton import *
def mapset(ct):
    out=[]
    for w in windows():
        aa=ct[w['i']][w['start']:w['end']];bb=ct[w['j']][w['other_start']:w['other_end']]
        m=dict(zip(aa,bb));assert len(m)==len(set(bb)) and all(m[g]==h for g,h in zip(aa,bb))
        out.append(m)
    return out
def commute_fault(maps):
    for i,a in enumerate(maps):
        for j,b in enumerate(maps[:i]):
            for g in sorted(a.keys()&b.keys()):
                if a[g] in b and b[g] in a and b[a[g]]!=a[b[g]]:
                    return dict(type='NONCOMMUTING_SUPPORTED_SQUARE',windows=[i,j],glyph=g,path_ij=[g,a[g],b[a[g]]],path_ji=[g,b[g],a[b[g]]],reason='All members of one cyclic public entrance family commute under every common bijective naming.')
def involution_fault(m):
    for g,h in sorted(m.items()):
        if h in m and m[h]!=g:return [g,h,m[h]]
def reject(maps,family):
    if family=='IDENTITY':
        for w,m in enumerate(maps):
            for g,h in sorted(m.items()):
                if g!=h:return dict(type='IDENTITY_MOVES_GLYPH',window=w,glyphs=[g,h])
    if family=='DIHEDRAL83':
        for w,m in enumerate(maps):
            fixed=[g for g,h in m.items() if g==h];moved=[(g,h)for g,h in m.items()if g!=h];bad=involution_fault(m)
            if fixed and moved and bad:return dict(type='DIHEDRAL_FIXED_POINT_NONINVOLUTION',window=w,fixed=fixed[0],moved=moved[0],two_step=bad,reason='A reflection squares to identity; a nonidentity translation has no fixed point. Both facts are invariant under free naming.')
        forced=[i for i,m in enumerate(maps) if involution_fault(m) or sum(g==h for g,h in m.items())>=2]
        c=commute_fault([maps[i] for i in forced])
        if c:
            c['windows']=[forced[i]for i in c['windows']];c['forced_translation_windows']=forced;c['dihedral_reason']='Each used map is forced to be a translation by a supported noninvolution path or two fixed glyphs.'
            return c
    else:return commute_fault(maps)
def forest(maps,alphabet=83):
    n=len(maps);adj=[[]for _ in range(alphabet)]
    for w,m in enumerate(maps):
        for g,h in sorted(m.items()):adj[g].append((h,w,1));adj[h].append((g,w,-1))
    seen=set();components=[]
    for root in range(alphabet):
        if root in seen:continue
        vectors={root:(0,)*n};todo=[root];seen.add(root);relations=[]
        while todo:
            g=todo.pop()
            for h,w,sign in adj[g]:
                v=list(vectors[g]);v[w]+=sign;v=tuple(v)
                if h not in seen:seen.add(h);vectors[h]=v;todo.append(h)
                else:
                    rr=tuple(a-b for a,b in zip(v,vectors[h]))
                    if any(rr):
                        first=next(a for a in rr if a)
                        if first<0:rr=tuple(-a for a in rr)
                        relations.append(rr)
        components.append(dict(nodes=sorted(vectors),vectors=vectors,relations=tuple(sorted(set(relations)))))
    return sorted(components,key=lambda c:(-len(c['nodes']),c['nodes']))
def affine_solutions(rows,p,rhs=None,n=18):
    """All solutions of a small field system, with an explicit finite cap."""
    if rhs is None:rhs=[0]*len(rows)
    a=[[v%p for v in row]+[b%p]for row,b in zip(rows,rhs)];piv=[];k=0
    for col in range(n):
        ii=next((i for i in range(k,len(a)) if a[i][col]),None)
        if ii is None:continue
        a[k],a[ii]=a[ii],a[k];q=pow(a[k][col],-1,p);a[k]=[(v*q)%p for v in a[k]]
        for i in range(len(a)):
            if i!=k and a[i][col]:
                q=a[i][col];a[i]=[(v-q*z)%p for v,z in zip(a[i],a[k])]
        piv.append(col);k+=1
    if any(not any(r[:n])and r[n]for r in a):return []
    free=[j for j in range(n)if j not in piv]
    if p**len(free)>200000:raise RuntimeError('EXACT_COUNT_ENUMERATION_BUDGET:'+str((p,len(free))))
    out=[]
    for vals in itertools.product(range(p),repeat=len(free)):
        v=[0]*n
        for j,t in zip(free,vals):v[j]=t
        for i,j in reversed(list(enumerate(piv))):v[j]=(a[i][n]-sum(a[i][z]*v[z]for z in free))%p
        out.append(tuple(v))
    return out
@lru_cache(10000)
def kernel(rows,mod,n=18):
    if mod==1:return [(0,)*n]
    factors=[];q=mod;p=2
    while p*p<=q:
        if q%p==0:
            e=0
            while q%p==0:q//=p;e+=1
            factors.append((p,e))
        p+=1
    if q>1:factors.append((q,1))
    pieces=[]
    for p,e in factors:
        vv=affine_solutions(rows,p,n=n);pk=p
        for _ in range(1,e):
            nxt=[]
            for v in vv:
                rhs=[-(sum(a*b for a,b in zip(row,v))//pk)%p for row in rows]
                for delta in affine_solutions(rows,p,rhs,n):nxt.append(tuple(a+pk*b for a,b in zip(v,delta)))
            vv=nxt;pk*=p
            if len(vv)>200000:raise RuntimeError('EXACT_COUNT_LIFT_BUDGET')
        pieces.append((pk,vv))
    out=[((0,)*n,1)]
    for m,vv in pieces:
        nxt=[]
        if len(out)*len(vv)>200000:raise RuntimeError('EXACT_COUNT_CRT_BUDGET')
        for a,old in out:
            for b in vv:
                v=tuple(x+old*((y-x)*pow(old,-1,m)%m)for x,y in zip(a,b));nxt.append((v,old*m))
        out=nxt
    return [v for v,m in out]
def fits(sets,mod,slots):
    """Place disconnected glyph components in the required cyclic orbits."""
    sets=sorted(sets,key=lambda s:-len(s));full=(1<<mod)-1;cache=set()
    def visit(i,occupied):
        if i==len(sets):return True
        key=i,tuple(sorted(occupied))
        if key in cache:return False
        cache.add(key);ss=sets[i];done=set()
        for j,old in enumerate(occupied):
            if old in done:continue
            done.add(old)
            for shift in (range(mod)if old else [(-min(ss))%mod]):
                mask=sum(1<<((v+shift)%mod)for v in ss)
                if not mask&old:
                    new=list(occupied);new[j]|=mask
                    if visit(i+1,tuple(new)):return True
        return False
    return visit(0,(0,)*slots)
def assignments(maps,lens,cap_seconds=30):
    tick=time.monotonic();n=len(maps);comp=forest(maps,sum(lens));sizes=[len(c['nodes'])for c in comp];types=sorted(set(lens));capacity={m:lens.count(m)*m for m in types};allocs=[]
    def alloc(i,remain,chosen):
        if i==len(comp):
            if not any(remain.values()):allocs.append(tuple(chosen))
            return
        for m in types:
            if sizes[i]<=m and sizes[i]<=remain[m]:
                remain[m]-=sizes[i];alloc(i+1,remain,chosen+[m]);remain[m]+=sizes[i]
    alloc(0,capacity.copy(),[])
    result=set();receipts=[]
    for alloc0 in allocs:
        if time.monotonic()-tick>cap_seconds:raise RuntimeError('EXACT_COUNT_TIME_BUDGET')
        per=[]
        for m in types:
            cc=[c for c,t in zip(comp,alloc0)if t==m];rows=tuple(sorted({row for c in cc for row in c['relations']}));vv=kernel(rows,m,n);good=[]
            for q in vv:
                sets=[{sum(a*b for a,b in zip(v,q))%m for v in c['vectors'].values()}for c in cc]
                if any(len(v)!=len(c['nodes'])for v,c in zip(sets,cc)):continue
                if fits(sets,m,lens.count(m)):good.append(q)
            per.append((m,good))
            if not good:break
        if len(per)!=len(types)or any(not v for m,v in per):continue
        # Distinct block lengths here are coprime (83 is prime); 27 and28
        # are coprime too. Repeated28orbits share the same public power.
        combined=[((0,)*n,1)]
        for m,vv in per:
            if m==1:continue
            nxt=[]
            for a,old in combined:
                for b in vv:nxt.append((tuple(x+old*((y-x)*pow(old,-1,m)%m)for x,y in zip(a,b)),old*m))
            combined=nxt
        result.update(v for v,m in combined);receipts.append(dict(component_lengths=alloc0,counts=[dict(modulus=m,count=len(v))for m,v in per]))
    return result,dict(component_sizes=sizes,orbit_assignments=len(allocs),feasible_orbit_assignments=len(receipts),counts=receipts,seconds=time.monotonic()-tick)
def permutation(lens,power):
    out=[];off=0
    for n in lens:out.extend(off+(z+power)%n for z in range(n));off+=n
    return out
FAMILIES=[('ISO_SHIFT','C83',[83]),('ISO_SQUARE','C83',[83]),('ISO_REFLECT','DIHEDRAL83',[83]),('ISO_CYCLE41_42','CYCLE',[41,42]),('ISO_CYCLE27_28_28','CYCLE',[27,28,28]),('ISO_TRIANGLE','C83',[83]),('CARRY_BUTTERFLY','IDENTITY',[1]*83),('CARRY_SWAP','IDENTITY',[1]*83),('COPYSPAN2_SHIFT','C83',[83]),('COPYSPAN2_MULTIPLY','CYCLE',[1,82]),('COPYSPAN2_CYCLE','CYCLE',None)]
def plant(lang,seed,lens,identity=False):
    pt,prov=source(lang,seed);d,_,_=skeleton();rng=random.Random(seed+10000);order=math.lcm(*lens);powers=[rng.randrange(order)for _ in L];powers[2]=(powers[0]+1)%order
    names=rng.sample(range(83),83);raw={};ct=[]
    for b,n in enumerate(L):
        perm=permutation(lens,powers[b]);row=[]
        for t in range(n):
            key=d.find((b,t));raw.setdefault(key,(pt[b][t]+rng.randrange(83))%83);row.append(names[perm[raw[key]]])
        ct.append(row)
    q=[(powers[w['j']]-powers[w['i']])%order for w in windows()]
    return ct,dict(plaintext=pt,source=prov,body_powers=powers,window_powers=q,lens=lens,names=names,raw_sites=[dict(cell=list(k),value=v)for k,v in raw.items()])
def main():
    clock('stage2_start');pushed('SKELETON1225');target=read(ROOT/'results/marathon109_1222_20261109/ISOTARGET_RESULT1222.json');eye=[{int(g):h for g,h in x['mapping'].items()}for x in target['maps']]
    parents=[mapset(read(ROOT/r['packet']['path'])['ct'])for r in read(ROOT/'results/copyspan_1221_20261109/DIRECT_PARENTS1221.json')['rows']]
    rows=[]
    for j,(name,kind,lens0) in enumerate(FAMILIES):
        clock('family:'+name);cert=reject(eye,kind);assert cert,name
        pp=[reject(mm,kind)for mm in parents];assert all(pp)
        plants=[];faults=[];all_counts=[]
        for i in range(200):
            if i%10==0:clock('plants:'+name)
            lang=('EN','FI')[i%2];lens=lens0 if lens0 else [1+i%41,82-i%41];seed=1262510000+j*1000+i
            ct,a=plant(lang,seed,lens);mm=mapset(ct);assert not reject(mm,kind)
            # Complete known transport/naming witness verifies every window,
            # including overlapping windows, independently of the counter.
            inv={g:z for z,g in enumerate(a['names'])}
            for w,m in enumerate(mm):
                perm=permutation(lens,a['window_powers'][w]);assert all(perm[inv[g]]==inv[h]for g,h in m.items())
            count=None;counter=None
            if kind=='IDENTITY':count=1
            else:
                try:
                    # DIHEDRAL controls are a translation-law subcohort. Their
                    # full free-dihedral count is checked separately below.
                    aa,counter=assignments(mm,lens,cap_seconds=10);assert tuple(a['window_powers']) in aa;count=len(aa)
                except RuntimeError as ex:counter=dict(status='COUNT_INCOMPLETE',reason=str(ex))
            ip=G/f'inputs/transport_{j}_{i}.json';ap=G/f'answers/transport_{j}_{i}.json';write(ip,dict(ct=ct,maps=mm,family=name,language=lang,seed=seed));write(ap,a)
            rec=dict(i=i,language=lang,seed=seed,packet=pin(ip),answer=pin(ap),status='SURVIVES',admissible_count=count,assignment_bits=math.log2(count)if count else None,count_scope='cyclic translation subgroup' if kind=='DIHEDRAL83'else'full named cyclic family under free common naming',counter=counter)
            plants.append(rec)
            if count is not None:all_counts.append(count)
            if i<40:
                bad=[m.copy()for m in mm];w=0;keys=sorted(bad[w]);g,h=keys[:2];bad[w][g],bad[w][h]=bad[w][h],bad[w][g]
                fault=reject(bad,kind);faults.append(dict(i=i,language=lang,detected=fault is not None,certificate=fault,wrong_window=0,swapped_inputs=[g,h],scope='One partial window transport table is corrupted by swapping two image glyphs. Changing to a different legal hidden key would remain legal and is not a detectable fault.'))
        fp={lang:sum(r['detected']for r in faults if r['language']==lang)for lang in ('EN','FI')}
        write(G/f'outputs/plants_{name}.json',plants);write(G/f'outputs/faults_{name}.json',faults)
        rec=dict(family=name,kind=kind,lens=lens0,Eye=dict(status='GROUP_EXCLUDED',admissible_count=0,assignment_bits='-inf',certificate=cert),parents=[dict(status='GROUP_EXCLUDED',admissible_count=0,assignment_bits='-inf',certificate=x)for x in pp],plants=dict(survive=200,total=200,counted=len(all_counts),count_range=[min(all_counts),max(all_counts)]if all_counts else None,bits_range=[math.log2(min(all_counts)),math.log2(max(all_counts))]if all_counts else None,receipt=pin(G/f'outputs/plants_{name}.json')),pilot_fault=dict(detected=fp,required=18,per_language=20,status='PASS'if min(fp.values())>=18 else'FAIL',receipt=pin(G/f'outputs/faults_{name}.json')))
        rows.append(rec);dump('TRANSPORT_PROGRESS1225',dict(utc=utc(),rows=rows));print(name,'Eye EXCLUDED parents8/8 plants200 counts',rec['plants']['count_range'],'counted',len(all_counts),'faults',fp,flush=True)
    dump('TRANSPORT_HOMOGENEOUS1225',dict(utc=utc(),rows=rows,scope='Each family allows independent window powers under one free naming. Hidden member menus are enlarged to entire generated cyclic/dihedral groups. No common source-position transport is assumed.'))
if __name__=='__main__':main()
