"""Follow-up 5. Necessary path decisions under partial reset information."""
from base import *
from practice import draw
import sys
import math

lib=C.CDLL(str(TMP/'anchors.dylib'))
lib.anchors.argtypes=[ptr,ptr,ptr,ip,ip,ip,ip,ip,ptr,vp,vp,ip,ptr,ptr,ip,ip,vp,vp,C.c_double]
lib.anchors.restype=ip

def screen(r,m,a,K,text,offsets,w,remaining,other=None,pairs=None):
    n=len(m.b)
    size=len(offsets)
    array=ip*size
    out=C.create_string_buffer(size)
    counts=(C.c_uint64*4)()
    assert len(w)<=64 and (other is None)==(pairs is None)
    if pairs is not None:
        assert len(other)==len(w) and len(pairs)==size and max(pairs)+len(w)<=len(text)
    assert max(offsets)+len(w)<=len(text) and 0<=K<=n
    if lib.anchors(m.b,m.s,m.q,n,a,K,*m.steps,text,array(*offsets),array(*pairs) if pairs is not None else None,
                   size,w,other,len(w),r,out,counts,remaining):
        raise TimeoutError
    return out.raw,list(counts)

def oracle(m,a,K,ts,ws):
    # Enumerate every assignment of the permitted powers. Form literal
    # permutations between the two kinds of endpoints, close by fixed point.
    n=len(m.b)
    for bits in itertools.product((0,1),repeat=a-1):
        reach={('g',m.b[i]):i for i in range(K,n)}
        links=[]
        for t,w in zip(ts,ws):
            deck=tuple(range(n))
            for x,g in zip(t,w):
                links.append((('g',g),('x',x),deck))
                mv=m.moves()[bits[x] if x<a-1 else 2]
                deck=tuple(deck[j] for j in mv)
        while True:
            l=len(reach)
            for u,v,table in links:
                if u in reach:
                    reach.setdefault(v,table.index(reach[u]))
                if v in reach:
                    reach.setdefault(u,table[reach[v]])
            if len(reach)==l:
                break
        if any(reach[u]!=table[reach[v]] for u,v,table in links if u in reach):
            continue
        if len(set((x[0],slot) for x,slot in reach.items()))==len(reach):
            return True
    return False

def practice():
    start=time.process_time()
    rand=rng('pins')
    stats=Counter()
    for _ in range(1600):
        n=rand.randint(3,8)
        a=rand.randint(2,min(5,n))
        K=rand.randint(0,n)
        m=Model('',*[bytes(rand.sample(range(n),n)) for _ in range(3)],rand.choice([(1,2),(-1,1)]))
        L=rand.randint(2,10)
        ts=[bytes(rand.choices(range(a),k=L)) for _ in range(rand.randint(1,2))]
        ws=[bytes(rand.choices(range(n),k=L)) for t in ts]
        truth=oracle(m,a,K,ts,ws)
        for route in (0,1):
            kw=dict(other=ws[1],pairs=[L]) if len(ts)==2 else {}
            assert screen(route,m,a,K,b''.join(ts),[0],ws[0],3,**kw)[0][0]==truth
        stats['possible' if truth else 'impossible']+=1
    for a,(book,starts,_) in books().items():
        for m in menu()[0]*2:
            K=rand.choice([32,40,48,56,64,74])
            ix=rand.sample(starts,2)
            plant=m._replace(b=bytes(rand.sample(m.b[:K],K))+m.b[K:])
            key=draw(m,a,rand)
            ws=[encode(plant,book[j:j+64],key) for j in ix]
            for route in (0,1):
                assert screen(route,m,a,K,book,ix[:1],ws[0],10,ws[1],ix[1:])[0][0]
                assert screen(route,m,a,K,book,ix[1:],ws[1],10)[0][0]
            stats['plants']+=1
    value=dict(checks=stats,cpu=time.process_time()-start)
    save('pincheck',value)
    print(value,flush=True)

def split_pairs(book,left,right,common):
    for i,j in itertools.product(left,right):
        if book[i:i+common]==book[j:j+common] and book[i+common]!=book[j+common]:
            yield i,j

def one(tag,rr,head,model,f,a,K,starts,rem,which,pilot,extra=False):
    book=books()[a][0]
    m=model if head is None else model._replace(b=bytes(model.b[j] for j in head)+model.b[74:])
    w,z=[rr[i][f:f+64] for i in (0,6)]
    data=[]
    def check(offsets,u,other=None,pairs=None):
        result=None
        records=[]
        for r in which:
            tic=time.process_time()
            bits,stats=screen(r,m,a,K,book,offsets,u,rem[r],other,pairs)
            dt=time.process_time()-tic
            rem[r]-=dt
            if rem[r]<=0:
                raise TimeoutError
            if result is not None:
                assert result==bits
            result=bits
            records.append([stats,dt])
        data.append([len(result),sum(result),sha(result),records])
        return [v for v,x in zip(offsets,result) if x]
    right=check(starts,z)
    if extra and right:
        from component import component
        trials=0
        kept=[]
        before=rem[:]
        for j in right:
            ok,n=component(m,a,K,book[j:j+64],z,rem)
            trials+=n
            if ok: kept.append(j)
        right=kept
        data.append(['components',len(kept),trials,[x-y for x,y in zip(before,rem)]])
    if right and not pilot:
        left=check(starts,w)
        if left:
            common=old.common.common(w,z)
            assert common in (0,2)
            bound=len(left)*len(right)
            if bound<=2_000_000:
                good=list(split_pairs(book,left,right,common))
                if good:
                    first,second=zip(*good)
                    check(first,w,z,second)
    return data

def run(K,mode,which,limit):
    rows,_=old.common.messages()
    models=menu()[0]
    data={}
    rem=[limit,limit]
    pilot=mode.startswith('test')
    path='pins_'+mode+'_'+str(K)+'_'+''.join(map(str,which))
    for tag,rr,head in packets(rows):
        if pilot and tag!='matched': continue
        if mode=='controls' and tag in ('matched','full'): continue
        if mode=='matched' and tag!='matched': continue
        if mode=='full' and tag!='full': continue
        for a,(_,starts,_) in books().items():
            subset=starts if tag=='full' else starts[:int(mode[4:]) if pilot else 1000]
            for m in models:
                for f in (1,3):
                    name=f'{tag}/{a}/{m.name}/c{f}'
                    data[name]=one(tag,rr,head,m,f,a,K,subset,rem,which,pilot)
                    print(name,[v[1] for v in data[name]],*[round(z,4) for z in rem],flush=True)
                    save(path,data)
    print(path,rem,flush=True)

if __name__=='__main__':
    if sys.argv[1]=='practice':
        practice()
    else:
        run(int(sys.argv[1]),sys.argv[2],list(map(int,sys.argv[3])),float(sys.argv[4]))
