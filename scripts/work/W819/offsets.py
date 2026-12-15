"""Measure necessary move size without supplied offsets or disjoint panels."""
from limit import *
from operator import itemgetter
from collections import defaultdict

def completion(f,g,x,y,n=83):
    # Independent constructive witness. Close odd paths by following
    # alternate edges, then pair like-sided ends of even paths.
    assert f.get(x)!=y
    a,b=f.copy(),g.copy()
    ia,ib=({v:k for k,v in m.items()} for m in (a,b))
    for u,v,iu,iv in ((a,b,ia,ib),(b,a,ib,ia)):
        for i in range(n):
            if i in u:continue
            j=i
            while j in v and v[j] in iu:j=iu[v[j]]
            if j in v:
                t=v[j]
                assert t not in iu
                u[i]=t
                iu[t]=i
    def ends(v,iu,iv):
        out=[]
        for i in range(n):
            if i in iu:continue
            j=i
            while j in v:
                j=iv[v[j]]
            out.append((i,j))
        return out
    left=ends(b,a,ia)
    right=ends(ib,ia,a)
    assert len(left)==len(right)>=2
    for i,((r,s),(t,u)) in enumerate(zip(left,right)):
        if (r,t)==(x,y):
            j=(i+1)%len(right)
            right[i],right[j]=right[j],right[i]
            break
    for (r,s),(t,u) in zip(left,right):
        a[r]=t;b[s]=u
    if a[x]==y:
        r=left[0][0]
        a[x],a[r]=a[r],a[x]
    assert a[x]!=y and f.items()<=a.items() and g.items()<=b.items()
    assert len(set(a.values()))==len(set(b.values()))==n
    vals=[a[i] for i in range(n)]
    cost=0
    for i in range(n):
        if vals[i]!=b[i]:
            j=vals.index(b[i])
            vals[i],vals[j]=vals[j],vals[i]
            cost+=1
    return cost

def price(rows,v,verify=False):
    p,a,q,b,z,nc=v
    s,t=rows[p][a-1:a+43],rows[q][b-1:b+43]
    if z==0:
        assert nc and bij(s,t)
        return 0
    f,g=dict(zip(s[:z-1],t[:z-1])),dict(zip(s[z:],t[z:]))
    hole=s[z-1],t[z-1]
    d=forbidden(f,g,*hole)
    assert nc==(d<=2)
    if verify or nc:
        assert bij(s[:z-1],t[:z-1]) and bij(s[z:],t[z:])
        assert completion(f,g,*hole)==d
        assert min(d,3)==gaps.distance(gaps.allowed(f,g,hole,83))
    return d

def custom(lang,k,i):
    r=rng('W819-offsets',lang,k,i)
    (alt,_,_),_,plants,_,_=C.sample(lang,'NC50',i,f'W819-offsets-{k}')
    size=len(W.TEXT[lang][1])
    while True:
        reads=r.sample(range(83),size)
        if reads[alt[0][0]]:break
    outside=sorted(set(range(83))-set(reads))
    target=r.sample(outside,size)
    rest=sorted(set(range(83))-set(target))
    r.shuffle(rest)
    common=dict(zip(reads+outside,target+rest))
    actions=[]
    for slot in reads:
        while True:
            u=[common[t] for t in range(83)]
            j=r.sample(range(83),2*k)
            for x,y in zip(j[::2],j[1::2]):u[x],u[y]=u[y],u[x]
            if all(u[t]!=slot for t in reads):break
        actions.append(u)
    key=dict(slots=reads,Ulist=actions,U=[itemgetter(*u) for u in actions])
    z=C.encode('NC100',key,alt,True)
    g=convert(z,D,BASE,MENU[i%4])
    assert convert(g,D,BASE,MENU[i%4],True)==z
    vals=checked(z,44,10,50)
    for p,a,q,b,n,j in plants:
        v=next(v for v in vals if v[:5]==(p,a,q,b,j+1))
        d=price(z,v,True)
        assert d<=2*k
        yield d

def stats():
    return dict(diagonals=[Counter() for _ in range(5)],pairing=[Counter() for _ in range(5)],
                costs_three=Counter(),costs_four=Counter(),three=None,four=None,
                best_nc=None,nonempty=0,nc=0,total=0)

def add(data,mode,delay,rows,opts):
    data['total']+=len(opts)
    data['nc']+=sum(c<=2 for c,v in opts)
    choices={}
    for c,v in sorted(opts):
        p,a,q,b,z,_=v
        choices.setdefault((p,q,b-a),(c,v))
    data['nonempty']+=bool(choices)
    selected=sorted(choices.values())
    def keep(name,k,items,better):
        current=data[name]
        if current is None or better(k,current[0]):
            for d,v in items:assert d==price(rows,v,True)
            data[name]=[k,mode,delay,items]
    for j,cost in enumerate((0,2,4,6,999)):
        subset=[item for item in selected if item[0]<=cost]
        edges=tuple(sorted({(v[0],v[2]) for d,v in subset}))
        data['diagonals'][j][len(subset)]+=1
        data['pairing'][j][pairing(edges)]+=1
        if cost==2:
            keep('best_nc',len(subset),subset,lambda k,b:k>b)
    if len(choices)>=3:
        k=selected[2][0]
        data['costs_three'][k]+=1
        keep('three',k,selected[:3],lambda k,b:k<b)
    if pairing(edges)==4:
        first={}
        for d,v in selected:first.setdefault((v[0],v[2]),(d,v))
        value,witness=min((max(first[e][0] for e in s),s) for s in ALL if all(e in first for e in s))
        data['costs_four'][value]+=1
        keep('four',value,[first[e] for e in witness],lambda k,b:k<b)

if __name__=='__main__':
    t=time.perf_counter()
    meta=dict(controls={lang+str(k):Counter(v for i in range(12) for v in custom(lang,k,i))
                        for lang,k in product(('EN','FI'),range(4))})
    print(meta,flush=True)
    wire=b''.join(map(bytes,I.E))
    full=[stats(),stats()]
    meta['panels']=full
    meta['groups']=0
    for group in json.loads((OUT/'relax.json').read_text())['groups']:
        mode=group['mode']
        stop,start,width,kind=mode
        old=[[s['total'],s['nc']] for s in full]
        for delay in ([4095] if stop==83 else range(4096)):
            if delay%32==0 and time.perf_counter()-t>1200:raise TimeoutError()
            rows=bodies(decode(wire,mode,delay))
            opts=[(price(rows,v),v) for v in options(rows,44,0,start)]
            narrow=[(d,v) for d,v in opts if min(v[1],v[3])>=50 and (not v[4] or 11<=v[4]<=34)]
            for data,o in zip(full,(opts,narrow)):add(data,mode,delay,rows,o)
        for tag,(data,base) in enumerate(zip(full,old)):
            assert data['total']-base[0]==group['placements'][3*tag]
            assert data['nc']-base[1]==group['placements'][3*tag+2]
        meta['seconds']=time.perf_counter()-t
        meta['groups']+=1
        print(mode,meta['seconds'],[(s['best_nc'][0],s['three'] and s['three'][0],
                                     s['four'] and s['four'][0]) for s in full],flush=True)
        save('offsets.json',meta)
