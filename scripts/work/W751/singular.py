"""The exceptional rank-11 nuisance cases allow a one-dimensional excess."""
from feedback import *
from controls import matrix


def lines(route):
    vectors=list(itertools.product(range(3),repeat=3))
    pairs=[]
    for v in vectors[1:]:
        if v>tuple((2*x)%3 for x in v):
            continue
        if route=='a':
            r=kernel(np.array([v]))
        else:
            ann=[u for u in vectors[1:] if np.dot(u,v)%3==0]
            r=np.array([ann[-1],next(t for t in ann if t!=ann[-1] and np.any((np.add(t,ann[-1])%3)))])
        assert r.shape==(2,3) and not np.any((r @ v)%3)
        pairs.append(r)
    assert len(pairs)==13
    for a,b in itertools.product(vectors,repeat=2):
        test=np.array([a,b])
        count=sum(not np.any((test @ q.T)%3) for q in pairs)
        rank=len(reduce_a(test)[1])
        assert count==[13,1,0][rank]
    return np.stack(pairs).astype(int)


def exact(route,x,y,a):
    # Compare combined ranks by projecting first or using the stacked rows.
    if route=='a':
        u=kernel(a)
        xt=(x.astype(int) @ u.T)%3
        yt=(y.astype(int) @ u.T)%3
        return not np.any((yt @ kernel(xt).T)%3)
    span=np.vstack((x,a))
    return row_b(span)==row_b(np.vstack((y,span)))


def group(route,c,spec,expected):
    tests=[]
    null=kernel if route=='a' else dependencies
    for v in range(81):
        y=(difference if route=='a' else diff_b)(c,v)
        a=nuisance(route,y,c,*spec,False)
        n=null(np.vstack((y,a)))
        if len(null(a))-len(n)==11:
            tests.append((v,y,a,n))
    assert len(tests)==expected
    common=prepare(route,c,*spec)[1]
    assert len(common)>=3
    for _,y,a,n in tests:
        assert not np.any((np.vstack((y,a)).astype(int) @ common.T)%3)
    return common,tests


def short_basis(common):
    x=common[:3].astype(int).copy()
    for j,u in enumerate(common[3:]):
        x[j%3]+=u
    return x%3


def sweep(route,t,w,common,tests,directions):
    base=short_basis(common)
    assert len(reduce_a(base)[1])==3
    seen=set()
    maximum=0
    total=0
    for checks in directions @ base%3:
        pairs=index(route,t,checks.astype(np.uint8))
        total+=len(pairs)
        maximum=max(maximum,len(pairs))
        # Equal windows and pairs with fewer than 11 differing columns
        # can never have the requisite rank, independently of v.
        for first in range(0,len(pairs),4096):
            sub=pairs[first:first+4096]
            i,j=sub.T
            count=np.zeros(len(sub),np.int16)
            for k in range(0,128,4):
                count+=w[i+k]!=w[j+k]
            seen.update(map(tuple,sub[count>=11].tolist()))
        if len(seen)>CAP:
            raise OverflowError('rank-one union')
    answers=[]
    for i,j in sorted(seen):
        u,v=(t[3*p:3*p+384].astype(int) for p in (i,j))
        d=((u-v)%3).reshape(32,12).T
        if len(reduce_a((d @ common.T)%3)[1])>1:
            continue
        for dup,y,a,n in tests:
            prod=(d @ n.T)%3
            if route=='a':
                if len(reduce_a(prod)[1])>1:
                    continue
            else:
                rows={min(tuple(x),tuple((2*x)%3)) for x in prod if x.any()}
                if len(rows)>1:
                    continue
            if exact(route,d,y,a):
                answers.append((i,j,dup))
    return [total,maximum,len(seen),len(answers),
            hashlib.sha256(repr(answers).encode()).hexdigest()]


def check(route,ls):
    rng=random.Random(751)
    for lang,text in enumerate(p.books()):
        for no,spec in enumerate([(15,0),(2,1),(2,12)]):
            t=encode(text[:3000],keywords(lang,route)[no],route)
            offsets=rng.sample(range(2800),4)
            t=np.concatenate([t[3*j:3*j+384] for j in offsets])
            pair=t[:768].reshape(2,32,12)
            x=(pair[0].astype(int)-pair[1]).T%3
            m=matrix(rng,12)
            m[1]=m[0]
            h=matrix(rng,12)
            y=(m @ x)%3
            p0,d=spec
            e=np.array(rng.choices(range(3),k=12*p0)).reshape(12,p0)
            for j in range(32):
                y[:,j]=(y[:,j]+e[:,j%p0]+(h @ y[:,j-d] if d and j>=d else 0))%3
            a=nuisance(route,y,None,*spec,False)
            n=kernel(np.vstack((a,y)))
            assert len(kernel(a))-len(n)==11
            assert exact(route,x,y,a)
            got=sweep(route,t,packed_words(t,route),n,[(0,y,a,n)],ls)
            assert got[3]>0
            origin=t.reshape(-1,384)[0]
            # Require the supplied ordered pair to enter the index.
            rels=(ls @ short_basis(n))%3
            assert any((0,128) in map(tuple,index(route,t,r.astype(np.uint8))) for r in rels)
    return 6


def run(route):
    cpu,wall=time.process_time(),time.monotonic()
    dirs=lines(route)
    plants=check(route,dirs)
    books=p.books() if route=='a' else books_b()
    eyes=eye_a() if route=='a' else eye_b()
    groups=[]
    for m,spec,count in [(3,(15,0),27),(0,(2,12),3),(11,(2,1),1)]:
        groups.append(group(route,observed(eyes[m],32),spec,count))
    rows=[]
    for lang,book in enumerate(books):
        for spaces in (1,0):
            source=book if spaces else book.replace(' ','')
            for k,alpha in enumerate(keywords(lang,route)):
                t=encode(source,alpha,route)
                words=packed_words(t,route)
                for g,(common,tests) in enumerate(groups):
                    r=sweep(route,t,words,common,tests,dirs)
                    rows.append([lang,spaces,k,g,*r])
                    if time.process_time()-cpu>1799:
                        raise TimeoutError('rank-one search')
            print(route,lang,spaces,round(time.process_time()-cpu,2),flush=True)
    save('singular_'+route,dict(rows=rows,plants=plants,lines=729,
         fields='lang spaced key group raw max filtered exact digest',
         cpu=time.process_time()-cpu,wall=time.monotonic()-wall))


if __name__=='__main__':
    run(sys.argv[1])
