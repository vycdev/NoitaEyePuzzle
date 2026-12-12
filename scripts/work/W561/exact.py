"""Aggregate exact random-letter tails, avoiding any fit or retained chart."""
from itertools import combinations, islice
from math import comb, prod
import json
from time import perf_counter
import numpy as np
from replay import recover, edges, ROOT, ABC, code

# One of 28 neutral pairs. Partition remaining six into two unordered triples.
pairs = list(combinations(range(8),2))
tri = list(combinations(range(8),3))
splits = []
for p in pairs:
    rest = sorted(set(range(8))-set(p))
    for other in combinations(rest[1:],2):
        a = (rest[0],)+other
        b = tuple(sorted(set(rest)-set(a)))
        splits.append((pairs.index(p),tri.index(a),tri.index(b)))
assert len(set(splits)) == 280
pi,ta,tb = np.array(splits).T
ix,iy = np.array(pairs).T
tx,ty,tz = np.array([[pairs.index(e) for e in combinations(t,2)] for t in tri]).T


def moments(c, sizes):
    # c is upper triangular, contains only off-diagonal weights.
    n = sum(sizes)
    fall = lambda m,k: prod(m-j for j in range(k))
    p = sum(fall(m,2) for m in sizes)/fall(n,2)
    q = sum(fall(m,3) for m in sizes)/fall(n,3)
    r = (sum(fall(m,4) for m in sizes) +
         sum(fall(m,2)*fall(l,2) for i,m in enumerate(sizes)
             for j,l in enumerate(sizes) if i!=j))/fall(n,4)
    t = c.sum()
    sq = np.square(c).sum()
    incident = np.square((c+c.T).sum(axis=1)).sum()-2*sq
    disjoint = t*t-sq-incident
    return [float(p*t),float(sq*p+incident*q+disjoint*r-(p*t)**2)]


def score(m, classes):
    return int(m[classes[:,None]==classes[None,:]].sum())


def census(m1,m3,cls):
    n = len(cls)
    a,b = int(m1.sum()),int(m3.sum())
    diag1,diag3 = int(m1.trace()),int(m3.trace())
    h = np.triu(m1,1)*b-np.triu(m3,1)*a
    const = diag1*b-diag3*a
    hs = h+h.T
    deg = hs.sum(axis=0)
    full = score(h,cls)
    binary = score(h,cls==4)
    off = score(np.triu(m1,1),cls)*(b-diag3)-score(np.triu(m3,1),cls)*(a-diag1)
    target = np.array([full,binary,full-binary,off])
    den = a*b
    total,mu,m2 = 0,0.,0.
    high = np.zeros(4,dtype=np.int64)
    equal = high.copy()
    choices = combinations(range(n),8)
    while True:
        batch = list(islice(choices,4096))
        if not batch:
            break
        v = np.array(batch).T
        x,y = v[ix],v[iy]
        def terms(mat, degree, total_weight):
            z = mat[x,y]
            inside = z.sum(axis=0)
            consonants = total_weight-degree[v].sum(axis=0)+inside
            triple = z[tx]+z[ty]+z[tz]
            within = z[pi]+triple[ta]+triple[tb]
            return consonants+within, consonants+inside, within-inside
        f,bb,diff = terms(hs,deg,h.sum())
        if diag1 == 0:
            # off = f - diag3 * equal-class d1 weight
            u = np.triu(m1,1)
            near = terms(u+u.T,(u+u.T).sum(axis=0),u.sum())[0]
            restricted = f-diag3*near
        else:
            u = np.triu(m1,1)*(b-diag3)-np.triu(m3,1)*(a-diag1)
            restricted = terms(u+u.T,(u+u.T).sum(axis=0),u.sum())[0]
        for j,r in enumerate([f,bb,diff,restricted]):
            mult = f.size//r.size
            high[j] += mult*np.count_nonzero(r>=target[j])
            equal[j] += mult*np.count_nonzero(r==target[j])
        total += f.size
        value = (f+const)/den
        mu += value.sum()
        m2 += np.square(value).sum()
    assert total == comb(n,8)*280
    expected = moments(h/den,[3,3,2,n-8])
    expected[0] += const/den
    actual = [float(mu/total),float(m2/total-(mu/total)**2)]
    np.testing.assert_allclose(actual,expected,rtol=1e-10,atol=1e-14)
    return dict(total=total, inclusive=high.tolist(), ties=equal.tolist(),
                ratios=(high/total).tolist(), expected=expected, observed=actual,
                numerators=[full+const,binary+const,full-binary,off],
                denominators=[den,den,den,(a-diag1)*(b-diag3)])


def toy():
    g = np.random.default_rng(int.from_bytes(__import__("hashlib").sha256(b"W561|toy|0").digest(),"big"))
    m,l = [np.triu(g.integers(30,size=(10,10))) for _ in range(2)]
    color = np.array([1,1,1,2,2,2,3,3,4,4])
    v = census(m,l,color)
    def single(s):
        def calc(a,b,c):
            return score(a,c)*int(b.sum())-score(b,c)*int(a.sum())
        f = calc(m,l,s)
        b = calc(m,l,s==4)
        return np.array([f,b,f-b,calc(np.triu(m,1),np.triu(l,1),s)])
    vals = []
    for a in combinations(range(10),3):
        others = set(range(10)).difference(a)
        for b in combinations(others,3):
            for c in combinations(others.difference(b),2):
                vals.append(single(np.array([1 if i in a else 2 if i in b else 3 if i in c else 4
                                             for i in range(10)])))
    target = single(color)
    assert len(vals)==v["total"]*2
    for op,k in [(np.equal,"ties"),(np.greater_equal,"inclusive")]:
        assert np.array_equal(op(vals,target).sum(axis=0),2*np.array(v[k]))
    return v


if __name__ == "__main__":
    start = perf_counter()
    small = toy()
    print("Toy passed",small,flush=True)
    wires,triples = recover()
    graph = edges(triples)
    f = np.bincount(sum([w[1:] for w in wires],[]))
    ms = []
    for k in (0,2):
        z = np.zeros((29,29),dtype=np.int64)
        for x,y in graph[k]:
            i,j = sorted([x%29,y%29])
            z[i,j] += f[x]*f[y]
        ms.append(z)
    result = census(*ms,code(ABC))
    assert result["numerators"][0] == json.loads((ROOT/"screen.json").read_text())["eye"]["numerator"]
    rec = dict(toy=small,eye=result,seconds=perf_counter()-start)
    print(rec)
    (ROOT/"exact.json").write_text(json.dumps(rec,indent=2)+"\n")
