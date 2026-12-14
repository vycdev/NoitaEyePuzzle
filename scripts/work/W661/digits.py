"""Full independent affine digit maps and shared nonlinear digit maps."""
from collections import Counter
import hashlib
from itertools import permutations,product
import json
from pathlib import Path
import struct
import subprocess
from time import perf_counter
from binary import deg,quotient,solve,rem,divisors,factors
from replay import reduce_column,step_bits
from packet import load,rng
from run import OUT
from orders import masked

EXE = Path('generated/work_W661/digits')
A = list(permutations(range(1,8),3))
B = list(permutations(range(1,8),4))
POS = list(permutations(range(3)))


def tables():
    ia,ib = ({v:i for i,v in enumerate(t)} for t in (A,B))
    def linear(c):
        return c[0]^c[1]==c[2]
    la = [ia[c] for c in A if linear(c)]
    lb = [ib[c] for c in B if linear(c)]
    tagged = []
    for c in B:
        if linear(c):
            continue
        def permute(p):
            return ib[tuple(sum(((x>>j)&1)<<i for i,j in enumerate(p)) for x in c)]
        for p,q in product(POS,repeat=2):
            tagged.append((ia[c[:3]],permute(p),permute(q)))
    assert (len(la),len(lb),len(tagged),len(set(tagged)))==(42,168,24192,24192)
    return la,lb,tagged


def columns(rows,f,j,route):
    if route==0:
        n = [len(t)*9 for t in rows]
        m = min(n)
        a,b = 1,3
        assert n[a]==n[b]+9
        v = [sum(1<<(9*h) for h,x in enumerate(reversed(t)) if x//(25,5,1)[f]%5==j)
             for t in rows]
        for i in range(len(n)):
            if i in (a,b):
                continue
            det = ((v[i]^v[b])<<n[a])^((v[i]^v[b])<<n[b])^((v[a]^v[b])<<n[i])^((v[a]^v[b])<<n[b])
            yield quotient(det>>m,513)
    else:
        bits = [''.join('000000001' if int(f'{x//25}{x//5%5}{x%5}'[f])==j else '000000000'
                        for x in t) for t in rows]
        zero,*rest = reduce_column(bits,True)
        assert zero==0 and len(rest)==7
        yield from rest


def encode(rows,pos,key):
    a,b,c = key
    lut = []
    for i in range(83):
        fields = [0]*3
        for z,code,k in zip((i//25,i//5%5,i%5),(A[a],B[b],B[c]),pos):
            fields[2-k] = ((0,)+code)[z]
        lut.append(''.join(format(t,'03b') for t in fields))
    return [''.join(lut[x] for x in t) for t in rows]


def args(rows,route,la,lb,tag):
    data = [route,len(A),len(B),len(tag)]
    for f in range(3):
        for j in range(1,4 if f==0 else 5):
            for x in columns(rows,f,j,route):
                assert x.bit_length()<1950
                data.extend((x>>(64*i))&((1<<64)-1) for i in range(32))
        for code in (A if f==0 else B):
            data.extend(code)
    data += [len(la),len(lb)]+la+lb
    for z in tag:
        data.extend(z)
    return (' '.join(map(str,data))+'\n').encode()


def evaluate(rows,la,lb,tag,tiny=False):
    data = [args(rows,i,la,lb,tag) for i in (1,0)]
    raw = subprocess.check_output([EXE],input=data[0])
    assert raw==subprocess.check_output([EXE],input=data[1])
    n = len(la)*len(lb)**2
    m = n+len(tag)
    assert len(raw)==12*m
    R = rng('digitspot',len(rows[0]))
    hist = [Counter(),Counter()]
    checked = 0
    hits = []
    for h,pos in enumerate(POS):
        spot = set(range(m)) if tiny else set(R.sample(range(n),16)+R.sample(range(n,m),16))
        for i,(size,) in enumerate(struct.iter_unpack('<H',raw[2*m*h:2*m*(h+1)])):
            hist[int(i>=n)][size-1]+=1
            if size>8 or i in spot or size==0:
                if i<n:
                    a,k = divmod(i,len(lb)**2)
                    b,c = divmod(k,len(lb))
                    key = (la[a],lb[b],lb[c])
                else:
                    key = tag[i-n]
                bits = encode(rows,pos,key)
                r = reduce_column(bits)[2]
                assert r and deg(r)+1==size
                checked += 1
                if size>8:
                    for g in divisors(factors(r),8,32):
                        st = masked(bits,9,g)
                        if st is not None:
                            hits.append([pos,key,g,st])
    return dict(hist=hist,checked=checked,hits=hits,sha256=hashlib.sha256(raw).hexdigest())


def controls(la,lb,tag):
    out = []
    for i,key in enumerate([(la[0],lb[1],lb[0]),tag[0]]):
        R = rng('digitplant',i)
        g,s,t = 0x105,117,43
        pos = POS[2+i]
        rows = []
        for n in [25,29,44,28,63,50,45,46,40]:
            row = [R.randrange(83) for _ in range(n-16)]+[0]*16
            def output(x):
                return step_bits(encode([x],pos,key)[0],g,s)
            y = output(row)
            cols = []
            for j in range(16):
                row[-1-j] = 1
                cols.append(output(row)^y)
                row[-1-j] = 0
            choice,_ = solve(cols,t^y)
            assert choice is not None
            for j in range(16):
                row[-1-j] = (choice>>j)&1
            assert output(row)==t
            rows.append(row)
        a = evaluate(rows,la[:2],lb[:2],tag[:8],True)
        assert any(z[:3]==[pos,key,g] for z in a['hits'])
        out.append(a)
    return out


if __name__=='__main__':
    start = perf_counter()
    la,lb,tag = tables()
    out = {'controls':controls(la,lb,tag)}
    print('both digit plants passed',perf_counter()-start,flush=True)
    _,rows = load()
    out['full'] = evaluate([t[1:] for t in rows],la,lb,tag)
    out['seconds'] = perf_counter()-start
    print(out['full']['hist'],out['seconds'])
    (OUT/'digits.json').write_text(json.dumps(out,indent=2)+'\n')
