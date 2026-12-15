"""Simultaneous modular certificates. Run after building the local libraries."""
from orbit import *
from dense import mod, initial

api.orbit=initial
libcrt=C.CDLL(str(TMP/'crt.dylib'))
libcrt.certificates.argtypes=api.orbit.argtypes
libcrt.certificates.restype=None
libcrt.factors.argtypes=[C.POINTER(i)]
libcrt.factors.restype=None
Q=(i*5)()
libcrt.factors(Q)
assert math.lcm(*Q)==math.prod(Q)==math.lcm(*range(1,84))


def verify(ts,ws,proof,code):
    targets=set()
    used=set()
    n=sum(map(len,ws))
    for k,q in enumerate(Q):
        v=proof[k*n:(k+1)*n]
        r,d,g=Counter(),Counter(),Counter()
        j=0
        for t,w in zip(ts,ws):
            count=Counter()
            for a,b in zip(t,w):
                if v[j]:
                    r[a]+=v[j];g[b]-=v[j]
                    used.add(a)
                    for x,num in count.items():
                        d[x]+=num*v[j]
                count[a]+=1
                j+=1
        x,y=(g,r) if code==1 else (r,g)
        assert all(not b%q for b in list(d.values())+list(y.values()))
        pair=sorted((b%q,key) for key,b in x.items() if b%q)
        assert [x[0] for x in pair]==[1,q-1]
        targets.add(tuple(x[1] for x in pair))
    assert len(targets)==1
    comp={next(iter(used))}
    edges=list(zip(b''.join(ts),b''.join(ws)))
    while True:
        cards={y for x,y in edges if x in comp}
        extra={x for x,y in edges if y in cards}-comp
        if not extra:
            break
        comp|=extra
    assert used<=comp


def crt(a,book,offsets,wires,sample=False):
    g=b''.join(wires)
    k=len(offsets)
    flat=list(itertools.chain(*offsets)) if len(wires)==2 else offsets
    idx=(i*len(flat))(*flat)
    out=(i*k)()
    weights=(z*(5*len(g)*k))() if sample else None
    libcrt.certificates(book,idx,len(wires),a,g,len(g),len(wires[0]),k,out,weights)
    if sample:
        for j,r in enumerate(out):
            if r>0:
                sites=offsets[j] if len(wires)==2 else [offsets[j]]
                ts=[book[o:o+len(w)] for o,w in zip(sites,wires)]
                verify(ts,wires,weights[j*5*len(g):(j+1)*5*len(g)],r)
    return out[:]


def test_crt():
    rand=rng('crt')
    assert crt(1,bytes([0]*3),[0],[bytes([0,0,1])],True)==[1]
    for a,(book,starts,_) in books().items():
        for j in range(24):
            b,s=[bytes(rand.sample(range(83),83)) for _ in range(2)]
            m=Rings(b,s)
            key=m.draw(rand,a)
            o=rand.sample(starts[:-60],2)
            ts=[book[idx:idx+n] for idx,n in zip(o,[98,118])]
            ws=tuple(physical(m,t,key) for t in ts)
            assert crt(a,book,[o],ws,True)==[0]
            for idx,w in zip(o,ws):
                assert crt(a,book,[idx],[w],True)==[0]


def run_crt():
    start=time.process_time()
    test_crt()
    rows,_=common.messages()
    invariance(rows)
    data={'plants':48,'factors':Q[:],'setup_cpu':time.process_time()-start,'cells':[]}
    print('plants',48,flush=True)
    t=time.process_time()
    for a,(book,starts,_) in books().items():
        for f in (1,3):
            wires=[r[f:] for r in (rows[0],rows[6])]
            rec=dict(a=a,frame=f,local=[None,None])
            lists=[None,None]
            for side in [1,0]:
                w=wires[side]
                offsets=[k for k in starts if k+len(w)<=len(book)]
                first,_=screen(a,book,offsets,[w])
                rem=[k for k,y in zip(offsets,first) if y<=0]
                status=crt(a,book,rem,[w])
                assert crt(a,book,rem[:128],[w],True)==status[:128]
                loose=[k for k,y in zip(rem,status) if y==0]
                print(a,f,len(w),'after CRT',len(loose),round(time.process_time()-t,2),flush=True)
                unresolved=[]
                codes=Counter()
                for j,k in enumerate(loose):
                    if j>=128 or time.process_time()-t>445:
                        unresolved.extend(loose[j:])
                        break
                    h,miss=mod(a,book[k:k+len(w)],w)
                    codes[miss]+=1
                    if miss:
                        unresolved.append(k)
                lists[side]=unresolved
                rec['local'][side]=dict(n=len(w),total=len(offsets),out=len(unresolved),prior=Counter(first),
                                        crt=Counter(status),modular=codes)
                if time.process_time()-t>=500:
                    print("UNKNOWN: exploratory CPU cap, unfinished cells uncredited")
                    return
            pre=math.prod(map(len,lists))
            rec['bound']=pre
            rec['joint']=None
            if pre<=1_999_990:
                codes=Counter()
                it=itertools.product(*lists)
                while True:
                    pairs=list(itertools.islice(it,1024))
                    if not pairs:
                        break
                    if time.process_time()-t>=500:
                        print("UNKNOWN: exploratory CPU cap, unfinished cells uncredited")
                        return
                    codes.update(crt(a,book,pairs,wires,not codes))
                rec['joint']=codes
            data['cells'].append(rec)
            data['cpu']=time.process_time()-t
            print(a,f,'unresolved',[len(L) for L in lists],pre,rec['joint'],round(data['cpu'],2),flush=True)
            save('crt.json',data)


if __name__=='__main__':
    run_crt()
