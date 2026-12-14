"""Full bit permutations with an unknown fixed XOR word."""
from itertools import permutations
from collections import Counter
import math
import hashlib
from pathlib import Path
import struct
import json
import subprocess
from time import perf_counter
from packet import load, rng
from binary import deg, odd, quotient, eliminant, solve, rem, factors, divisors, clock
from run import OUT,plant
from replay import reduce_column

EXE = Path('generated/work_W661/perm')


def columns(rows,w,kind):
    mat = []
    for j in range(w):
        bits = [''.join(format(x>>j&1,f'0{w}b') for x in t) for t in rows]
        if kind:
            col = reduce_column(bits,True)
        else:
            n = list(map(len,bits))
            a,b = next((i,k) for i in range(len(n)) for k in range(len(n)) if n[i]-n[k]==w)
            v = [int(s,2) for s in bits]
            col = []
            for i in range(len(v)):
                if i in (a,b):
                    continue
                z = ((v[i]^v[b])<<n[a])^((v[i]^v[b])<<n[b])^((v[a]^v[b])<<n[i])^((v[a]^v[b])<<n[b])
                col.append(quotient(z>>min(n),(1<<w)^1))
        mat.append(col)
    return list(zip(*mat))


def table(rows,w,kind):
    mat = columns(rows,w,kind)
    data = [str(w),str(len(mat)),str(kind)]
    for row in mat:
        for x in row:
            assert x.bit_length()<=31*64
            data.extend(str((x>>(64*i))&((1<<64)-1)) for i in range(32))
    raw = subprocess.check_output([str(EXE)],input=(' '.join(data)+'\n').encode())
    assert len(raw)==math.factorial(w)*2
    return raw


def serialize(rows,perm,mask=0):
    tab = {x:format(mask^sum((x>>k&1)<<j for j,k in enumerate(perm)),f'0{len(perm)}b')
           for x in set().union(*map(set,rows))}
    return [''.join(tab[x] for x in t) for t in rows]


def masked(bits,w,g):
    d = deg(g)
    def target(s,m,use_data):
        v = [rem((s<<len(b)) ^ (int(b,2) if use_data else 0) ^
                 int(format(m,f'0{w}b')*(len(b)//w),2),g) for b in bits]
        return sum((x^v[0])<<(d*j) for j,x in enumerate(v[1:]))
    v,_ = solve([target(1<<j,0,False) for j in range(d)]+
                [target(0,1<<j,False) for j in range(w)],target(0,0,True))
    if v is None:
        return None
    s,m = v&((1<<d)-1),v>>d
    ends = set()
    for b in bits:
        z = int(b,2)^int(format(m,f'0{w}b')*(len(b)//w),2)
        ends.add(clock(format(z,f'0{len(b)}b'),g,s))
    assert len(ends)==1
    return [s,m,ends.pop()]


def check(rows,w,synthetic):
    raw = table(rows,w,0)
    assert raw==table(rows,w,1)
    hist = Counter()
    seen = 0
    hits = []
    R = rng('replay',w)
    samples = set(R.sample(range(math.factorial(w)),min(64,math.factorial(w))))
    samples.update([0,math.factorial(w)-1])
    for i,(perm,(size,)) in enumerate(zip(permutations(range(w)),struct.iter_unpack('<H',raw))):
        hist[size-1]+=1
        if size>8 or i in samples:
            bits = serialize(rows,perm)
            r = reduce_column(bits)[2]
            assert deg(r)+1==size and r
            z = serialize(rows,perm,R.randrange(1<<w))
            h = eliminant([(len(b),int(b,2)) for b in z])
            assert h==r^(r<<w)
            seen += 1
            if size>8:
                for g in divisors(factors(r),8,32):
                    st = masked(bits,w,g)
                    if st is not None:
                        hits.append([perm,g,st])
    if synthetic:
        assert any(p==tuple(range(w)) and g==0x105 for p,g,s in hits)
    return dict(histogram=hist,checked=seen,hits=hits,sha256=hashlib.sha256(raw).hexdigest())


def main():
    start = perf_counter()
    out = {}
    for w in [4,5,6]:
        R = rng('permplant',w)
        s,t,bits = plant(R,0x105,[n*w for n in [8,17,12,16,19,23,11,15,20]])
        m = R.randrange(1,1<<w)
        rows = [[int(b[i:i+w],2)^m for i in range(0,len(b),w)] for b in bits]
        out['plant'+str(w)] = check(rows,w,True)
    _,bodies = load()
    for w in [7,8,9]:
        rows = [[x if w!=9 else (x//25)*64+(x//5%5)*8+x%5 for x in t[1:]] for t in bodies]
        out[str(w)] = check(rows,w,False)
        print(w,out[str(w)],perf_counter()-start,flush=True)
    out['seconds'] = perf_counter()-start
    (OUT/'orders.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
