from screen import *
from collections import defaultdict

def lookup(p):
    # For each source path, intersect bitmasks of panels containing each edge.
    db=defaultdict(int)
    for j in range(9):
        for i in starts[j]:
            a,b=p[j][i:i+2]
            db[a,b]|=1<<j
            db[b,a]|=1<<(9+j)
    mask=[sum(513<<j for j in range(k,9,2)) for k in (1,0)]
    amax=bmax=0
    strings=[' '.join(''.join(chr(128+x) for x in v[l:h]) for l,h in rs) for v,rs in zip(p,runs)]
    for j,v in enumerate(p):
        for l,h in runs[j]:
            for i in range(l,h-1):
                m=db[v[i],v[i+1]]&mask[j%2]
                if not m:continue
                amax=max(amax,1)
                bmax=max(bmax,1)
                for k in range(i+1,h-1):
                    m&=db[v[k],v[k+1]]
                    if not m:break
                    amax=max(amax,k-i+1)
                    if k-i+1>bmax:
                        word=''.join(chr(128+x) for x in v[i:k+2])
                        rest=m
                        while rest:
                            bit=rest&-rest
                            rest-=bit
                            idx=bit.bit_length()-1
                            if (word if idx<9 else word[::-1]) in strings[idx%9]:
                                bmax=k-i+1
                                break
    return amax,bmax

def trace(p,save=False):
    maps=defaultdict(list)
    for j,v in enumerate(p):
        for i in starts[j]:
            maps[v[i]*83+v[i+1]].append((j,i))
    ma=mb=0
    records=[]
    for j,v in enumerate(p):
        live={}
        for i in starts[j]:
            a,b=v[i:i+2]
            for direction,code in [(1,a*83+b),(-1,b*83+a)]:
                for k,t in maps[code]:
                    if k%2==j%2:continue
                    n=live.get((k,direction,i-1),0)+1
                    live[k,direction,i]=n
                    c=live.get((k,direction,i-1,t-direction),0)+1
                    live[k,direction,i,t]=c
                    ma=max(ma,n)
                    mb=max(mb,c)
                    if save and n>=2:records.append((j,i,k,t,direction,n,c))
    if save:return records
    return ma,mb

def trial(p):
    a=lookup(p)
    assert a==trace(p)
    return a

def inject(p,r):
    for attempt in range(100):
        q=shuffle(p,r)
        e,w=q[4:6]
        choices=[i for l,h in runs[4] for i in range(l,h-3)]
        r.shuffle(choices)
        for i in choices:
            target=e[i:i+4][::-1]
            opts=[(t,u) for t in range(24,len(w)-3)
                  for u in product(*[[j for j in free[5] if w[j]==x] for x in target])
                  if len(set(u))==4]
            r.shuffle(opts)
            for t,u in opts:
                order=list(range(len(w)))
                for a,b in enumerate(u,t):
                    m=order.index(b)
                    order[a],order[m]=order[m],order[a]
                z=[w[j] for j in order]
                if not clean(z):continue
                assert z[t:t+4]==target
                q[5]=z
                verify(p,q)
                return q,[attempt,i,t,u]
    raise RuntimeError('no path')

def holm(tails,n):
    adj=[0]*3
    x=0
    for j,k in enumerate(sorted(range(3),key=tails.__getitem__)):
        x=max(x,(3-j)*tails[k])
        adj[k]=min(x,n+1)
    return adj

def diag(p):
    f=[{(v[i],v[i+1]) for i in ix} for v,ix in zip(p,starts)]
    return sum(((b,a) in w)-((a,b) in w) for e,w in zip(f[::2],f[1::2]) for a,b in e)

def gradepath(p,arm,n):
    obs=trial(p)+(diag(p),)
    null=Counter()
    for i in range(n):
        q=shuffle(p,rng(arm,i))
        null[trial(q)+(diag(q),)]+=1
    tails=[1+sum(y for x,y in null.items() if x[k]>=v) for k,v in enumerate(obs)]
    return dict(observed=obs,tails=tails,adjusted=holm(tails,n),den=n+1,
                counts=sorted(null.items()) if n>199 else None)

def orbit(p):
    # Local event union. Choose orientations by panel and combine with bit sets.
    from orbit import orientations
    variants=[]
    for j,v in enumerate(p):
        rows=[]
        for bits in product(*[range(1+(h-l>1)) for l,h in runs[j]]):
            q=v.copy()
            for b,(l,h) in zip(bits,runs[j]):
                if b:q[l:h]=reversed(q[l:h])
            if clean(q):rows.append(q)
        variants.append(rows)
    a,b=trial(p)
    bad={}
    for i in range(0,9,2):
        for j in range(1,8,2):
            for u,e in enumerate(variants[i]):
                for v,w in enumerate(variants[j]):
                    best=[0,0]
                    for s,t,k,m in [(e,w,i,j),(w,e,j,i)]:
                        for sign in [1,-1]:
                            edges={tuple(t[x:x+2][::sign]) for x in starts[m]}
                            for l,h in runs[k]:
                                for x in range(l,h-1):
                                    for y in range(x+2,h+1):
                                        if tuple(s[y-2:y]) not in edges:break
                                        best[0]=max(best[0],y-x-1)
                                        if any(s[x:y]==t[z:z+y-x][::sign] for g,f in runs[m] for z in range(g,f-y+x+1)):
                                            best[1]=max(best[1],y-x-1)
                    bad[i,j,u,v]=int(best[0]>=a)+2*int(best[1]>=b)
    counts=Counter()
    for idx in product(*(range(len(r)) for r in variants)):
        mask=0
        for i in range(0,9,2):
            for j in range(1,8,2):
                mask|=bad[i,j,idx[i],idx[j]]
        counts[mask]+=1
    return counts

if __name__=='__main__':
    t=perf_counter()
    p=load()
    result={}
    for arm in ['pathneg','pathpos']:
        rows=[]
        for i in range(24):
            r=rng(arm,i)
            q,log=inject(p,r) if arm=='pathpos' else (shuffle(p,r),None)
            rows.append(dict(gradepath(q,f'{arm}ref-{i}',199),log=log))
        result[arm]=rows
        print(arm,[sum(x['adjusted'][j]<=10 for x in rows) for j in range(3)],perf_counter()-t,flush=True)
    result['eye']=gradepath(p,'chain',9999)
    result['records']=trace(p,True)
    result['orbit']=orbit(p)
    result['seconds']=perf_counter()-t
    print({k:v for k,v in result['eye'].items() if k!='counts'},result['records'],result['orbit'],result['seconds'])
    (out/'paths.json').write_text(json.dumps(result)+'\n')
