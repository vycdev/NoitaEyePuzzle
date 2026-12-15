"""Exhaustive small comparisons and known Finnish controls before target runs."""
from itertools import product
from pairs import *
import argparse

def tiny(solver,other):
    stats=defaultdict(Counter)
    def audit(m,graph,masks,arm,tag):
        n=max(max(t) for t in graph)+1
        edges=dict(zip(graph,masks))
        rev={k:set(members(z)) for k,z in reversed(list(edges.items()))}
        key=stats[str(m)+tag]
        if arm=='both':
            cases=[(e,d) for e in (1,-1) for d in range(m)]
        else:
            cases=[(0,0)]
        for e,d in cases:
            if e:
                sat=any(all((x[g]+e*x[h]+d)%m in A for (g,h),A in rev.items())
                        for x in product(range(m),repeat=n))
                detail,sol=shared(solver,m,n,edges,rev,e,d)
            else:
                sat=any(all((x[g]-x[n+h])%m in A for (g,h),A in rev.items())
                        for x in product(range(m),repeat=2*n))
                detail,sol=independent(other,m,n,edges,rev)
            assert detail['status']!='UNKNOWN' and (sol is not None)==sat
            key[detail['status']]+=1
            if not sat and all(masks):key['nonlocal']+=1
            if detail.get('checked',0)>1:key['branched']+=1
    triangle=[(0,1),(1,2),(2,0)]
    square=[(0,0),(0,1),(1,0),(1,1)]
    both=[(0,0),(0,1),(1,0)]
    for m in (4,6):
        for S in range(1<<m):
            audit(m,[(0,0)],[S],'both','loop')
        for graph,tag,arm in ((triangle,'triangle','both'),(both,'reverse','both'),(square,'square','independent')):
            # m=4 includes every possible subset including the empty set.
            # At m=6 cover every tuple of singletons and all assignments.
            alphabet=range(16) if m==4 else [1<<k for k in range(m)]
            for masks in product(alphabet,repeat=len(graph)):
                audit(m,graph,masks,arm,tag)
    r=rng('extra')
    for m in (6,8,9,10,12,30):
        for k in range(50):
            masks=[r.randrange(1,1<<m) for _ in range(3)]
            audit(m,triangle,masks,'both','random')
    # Explicit non-empty contradictions around a cycle. The sum cycle
    # requires 2x odd, the difference cycle requires the sum to vanish.
    for e in (1,-1):
        ed=dict(zip(triangle,[1,1,2]))
        rev={key:set(members(z)) for key,z in ed.items()}
        assert shared(solver,30,3,ed,rev,e,0)[0]['status']=='proof'
    # Four three-colour residues required to be pairwise distinct mod 3.
    graph=[(i,j) for i in range(4) for j in range(i)]
    ed={k:54 for k in graph}
    rev={k:set(members(z)) for k,z in ed.items()}
    neg=shared(solver,6,4,ed,rev,-1,0)[0]
    assert neg['status']=='proof' and neg['checked']>1
    for limit in ((0,1),(1,0)):
        assert shared(solver,6,4,ed,rev,-1,0,limit)[0]['status']=='UNKNOWN'
    return dict(counts=stats,cycle30=2,colour=neg,zero_caps=2)

def plant(cid,e,mode,seed='verse'):
    c=I.cell(cid)
    r=rng(seed,cid,e,mode)
    word=r.choice(L.KEYS)
    alpha,H=M.key(c,word)
    first,d=30,0
    if mode!='literal':
        H=[r.randrange(30) for _ in range(83)]
        first,d=r.randrange(31),r.randrange(30)
    assert len(set(H))<len(H)
    book=B.book(c.lang)
    js=[]
    for n in lengths:
        n+=1-c.frame
        o=r.randrange(len(book)-n+1)
        js.append([alpha.index(ch) for ch in book[o:o+n]])
    for p0,t in ((0,25),(6,21)):
        for p in (p0+1,p0+2):
            js[p][:t-c.frame]=js[p0][:t-c.frame]
        for q,j in enumerate(r.sample(range(30),3)):
            js[p0+q][t-c.frame]=j
    if c.frame==1:
        for j in js[1:]:j[:2]=js[0][:2]
    U,V=signs(H,e,d)
    if mode=='independent':
        V=[r.randrange(30) for _ in range(83)]
    wires=[emit(c,[B.C0[p],66,5][:c.frame],seq,first,U,V) for p,seq in enumerate(js)]
    return c,wires,js,word,first,d,U,V

def practice(solver,other):
    rows=[]
    for cid,e,mode in product(IDS,(1,-1),('literal','arbitrary')):
        c,wires,js,word,first,d,U,V=plant(cid,e,mode)
        ys,_=I.traces(c,wires)
        replay(c,wires,ys,first,U,V,js)
        if mode=='literal':
            match=[a for w,z,ts,a in literal(c,wires,ys) if (w,z)==(word,e)]
            assert match==[list(B.PANELS)]
        R,edges,rev,events=groups(c,wires,ys)
        assert first in R and all((U[g]-V[h])%30 in S for (g,h),S in rev.items())
        meta=inspect(c,wires,events,rev)
        assert meta['different'] and not meta['empty']
        s,H=shared(solver,30,83,edges,rev,e,d,(1,1))
        if H is not None:replay(c,wires,ys,min(R),*signs(H,e,d))
        else:assert s['status']=='UNKNOWN'
        a,uv=independent(other,30,83,edges,rev,(0.5,0.5))
        if uv:replay(c,wires,ys,min(R),*uv)
        else:assert a['status']=='UNKNOWN'
        row=dict(cid=cid,e=e,mode=mode,first=first,d=d,distinct=len(set(U)),
                 different=meta['different'],pairs=meta['pairs'],shared=s,independent=a)
        print(cid,e,mode,s['status'],s['nodes'],a['status'],a['nodes'],flush=True)
        rows.append(row)
    return rows

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('mode',choices=('tiny','practice'))
    mode=arg.parse_args().mode
    start,wall=process_time(),monotonic()
    I.prepare()
    with process('shared') as solver,process('rows') as other:
        results=globals()[mode](solver,other)
    if mode=='tiny':print(results)
    save(mode,dict(results=results,wall=monotonic()-wall,python=process_time()-start))
