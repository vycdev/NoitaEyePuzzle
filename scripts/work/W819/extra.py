"""Distance audit and edit sensitivity. Uses W805 bridge and W785 permutation checks."""
from geometry import *
from itertools import permutations, product

Z=ct.CDLL(str(TMP/'extra.dylib'))
Z.mindistance.argtypes=[ct.c_char_p]*2+[ct.c_int]
Z.changes.argtypes=[ct.c_char_p]*2+[ct.c_int]*5+[ct.c_void_p]

def dist(f,g,n=83):
    def pack(a):return bytes(a.get(i,n) for i in range(n))
    return Z.mindistance(pack(f),pack(g),n)

def tiny():
    counts={}
    for n in (3,4,5,6):
        perms=list(permutations(range(n)))
        def direct(a,b):
            a=list(a)
            m=0
            for i,x in enumerate(b):
                if a[i]!=x:
                    j=a.index(x)
                    a[i],a[j]=x,a[i]
                    m+=1
            return m
        lookup={}
        for p in perms:
            for mask in range(1<<n):
                f=tuple((j,p[j]) for j in range(n) if mask>>j&1)
                lookup.setdefault(f,[]).append(p)
        r=rng('tiny',n)
        labels=list(lookup)
        trials=product(labels,repeat=2) if n<=4 else (r.choices(labels,k=2) for _ in range(2000))
        c=Counter()
        for f,g in trials:
            val=dist(dict(f),dict(g),n)
            assert val==min(direct(a,b) for a in lookup[f] for b in lookup[g])
            c[val]+=1
        counts[n]=c
    return counts

def audit(rows,n,o):
    loose=[]
    for p,a,q,b,j,nc in o:
        if not j:
            assert nc
            loose.append((p,a,q,b,j,1))
            continue
        x,y=rows[p][a-1:a+n-1],rows[q][b-1:b+n-1]
        f,g=dict(zip(x[:j-1],y[:j-1])),dict(zip(x[j:],y[j:]))
        hole=x[j-1],y[j-1]
        assert f.get(hole[0])!=hole[1]
        k=dist(f,g)
        if k<=2:
            loose.append((p,a,q,b,j,1))
            v=gaps.distance(gaps.allowed(f,g,hole,83))
            assert k<=v and nc==(v<=2)
        else:
            assert not nc
    return loose

def from_key(lang,law,i,batch):
    r=rng(batch,lang,law,i)
    tx,_,_=W.plaintext(r,lang,'N')
    size=len(W.TEXT[lang][1])
    while True:
        key=V.make_key(law,size,r)
        if key['slots'][tx[0][0]]:return r,tx,key,size

def controls():
    dist0=Counter()
    for lang,law in C.CELLS:
        for i in range(25):
            r,tx,key,size=from_key(lang,law,i,'W819-extra')
            order=r.sample(range(9),8)
            pairs=list(zip(order[::2],order[1::2]))
            for w in (0,44,45):
                alt=[row.copy() for row in tx]
                ranges=[]
                for p,q in pairs:
                    length=w or 44
                    while True:
                        a,b=(r.randrange(49,L[v]-length+1) for v in (p,q))
                        if a!=b:break
                    seq=tx[p][a:a+length]
                    if not w:
                        off=sorted(r.sample(range(10,34),2))
                        for j in off:seq[j]=(seq[j]+r.randrange(1,size))%size
                    else:
                        off=[r.randrange(10,w-10)]
                        del seq[off[0]]
                    alt[q][b:b+len(seq)]=seq
                    ranges.append((p,q,a,b,off))
                z=C.encode(law,key,alt,i==0)
                setting=MENU[i%4]
                assert convert(convert(z,D,BASE,setting),D,BASE,setting,True)==z
                for p,q,a,b,off in ranges:
                    u,v=z[p][a:a+(w or 44)],z[q][b:b+(w-1 if w else 44)]
                    if not w:
                        assert verify(u,v,*off)==2
                    else:assert bij(u[:off[0]],v[:off[0]]) and bij(u[off[0]+1:],v[off[0]:])
                    for j in (0,1) if i==0 else (0,):
                        cells=pair(z,p,q,50,10,j)
                        assert cells[{0:2,44:3,45:5}[w]][0]>0
                    dist0[w]+=1
    return dist0

def bij(x,y):return len(set(x))==len(set(y))==len(set(zip(x,y))) and len(x)==len(y)

def verify(x,y,i,j):
    runs=[(x[:i],y[:i]),(x[i+1:j],y[i+1:j]),(x[j+1:],y[j+1:])]
    assert all(bij(*run) for run in runs)
    a,b,c=[dict(zip(*run)) for run in runs]
    assert a.get(x[i])!=y[i] and b.get(x[j])!=y[j]
    for f,g,k in ((a,b,i),(b,c,j)):
        if gaps.distance(gaps.allowed(f,g,(x[k],y[k]),83))>2:return 0
    return 1+int(dist(a,c)<=4)

def pair(rows,p,q,first,pad,mode):
    o=(ct.c_int*35)()
    Z.changes(rows[p],rows[q],L[p],L[q],first,pad,mode,o)
    return [o[t:t+5] for t in range(0,35,5)]

def analyze(rows,first,pad):
    results=[[] for _ in range(7)]
    sums=[0]*7
    for p,q in combinations(range(9),2):
        v=pair(rows,p,q,first,pad,0)
        assert [x[0] for x in v]==[x[0] for x in pair(rows,p,q,first,pad,1)]
        for t,(n,a,b,i,j) in enumerate(v):
            if not n:continue
            u,w=(q,p) if t in (4,6) else (p,q)
            x,y=rows[u][a-1:],rows[w][b-1:]
            if t<3:assert verify(x[:44],y[:44],i,j)>=t
            else:
                end=44+int(t>=5)
                assert bij(x[:i],y[:i]) and bij(x[i+1:end],y[i:end-1])
            sums[t]+=n
            results[t].append((p,a if u==p else b,q,b if u==p else a,i+1,1))
    options1=options(rows,44,pad,first)
    indel=results[3]+results[4]+results[5]+results[6]
    groups=[*results[:3],results[3]+results[4],results[5]+results[6],indel,
            options1+results[0]+indel,[o for o in options1 if o[-1]]+results[2]+indel]
    return dict(counts=sums,edges=[r['pairs'] for r in map(report,groups)],
                maxima=[report(g)['disjoint'] for g in groups])

if __name__=='__main__':
    t=time.perf_counter()
    meta=dict(tiny=tiny(),controls=controls())
    print(meta,flush=True)
    wire=[bytes(x[1:]) for x in I.E]
    for s in [None]+MENU:
        rows=wire if s is None else convert(wire,D,BASE,s,True)
        tag='printed' if s is None else str(s[0])+'WI'[s[1]]
        meta[tag]={}
        for first,pad in [(50,10),(1,0)]:
            v=analyze(rows,first,pad)
            meta[tag][first]=v
            print(tag,first,v['counts'],v['maxima'],time.perf_counter()-t,flush=True)
    meta['seconds']=time.perf_counter()-t
    save('extra.json',meta)
