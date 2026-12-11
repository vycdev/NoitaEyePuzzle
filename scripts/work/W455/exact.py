"""Count all colourings by clash locations without iterating over label vectors.

Panels 6,7,8 are E4,W4,E5. A, B, C denote the overlapping alignments
6->7, 6->8, 7->8. Numbers in blocks are zero-based class indices from scheme.
All structural assumptions are checked against the fixed interval graphs.
"""
import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import comb, perm, prod
from time import perf_counter

import screen as sc
import clashes

# Old classes (rows) vs later classes (columns). Only equalities between
# expired rows and new columns are variable in the compared pairs.
A6 = (range(10,20),range(37,43))
A7 = (range(30,40),range(57,63))
B6 = (range(10),range(30,36))
C7 = (range(27,30),range(55,56))
BC8 = (range(19,31),range(49,56))
BLOCKS = {6:[B6,A6],7:[C7,A7],8:[BC8]}


def multipliers(model,condition):
    _,nodes,steps,q = model
    if not condition:
        return [(83,1)]
    # Choose q names. Count surjections by excluding unused names.
    return [(m,(-1)**(q-m)*comb(q,m)*comb(83,q))
            for m in range(1+max(d for _,d in steps),q+1)]


def weights(panel,model,condition):
    _,nodes,steps,q = model
    query = {}
    ranges = []
    for rr,cc in BLOCKS[panel]:
        assert max(nodes[r][0] for r in rr)<=min(nodes[r][1] for r in rr)
        assert max(nodes[c][0] for c in cc)<=min(nodes[c][1] for c in cc)
        for c in cc:
            expired = {r for r in rr if nodes[r][1]<nodes[c][0]}
            # No intervening non-query node can consume an eligible name.
            assert all(i in cc for r in expired for i in range(c) if nodes[i][0]>nodes[r][1])
            query[c]=len(expired)
        ranges.append(range(len(cc)+1))
    if panel==8:
        ranges = [range(6),range(2),range(2)]
    out = Counter()
    for m,factor in multipliers(model,condition):
        base = factor*prod(m-active for j,(_,active) in enumerate(steps) if j not in query)
        for signature in product(*ranges):
            ways = base
            cursor = 0
            for rr,cc in BLOCKS[panel]:
                hits = 0
                for c in cc:
                    if c==cc.start or query[c]!=query[c-1]:
                        want = signature[cursor]
                        cursor+=1
                    if want:
                        # One SPECIFIC matching. Any choice of the same number
                        # of hit columns within a run has the same weight.
                        want-=1
                        hits+=1
                    else:
                        ways*=max(0,m-steps[c][1]-(query[c]-hits))
            out[signature]+=ways
    assert min(out.values())>=0
    return out


def right8():
    # 7 symmetric candidates for the first 5 columns. Later columns may
    # additionally hit the 4 and 1 newly expired classes respectively.
    for mask in product((False,True),repeat=5):
        used = iter(range(19,26))
        selected = {c:next(used) for c,hit in enumerate(mask,49) if hit}
        for u,v in product([-1,*range(19,30)],[-1,*range(19,31)]):
            if u in selected.values() or v in selected.values() or (u==v!=-1):
                continue
            yield selected|{54:u,55:v}, (sum(mask),int(u>=0),int(v>=0)),perm(7,sum(mask))


def right7():
    # For A, row 32 is double, the other nine are symmetric.
    for mask in product((False,True),repeat=6):
        for double in [-1]+[j for j,z in enumerate(mask) if z]:
            ordinary = iter([x for x in A7[0] if x!=32])
            chosen = {57+j:(32 if j==double else next(ordinary)) for j,z in enumerate(mask) if z}
            yield chosen,sum(mask),perm(9,sum(mask)-int(double!=-1))


def matrix(left,comparisons,right):
    # First score the all-miss left matching. Each left hit adds the
    # signed difference (score if hit minus score if miss).
    rr,cc = left
    changes = [[[0,0] for _ in cc] for _ in rr]
    base = early = 0
    for x,y,u,v,flag in comparisons:
        eq = (u==v or right.get(v)==u)
        cost = int((x==y)!=eq)
        base+=cost
        early+=cost*flag
        if x in rr and y in cc:
            entry = changes[x-rr.start][y-cc.start]
            entry[0]+=1-2*cost
            entry[1]+=flag*(1-2*cost)
    return base,early,tuple(sorted(tuple(map(tuple,row)) for row in changes))


@lru_cache(None)
def placements(rows):
    # Merge symmetric ordinary rows while choosing at most one hit per column.
    if not rows or not rows[0]:
        return {(0,0,0):1}
    shorter = tuple(row[1:] for row in rows)
    d = Counter(placements(tuple(sorted(shorter))))
    for row,n in Counter(rows).items():
        rest = list(shorter)
        rest.remove(row[1:])
        dx,dy = row[0]
        for (used,x,y),w in placements(tuple(sorted(rest))).items():
            d[used+1,x+dx,y+dy]+=w*n
    return d


def score(left,comparisons,right):
    base,early,rows = matrix(left,comparisons,right)
    for (n,x,y),w in placements(rows).items():
        yield n,x+base,y+early,w


def polynomials(cmp):
    a,b,c = [z for _,_,z in cmp]
    a_dist = Counter()
    for selected,n7,k in right7():
        for n6,x,e,n in score(A6,a,selected):
            assert e==0
            a_dist[n6,n7,x]+=n*k
    bc_dist = Counter()
    for selected,sig,k in right8():
        for n7,z,ec,w in score(C7,c,selected):
            assert ec==0
            for n6,y,e,n in score(B6,b,selected):
                bc_dist[n6,n7,sig,y,z,e]+=k*w*n
    # Matchings marginalized over scores must have the expected cardinalities.
    count_a = Counter()
    for (n6,n7,x),k in a_dist.items():
        count_a[n6,n7]+=k
    assert all(count_a[i,j]==comb(6,i)*perm(10,i)*comb(6,j)*perm(10,j)
               for i,j in product(range(7),repeat=2))
    count_bc = Counter()
    for (n6,n7,sig,y,z,e),k in bc_dist.items():
        count_bc[n6,n7,sig]+=k
    for i,j,a,b,c in product(range(7),range(2),range(6),range(2),range(2)):
        n8 = comb(5,a)*perm(7,a)*perm(11-a,b)*perm(12-a-b,c)
        assert count_bc[i,j,(a,b,c)]==comb(6,i)*perm(10,i)*perm(3,j)*n8
    return a_dist,bc_dist


def combine(mass,polys):
    a,bc = polys
    # Given B6 and C7 matching sizes, sum over all A matchings.
    partial = Counter()
    for (s,t,x),w in a.items():
        for i,j in product(range(7),range(2)):
            partial[i,j,x]+=mass[6][i,s]*mass[7][j,t]*w
    joint = Counter()
    for (i,j,sig,y,z,e),w in bc.items():
        for x in range(15):
            weight = partial[i,j,x]*w*mass[8][sig]
            if weight:
                joint[x,y,z,e]+=weight
    return joint


def chance(model,x,y,condition):
    # Direct one-event count. Once x expires, avoid its name until y.
    if x==y:
        return Fraction(1)
    _,nodes,steps,q = model
    if nodes[x][1]>=nodes[y][0]:
        return Fraction(0)
    avoid = [k for k in range(y) if nodes[k][0]>nodes[x][1]]
    assert all(nodes[k][1]>=nodes[y][0] for k in avoid)
    num = den = 0
    for m,w in multipliers(model,condition):
        den+=w*prod(m-d for _,d in steps)
        num+=w*prod(m-d-int(k in avoid) for k,(_,d) in enumerate(steps) if k!=y)
    return Fraction(num,den)


def verify(models,cmp,joint,condition):
    total = prod(clashes.sampler(steps,83,q if condition else None)[0]
                 for _,_,steps,q in models.values())
    assert total==sum(joint.values()) and min(joint.values())>0
    exact = [Fraction(sum(w*key[k] for key,w in joint.items()),total) for k in range(4)]
    check = [Fraction(0)]*4
    for k,(i,j,items) in enumerate(cmp):
        for x,y,u,v,early in items:
            p = chance(models[i],x,y,condition)
            q = chance(models[j],u,v,condition)
            rate = p+q-2*p*q
            check[k]+=rate
            check[3]+=early*rate
    assert check==exact,(check,exact)
    return dict(mass=str(total),means=list(map(float,exact)),support=len(joint))


def analyze(models,cmp,polys,condition):
    mass = {p:weights(p,m,condition) for p,m in models.items()}
    joint = combine(mass,polys)
    report = verify(models,cmp,joint,condition)
    for field in ['by_total','by_vector']:
        dist = Counter()
        for (x,y,z,e),w in joint.items():
            if (x+y+z==10 if field=='by_total' else (x,y,z)==(2,6,2)):
                dist[e]+=w
        n = sum(dist.values())
        p = Fraction(sum(w for e,w in dist.items() if e<=2),n)
        report[field] = dict(p=float(p),adjusted=min(1,float(4*p)),fraction=str(p),
                             probability=n/sum(joint.values()),counts={k:str(v) for k,v in sorted(dist.items())})
    return report


def main():
    start = perf_counter()
    v,layouts = sc.inputs()
    panels = [[v[i,k] for k in range(sum(p==i for p,q in v))] for i in range(9)]
    models,observed,cmp = clashes.analyze(panels,layouts['original'])
    assert [(i,j) for i,j,items in cmp]==[(6,7),(6,8),(7,8)]
    assert [len(g['clashes']) for g in observed.values()]==[2,6,2]
    assert sum(len(g['early']) for g in observed.values())==2
    polys = polynomials(cmp)
    out = {}
    for key in ('uniform','distinct'):
        report = analyze(models,cmp,polys,key=='distinct')
        print(key,report['means'],[(report[f]['probability'],report[f]['p']) for f in ('by_total','by_vector')])
        out[key]=report
    sc.save('exact.json',out,start)


if __name__=='__main__':
    main()
