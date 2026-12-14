"""Finite comparison of start orders as edge-scoring tables."""
import time
import numpy as np

from benchmark import D, D9, ID, MAPS, W, dump, inv
from symmetry import orbit


def table(deck):
    v=np.frombuffer(deck,'u1')
    counts=(v[None,:,None]==MAPS[:,v][:,None,:])
    for a in counts:
        np.fill_diagonal(a,False)
    return counts


def parts(bits):
    return np.stack([bits[:6].sum(axis=0),bits[6:].sum(axis=0)])


def sums(x,y):
    # Return sums over all ordered non-loop slot pairs. Under a random
    # permuted head, E[y²] totals equal x² totals by permutation.
    return dict(D=float(x[0]),F=float(x[1]),cross_twice=float(y),
                total=float(x.sum()+y),per_edge=float((x.sum()+y)/(83*82)))


def contrast(base,alt):
    diff=base-alt
    return sums((diff**2).sum(axis=(1,2)),2*(diff[0]*diff[1]).sum())


def uniform(base):
    expected=np.stack([orbit(mat,range(74)) for mat in base])
    out=2*(base*(base-expected)).sum(axis=(1,2))
    cross=2*(2*base[0]*base[1]-base[0]*expected[1]-base[1]*expected[0]).sum()
    return sums(out,cross)


def refinement(weight):
    color=[0]*74+list(range(1,10))
    sizes=[len(set(color))]
    while sizes[-1]<83:
        labels={}
        out=[]
        for i,row in enumerate(weight):
            signature=(color[i],tuple(sorted((color[j],int(w)) for j,w in enumerate(row) if w)))
            out.append(labels.setdefault(signature,len(labels)))
        if len(labels)==sizes[-1]:
            break
        sizes.append(len(labels))
        color=out
    return sizes,color


def aliases(weight,color):
    from itertools import permutations, product
    free=[[i for i,v in enumerate(color) if v==c] for c in sorted(set(color)) if color.count(c)>1]
    result=dict(slots=free,cards=[[D[i] for i in g] for g in free],candidates=0,accepted=0,per_map=0)
    for choices in product(*(permutations(g) for g in free)):
        p=list(ID)
        for g,v in zip(free,choices):
            for i,j in zip(g,v):
                p[i]=j
        assert p[74:]==list(ID[74:])
        tentative=np.array_equal(weight[np.ix_(p,p)],weight)
        label={D[i]:D[j] for i,j in enumerate(p)}
        joint=separate=True
        for b in ID:
            col=[label[v] for v in MAPS[:,b]]
            actual=list(MAPS[:,label[b]])
            # Only distinct endpoints are eligible in a sample.
            joint &= sorted(x for x in col if x!=label[b])==sorted(x for x in actual if x!=label[b])
            separate &= col==actual
        assert joint==tentative
        result['candidates']+=1
        result['accepted']+=int(joint)
        result['per_map']+=int(separate)
    return result


def tiny():
    from itertools import permutations
    # Check all terms for two symmetric weights, on a small freely permuted subset.
    base=parts(table(D))
    expected=np.stack([orbit(mat,range(5)) for mat in base])
    check=[]
    for p in permutations(range(5)):
        indices=list(p)+list(range(5,83))
        alt=base[:,indices,:][:,:,indices]
        check.append([*contrast(base,alt).values()])
    m=np.mean(check,axis=0)
    out=2*(base*(base-expected)).sum(axis=(1,2))
    cross=2*(2*base[0]*base[1]-base[0]*expected[1]-base[1]*expected[0]).sum()
    assert np.allclose(m,list(sums(out,cross).values()))
    return len(check)


def main():
    t=time.monotonic()
    direct=table(D)
    identity=table(ID)
    short=table(D9)
    assert np.array_equal(direct[:6],identity[:6])
    start=parts(direct)
    total=start.sum(axis=0)
    check=W[np.ix_(list(D),list(D))]
    np.fill_diagonal(check,0)
    assert np.array_equal(total,check)
    # Independent direct walk of powers on each label.
    for i,x in enumerate(D):
        for j,y in enumerate(D):
            if i==j:
                continue
            for z in (D,inv(D)):
                a,b=j,y
                for _ in range(3):
                    a,b=z[a],z[b]
                    assert (a==i)==(b==x)
    sizes,color=refinement(total)
    report=dict(D9_slots_changed_from_identity=sum(i!=x for i,x in enumerate(D9)),
                D9=contrast(start,parts(short)),identity=contrast(start,parts(identity)),
                uniform=uniform(start),colors=sizes,aliases=aliases(total,color),tiny=tiny(),
                first_66_site=D.index(66),seconds=round(time.monotonic()-t,3))
    print(report)
    dump('edges.json',report)


if __name__=='__main__':
    main()
