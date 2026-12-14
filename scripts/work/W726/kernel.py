"""Follow-up 7: use small integer kernel vectors as SD certificates."""
import time
import random
import numpy as np
from inputs726 import eye, dump, heads
from universal import premises, other_rows
from dual import terms,verify


def matrices(m,rows):
    data = [terms(m,row) for row in rows]
    keys = sorted({k for d in data for k in d if k!='c'})
    def select(keys):
        return np.array([[d[k] for k in keys] for d in data],dtype=np.int64)
    return select([k for k in keys if k[0]!='b']),select([k for k in keys if k[0]=='b']),select(['c'])


def kernel(mat,rng):
    # Pivot on unit entries, favoring sparse equations. Unusable pivots
    # only cost coverage. Final products are checked again with Python ints.
    nr,nc = mat.shape
    cols = list(range(nc))
    rng.shuffle(cols)
    work = np.hstack((mat[:,cols],np.eye(nr,dtype=np.int64)))
    for _ in range(nr):
        a = work[:,:nc]
        candidates = np.abs(a)==1
        if not candidates.any():
            break
        degree = np.count_nonzero(a,axis=0)
        degree[~candidates.any(axis=0)] = nr+1
        j = int(np.argmin(degree))
        which = np.flatnonzero(candidates[:,j])
        costs = np.sum(abs(work[which]),axis=1)
        k = int(which[np.argmin(costs)])
        work[[k,-1]] = work[[-1,k]]
        pivot = work[-1]*work[-1,j]
        work = work[:-1]
        idx = np.flatnonzero(work[:,j])
        work[idx] -= work[idx,j,None]*pivot
        if idx.size and np.max(np.abs(work[idx]))>10**7:
            break
    return work[~np.any(work[:,:nc],axis=1),nc:]


def reduce(base,bits):
    # Integer combinations only. QR suggests subtractions but proves nothing.
    mat = base.copy()
    for _ in range(10):
        extended = np.hstack((mat,mat@bits))
        order = np.argsort((extended.astype(float)**2).sum(axis=1))
        mat = mat[order]
        r = np.linalg.qr(extended[order].T.astype(float),mode='r')
        changed = False
        for j in range(len(r)-2,-1,-1):
            if abs(r[j,j])<1e-8:
                continue
            q = np.rint(r[j,j+1:]/r[j,j])
            if np.max(abs(q))>10**5 or np.max(abs(mat[j]))>10**8:
                continue
            idx = np.flatnonzero(q)+j+1
            if len(idx):
                changed = True
                mult = q[idx-j-1]
                mat[idx] -= mult.astype(np.int64)[:,None]*mat[j]
                r[:j+1,idx] -= r[:j+1,j,None]*mult
        if not changed:
            break
    return mat


def candidate(v,b,c):
    if not len(v):
        return None
    diff = v@b
    lo = ((v@c).ravel()+np.minimum(0,diff).sum(axis=1))%82
    hi = lo+abs(diff).sum(axis=1)
    ok = np.flatnonzero((lo>0)&(hi<82))
    if len(ok):
        return v[ok[np.argmin(np.sum(abs(v[ok]),axis=1))]]


def search(m,rows,rng):
    a,b,c = matrices(m,rows)
    for i in range(10):
        basis = kernel(a,rng)
        if not len(basis):
            continue
        assert not np.any(basis@a)
        sm = reduce(basis,b)
        assert not np.any(sm@a)
        best = candidate(sm,b,c)
        if best is None and len(sm)>1:
            s,t = np.triu_indices(len(sm),1)
            for sign in (-1,1):
                best = candidate(sm[s]+sign*sm[t],b,c)
                if best is not None:
                    break
        if best is not None:
            return [(row,int(x)) for row,x in zip(rows,best) if x]
    return []


def direct(m,path,interval):
    for deck in heads():
        def val(e):
            i,c = e
            return [x for x in deck if x!=m[i][c-1]].index(m[i][c])
        v = sum(k*(val(a)-val(b)) for (a,b),k in path)
        assert interval[0]<=v<=interval[1] and v%82


def main():
    t0 = time.monotonic()
    rng = random.Random(726)
    m = eye()
    out = {}
    seen = {}
    for name,g,pairs in premises():
        if g not in ('H','HR'):
            continue
        hits = []
        first = {}
        for d in range(19,-1,-1):
            rows = tuple(sorted(other_rows(pairs,d)))
            if rows not in seen:
                seen[rows] = search(m,rows,rng)
            path = seen[rows]
            if path:
                bound = verify(m,pairs,d,path,limit=max(abs(z) for _,z in path))
                direct(m,path,bound)
                hits.append(d)
                if not first:
                    first = {'d':d,'path':path,'interval':bound}
            print(name,g,d,len(path),round(time.monotonic()-t0,2),flush=True)
        out[name+g] = dict(best=first,hits=hits)
    dump('kernel.json',{'results':out,'unique':len(seen),'seconds':round(time.monotonic()-t0,3)})


if __name__=='__main__':
    main()
