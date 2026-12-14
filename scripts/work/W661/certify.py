"""Audit the all-degree bound without the solver's matrix, divisor or rank code."""
import json
from time import perf_counter
from pathlib import Path
from collections import Counter
from packet import load
from replay import step_bits

OUT = Path('results/work/W661')


def mod(x,p):
    while x.bit_length()>=p.bit_length():
        x ^= p<<(x.bit_length()-p.bit_length())
    return x


def mult(x,y):
    z = 0
    for bit in bin(y)[2:]:
        z = (z<<1)^(x if bit=='1' else 0)
    return z


def prime(g):
    d = g.bit_length()-1
    tests = set()
    a = d
    for p in range(2,d+1):
        if a%p==0:
            tests.add(d//p)
            while a%p==0:
                a //= p
    # Tabulate the Frobenius linear map, one byte at a time.
    tab = []
    x = 1
    for i in range(0,d,8):
        t = [0]
        for j in range(8):
            t += [a^x for a in t]
            x = mod(x<<2,g)
        tab.append(t)
    v = mod(2,g)
    for i in range(1,d+1):
        r = 0
        for t,b in zip(tab,v.to_bytes(len(tab),'little')):
            r ^= t[b]
        v = r
        if i in tests:
            a,b = g,v^2
            while b:
                a,b = b,mod(a,b)
            assert a==1
    assert v==mod(2,g)


def independent_matrix(rows):
    # Independent pivot: payload lengths 117 and 118, evaluate columns by Horner.
    low = min(map(len,rows))
    a,b = 7,6
    assert len(rows[a])==len(rows[b])+1
    mat = []
    for i in range(9):
        if i in (a,b):
            continue
        row = []
        for j in range(7):
            def field(k):
                u = 0
                for x in rows[k]:
                    u = (u<<1)+(x>>j&1)
                return u
            v = (field(i)^field(b))<<(len(rows[b])-low)
            for h in range(min(len(rows[b]),len(rows[i])),max(len(rows[b]),len(rows[i]))):
                v ^= (field(a)^field(b))<<(h-low)
            row.append(v)
        mat.append(row)
    def determinant(i,cols):
        if len(cols)==1:
            return mat[i][cols[0]]
        v = 0
        for j,c in enumerate(cols):
            v ^= mult(determinant(i+1,cols[:j]+cols[j+1:]),mat[i][c])
        return v
    v = determinant(0,list(range(7)))
    return v//(v&-v)


def direct(rows,w,g,dim):
    d = g.bit_length()-1
    # Nuisance column V=(X^w+1)S + offset is unrestricted. A unit gap
    # determines it uniquely from the differences. No explicit determinant.
    b,a = 3,1
    assert len(rows[a])==len(rows[b])+1
    def advance(x):
        return mod(x<<w,g)
    def undo(x):
        for _ in range(w):
            if x&1:
                x ^= g
            x >>= 1
        return x
    def column(j,h):
        panel = []
        for row in rows:
            x = 0
            for y in row:
                x = advance(x)^((y>>j&1)<<h)
            panel.append(x)
        delta = panel[a]^panel[b]
        vals = {len(rows[b]):0}
        x = 0
        for i in range(len(rows[b])+1,max(map(len,rows))+1):
            x = advance(x)^delta
            vals[i] = x
        x = 0
        for i in range(len(rows[b])-1,min(map(len,rows))-1,-1):
            x = undo(x^delta)
            vals[i] = x
        return sum((vals[len(t)]^v^panel[b])<<(i*d) for i,(t,v) in enumerate(zip(rows,panel)))
    r = min(d,w)
    axes = {}
    kernel = [0]
    for j in range(7):
        for h in range(r):
            v = column(j,h)
            mask = 1<<(j*r+h)
            while v:
                pivot = v&-v
                if pivot not in axes:
                    axes[pivot] = v,mask
                    break
                x,y = axes[pivot]
                v ^= x
                mask ^= y
            if not v:
                kernel += [z^mask for z in kernel]
    assert len(kernel)==1<<dim
    best = 0
    for z in kernel:
        words = {0}
        for j in range(7):
            u = (z>>(j*r))&((1<<r)-1)
            words |= {v^u for v in words}
        best = max(best,len(words).bit_length()-1)
    return best+w-r>=7


def audit(rows,w,rec,delta):
    fs = {int(p):m for p,m in rec['bound_factors'].items()}
    rebuilt = 1
    for p,m in fs.items():
        prime(p)
        for _ in range(m):
            rebuilt = mult(rebuilt,p)
    want = sum(1<<(w*j) for j in range(delta.bit_length()) if delta>>j&1)
    if w>=8:
        want = mult(want,3)
    if w==9:
        want = mult(want,9)
    assert want==rebuilt
    cases = {int(g):s for g,s in rec['tested'].items()}
    good = set()
    for g,(dim,ok) in cases.items():
        assert direct(rows,w,g,dim)==ok
        if not ok:
            continue
        good.add(g)
        cols,(s,m,t) = rec['hits'][str(g)]
        words = []
        for i in range(128):
            v = m
            for j,c in enumerate(cols):
                if i>>j&1:
                    v ^= c
            words.append(format(v,f'0{w}b'))
        assert len(set(words))==128
        assert all(step_bits(''.join(words[x] for x in row),g,s)==t for row in rows)
    # First rejected prefix on each branch suffices. Require all extensions
    # in nondecreasing prime order after every positive prefix.
    def walk(v,start):
        for p in sorted(fs):
            if p<start or not fs[p]:
                continue
            h = mult(v,p)
            assert h in cases
            if h in good:
                fs[p]-=1
                walk(h,p)
                fs[p]+=1
    walk(1,1)
    return dict(primes=len(fs),rank_checks=len(cases),positive=sorted(good))


if __name__=='__main__':
    start = perf_counter()
    _,bodies = load()
    rows = [t[1:] for t in bodies]
    rec = json.loads((OUT/'allwidth.json').read_text())
    delta = independent_matrix(rows)
    out = {}
    for w in [7,8,9]:
        out[str(w)] = audit(rows,w,rec[str(w)],delta)
        print(w,out[str(w)],perf_counter()-start,flush=True)
    out['seconds'] = perf_counter()-start
    (OUT/'certify.json').write_text(json.dumps(out,indent=2)+'\n')
