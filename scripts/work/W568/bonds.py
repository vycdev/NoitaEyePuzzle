"""Independent exact legal-completion check via signed equal-occurrence bonds."""
from collections import Counter
from functools import lru_cache
from fractions import Fraction
from itertools import permutations, product
from math import factorial, prod, comb
from time import perf_counter
import json
from exact import replay
from support import independent, verify
from screen import OUT, write


@lru_cache(None)
def cuts(lengths,doubles,triples):
    """Orders of indistinguishable rods of lengths 1,2,3 respecting every cut."""
    if not lengths:
        return int(not doubles and not triples)
    L = lengths[0]
    value = 0
    for t in range(min(triples,L//3)+1):
        for d in range(min(doubles,(L-3*t)//2)+1):
            blocks = L-2*t-d
            value += comb(blocks,t)*comb(blocks-t,d)*cuts(lengths[1:],doubles-d,triples-t)
    return value


@lru_cache(None)
def signed(freq):
    # m! times the signed polynomial of rod lengths, for m indistinct copies.
    # Joining j consecutive links contributes (-1)^j.
    a,b,c = freq
    dp = {(a,0,0):1}
    pair = {(2,0,0):1,(0,1,0):-2}
    triple = {(3,0,0):1,(1,1,0):-6,(0,0,1):6}
    for terms in [pair]*b+[triple]*c:
        new = Counter()
        for (u,v,w),n in dp.items():
            for (i,j,k),m in terms.items():
                new[u+i,v+j,w+k]+=n*m
        dp = new
    return [(v,w,n*factorial(u)*factorial(v)*factorial(w)) for (u,v,w),n in dp.items()]


@lru_cache(None)
def plain(freq,lengths):
    a,b,c = freq
    assert a+2*b+3*c==sum(lengths)
    total = sum(v*cuts(lengths,d,t) for d,t,v in signed(freq))
    value,rem = divmod(total,2**b*6**c)
    assert rem==0 and value>=0
    return value


def separate(word,free,pinned):
    wire = word.copy()
    for u in free:
        wire[u] = None
    bag = Counter(word[u] for u in free)
    for u,x in pinned.items():
        wire[u] = x
        bag[x] -= 1
        if bag[x]<0:
            return 0
    if any(x is not None and x==y for x,y in zip(wire,wire[1:])):
        return 0
    assert max(bag.values(),default=0)<=3
    runs = []
    i = 0
    while i<len(wire):
        if wire[i] is not None:
            i += 1
            continue
        j = i
        while j<len(wire) and wire[j] is None:
            j += 1
        runs.append((j-i,wire[i-1] if i else None,wire[j] if j<len(wire) else None))
        i = j

    def solve(gaps):
        # Drop a ban, then subtract the strings starting with the banned name.
        # This creates another ban on the smaller gap to prevent a doubled letter.
        for j,(n,left,right) in enumerate(gaps):
            if n==0:
                if left is not None and left==right:
                    return 0
                continue
            if not bag[left] and not bag[right]:
                continue
            if not bag[left]:
                left,right = right,left
            rest = gaps[:j]+gaps[j+1:]
            all_first = solve(rest+[(n,None,right)])
            bag[left]-=1
            bad = solve(rest+[(n-1,left,right)])
            bag[left]+=1
            return all_first-bad
        freq = Counter(bag.values())
        return plain((freq[1],freq[2],freq[3]),tuple(sorted(n for n,_,_ in gaps if n)))
    return solve(runs)


def small():
    tested = 0
    for w in [[1,1,2,2,3,3,3],[0,2,1,2,1,2,0],[1,1,1,0,0,0,2]]:
        for bits in product(range(2),repeat=len(w)):
            free = [i for i,b in enumerate(bits) if b]
            brute = 0
            for values in set(permutations(w[u] for u in free)):
                v = w.copy()
                for i,x in zip(free,values):
                    v[i] = x
                brute += all(a!=b for a,b in zip(v,v[1:]))
            assert separate(w,free,{})==brute
            tested += 1
    return tested


def main():
    start = perf_counter()
    toy = small()
    w,groups,_,free = independent()
    ref = json.loads((OUT/'population.json').read_text())
    support = json.loads((OUT/'support.json').read_text())
    laws = []
    checked = certs = 0
    for group,g in enumerate(groups):
        info = ref['groups'][group]
        clocks = sorted(set.intersection(*(set(free[i]) for i in g)))
        # Count indicator unions directly: for the first group at most two can overlap.
        totals = Counter()
        names = set.intersection(*(set(w[i][u] for u in free[i]) for i in g))
        assert len(info['raw'])==1+len(clocks)*len(names)+comb(len(clocks),2)*len(names)*(len(names)-1)
        seen = set()
        for sites,vals,expected in info['raw']:
            assert set(sites)<=set(clocks) and set(vals)<=names
            assert len(sites)==len(set(sites))==len(set(vals))==len(vals)
            pins = dict(zip(sites,vals))
            key = tuple(sorted(pins.items()))
            assert key not in seen
            seen.add(key)
            counts = [separate(w[i],free[i],pins) for i in g]
            assert counts==expected
            totals[len(sites)] += prod(counts)
            checked+=len(counts)
        exact = [totals[0]-totals[1]+totals[2],totals[1]-2*totals[2],totals[2]]
        assert exact[:len(names)+1]==info['paths']
        laws.append(exact)
        for cert in info['certs']+support['groups'][group]['witnesses']:
            verify(w,g,free,clocks,cert)
            certs += 1
    masses = Counter()
    for i,j in product(range(3),repeat=2):
        masses[i+j]+=laws[0][i]*laws[1][j]
    dist = replay(83,[4,2,8,3])
    passes = []
    for p,t in sorted(dist):
        if not any(i+j==t and i*j>0 and laws[0][i]*laws[1][j] for i,j in product(range(3),repeat=2)):
            continue
        first = Fraction(sum(n for (r,u),n in dist.items() if r==p and u>=t),
                         sum(n for (r,u),n in dist.items() if r==p))
        second = Fraction(sum(v for k,v in masses.items() if k>=t),sum(masses.values()))
        if max(first,second)*20<=1 and min(first,second)*40<=1:
            passes.append([p,t])
    assert passes==[[r['P'],r['T']] for r in ref['frontier'] if r['population_pass']]
    receipt = dict(toy=toy,checked=checked,certs=certs,passes=passes,
                   at_least_two=str(Fraction(masses[2]+masses[3],sum(masses.values()))),
                   seconds=perf_counter()-start)
    print(receipt)
    write('bonds',receipt)


if __name__=='__main__':
    main()
