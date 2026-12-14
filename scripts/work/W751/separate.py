"""Follow-up 7: index by the row space after quotient, not by XN itself."""
from primary import *
from controls import matrix


@lru_cache(None)
def binary():
    fn=ct.CDLL(str((TMP/'separate.dylib').resolve())).keys
    i,v=ct.c_int,ct.c_void_p
    fn.argtypes=[i,v,v,i,v,i,ct.c_uint32,v,v]
    fn.restype=None
    return fn


def signatures(route,charts,y,good):
    u=np.vstack((y[:,good],np.ones(len(good),np.uint8)))
    info=u if route=='a' else dependencies(u)
    pad=np.zeros((len(info),32),np.uint8)
    pad[:,good]=info
    active=sum(1<<int(i) for i in good)
    codes=[]
    ranks=[]
    for t,ix in charts:
        assert t.flags.c_contiguous and ix.flags.c_contiguous
        assert t.dtype==np.uint8 and ix.dtype==np.int32
        assert ix.min()>=0 and 3*(ix.max()+128)<=len(t)
        h=np.empty(len(ix),np.uint64)
        r=np.empty(len(ix),np.uint8)
        binary()(route=='b',t.ctypes.data,ix.ctypes.data,len(ix),
                 pad.ctypes.data,len(pad),active,h.ctypes.data,r.ctypes.data)
        codes.append(h)
        ranks.append(r)
    return u,np.concatenate(codes),np.concatenate(ranks)


def extract(charts,good):
    limits=np.cumsum([len(x) for t,x in charts])
    def at(j):
        k=int(np.searchsorted(limits,j,side='right'))
        t,ix=charts[k]
        pos=3*int(ix[j-limits[k-1] if k else j])
        return t[pos:pos+384].reshape(32,12).T[:,good]
    return at


def direct(route,a,b,u):
    if route=='a':
        left=reduce_a(np.vstack((u,a)))[0]
        right=reduce_a(np.vstack((u,b)))[0]
        if not np.array_equal(left,right):
            return False,False
        sources=reduce_a(np.vstack((u[-1:],a,b)))[0]
        return True,np.array_equal(sources,left)
    ua,ub=row_b(np.vstack((a,u))),row_b(np.vstack((b,u)))
    if ua!=ub:
        return False,False
    return True,row_b(np.vstack((a,b,u[-1:])))==ua


def join(route,charts,y,good,small=False):
    u,h,r=signatures(route,charts,y,good)
    n=len(h)
    at=extract(charts,good)
    order=np.argsort(h,kind='stable')
    eql=np.flatnonzero(h[order[:-1]]==h[order[1:]])
    projected=n
    attempted=n
    viable=[]
    # Diagonals have source-span dimension at most 13, including the constant.
    for j in np.flatnonzero(r<=13):
        if direct(route,at(j),at(j),u)[1]:
            viable.append((int(j),int(j)))
    for k in eql:
        j=k
        while j>=0 and h[order[j]]==h[order[k+1]]:
            attempted+=2
            if attempted>CAP:
                raise OverflowError('paired row spaces')
            a,b=int(order[j]),int(order[k+1])
            x,z=at(a),at(b)
            if np.array_equal(x,z) and r[a]>13:
                projected+=2
            else:
                hit,ok=direct(route,x,z,u)
                projected+=2*int(hit)
                if ok:
                    viable.extend([(a,b),(b,a)])
            j-=1
    if small:
        expect=[]
        count=0
        for a,b in itertools.product(range(n),repeat=2):
            x,z=at(a),at(b)
            m=len(reduce_a(np.vstack((x,z,u)))[1])
            match=m==len(reduce_a(np.vstack((x,u)))[1])==len(reduce_a(np.vstack((z,u)))[1])
            count+=int(match)
            if match:
                assert h[a]==h[b]
                if m==len(reduce_a(np.vstack((x,z,u[-1:])))[1]):
                    expect.append((a,b))
        assert projected==count and sorted(viable)==expect
    return [n,attempted,projected,len(viable),np.bincount(r).tolist(),
            hashlib.sha256(repr(sorted(viable)).encode()).hexdigest()]


def controls():
    rng=random.Random(751)
    books=p.books()
    tests=0
    for j in range(12):
        charts=[]
        y=np.zeros((12,32),int)
        for lang,text in enumerate(books):
            t=encode(text,keywords(lang,'a')[j%8],'a')
            ix=np.array(rng.sample(indices(text,'a',128).tolist(),3),np.int32)
            ix=np.append(ix,ix[0])
            charts.append((t,ix))
            block=t[3*ix[0]:3*ix[0]+384].reshape(32,12).T
            y+=(1-2*lang)*(matrix(rng,12) @ block)
        y=(y+np.array(rng.choices(range(3),k=12))[:,None])%3
        good=sorted(rng.sample(range(32),32-j%4))
        for law in (y,np.zeros_like(y),y*np.array([0]*8+[1]*4)[:,None]):
            a,b=[join(r,charts,law,good,True) for r in 'ab']
            assert a==b
            if law is y:
                assert a[3]>=8
            tests+=64
    return tests


def run():
    t0=time.process_time()
    checks=controls()
    print('independent mixers',checks,time.process_time()-t0,flush=True)
    records=[]
    for route in 'ab':
        cpu,wall=time.process_time(),time.monotonic()
        books=p.books() if route=='a' else books_b()
        charts=[]
        for l,book in enumerate(books):
            ii=indices(book,route,128).astype(np.int32)
            for a in keywords(l,route):
                charts.append((encode(book,a,route),ii))
        table=[]
        for m,pkt in enumerate(eye_a() if route=='a' else eye_b()):
            c=observed(pkt,32)
            if route=='a':
                y=difference(c,0)
                good=[j for j in range(32) if not np.any(c[:,3*j:3*j+3]==81)]
            else:
                y=diff_b(c,80)
                good=sorted(set(range(32))-{i//3 for r in c.tolist() for i,k in enumerate(r) if k==81})
            result=join(route,charts,y,good)
            table.append([len(good),*result])
            assert time.process_time()-cpu<1800
            print(route,m,result[:4],round(time.process_time()-cpu,2),flush=True)
        records.append(table)
        save('separate_'+route,dict(rows=table,checks=checks,starts=[len(ix) for t,ix in charts],
                    fields='retained starts attempted projected combined ranks digest',
                    cpu=time.process_time()-cpu,wall=time.monotonic()-wall))
    assert records[0]==records[1]


if __name__=='__main__':
    run()
