"""Common low-codimension projection of the output. See follow-up 6."""
from math import prod
from collections import Counter
import json
from time import perf_counter
from pathlib import Path
import subprocess
from itertools import combinations
from functools import reduce
from operator import xor
from binary import deg,solve,rem,gcd,odd,mul,quotient,divisors,factors,clock
from packet import load,menu,rng
from replay import step_bits
from run import OUT

EXE = Path('generated/work_W661/project')


def residual(eq):
    d,r = 0,0
    for a,c in eq:
        d = gcd(a,d)
        for b,v in eq:
            r = gcd(r,mul(a,v)^mul(b,c))
    return odd(quotient(r,d))


def solution(eq,g):
    d = deg(g)
    cols = [0]*d
    rhs = 0
    for i,(a,c) in enumerate(eq):
        rhs ^= rem(c,g)<<(d*i)
        for j in range(d):
            cols[j] |= rem(a<<j,g)<<(d*i)
    return solve(cols,rhs)[0]


def rank(v):
    span = {0}
    for x in v[1:]:
        span |= {z^x^v[0] for z in span}
    return deg(len(span))


def screen(bits,w,k,lo=8,hi=32):
    n = len(bits)-1
    inp = ' '.join([str(n),str(w),str(k),str(lo)]+bits)+'\n'
    s = subprocess.check_output([str(EXE)],input=inp.encode()).decode()
    hist = {}
    hits = []
    seen = set()
    tried = 0
    for line in s.splitlines():
        key,*data = line.split()
        a,*b = map(int,data)
        if key=='T':
            count = a
        elif key=='H':
            hist[a] = b[0]
        else:
            assert key=='C' and len(b)==k
            assert tuple(b) not in seen
            seen.add(tuple(b))
            eq = []
            for mask in b:
                x,y = 0,0
                for j,t in enumerate(bits[1:]):
                    if mask>>j&1:
                        x ^= (1<<len(t))^(1<<len(bits[0]))
                        y ^= int(t,2)^int(bits[0],2)
                eq.append((x,y))
            f = residual(eq)
            assert deg(f)==a
            if f:
                candidates = divisors(factors(f),lo,hi)
            else:
                candidates = range((1<<lo)+1,1<<(hi+1),2)
                if len(candidates)>1000000:
                    raise RuntimeError('zero residual beyond cap')
            for g in candidates:
                tried += 1
                u = solution(eq,g)
                if u is None:
                    continue
                ends = [clock(x,g,u) for x in bits]
                assert ends==[step_bits(x,g,u) for x in bits]
                d = rank(ends)
                assert d<=n-k
                for mask in b:
                    assert not reduce(xor,(v^ends[0] for j,v in enumerate(ends[1:]) if mask>>j&1))
                hits.append([b,g,u,ends,d])
    assert count==sum(hist.values())==prod(2**n-2**j for j in range(k))//prod(2**k-2**j for j in range(k))
    return dict(hist=hist,tried=tried,hits=hits)


def small():
    c = Counter()
    for i in range(12):
        R = rng('project-small',i)
        n,k = 5,3+i%2
        w = 1+i%3
        bits = [format(R.getrandbits(w*j),f'0{w*j}b') for j in [5,8,7,9,10,12]]
        a = screen(bits,w,k,1,6)
        c['spaces']+=sum(a['hist'].values())
        expected = set()
        for g in range(3,128,2):
            for u in range(1<<deg(g)):
                v = [step_bits(t,g,u) for t in bits]
                c['starts']+=1
                if rank(v)<=n-k:
                    expected.add(g)
        assert expected=={h[1] for h in a['hits']}
        c['moduli']+=len(expected)
    return c


def planted(w,k,rows):
    R = rng('project-plant',w)
    g = 0x105
    start,common = R.randrange(256),R.randrange(256)
    targets = [0]+[1<<i for i in range(8-k)]
    targets += [R.randrange(1<<(8-k)) for _ in range(9-len(targets))]
    bits = []
    for t,target in zip(rows,targets):
        n = len(t)*w
        z = format(R.getrandbits(n-8),f'0{n-8}b')
        check = step_bits(z+'0'*8,g,start)^target^common
        bits.append(z+format(check,'08b'))
    a = screen(bits,w,k)
    assert any(h[1]==g and h[-1]<=8-k for h in a['hits'])
    return a


if __name__=='__main__':
    start = perf_counter()
    out = {'tiny':small()}
    print(out,flush=True)
    _,rows = load()
    for k,w in [(5,7),(4,9)]:
        out['plant'+str(k)] = planted(w,k,rows)
        print(k,'plant pass',perf_counter()-start,flush=True)
    for name,bits in menu(rows):
        if name[0]=='B' or 'rank' in name:
            continue
        w = 9 if 'digits' in name else 7
        out[name] = {}
        for k in (5,4):
            a = screen(bits,w,k)
            out[name][k] = a
            print(name,k,a['hist'],a['tried'],len(a['hits']),perf_counter()-start,flush=True)
    out['seconds'] = perf_counter()-start
    (OUT/'project.json').write_text(json.dumps(out,indent=2)+'\n')
