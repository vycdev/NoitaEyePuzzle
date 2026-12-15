"""Global upper bound by monotonically increasing minimum lengths."""
from broad import *
from extra import *
import struct

Lib=ct.CDLL(str(TMP/'limit.dylib'))
Lib.feasible.argtypes=[ct.c_char_p]*2+[ct.c_int]*4+[ct.c_void_p]
Lib.feasible.restype=ct.c_uint64
Lib.with_hole.argtypes=[ct.c_char_p]*2+[ct.c_int]*3
PAIRS=list(combinations(range(9),2))
def forbidden(f,g,x,y,n=83):
    def asbytes(z):return bytes(z.get(i,n) for i in range(n))
    return Lib.with_hole(asbytes(f),asbytes(g),x,y,n)

def tiny_gap():
    # Keep two unused labels on either side, as in the actual theorem.
    r=rng('W819-hole')
    cases=Counter()
    for n in (4,5,6,7):
        perms=list(permutations(range(n)))
        memo={}
        def extension(f):
            k=tuple(sorted(f.items()))
            if k not in memo:memo[k]=[p for p in perms if all(p[i]==v for i,v in k)]
            return memo[k]
        def direct(p,q):
            a=list(p)
            t=0
            for i,v in enumerate(q):
                if a[i]!=v:
                    j=a.index(v)
                    a[i],a[j]=v,a[i]
                    t+=1
            return t
        for i in range(400):
            def partial():
                use=range(n-2)
                k=r.randint(max(n-5,0),n-2)
                return dict(zip(r.sample(use,k),r.sample(use,k)))
            a,b=partial(),partial()
            x,y=r.choice(list(b.items())) if b and i%2 else (r.randrange(n),r.randrange(n))
            d=forbidden(a,b,x,y,n)
            expect=min((direct(p,q) for p in extension(a) if p[x]!=y for q in extension(b)),default=n+1)
            assert d==expect
            cases['excluded' if d>n else 'penalty' if d>dist(a,b,n) else 'same']+=1
    return cases

def apply(rows,first,w,pad,method):
    v=(ct.c_int*108)()
    mask=Lib.feasible(b''.join(rows),SIZES,first,w,pad,method,v)
    edges=tuple(e for i,e in enumerate(PAIRS) if (mask>>i)&1)
    return mask,pairing(edges),[(p,v[i*3],q,v[i*3+1],v[i*3+2])
                      for i,(p,q) in enumerate(PAIRS) if mask>>i&1]

def witness(rows,w,pad,first,slots):
    for p,a,q,b,j in slots:
        assert a!=b and min(a,b)>=first and p<q
        x,y=rows[p][a-1:a-1+w],rows[q][b-1:b-1+w]
        assert len(x)==len(y)==w
        if j==-1:assert bij(x,y)
        else:
            assert pad<=j<w-pad and bij(x[:j],y[:j]) and bij(x[j+1:],y[j+1:])
            f,g=dict(zip(x[:j],y[:j])),dict(zip(x[j+1:],y[j+1:]))
            hole=x[j],y[j]
            d=forbidden(f,g,*hole)
            assert d==gaps.distance(gaps.allowed(f,g,hole,83))==gaps.exhaustive(f,g,hole,83)<=2
    terms={(p,q):v for v in slots for p,_,q,_,_ in [v]}
    return [terms[e] for e in next(k for k in ALL if all(e in terms for e in k))]

def controls():
    draws=0
    for lang,law in C.CELLS:
        for i in range(12):
            mode=(K.STOPS[i%3],(1,3)[i//3%2],82,i%4)
            stop,start,width,typ=mode
            r,tx,_,size=from_key(lang,law,i,'W819-limit')
            d=K.DECKS[stop]
            while True:
                key=V.make_key(law,size,r)
                if all(d[key['slots'][row[start-1]]]!=K.s.first_prev(d,start) for row in tx):break
            first,pad=(50,10) if i%2==0 else (start,0)
            w=r.randrange(30,41)
            # Placements after c49 preserve all initial openings even in the c1 arm.
            for change in (False,True):
                alt=[row.copy() for row in tx]
                order=r.sample(range(9),8)
                for p,q in zip(order[::2],order[1::2]):
                    while True:
                        a,b=(r.randrange(49,L[v]-w+1) for v in (p,q))
                        if a!=b:break
                    seq=tx[p][a:a+w]
                    if change:
                        j=r.randrange(pad,w-pad)
                        seq[j]=(seq[j]+r.randrange(1,size))%size
                    alt[q][b:b+w]=seq
                z=[V.encode(law,key,t[start-1:],list(d),d,None)[0] for t in alt]
                delay=r.randrange(4096)
                masks0=list(K.mask_rows(stop,delay,width,typ,N))
                wire=K.print_cards(d,start,z,width,masks0)
                data=b''.join(bytes(t[:start]+v) for t,v in zip(I.E,wire))
                raw=decode(data,mode,delay)
                assert raw==b''.join(bytes(t[:start]+v) for t,v in zip(I.E,z))
                rows=bodies(raw)
                a,b=(apply(rows,first,w,pad,t) for t in range(2))
                assert a[:2]==b[:2] and a[1]==4
                for _,_,e in [a,b]:witness(rows,w,pad,first,e)
                draws+=1
    return draws

def run(method):
    t=time.perf_counter()
    meta={'method':method,'tiny':tiny_gap(),'controls':controls(),'records':[],'changes':[]}
    print('preflight',meta['tiny'],meta['controls'],time.perf_counter()-t,flush=True)
    best=[0,0]
    peak=[None,None]
    wire=b''.join(map(bytes,I.E))
    for group in json.loads((OUT/'broad.json').read_text())['groups']:
        mode=group['mode']
        stop,start,width,kind=mode
        if width==83:continue
        sha=hashlib.sha256()
        counts=Counter()
        for delay in ([4095] if stop==83 else range(4096)):
            if delay%32==0 and time.perf_counter()-t>1920:raise TimeoutError()
            raw=decode(wire,mode,delay)
            rows=bodies(raw)
            for tag,(first,pad) in enumerate(((start,0),(50,10))):
                while best[tag]<44:
                    w=best[tag]+1 if best[tag] else 28
                    mask,n,choices=apply(rows,first,w,pad,method)
                    sha.update(struct.pack('<BBQ',tag,w,mask))
                    counts[(tag,w,n)]+=1
                    if n<4:
                        assert best[tag]>0
                        break
                    best[tag]=w
                    example=witness(rows,w,pad,first,choices)
                    peak[tag]=[mode,delay,first,pad,w,example]
                    meta['changes'].append(peak[tag])
                    print('bound',tag,mode,delay,w,flush=True)
        meta['records'].append(dict(mode=mode,total=group['total'],sha256=sha.hexdigest(),
                                 scores=[[*k,v] for k,v in sorted(counts.items())]))
        meta.update(best=best,peak=peak,seconds=time.perf_counter()-t)
        save('limit%d.json'%method,meta)
        print(mode,best,meta['seconds'],flush=True)
    assert sum(r['total'] for r in meta['records'])==65544
    if method:
        ref=json.loads((OUT/'limit0.json').read_text())
        assert meta['records']==ref['records'] and best==ref['best']
        print('all masks agree')
if __name__=='__main__':run(int(sys.argv[1]))
