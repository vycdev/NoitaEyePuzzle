"""Follow-up 6. All possible header lengths allowing 20 complete blocks."""
from primary import *
from controls import matrix


@lru_cache(None)
def binary():
    v=ct.c_void_p
    i=ct.c_int
    lib=ct.CDLL(str((TMP/'window.dylib').resolve()))
    lib.make.argtypes=[i,v,v,i]
    lib.make.restype=v
    lib.drop.argtypes=[v]
    lib.drop.restype=None
    lib.join_pairs.argtypes=[v,v,ct.c_uint32,v,i,v]
    lib.join_pairs.restype=i
    return lib


class Matcher:
    def __init__(self,route,t,ix):
        self.route=route
        self.t=t
        self.ix=np.ascontiguousarray(ix,np.int32)
        assert ix.min()>=0 and 3*(ix.max()+80)<=len(t) and len(ix)<CAP
        assert t.dtype==np.uint8 and t.flags.c_contiguous
        self.obj=binary().make(route=='b',t.ctypes.data,self.ix.ctypes.data,len(ix))
        self.ans=np.empty(((CAP-len(ix))//2,2),np.int32)
        self.count=ct.c_int()

    def join(self,probes,required):
        tests=np.ascontiguousarray(probes,np.uint8)
        assert tests.shape==(2,20)
        n=binary().join_pairs(self.obj,tests.ctypes.data,required,self.ans.ctypes.data,
                              len(self.ans),ct.byref(self.count))
        if n<0:
            raise OverflowError('window joins')
        return self.count.value,self.ix[self.ans[:n]]

    def close(self):
        binary().drop(self.obj)


def layout(route,c):
    if route=='a':
        y=difference(c,0)
        spare=(c==81).astype(np.int16)
        k=((spare[0]-spare[1])%3).reshape(20,3).T
        active=np.any(y,axis=0)&~np.any(k,axis=0)
        required=sum(1<<int(i) for i in np.flatnonzero(active))
        u=kernel(np.vstack((y,k)))
        w=kernel(k)
    else:
        y=diff_b(c,0)
        k=np.zeros((3,20),int)
        required=0
        for j in range(20):
            changed=False
            for z in range(3):
                i=3*j+z
                m,n=c[:,i].tolist()
                changed |= (m!=n)
                k[z,j]=(int(m==81)-int(n==81))%3
            if changed and not k[:,j].any():
                required|=1<<j
        u=dependencies(np.vstack((y,k)))
        w=dependencies(k)
    assert len(u)>=5 and required and len(w)>len(u)
    checks=u[:2].astype(int).copy()
    for j,r in enumerate(u[2:]):
        checks[j%2]+=r
    checks=(checks%3).astype(np.uint8)
    return checks,required,u,w,k,y


def inspect(matcher,c,plan):
    route,t=matcher.route,matcher.t
    checks,required,u,w,k,y=plan
    raw,pairs=matcher.join(checks,required)
    hits=[]
    relaxed=0
    for i,j in pairs:
        i,j=int(i),int(j)
        s=t[3*i:3*i+240].astype(int)
        d=((s-t[3*j:3*j+240])%3).reshape(20,12).T
        if route=='a':
            if np.any((d @ u.T)%3) or len(reduce_a((d @ w.T)%3)[1])!=len(w)-len(u):
                continue
        else:
            if row_b(np.vstack((d,k)))!=row_b(np.vstack((y,k))):
                continue
        relaxed+=1
        for v in range(81):
            if route=='a':
                ok=flag_a(d,kernel(difference(c,v)))==2
            else:
                ok=row_b(d)==row_b(diff_b(c,v))
            if ok:
                hits.append((i,j,v))
    return raw,len(pairs),relaxed,sorted(hits)


def arm(route):
    # Reuse the c1 trace. Every later start omits the previous printed card.
    packets=eye_a() if route=='a' else eye_b()
    wires=p.w.load_messages() if route=='a' else p.w.load_trigrams()
    pairs=[]
    for h,(stop,start,inv) in enumerate(CELLS):
        if start!=1:
            continue
        b,_=ind.shuffle(83,234899046,dict(D9=9,D=82,D1=83)[stop])
        q,_=ind.shuffle(82,p.STOPS[stop],81)
        if inv:
            q=p.inverse(q)
        ob=[]
        for i in (0,6):
            w=wires[i]
            series=packets[h][i]
            portions=[]
            for pos in range(1,len(w)-59):
                code=series[pos-1:pos-1+60]
                last=b[0] if pos==1 else w[pos-1]
                replay=w[:pos]
                for x in code:
                    if route=='a':
                        last=[j for j in b if j!=last][q[x]]
                    else:
                        last=b[q[x]+int(q[x]>=b.index(last))]
                    replay.append(last)
                assert replay==w[:pos+60]
                portions.append(code)
            ob.append(portions)
        assert list(map(len,ob))==[39,59]
        pairs.append(ob)
    return pairs


def check(route):
    cpu=time.process_time()
    rng=random.Random(751)
    tests=0
    packets=arm(route)
    for lang,book in enumerate(p.books()):
        for no,(left,right) in enumerate(packets):
            alpha=keywords(lang,route)[no%8]
            locs=rng.sample(indices(book,route,80).tolist(),7)
            x=np.stack([encode(book[i:i+80],alpha,route) for i in locs])
            x[2]=x[0]
            m=matrix(rng,12)
            k=np.array(rng.choices(range(3),k=240)).reshape(20,12)
            z=(x[:2].reshape(2,20,12) @ m.T+k)%3
            v=rng.randrange(81)
            for j in (0,3):
                z[:,j,:4]=(z[:,j,:4]+T4[v]-z[0,j,:4])%3
            code=z.reshape(2,60,4) @ [27,9,3,1]
            code[0,0]=81
            assert code[0,9]==v
            deck=rng.sample(range(83),83)
            q=rng.sample(range(82),82)
            for j in range(2):
                size=(1+no,59-no)[j]
                head=ind.write_slots(deck,[deck[74+6*j]],rng.choices(range(82),k=size-1))
                whole=ind.write_slots(deck,[head[0]],ind.read_slots(deck,1,head)+p.apply(code[j],q))
                assert whole[:size]==head
                assert p.apply(p.w.y_sd(deck,whole,1)[0][size-1:],p.inverse(q))==code[j].tolist()
            offsets=np.arange(len(x))*80
            match=Matcher(route,x.ravel(),offsets)
            try:
                for c in (code,np.array([left[-1],right[-1]])):
                    plan=layout(route,c)
                    a,b,relaxed,hits=inspect(match,c,plan)
                    exact=[]
                    for i,j in itertools.combinations(range(len(x)),2):
                        d=((x[i].astype(int)-x[j])%3).reshape(20,12).T
                        for value in range(81):
                            if row_b(d)==row_b(difference(c,value)):
                                exact.append((int(offsets[i]),int(offsets[j]),value))
                            tests+=1
                    assert hits==exact
                    if c is code:
                        assert (0,80,v) in hits
            finally:
                match.close()
    print(route,'window checks',tests,time.process_time()-cpu,flush=True)
    save('window_checks_'+route,dict(agreements=tests,plants=12,cpu=time.process_time()-cpu))


def run(route,pilot=False):
    st,wall=time.process_time(),time.monotonic()
    books=p.books() if route=='a' else books_b()
    packets=arm(route)
    groups=[]
    for inside in (True,False):
        plans=[]
        for m,(a,b) in enumerate(packets):
            for i,j in itertools.product(range(len(a)),range(len(b))):
                if inside!=(i<25 and j<21):
                    continue
                c=np.array([a[i],b[j]])
                plans.append((c,layout(route,c)))
        print('plans',len(plans),time.process_time()-st,flush=True)
        rows=[]
        for lang,text in enumerate(books):
            ix=indices(text,route,width=80)
            for key,alpha in enumerate(keywords(lang,route)):
                t=encode(text,alpha,route)
                matcher=Matcher(route,t,ix)
                results=[]
                digest=hashlib.sha256()
                try:
                    for h,(c,plan) in enumerate(plans):
                        if h%128==0 and time.process_time()-st>1797:
                            save('window_partial_'+route,dict(groups=groups,completed=rows,elapsed=time.process_time()-st))
                            raise TimeoutError('window search')
                        a,b,r,hits=inspect(matcher,c,plan)
                        results.append([a,b,r,len(hits)])
                        digest.update(repr((r,hits)).encode())
                finally:
                    matcher.close()
                rows.append([lang,key,len(ix),np.sum(results,axis=0).tolist(),
                             max(x[0] for x in results),digest.hexdigest()])
                print(route,inside,lang,key,rows[-1][3],round(time.process_time()-st,2),flush=True)
                if pilot:
                    return
        groups.append(dict(inside=inside,plans=len(plans),rows=rows))
        save('window_'+route,dict(groups=groups,fields='lang key starts (raw filtered relaxed hits) maxraw digest',
             cpu=time.process_time()-st,wall=time.monotonic()-wall))


if __name__=='__main__':
    if sys.argv[-1]=='check':
        check(sys.argv[1])
    else:
        run(sys.argv[1],len(sys.argv)>2)
