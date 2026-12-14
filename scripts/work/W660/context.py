"""Context can start anywhere after each copied line. One rank requires one letter."""
from source import *
from anchor import common
from itertools import product
from split import inverse_ok

def anchors(a,b,e,x):
    d=defaultdict(list)
    for p,r in enumerate(x):
        for s in range(len(r)-len(a)+1):
            u=r[s:s+len(a)]
            if inverse_ok(a,u):d[bytes(u[i] for i,j in e)].append((p,s,u))
    for q,r in enumerate(x):
        for t in range(len(r)-len(b)+1):
            v=r[t:t+len(b)]
            if inverse_ok(b,v):
                for p,s,u in d[bytes(v[j] for i,j in e)]:
                    if p!=q and inverse_ok(a+b,u+v):yield p,s,q,t,u,v

def join(a,u,c,d,x,y,i,j,n):
    # n=None means two complete continuations.
    seen=dict(zip(u,a))
    def options(row,start,t):
        out=[]
        for k in range(start,len(row)-len(t)+1):
            w=row[k:k+len(t)]
            z={}
            for r,v in zip(w,t):
                if seen.get(r,v)!=v or z.setdefault(r,v)!=v:break
            else:out.append((k,z))
        return out
    h=Counter();first=None
    for (m,left),(k,right) in product(options(x,i,c[:n]),options(y,j,d[:n])):
        shared=left.keys()&right.keys()
        if all(left[z]==right[z] for z in shared):
            h['full']+=1
            h['extra']+=bool(shared-seen.keys())
            if first is None:first=[m,k]
    return h,first

def direct(a,u,c,d,x,y,i,j,n):
    def ok(t,w):
        return all(t[m]==t[k] for m in range(len(t)) for k in range(m) if w[m]==w[k])
    def windows(r,start,t):
        for s in range(start,len(r)-len(t)+1):
            v=r[s:s+len(t)]
            if ok(t,v) and all(ch==a[u.index(z)] for z,ch in zip(v,t) if z in u):yield s,v
    h=Counter();first=None
    for (m,l),(k,r) in product(windows(x,i,c[:n]),windows(y,j,d[:n])):
        if all(c[b]==d[g] for b,z in enumerate(l) for g,w in enumerate(r) if z==w):
            h['full']+=1
            h['extra']+=any(z in r and z not in u for z in l)
            if first is None:first=[m,k]
    return h,first

def run():
    t0=time.perf_counter()
    arms,lines,_,_=roster()
    seq=encode(lines)
    X=physical()[0]
    out={}
    for k in range(1,25):
        r=rng('context',k)
        c,d=[''.join(r.choices('CD',k=5)) for _ in range(2)]
        a='ABAB';u=bytes([0,1,0,1])
        for bad in (0,1):
            x=bytes([0,1]*k+[2,4,5,6,7])
            y=bytes([0,1]*(25-k)+[2,8,9,10,11])
            args=(a,u,'C'+c[1:],('D' if bad else 'C')+d[1:],x,y,2,2,None)
            h,w=join(*args)
            assert (h,w)==direct(*args)
            assert h['full']==h['extra']==1-bad
    for arm,ps in arms.items():
        total=Counter();best=0;ex=None;lengths=Counter();full=[]
        for i,j in ps:
            (a,c),(b,d)=[tuple(s.upper() for s in seq[z]) for z in (i,j)]
            e=[(m,r) for m,r in common(lines[i][0],lines[j][0]) if seq[i][0][m]==seq[j][0][r]]
            for p,s,q,t,u,v in anchors(a,b,e,X):
                total['anchors']+=1
                g=s+len(a);f=t+len(b)
                args=(a+b,u+v,c,d,X[p],X[q],g,f)
                total['menu']+=max(0,len(X[p])-g-len(c)+1)*max(0,len(X[q])-f-len(d)+1)
                z,w=join(*args,None)
                assert (z,w)==direct(*args,None)
                total.update(z)
                if z['full']:
                    full.append([i,j,p,s,q,t,*w]);continue
                top=min(len(c),len(d),len(X[p])-g,len(X[q])-f)
                lo=0;hi=top+1
                while hi-lo>1:
                    n=(hi+lo)//2
                    if join(*args,n)[0]['full']:lo=n
                    else:hi=n
                lengths[lo]+=1
                if lo:
                    y=join(*args,lo)
                    assert y==direct(*args,lo) and y[0]['full']
                    if lo>best:
                        best=lo;ex=[i,j,p,s,q,t,*y[1]]
                if hi<=top:assert direct(*args,hi)[0]['full']==0
        print(arm,total,best,ex,flush=True)
        out[arm]=dict(counts=total,best=best,first=ex,hist=lengths,full=full)
    out['seconds']=time.perf_counter()-t0
    save('context',out)
if __name__=='__main__':run()
