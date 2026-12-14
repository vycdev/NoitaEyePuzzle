"""Follow-up 4: quotient out periodic differences and linear output feedback."""
from primary import *
from collections import Counter

MENU=[(n,0) for n in range(1,17)]+[(2,d) for d in range(1,32)]


def nuisance(route,y,c,period,delay,widen):
    n=y.shape[1]
    if route=='a':
        a=np.eye(period,dtype=np.uint8)[np.arange(n)%period].T
        x=y
        if widen:
            h=(c==81).astype(np.int16)
            extra=(h[0]-h[1]).reshape(n,3).T%3
            extra=extra[np.any(extra,axis=1)]
            a=np.vstack([a,extra])
            x=np.vstack([x,extra])
        if delay:
            a=np.vstack([a,np.pad(x[:,:-delay],((0,0),(delay,0)))])
        return a.astype(np.uint8)
    a=[[int(t%period==k) for t in range(n)] for k in range(period)]
    x=y.tolist()
    if widen:
        for j in range(3):
            u=[(int(c[0,i]==81)-int(c[1,i]==81))%3 for i in range(j,3*n,3)]
            if any(u):
                x.append(u)
                a.append(u)
    if delay:
        for u in x:
            a.append([0]*delay+u[:-delay])
    return np.array(a,np.uint8)


def prepare(route,c,period,delay):
    y=difference(c,0) if route=='a' else diff_b(c,0)
    k=nuisance(route,y,c,period,delay,True)
    yk=np.vstack((y,k))
    fn=kernel if route=='a' else dependencies
    ns=fn(yk)
    nk=fn(k)
    q=len(nk)-len(ns)
    assert q>0 and len(ns)>=2 and not np.any((yk.astype(int) @ ns.T)%3)
    # Two independent combinations. Add later rows to reach both window ends.
    probes=ns[:2].astype(int).copy()
    for i,r in enumerate(ns[2:]):
        probes[i%2]+=r
    probes=(probes%3).astype(np.uint8)
    assert len(reduce_a(probes)[1])==2
    return (probes,ns,nk,q,k,yk)


@lru_cache(None)
def long_lib():
    f=ct.CDLL(str((TMP/'long.dylib').resolve())).scan
    f.argtypes=[ct.c_void_p,ct.c_int]*3
    f.restype=ct.c_int
    return f


def index(route,t,rel):
    assert rel.flags.c_contiguous and t.flags.c_contiguous
    assert rel.dtype==t.dtype==np.uint8
    if route=='a':
        out=np.empty((CAP,2),np.int32)
        count=long_lib()(t.ctypes.data,len(t)//3,rel.ctypes.data,rel.shape[1],out.ctypes.data,CAP)
        if count<0:
            raise OverflowError(('packed index',count))
        return out[:count].copy()
    return hash_index(t,np.arange(len(t)//3-4*rel.shape[1]+1,dtype=np.int32),rel,CAP)


def quotient(route,d,y,a):
    if route=='a':
        u=kernel(a)
        return flag_a((d.astype(int) @ u.T)%3,kernel((y.astype(int) @ u.T)%3))==2
    return row_b(np.vstack((d,a)))==row_b(np.vstack((y,a)))


def scan(route,t,words,c,spec,plan):
    probes,ns,nk,q,k,yk=plan
    raw=index(route,t,probes)
    windows=np.lib.stride_tricks.sliding_window_view(t,12*ns.shape[1])
    block=np.lib.stride_tricks.sliding_window_view(words,4*ns.shape[1]-3)[:,::4]
    hits=[]
    full=[]
    filtered=0
    for start in range(0,len(raw),4096):
        group=raw[start:start+4096]
        # At least q nonzero columns are needed regardless of the quotient.
        if route=='a':
            v,w=block[group.T]
            eligible=np.count_nonzero(v!=w,axis=1)>=q
        else:
            lo,hi=group.T
            count=np.zeros(len(group),np.int16)
            for i in range(0,4*ns.shape[1],4):
                count+=(words[lo+i]!=words[hi+i])
            eligible=count>=q
        group=group[eligible]
        filtered+=len(group)
        if len(group)==0:
            continue
        v,w=windows[3*group.T]
        d=(v.astype(np.int16)-w).reshape(len(group),-1,12)
        if route=='a':
            viable=~np.any((ns.astype(np.int16) @ d)%3,axis=(1,2))
        else:
            # Hash index has already proved two dependencies. Check the
            # others by signed addition, eliminating on mismatches.
            viable=np.ones(len(group),bool)
            for rel in ns[2:]:
                acc=np.zeros((len(group),12),np.int16)
                for i in np.flatnonzero(rel):
                    acc+=d[:,i,:] if rel[i]==1 else -d[:,i,:]
                viable&=~np.any(acc%3,axis=1)
                if not viable.any():
                    break
        for (i,j),delta in zip(group[viable],d[viable]):
            x=delta.T%3
            if route=='a':
                ok=len(reduce_a((x @ nk.T)%3)[1])==q
            else:
                ok=row_b(np.vstack((x,k)))==row_b(yk)
            if ok:
                hits.append((int(i),int(j)))
                for val in range(81):
                    y=(difference if route=='a' else diff_b)(c,val)
                    a=nuisance(route,y,c,*spec,False)
                    if quotient(route,x,y,a):
                        full.append((int(i),int(j),val))
    return len(raw),filtered,sorted(hits),sorted(full)


def packed_words(t,route):
    if route=='a':
        digits=t.reshape(-1,3)
        letters=(digits @ np.array([9,3,1],np.uint8))
        return np.lib.stride_tricks.sliding_window_view(letters,4).view(np.uint32).ravel()
    v=np.lib.stride_tricks.sliding_window_view(t,12)[::3]
    return v @ (3**np.arange(12,dtype=np.uint32))


def run(route,pilot=False):
    cpu,wall=time.process_time(),time.monotonic()
    books=p.books() if route=='a' else books_b()
    eyes=eye_a() if route=='a' else eye_b()
    codes=[observed(pkt,32) for pkt in eyes]
    plans=[(m,spec,prepare(route,c,*spec)) for spec in MENU for m,c in enumerate(codes)]
    meta=[[m,*s,len(plan[1]),plan[3]] for m,s,plan in plans]
    rows=[]
    for lang,book in enumerate(books):
        for spaces in (1,0):
            source=book if spaces else book.replace(' ','')
            for key,alpha in enumerate(keywords(lang,route)):
                t=encode(source,alpha,route)
                words=packed_words(t,route)
                trace=[]
                possible=[]
                for h,(m,spec,plan) in enumerate(plans):
                    if time.process_time()-cpu>1799:
                        raise TimeoutError('feedback traversal')
                    a,b,x,y=scan(route,t,words,codes[m],spec,plan)
                    trace.append([a,b,len(x),len(y)])
                    if x:
                        possible.append([h,hashlib.sha256(repr(x).encode()).hexdigest(),
                                         hashlib.sha256(repr(y).encode()).hexdigest()])
                rows.append([lang,spaces,key,len(source)-127,trace,possible])
                print(route,lang,spaces,key,np.sum(trace,axis=0),round(time.process_time()-cpu,3),flush=True)
                if pilot:
                    return
    save('feedback_'+route,dict(rows=rows,meta=meta,meta_fields='mechanical period delay dimension q',
        fields='language spaced keyword starts [(raw filtered relaxed exact) per plan] nonempty_digests',
        cpu=time.process_time()-cpu,wall=time.monotonic()-wall))


if __name__=='__main__':
    run(sys.argv[1],len(sys.argv)>2)
