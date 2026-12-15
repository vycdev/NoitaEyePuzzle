"""Exact first-conflict comparison and the final two-row test."""
import math
import resource
import subprocess
from functools import lru_cache
import time
import numpy as np
from model import G,UNITS,LIMITS,events,endpoints,det,forward,decode,sha

def child():
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime+usage.ru_stime

@lru_cache(None)
def representatives(header):
    dirs=np.frombuffer(header,'u1').reshape(126,2).tolist()
    covered={}
    for i,(a,b) in enumerate(dirs):
        for k in UNITS:
            d=(a*k%82,b*k%82)
            assert d not in covered
            covered[d]=(i,k)
    assert set(covered)=={(a,b) for a in range(82) for b in range(82)
                         if math.gcd(a,b,82)==1}
    return dirs,covered

@lru_cache(None)
def reindex(ha,hb):
    da,ca=representatives(ha)
    db,cb=representatives(hb)
    u,v=np.indices((82,82),dtype='i4')
    table=[]
    for a,b in da:
        i,k=cb[a,b]     # A=k*B, so B's preceding coefficients are inv(k) times A's.
        r=pow(k,-1,82)
        table.append(i*82**2+82*(r*u%82)+(r*v%82))
    arr=np.array(table).ravel()
    assert np.array_equal(np.sort(arr),np.arange(847224))
    return arr

def native(name,zs):
    if name=='crt':
        bank=events(zs)
        blob=[str(len(bank))]+[' '.join(map(str,row)) for row in bank]
    else:
        blob=[str(len(zs))]+[' '.join(map(str,[len(z)]+z)) for z in zs]
    b=child()
    data=subprocess.run([G/name],input=('\n'.join(blob)+'\n').encode(),check=True,
                        stdout=subprocess.PIPE).stdout
    dur=child()-b
    assert len(data)==252+847224*6
    return data[:252],np.frombuffer(data,'=u2',offset=252).reshape(-1,3),dur

def both(zs):
    h,a,t=native('crt',zs)
    h2,b,t2=native('orbits',zs)
    assert np.array_equal(a,b[reindex(h,h2)])
    return h,a,(t,t2)

def restore(rows,single,m,limit):
    """rows is an iterable of (a,b,c,d,base support) for the normalized rows.
    Deduplicate equal masks per direction, preserving one lift per mask.
    Independent directions ensure each pair of lifts gives a unit determinant."""
    singles=sum(1<<int(s) for s in set(single))
    units=[i for i in range(m) if math.gcd(i,m)==1]
    pool={}
    for a,b,c,d,support in rows:
        if len(support)>limit: continue
        masks=pool.setdefault((a,b),{})
        for k in units:
            scale=tuple(x*k%m for x in (a,b,c,d))
            for shift in range(m):
                mask=singles
                for x in support: mask|=1<<((k*x+shift)%m)
                if mask.bit_count()<=limit:
                    masks.setdefault(mask,scale+(shift,))
    for (a,b),left in pool.items():
        for (c,d),right in pool.items():
            if (a,b)>=(c,d) or math.gcd(a*d-b*c,m)!=1: continue
            for x,rx in left.items():
                for y,ry in right.items():
                    if (x|y).bit_count()<=limit:
                        return rx[:2]+ry[:2],rx[2:4]+ry[2:4],(rx[4],ry[4])
    return None

def replay(zs,witness,m,limit):
    M,N,b=witness
    assert math.gcd(det(M),m)==1
    support=set()
    for z in zs:
        x=decode(z,M,N,b,m)
        assert forward(x,M,N,b,m)==z
        support.update(x)
    assert len(support)<=limit

def candidates(zs,h,hits):
    dirs,_=representatives(h)
    E=np.array(events(zs),dtype='i4')
    for i in np.flatnonzero(hits[:,2]==0).tolist():
        j,r=divmod(i,82**2)
        a,b=dirs[j]
        c,d=divmod(r,82)
        values=set(((E@[a,b,c,d])%82).tolist())
        assert len(values)<=37
        yield a,b,c,d,values

def summary(zs,h,hits,detail=False):
    nr=len(events(zs))
    out=dict(pairs=nr,odd=len(endpoints(zs)),first_sha=sha(hits.tobytes()))
    survivors=list(candidates(zs,h,hits))
    for j,k in enumerate(LIMITS):
        hist=np.bincount(hits[:,j])
        assert hist.sum()==847224 and len(hist)<=nr+1
        assert hist[0]==sum(len(row[-1])<=k for row in survivors)
        w=restore(survivors,endpoints(zs),82,k)
        if w is not None: replay(zs,w,82,k)
        fail=np.flatnonzero(hist[1:])+1
        d=dict(rows=int(hist[0]),feasible=w is not None,
               first=int(fail[0]) if len(fail) else None,
               last=int(fail[-1]) if len(fail) else None)
        if detail and len(fail):
            d['hist']=hist[fail[0]:].tolist()
        out[k]=d
    return out

def row_index(h,m,n):
    _,mapdir=representatives(h)
    i,k=mapdir[tuple(m)]
    scale=pow(k,-1,82)
    return 82**2*i+82*(scale*n[0]%82)+(scale*n[1]%82)

def direct(zs,m,n):
    support=set()
    conflicts=[0]*3
    for i,(x,y,u,v) in enumerate(events(zs),1):
        value=(x*m[0]+y*m[1]+u*n[0]+v*n[1])%82
        if value in support: continue
        support.add(value)
        if len(support)-1 in LIMITS: conflicts[LIMITS.index(len(support)-1)]=i
    return conflicts
