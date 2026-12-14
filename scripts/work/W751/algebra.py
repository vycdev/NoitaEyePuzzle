"""A reduces rows first. B records dependencies while inserting columns."""
import numpy as np


def reduce_a(x):
    a = np.array(x, dtype=np.int16)
    piv = []
    for c in range(a.shape[1]):
        k = len(piv)
        opts = np.flatnonzero(a[k:,c])
        if not len(opts):
            continue
        j = k+opts[0]
        if j != k:
            a[[k,j]] = a[[j,k]]
        a[k] = (a[k]*a[k,c])%3
        v = a[:,c].copy()
        v[k] = 0
        a = (a-v[:,None]*a[k])%3
        piv.append(c)
        if len(piv)==len(a):
            break
    return a[:len(piv)].astype(np.uint8), piv


def kernel(x):
    r, piv = reduce_a(x)
    f = [j for j in range(x.shape[1]) if j not in piv]
    n = np.eye(x.shape[1],dtype=np.uint8)[f]
    n[:,piv] = (3-r[:,f].T)%3
    return n


def dependencies(y, skip=()):
    # Rightmost basis first. Each saved pair is (reduced column, combination).
    rows, cols = y.shape
    basis = {}
    relations = []
    for j in reversed(range(cols)):
        if j in skip:
            continue
        u = y[:,j].tolist()
        u += [int(j==i) for i in range(cols)]
        for i in reversed(range(rows)):
            if u[i]==0:
                continue
            if i not in basis:
                basis[i] = [(v*u[i])%3 for v in u]
                break
            u = [(a-u[i]*b)%3 for a,b in zip(u,basis[i])]
        else:
            relations.append(u[rows:])
    return np.array(relations,dtype=np.uint8).reshape(-1,cols)


def row_b(m):
    # Direct row-space normal form by list recursion on a leading nonzero.
    work = m.tolist()
    result = []
    for j in range(m.shape[1]):
        row = next((r for r in work if r[j]), None)
        if row is None:
            continue
        work.remove(row)
        lead = [(x*row[j])%3 for x in row]
        for group in (work,result):
            for i, r in enumerate(group):
                if r[j]:
                    group[i] = [(a-r[j]*b)%3 for a,b in zip(r,lead)]
        result.append(lead)
    return bytes(x for r in result for x in r)


def flag_a(t,n):
    if np.any((t.astype(np.int16) @ n.T)%3):
        return 0
    return 1+int(len(reduce_a(t)[1]) == t.shape[1]-len(n))


def flag_b(t,y):
    # Containment by stacking and equality by separate normal forms.
    a,b = row_b(t),row_b(y)
    if a==b:
        return 2
    if len(a)>=len(b):
        return 0
    return int(row_b(np.vstack((y,t)))==b)
