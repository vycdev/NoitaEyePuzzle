"""Simultaneous necessary last-exchange test on anonymous repeat classes."""
from collections import Counter
import ctypes as C
from fractions import Fraction
from itertools import combinations, permutations
import json
import math
import subprocess
import numpy as np
from local825 import TMP, OUT, HERE
from data815 import L, CELLS, model, physical, EDGES
from packets import Case, book, insert, SEED
from screen import save
from distance825 import pools,samples
from masks import independent, word_rows, direct
from run import Timer
from search import cap


def build():
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-shared','-fPIC',
                    HERE/'last.cpp','-o',TMP/'last.so'],check=True)
    lib = C.CDLL(str(TMP/'last.so'))
    f = lib.compatibility
    f.argtypes = [C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_uint32,C.c_void_p,C.c_int]
    f.restype = None
    return f


def signature(words):
    return tuple(sum((x!=y)<<t for t,(x,y) in enumerate(zip(words[i],words[j])))
                 for i,j in EDGES)


def options(row):
    post = list(dict.fromkeys(row[6:]))
    other = sorted(set(row[:6])-set(post))
    other.append(min(set(range(83))-set(row)))
    variants = [(post,0)]
    for code,(i,j) in enumerate(combinations(range(len(post)),2),1):
        chart = post.copy()
        chart[i],chart[j] = post[j],post[i]
        variants.append((chart,code))
    for k in range(len(post)):
        for y in other:
            variants.append((post[:k]+[y]+post[k+1:],-k-1))
    seq = []
    for chart,code in variants:
        inv = {v:k for k,v in enumerate(chart)}
        seq.append([inv.get(x,~x) for x in row[:6]]+[code])
    return np.array(seq,np.int32),variants


def check_pair(x,y,mask,u,v):
    # Independent Python test of the revised pair correspondence.
    from charts import minimum
    (a,c),(b,d) = u,v
    last = mask&16
    if not last and c!=d:
        return False
    full = tuple(zip(a,b))
    if last and (x[5],y[5]) in full:
        return False
    cuts = [-1]+[i+1 for i in range(4) if (mask>>i)&1]+[5 if last else 6]
    for k,(l,r) in enumerate(zip(cuts,cuts[1:])):
        block = tuple(set(zip(x[l+1:r],y[l+1:r])))
        if minimum(block,full)>2*(len(cuts)-k-2):
            return False
    return True


def join(tables,order):
    """Bitset intersection, with pruning at each successive role."""
    a,b,c,d = order
    def pairs(i,j):
        return tables[i,j] if i<j else tables[j,i].T
    def bitset(mat):
        return [int.from_bytes(row,'little') for row in np.packbits(mat,axis=1,bitorder='little')]
    ac,ad,bc,bd,cd = [bitset(pairs(i,j)) for i,j in ((a,c),(a,d),(b,c),(b,d),(c,d))]
    for i,j in zip(*np.nonzero(pairs(a,b))):
        x,y = ac[i]&bc[j],ad[i]&bd[j]
        while x and y:
            k = (x&-x).bit_length()-1
            if (z:=y&cd[k]):
                return dict(zip(order,(int(i),int(j),k,(z&-z).bit_length()-1)))
            x &= x-1


def solve(rows,patterns,f,audit):
    choices = [options(r) for r in rows]
    assert len({len(v[0][0]) for _,v in choices})==1
    cache = {}
    for q,(i,j) in enumerate(EDGES):
        masks = {p[q] for p in patterns}
        a,v = choices[i]
        b,w = choices[j]
        dest = np.zeros((len(a),len(b)),np.uint32)
        f(a.ctypes.data,len(a),b.ctypes.data,len(b),sum(1<<z for z in masks),dest.ctypes.data,audit)
        for mask in masks:
            cache[i,j,mask] = ((dest>>mask)&1).astype(bool)
            if audit:
                # Cover arbitrary outside endpoints as well as chart identity.
                for s in range(0,len(v),17):
                    for t in range(0,len(w),19):
                        assert check_pair(rows[i],rows[j],mask,v[s],w[t])==cache[i,j,mask][s,t]
    survivors = set()
    separate = 0
    for p in patterns:
        edges = {(i,j):cache[i,j,mask] for (i,j),mask in zip(EDGES,p)}
        if not all(mat.any() for mat in edges.values()):
            continue
        separate += 1
        a = join(edges,(0,1,2,3))
        b = join(edges,(3,2,1,0))
        assert bool(a)==bool(b)
        if a:
            for z in (a,b):
                for (i,j),mask in zip(EDGES,p):
                    assert check_pair(rows[i],rows[j],mask,choices[i][1][z[i]],choices[j][1][z[j]])
            survivors.add(p)
    return survivors,separate,[len(a) for a,v in choices]


def count_types(b,roots,choices,patterns,passed):
    wt = b.wt
    count = Counter()
    masses = [Fraction() for _ in range(3)]
    groups = [set() for _ in masses]
    for i in roots.ids:
        pool = choices[i][2]
        ids = (i,)+pool.ids
        words = [b.lex.labels[j] for j in ids]
        # With the last letter different, the other change must be in the first four.
        ref = {j for j in b.all[5].ids if b.lex.labels[i][-1]!=b.lex.labels[j][-1] and
               sum(x!=y for x,y in zip(b.lex.labels[i][:-1],b.lex.labels[j][:-1]))==1}
        assert ref==set(pool.ids)
        pair = {(s,t):sum(1<<j for j in range(5) if a[j]!=c[j])
                for s,a in zip(ids,words) for t,c in zip(ids,words)}
        checks = [0.]*3
        total = pool.mass
        for x,y in permutations(pool.ids,2):
            subtotal = [0]*3
            den = total-wt[x]-wt[y]
            for z in pool.ids:
                if x==z or y==z:
                    continue
                q = (i,x,y,z)
                key = tuple(pair[q[r],q[s]] for r,s in EDGES)
                assert key==signature([b.lex.labels[o] for o in q])
                for m,ok in enumerate((True,key in patterns,key in passed)):
                    if ok:
                        count[m]+=1
                        subtotal[m]+=wt[z]
                        checks[m]+=wt[x]/total*wt[y]/(total-wt[x])*wt[z]/den
                        groups[m].add(key)
            assert subtotal[0]==den
            for m,sub in enumerate(subtotal):
                masses[m]+=Fraction(wt[i]*wt[x]*wt[y]*sub,
                                    roots.mass*total*(total-wt[x])*den)
        assert abs(checks[0]-1)<1e-10
        if i==roots.ids[0]:
            direct_sum = [0.]*3
        for m,v in enumerate(checks):
            direct_sum[m]+=v*wt[i]/roots.mass
    assert masses[0]==1
    assert all(abs(q-float(p))<1e-10 for p,q in zip(masses,direct_sum))
    return dict(counts=[count[k] for k in range(3)],patterns=list(map(len,groups)),
                mass=[float(v) for v in masses],exact=[str(v) for v in masses])


def run():
    t = Timer()
    f = build()
    chk = Counter()
    tables = {lang:pools(book(lang))[:2] for lang in ('EN','FI')}
    for lang,act in CELLS:
        for i in range(25):
            case = Case(lang,act,i,f'{SEED}/joint')
            arm,segs,ds = next(samples(case,*tables[lang],False))
            assert arm==2
            tx = insert(case.base,segs)
            ct = physical(tx,case.key)
            assert model.encode(tx,case.key)==ct
            rows = word_rows(ct,5)
            p = signature([s[6:11] for s in segs])
            assert solve(rows,[p],f,i==0)[0]=={p}
            chk[lang+str(act)]+=1
    print(chk,t.end(),flush=True)
    rows = word_rows(L.EYES,5)
    opts = json.loads((OUT/'masks.json').read_text())['allowed5']
    pat = {p for p in independent(opts) if all(m.bit_count()==2 for m in p[:3])}
    assert len(pat)==102
    kept,separate,count = solve(rows,sorted(pat),f,True)
    print(len(kept),separate,count,t.end(),flush=True)
    freq = {lang:count_types(book(lang),*tables[lang],pat,kept) for lang in tables}
    save('joint',dict(controls=chk,patterns=len(pat),separate=separate,joint=len(kept),
         choices=count,dictionary=freq,timing=t.end()))
    print(freq,t.end())


if __name__=='__main__':
    cap()
    run()
