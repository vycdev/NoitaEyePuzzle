"""Finite matrices and 32-block forward controls on the quotient law."""
from feedback import *
from controls import matrix


def tiny():
    # Dimension 2, two clocks, one nuisance row. All x, y, all three-value
    # directions (up to scale) and the zero nuisance.
    matrices=np.array(list(itertools.product(range(3),repeat=4)),int).reshape(-1,2,2)
    gl=np.stack([m for m in matrices if (m[0,0]*m[1,1]-m[1,0]*m[0,1])%3])
    choices=np.array(list(itertools.product(range(3),repeat=2)),int)
    checks=0
    for a in ([[0,0]],[[1,0]],[[0,1]],[[1,1]],[[1,2]]):
        a=np.array(a,np.uint8)
        extra=choices.reshape(-1,2,1) @ a
        for x in matrices:
            legal={m.tobytes() for m in (((gl @ x)[:,None]+extra)%3).reshape(-1,2,2)}
            for y in matrices:
                truth=y.tobytes() in legal
                assert quotient('a',x,y,a)==truth==quotient('b',x,y,a)
                checks+=1
    return checks


def plant(rng,book,alphabet,period,delay,degenerate):
    a=encode(book,alphabet,'a')
    locs=rng.sample(range(len(book)-128),2)
    x=np.array([a[3*j:3*j+384] for j in locs]).reshape(2,32,12).astype(int)
    if degenerate:
        x[1,3:]=x[0,3:]
    m=matrix(rng,12)
    h=matrix(rng,12)
    mask=np.array(rng.choices(range(3),k=384)).reshape(32,12)
    residual=np.array(rng.choices(range(3),k=period*12)).reshape(period,12)
    y=np.zeros_like(x)
    v=rng.randrange(81)
    for i in range(32):
        y[:,i]=x[:,i] @ m.T+mask[i]
        if delay and i>=delay:
            y[:,i]+=y[:,i-delay] @ h.T
        y[1,i]+=residual[i%period]
        if i in (0,1):
            y[:,i,:4]+=T4[v].astype(int)-y[0,i,:4]
        y[:,i]%=3
    c=y.reshape(2,96,4) @ [27,9,3,1]
    assert c[0,0]==c[0,3]==v
    c[0,3]=81
    for i,j in zip(*np.where(c==v)):
        if j and j%3!=2 and rng.randrange(2):
            c[i,j]=81
    source=x.astype(np.uint8).ravel()
    rng2=np.asarray(rng.choices(range(3),k=90),np.uint8)
    source=np.concatenate((source,rng2))
    t=(x[0]-x[1]).T%3
    for route in 'ab':
        y0=(difference if route=='a' else diff_b)(c,v)
        assert np.array_equal(y0,(y[0]-y[1]).T%3)
        a0=nuisance(route,y0,c,period,delay,False)
        assert quotient(route,t,y0,a0)
    return c,v,source


def check():
    cpu=time.process_time()
    rng=random.Random(751)
    tests=tiny()
    packs=0
    scans=0
    for lang,book in enumerate(p.books()):
        for no,spec in enumerate(MENU):
            alphabet=keywords(lang,'a')[no%8]
            short=book[:4000]
            c,v,t=plant(rng,short,alphabet,*spec,False)
            a,b=[prepare(route,c,*spec) for route in 'ab']
            assert a[3]==b[3] and row_b(a[1])==row_b(b[1])
            lists=[]
            for r,plan in zip('ab',[a,b]):
                probe=plan[0]
                view=np.lib.stride_tricks.sliding_window_view(t,384)[::3].reshape(-1,32,12)
                sig=(probe.astype(int) @ view)%3
                ix=defaultdict(list)
                for k,rel in enumerate(sig):
                    ix[rel.tobytes()].append(k)
                exact={pair for g in ix.values() for pair in itertools.combinations(g,2)}
                ids={tuple(x) for x in index(r,t,probe)}
                assert exact<=ids and (r=='a' or ids==exact) and (0,128) in exact
                if no%8==0:
                    out=scan(r,t,packed_words(t,r),c,spec,plan)
                    lists.append(out[2:])
                    assert (0,128,v) in out[3]
                    scans+=1
            if lists:
                assert lists[0]==lists[1]
            plant(rng,short,alphabet,*spec,True)
            packs+=2
    save('feedback_checks',dict(tiny=tests,plants=packs,scans=scans,cpu=time.process_time()-cpu))
    print(tests,packs,scans,time.process_time()-cpu)


if __name__=='__main__':
    check()
