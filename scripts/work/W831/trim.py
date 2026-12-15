"""Price every contiguous shortening of the minimum window triple."""
from subsets import *
import errors

TRIPLE=(3,7,15)

@lru_cache(None)
def kernel():
    k=C.CDLL(str(TMP/'trim.dylib'))
    p=C.c_char_p
    i=C.c_int
    k.prepare_trim.argtypes=[p]
    k.trim_search.argtypes=[i,i,p,p,p,i,p,i,C.c_double]
    k.finish_trim.argtypes=[C.c_void_p,C.c_void_p]
    k.show_frontier.argtypes=[C.c_void_p]
    return k

def selected(frame,limits=None):
    out=[]
    for j,k in enumerate(TRIPLE):
        p,a,q,b,n=w.TIES['trim_windows'][k]
        l,r=limits[2*j:2*j+2] if limits else (0,n-1)
        out.append((p,a+1-frame+l,q,b+1-frame+l,r-l+1))
    return out

def alignment(frame,limits):
    E=retained(frame,0)
    for p,a,q,b,n in selected(frame,limits):
        E.extend((p*d.N+a+i,q*d.N+b+i) for i in range(n))
    return E

def total(limits):
    return sum(b+1-a for a,b in zip(limits[::2],limits[1::2]))

def finish(size):
    counts=(C.c_uint64*64)()
    status=C.create_string_buffer(size)
    n=kernel().finish_trim(counts,status)
    vals=(C.c_uint32*(7*n))()
    kernel().show_frontier(vals)
    frontier=[(vals[j],vals[j+1:j+7]) for j in range(0,n*7,7)]
    assert sum(counts)+status.raw.count(1)==size
    return list(counts),status.raw,frontier

def tiny(rev):
    r=rng('shortened')
    count=0
    for h in range(3,8):
        g=bytes(r.randrange(4) for _ in range(6*h*16))
        e=bytes(int((k==h or k>=j+2) and r.random()<.85) for j in range(h) for k in range(h+1))
        spans=[(0,0,1,1,h-1),(2,0,3,0,h),(4,1,5,0,h-1)]
        b=bytes(r.randrange(2) for _ in range(h))
        size=kernel().prepare_trim(w.flat(spans))
        ok=kernel().trim_search(rev,h,g,e,b,2,w.flat(spans),0,1.)
        counts,raw,frontier=finish(size)
        legal=[]
        for tab in it.product(range(2,17),repeat=2):
            tr,clip=calendar(tab,b)
            if all(e[s*(h+1)+s+k] for s,k in Counter(tr).items()):
                legal.append(tuple(tr))
        assert len(legal)==ok
        choices=[[(a,a+size-1) for size in range(n,0,-1) for a in range(n+1-size)] for *_,n in spans]
        expected=bytearray(size)
        for tr in set(legal):
            z=[[g[(p*h+t)*16+t-s] for t,s in enumerate(tr)] for p in range(6)]
            for i,sub in enumerate(it.product(*choices)):
                ranges=[(p,a+l,q,b0+l,r-l+1) for (l,r),(p,a,q,b0,n) in zip(sub,spans)]
                if holes.ok(z,ranges,set()):expected[i]=1
        assert expected==raw
        count+=size
    return count

def check(wire,decks,cell,rule,code,limits):
    stop,frame,inv=cell
    h=max(map(len,wire))-frame
    tr,_=calendar(decode(code,rule[-1]),bins2(stop,h,rule))
    z=d.undo(wire,cell,tr)
    assert not c.failures(z,d.bar(wire,decks[stop],frame))
    E=alignment(frame,limits)
    assert holes.ok(z,selected(frame,limits),set())
    assert d.check_slots(z,E,2)

def run(rev):
    tic=time.process_time()
    start=time.monotonic()
    t=tiny(rev)
    print('tiny',t,flush=True)
    rows=preflight()
    ref=read('errors_eyes')['packets'][0]['cases']
    size=kernel().prepare_trim(w.flat(selected(1)))
    assert size==9216900
    for ci,(cell,x) in enumerate(zip(d.CELLS,ref)):
        stop,frame,inv=cell
        h=max(map(len,rows))-frame
        data=errors.materials(rows,w.DECKS,cell)[rev]
        for ri,(rule,y) in enumerate(zip(RULES,x['rules'])):
            b=(bins2 if rev else bins)(stop,h,rule)
            n=kernel().trim_search(rev,h,*data,b,rule[-1],w.flat(selected(frame)),12*ci+ri,60)
            assert n==y['legal']
        print(rev,cell,round(time.process_time()-tic,2),flush=True)
    counts,raw,frontier=finish(size)
    minimal=[u for code,u in frontier if not code]
    maximal=[u for code,u in frontier if code]
    best=min(map(total,minimal))
    print('frontier',len(minimal),len(maximal),'min',best,'examples',sorted(minimal,key=total)[:4],flush=True)
    for code,limits in frontier:
        if code:
            ci,ri=divmod(code>>24,12)
            check(rows,w.DECKS,d.CELLS[ci],RULES[ri],code&((1<<24)-1),limits)
    save('trim'+str(rev),dict(tiny=t,counts=counts,digest=hashlib.sha256(raw).hexdigest(),
         minimal=minimal,maximal=maximal,best=best,cpu=time.process_time()-tic,wall=time.monotonic()-start))

if __name__=='__main__':run(int(sys.argv[1]))
