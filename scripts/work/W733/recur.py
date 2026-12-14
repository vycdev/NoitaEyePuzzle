"""Traversal A. Differences relative to E3 or E4, reference-letter masks, x-prefix index."""
from collections import defaultdict
import numpy as np

def masks(X,m=82):
    pool = set(X)
    return [sum(1<<x for x in X if (x+d)%m in pool) for d in range(m)]

def diffs(rows,ref,a,b,m=82):
    return [sequence(row,rows[ref],a,b,m) for row in rows]

def sequence(row,ref,a,b,m=82):
    p=q=0
    out=[]
    for y,z in zip(row,ref):
        p,q = (y-z-a*p-b*q)%m,p
        out.append(p)
    return out

def first(rows,ref,a,b,charts,m=82):
    # Score all sets in a single pass stopping when every set has failed.
    base = rows[ref]
    end = max(map(len,rows))
    assert end==len(base)
    work = list(enumerate(charts))
    answer = [end]*len(work)
    prior = [0]*len(rows)
    older = [0]*len(rows)
    for t,zero in enumerate(base):
        ds = []
        for i,row in enumerate(rows):
            if i==ref or t>=len(row):
                continue
            d = (row[t]-zero-a*prior[i]-b*older[i])%m
            older[i],prior[i]=prior[i],d
            if d:
                ds.append(d)
        if not ds:
            continue
        live=[]
        for j,table in work:
            u=table[ds[0]]
            for d in ds[1:]:
                u &= table[d]
                if not u:
                    break
            if u:
                live.append((j,table))
            else:
                answer[j]=t
        if not live:
            break
        work=live
    return answer

def test(Y,coefs,laws):
    cs=[masks(X) for X in laws.values()]
    n=min(len(Y[0]),len(Y[6]))
    pair=[Y[0][:n],Y[6][:n]]
    return np.array([[first(Y,4,a,b,cs),first(pair,1,a,b,cs)] for a,b in coefs],dtype='u1')

class Index:
    def __init__(self,x):
        self.x=x
        self.post=defaultdict(list)
        for i,row in enumerate(x[:,:20].tolist()):
            self.post[bytes(row)].append(i)
        self.starts=np.array([v[0] for v in self.post.values()])
        self.values=x[self.starts,:20]
    def join(self,Y,a,b,m=82):
        d = sequence(Y[0][:64],Y[6][:64],a,b,m)
        # E4 starts are the query, E1 must equal E4+d.
        want = (self.values+np.array(d[:20],dtype='i2'))%m
        ok = np.zeros(m,dtype=bool)
        ok[np.unique(self.x)] = True
        probes=np.flatnonzero(ok[want].all(axis=1))
        pairs=[]
        for idx in probes:
            left=self.post.get(bytes(want[idx].astype('u1')))
            if left:
                for j in self.post[bytes(self.values[idx])]:
                    pairs.extend((i,j) for i in left)
        res=[sorted(pairs)]
        for t in (40,64):
            res.append([(i,j) for i,j in res[-1] if all(
                (int(self.x[i,s])-int(self.x[j,s]))%m==d[s] for s in range(t))])
        return res

def pinned(Y,X,a,b,x,z,n,m=82):
    ds=diffs([row[:n] for row in Y],4,a,b,m)
    tables=masks(X,m)
    for t in range(n):
        ref=(int(x[t])-ds[0][t])%m
        if (int(z[t])-ds[6][t])%m!=ref:
            return False
        for seq in ds:
            if t<len(seq) and not ((1<<ref)&tables[seq[t]]):
                return False
    return True
