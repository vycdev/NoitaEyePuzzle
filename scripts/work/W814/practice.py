"""Positive and deliberately incompatible practice packets, and the X4 comparison."""
from collections import Counter
import itertools
from statistics import median
import time
from setup814 import (K, C, A, rng, save, deals, moves, greedy, physical, encode)
from literal814 import check, stats_array, pack, baseline
from decision814 import decide,visit

def settings(lang,i,rand):
    m=i%6
    kw=(i%6+i//12)%8
    odd=(i//6)%2
    b,s,q=deals()[m]
    for _ in range(500):
        d=rand.randrange(1,83)
        z=rand.randrange(83)
        bank=greedy(s,q,d,lang,kw,odd,z)
        if bank is not None:
            yield m,kw,odd,d,z,b,s,q,*bank

def invalidate(b,s,q,d):
    # The second first read lands outside both, but the first reader
    # sends its own card into the newly added second reader for either bit.
    pos,_,_=moves(s,q,d)
    r=next(i for i,j in enumerate(pos[0])
           if j!=i and pos[1+i][i]==j and pos[0][j] not in {i,j})
    pair=[bytes([b[r]]),bytes([b[pos[0][r]]])]
    for mode,route in itertools.product(range(2),repeat=2):
        for row in pair:
            assert decide([row],b,s,q,d,mode,route)[0]=='pass'
        assert decide(pair,b,s,q,d,mode,route)[0]==('pair' if route else 'earlier')

def practice():
    log=[]
    for lang in range(2):
        text=A.books()[len(K.ALPHA[lang])][0]
        for i in range(24):
            rand=rng(f'practice/{lang}/{i}')
            f=1 if (i//6+i)%2==0 else 3
            # Guarantee a reset prefix, then independent continuations.
            a=rand.randrange(len(text)-24)
            plain=[]
            for length in C.LENS:
                j=rand.randrange(len(text)-length)
                plain.append(text[a:a+12]+text[j:j+length+1-f-12])
            counts=Counter(b''.join(plain))
            for m,kw,odd,d,z,b,s,q,slots,on in settings(lang,i,rand):
                active={x for c,(x,v) in enumerate(zip(slots,on)) if v and counts[c]>=2}
                intersects=sum((x+d)%83 in active for x in active)
                if intersects: break
            else:
                raise RuntimeError('intersecting practice bank unavailable')
            paths=[[(slots[c],on[c]) for c in r] for r in plain]
            body=[encode(b,s,q,d,slots,on,r) for r in plain]
            physical(body,b,s,q,d,paths,False,37)
            rows=[bytes([K.C0[h],66,5])[:f]+r for h,r in enumerate(body)]
            key=lang*16+kw*2+odd
            stats=stats_array()
            uniq,hits=check(b,s,q,rows,pack(rows),d,stats,key,z,f)
            assert uniq==1 and sum(stats[1::202])==1 and len(hits)==9
            assert hits==[[key,z,f,h,''.join(K.ALPHA[lang][c] for c in p)]
                          for h,p in enumerate(plain)]
            # Independently follow each queried card along the supplied
            # path, including every earlier swap. Also test both unbound
            # solvers on the shared opening without supplying any choices.
            for row,path in zip(body,paths):
                for t,g in enumerate(row):
                    x=b.index(g)
                    for j in range(t):
                        r,k=path[j]
                        x=s.index(x)
                        if k:
                            first,last=q[r],q[(r+d)%83]
                            if x in (first,last): x=first^last^x
                    assert x==path[t][0]
            tests=[]
            for mode,route in itertools.product(range(2),repeat=2):
                tag,_,u=decide([r[:12] for r in body],b,s,q,d,mode,route)
                assert tag=='pass'
                if mode:
                    assert visit([r[:12] for r in body],b,s,q,d,route)[0]=='pass'
                    if route: assert visit([r[:12] for r in body],b,s,q,d,route,cap=0)[0]=='cap'
                tests.append(u)
            invalidate(b,s,q,d)
            log.append([lang,i,m,f,kw,odd,d,z,len(active),intersects,tests])
    return log

def x4():
    result={}
    for lang in [0,1]:
        text=A.books()[len(K.ALPHA[lang])][0]
        for k in range(1,5):
            rand=rng(f'edit/{lang}/{k}')
            values=[]
            for i in range(2000):
                m,kw,odd,d,z,b,s,q,slots,on=next(settings(lang,i,rand))
                p,t=A.edits.make_pair(rand,text,k)
                u,v=[encode(b,s,q,d,slots,on,r) for r in (p,t)]
                assert u[:20]==v[:20] and u[20]!=v[20]
                x=A.edits.xq([g!=h for g,h in zip(u[20:],v[20:])],4) or 41
                assert x==next((j for j in range(1,41) if u[20+j:24+j]==v[20+j:24+j]),41)
                values.append(x)
            result[f'{lang}/{k}']=dict(hist=Counter(values),median=median(values),
                                      by4=sum(x<=4 for x in values))
    return result

if __name__=='__main__':
    start=time.process_time()
    counts=baseline()
    supplied=practice()
    st=time.process_time()
    ret=x4()
    print(len(supplied),ret)
    save('practice',dict(packets=len(supplied),details=supplied,unmarked=counts,x4=ret,
                         cpu=[st-start,time.process_time()-st]))
