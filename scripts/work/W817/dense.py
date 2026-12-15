"""Follow-up 4: signed certificates after Euclidean elimination, modular fallback."""
import orbit
from orbit import *
from pathlib import Path

dense=C.CDLL(str(TMP/'dense.dylib'))
dense.dense.argtypes=api.orbit.argtypes
dense.dense.restype=i
dense.modular.argtypes=[p,i,p,i,C.POINTER(i),C.POINTER(z)]
dense.modular.restype=None
initial=orbit.api.orbit
orbit.api.orbit=dense.dense


def mod(a,t,w):
    n=len(w)
    result=(i*84)()
    proof=(z*(n*84))()
    dense.modular(t,a,w,n,result,proof)
    h=result[0]
    for m in range(h,84):
        if not result[m]:
            return h,m
        coeff=proof[m*n:(m+1)*n]
        # Independent check of every successful modular certificate.
        r,d,g=Counter(),Counter(),Counter()
        letters={t[next(k for k,b in enumerate(coeff) if b)]}
        for j,c in enumerate(coeff):
            if c:
                r[t[j]]+=c;g[w[j]]-=c
                for x in t[:j]:
                    d[x]+=c
        while True:
            cards={v for x,v in zip(t,w) if x in letters}
            L={x for x,v in zip(t,w) if v in cards}
            if L==letters:
                break
            letters=L
        assert len(cards)==h and all(not b or t[j] in letters for j,b in enumerate(coeff))
        x,y=(g,r) if result[m]==1 else (r,g)
        assert sorted(b%m for b in x.values() if b%m)==[1,m-1]
        assert all(b%m==0 for b in list(d.values())+list(y.values()))
    return h,0


def plants2():
    assert mod(2,bytes([0,0,0,1,1]),bytes([0,1,0,0,2]))==(3,4)
    rand=rng('dense-practice')
    for a,(book,starts,_) in books().items():
        for j in range(24):
            b,s=[bytes(rand.sample(range(83),83)) for _ in range(2)]
            m=Rings(b,s)
            key=m.draw(rand,a)
            o=rand.sample(starts[:-60],2)
            ts=[book[idx:idx+n] for idx,n in zip(o,[98,118])]
            ws=tuple(physical(m,t,key) for t in ts)
            assert screen(a,book,[o],ws)[0][0]==0
            for idx,w,t in zip(o,ws,ts):
                assert screen(a,book,[idx],[w])[0][0]==0
                assert mod(a,t,w)[1]!=0


def run2():
    start=time.process_time()
    plants2()
    rows,_=common.messages()
    invariance(rows)
    data={'plants':48,'setup_cpu':time.process_time()-start,'cells':[]}
    print('plants',48,flush=True)
    t=time.process_time()
    for a,(book,starts,_) in books().items():
        for f in (1,3):
            wires=[r[f:] for r in (rows[0],rows[6])]
            rec=dict(a=a,frame=f,local=[])
            lists=[]
            for w in wires:
                offsets=[k for k in starts if k+len(w)<=len(book)]
                # The earlier screen is repeated for its complement only.
                route=orbit.api.orbit
                orbit.api.orbit=initial
                first,_=screen(a,book,offsets,[w])
                orbit.api.orbit=route
                rem=[k for k,y in zip(offsets,first) if y<=0]
                status,limited=screen(a,book,rem,[w])
                assert screen(a,book,rem[:256],[w],True)[0]==status[:256]
                loose=[k for k,y in zip(rem,status) if y==0]
                print(a,f,len(w),'after dense',len(loose),'limited',limited,round(time.process_time()-t,2),flush=True)
                unresolved=[]
                codes=Counter()
                for j,k in enumerate(loose):
                    if time.process_time()-t>=450:
                        print("UNKNOWN: exploratory CPU cap, unfinished cells uncredited")
                        return
                    h,miss=mod(a,book[k:k+len(w)],w)
                    codes[miss]+=1
                    if miss:
                        unresolved.append(k)
                lists.append(unresolved)
                rec['local'].append(dict(n=len(w),total=len(offsets),out=len(unresolved),prior=Counter(first),
                                         dense=Counter(status),limited=limited,modular=codes))
            pre=math.prod(map(len,lists))
            rec['bound']=pre
            rec['joint']=None
            if pre<=1_999_990:
                codes=Counter()
                it=itertools.product(*lists)
                while True:
                    pairs=list(itertools.islice(it,8192))
                    if not pairs:
                        break
                    codes.update(screen(a,book,pairs,wires,True)[0])
                rec['joint']=codes
            data['cells'].append(rec)
            data['cpu']=time.process_time()-t
            print(a,f,'unresolved',[len(L) for L in lists],pre,rec['joint'],round(data['cpu'],2),flush=True)
            save('dense.json',data)


if __name__=='__main__':
    run2()
