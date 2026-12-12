"""Exact N via inclusion-exclusion on bonds between equal occurrences."""
import hashlib
import itertools as it
import json
import random
import time
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from math import comb, prod

import echo as e

BANK = {''.join(s) for s in it.permutations('243')}


@lru_cache(None)
def total(counts):
    # Interleave blocks of a new symbol, subtracting glued equal neighbors.
    if not counts:
        return 1
    return sum(poly(counts))


@lru_cache(None)
def poly(counts):
    if not counts:
        return (1,)
    m = counts[-1]
    prev = poly(counts[:-1])
    out = [0]*(len(prev)+m)
    for k in range(1,m+1):
        glue = (-1)**(m-k)*comb(m-1,k-1)
        for i,v in enumerate(prev):
            out[i+k] += v*comb(i+k,k)*glue
    return tuple(out)


def pack(counts):
    return tuple(sorted(c for c in counts if c))


@lru_cache(None)
def finish(others, last):
    # Of all valid suffixes subtract precisely those starting with last.
    return total(pack(others+(last,))) - (finish(others,last-1) if last else 0)


@lru_cache(None)
def at(others,last,want,same,offset):
    """Count legal suffixes with a specified label at offset.
    last is remaining multiplicity of the preceding label, zero if same
    (in that case want counts that label). others excludes both.
    """
    if not want:
        return 0
    rest = pack(others+(last,))
    if offset==0:
        return 0 if same else finish(rest,want-1)
    n = 0 if same else at(rest,0,want-1,True,offset-1)
    for m,c in Counter(others).items():
        keep = list(rest)
        keep.remove(m)
        n += c*at(tuple(keep),m-1,want,False,offset-1)
    return n


def stats(line,targets,indices):
    last = line[1]
    counts = Counter(line[2:])
    den = finish(pack(v for k,v in counts.items() if k!=last),counts[last])
    nums = {}
    for t in targets:
        same = t==last
        other = pack(v for k,v in counts.items() if k not in (t,last))
        nums[t] = [at(other,0 if same else counts[last],counts[t],same,i-2)
                   for i in indices]
    return den,nums


def small():
    tested = 0
    for n in range(1,9):
        counts = {}
        for seq in it.product('abc',repeat=n):
            key = ''.join(sorted(seq))
            ctr = counts.setdefault(key,Counter())
            if seq[0]=='a' or any(a==b for a,b in zip(seq,seq[1:])):
                continue
            ctr['den'] += 1
            ctr.update(enumerate(seq))
        for key,ctr in counts.items():
            den,nums = stats('za'+key,'abcd',range(2,2+n))
            assert den==ctr['den']
            for t,arr in nums.items():
                assert arr==[ctr[i,t] for i in range(n)]
            tested += 1
    return tested


def law(probs):
    # First role needs literal 234, second cannot hit, free needs any
    # permutation. Two distinct right panels suffice (seven spare lefts).
    zero = prod(1-p for p,q in probs)
    two = 1-prod(1-q for p,q in probs)
    for i,(p,q) in enumerate(probs):
        two -= q*prod(1-u for j,(u,v) in enumerate(probs) if j!=i)
    return [zero,1-zero-two,two]


def direct(body,k):
    exits = [row[k] for row in body]
    n = sum(sorted(x)==list('234') for x in exits)
    return int(n>0)+int(n>1 and '234' in exits)


def main():
    start = time.perf_counter()
    toy = small()
    body = e.inputs()
    assert all(row[:2]==['231','010'] for row in body)
    assert [o for o in e.ORD if ''.join('231'[int(i)] for i in o)=='123']==['201']
    info = [stats(line,sorted(BANK),[4,5]) for line in body]
    probs = [[(Fraction(sum(x[j] for x in nums.values()),den),
               Fraction(nums['234'][j],den)) for den,nums in info] for j in (0,1)]
    raw = law(probs[1])
    cond = []
    for ps in probs:
        fixed = ps[:]
        fixed[3] = (1,1)
        cond.append(law(fixed))
    # W2 cannot emit 234 at both adjacent clocks.
    selected = [sum(probs[j][3][1]*cond[j][i] for j in (0,1)) for i in range(3)]
    selected[0] += 1-sum(selected)
    laws = dict(filtered=selected,unfiltered=raw,conditional=cond[1])
    for dist in laws.values():
        assert sum(dist)==1 and min(dist)>=0
    observed = json.loads((e.OUT/'echo.json').read_text())
    hist = {k:Counter() for k in laws}
    for case in range(999):
        sample,_ = e.packet(body,case)
        s = max([direct(sample,k) for k in (4,5) if sample[3][k]=='234']+[0])
        assert observed['draws'][case][0]==s
        hist['filtered'][s] += 1
        hist['unfiltered'][direct(sample,5)] += 1
        # Independently generate the stronger null. For other panels only
        # the two root cells are fixed. W2 has its full six-cell head.
        rng = random.Random(int.from_bytes(hashlib.sha256(f'W515|pin|{case}'.encode()).digest(),'big'))
        pin = []
        for i,line in enumerate(body):
            cut = 6 if i==3 else 2
            while True:
                tail = line[cut:]
                rng.shuffle(tail)
                whole = line[:cut]+tail
                if all(x!=y for x,y in zip(whole,whole[1:])):
                    pin.append(whole)
                    break
        score = direct(pin,5)
        assert score>=1 and score==e.independent_max(pin,e.CONV[0])
        hist['conditional'][score] += 1
    report = dict(small=toy,counts=info,simulated=hist,
                  exact={k:list(map(float,v)) for k,v in laws.items()},
                  seconds=time.perf_counter()-start)
    (e.OUT/'exact.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:v for k,v in report.items() if k!='counts'})


if __name__=='__main__':
    main()
