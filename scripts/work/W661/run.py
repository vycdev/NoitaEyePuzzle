"""From root run python3 -B scripts/work/W661/run.py."""
import json
from collections import Counter
from pathlib import Path
from time import perf_counter
from hashlib import sha256
from binary import deg, scan, clock, mul, divisors, factors, rem
from packet import rng,load,menu,alternative,shuffle
from replay import reduce_column, compatible, brute, step_bits

OUT = Path('results/work/W661')


def verify(bits,a,lo,hi):
    d,u,r,step = reduce_column(bits)
    assert a['h']==((r<<step)^r)
    assert not a['capped']
    if r and r.bit_length()<=17:
        # Enumerate residual divisors independently by trial division.
        candidates = [g for g in range((1<<lo)+1,min(1<<(hi+1),r+1),2)
                      if compatible(d,u,r,g)]
        assert set(candidates)==set(a['hits'])
    for g,(s,t,k) in a['hits'].items():
        assert compatible(d,u,r,g)
        assert all(step_bits(b,g,s)==t for b in bits)
    a.update(residual=r,step=step)
    return a


def plant(R,g,lens):
    d = deg(g)
    s,t = R.randrange(1,1<<d),R.randrange(1,1<<d)
    bits = []
    for n in lens:
        prefix = ''.join(str(R.randrange(2)) for _ in range(n-d))
        tail = t^step_bits(prefix+'0'*d,g,s)
        bits.append(prefix+format(tail,f'0{d}b'))
    return s,t,bits


def flip(bits,i,j):
    t = bits.copy()
    t[i] = t[i][:j]+str(1-int(t[i][j]))+t[i][j+1:]
    return t


def controls():
    counts = Counter()
    for f in range(1,1<<12,2):
        got = divisors(factors(f),0,11)
        assert got==[g for g in range(1,f+1,2) if rem(f,g)==0]
        counts['factor_tests']+=1
    for i in range(36):
        R = rng('tiny',i)
        g = [5,9,15,21,31,63][i%6]
        lens = [[6]*4,[7,9,13,15],[7,10,11,12],[6,9,15,18]][i//6%4]
        s,t,bits = plant(R,g,lens)
        for b in (bits,flip(bits,0,i%lens[0])):
            a = verify(b,scan(b,1,6),1,6)
            tab = brute(b,6)
            counts['tiny']+=1
            counts['tiny_states']+=sum(1<<(2*j-1) for j in range(1,7))
            assert set(tab)==set(a['hits'])
            for h,(v,w,ker) in a['hits'].items():
                vals = [v]
                for x in ker:
                    vals += [k^x for k in vals]
                assert {(k,step_bits(b[0],h,k)) for k in vals}==tab[h]
                counts['singular_hits']+=int(bool(ker))
            assert ((s,t) in tab.get(g,set()))==(b==bits)
    for i in range(50):
        R = rng('large',i)
        d = 8+i%25
        g = mul(5,(1<<(d-2))|1|(R.getrandbits(d-3)<<1))
        lens = [(85+v)*[7,9][i%2] for v in [0,6,9,13,21,27,34,41,53]]
        s,t,bits = plant(R,g,lens)
        a = verify(bits,scan(bits),8,32)
        assert g in a['hits'] and all(clock(b,g,s)==t for b in bits)
        counts['large']+=1
        counts['large_hits']+=len(a['hits'])
        j = i%9
        b = flip(bits,j,R.randrange(lens[j]))
        assert clock(b[j],g,s)!=t
        z = verify(b,scan(b),8,32)
        counts['changed_hits']+=len(z['hits'])
        counts['changed_original_modulus']+=int(g in z['hits'])
    # Explicitly exercise the zero-eliminant cap at small size.
    assert scan(['01']*3,1,6,4)['capped']
    return counts


def packet(rows,eye=False):
    found = {}
    seen = {}
    hist = Counter()
    for name,bits in menu(rows):
        if eye:
            assert list(alternative(rows,name))==bits
        key = tuple(bits)
        if key not in seen:
            seen[key] = verify(bits,scan(bits),8,32)
        a = seen[key]
        found[name] = a
        hist[deg(a['residual'])]+=1
    return dict(maximum=max((deg(g) for a in found.values() for g in a['hits']),default=0),
                unique=len(seen),candidates=sum(a['candidates'] for a in found.values()),
                residual_degrees=hist,arms=found if eye else None)


if __name__=='__main__':
    start = perf_counter()
    c = controls()
    print(c,flush=True)
    mid = perf_counter()
    c0,rows = load()
    eye = packet(rows,True)
    print(eye,flush=True)
    checkpoint = perf_counter()
    null = [packet(shuffle(rows,i)) for i in range(199)]
    p = (1+sum(a['maximum']>=eye['maximum'] for a in null))/200
    print(p,Counter(a['maximum'] for a in null))
    files = ['data/derived/messages.json','data/derived/trigrams.csv']
    out = dict(controls=c,hashes={f:sha256(Path(f).read_bytes()).hexdigest() for f in files},
               lengths=list(map(len,rows)),labels=sorted(set().union(*map(set,rows))),
               eye=eye,null=null,p=p,seconds=[mid-start,checkpoint-mid,perf_counter()-checkpoint])
    (OUT/'primary.json').write_text(json.dumps(out,indent=2)+'\n')
