"""Exact background expectations under independent no-repeat multiset permutations."""
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product, permutations
import json
from math import comb, factorial
import time

import forks


@cache
def pieces(n):
    # Inclusion-exclusion over bonds of identical letters, scaled by n!.
    if not n:
        return [(0, 1)]
    return [(b, (-1)**(n-b)*comb(n-1,b-1)*(factorial(n)//factorial(b))) for b in range(1,n+1)]


@cache
def polynomial(ns):
    if not ns:
        return (1,), 1
    n = ns[-1]
    sub, div = polynomial(ns[:-1])
    out = [0]*(len(sub)+n)
    for k, v in enumerate(sub):
        for b, c in pieces(n):
            out[k+b] += v*c
    return tuple(out), div*factorial(n)


@cache
def count(ns):
    p, scale = polynomial(ns)
    total = sum(v*factorial(b) for b, v in enumerate(p))
    assert total % scale == 0
    return total//scale


@cache
def marked(ordinary, left, right, same):
    # A distinguished occurrence is a single special block. Exclude an
    # ordinary block ending with its first symbol just before it, and
    # one starting with its last symbol just after it. Use both constraints
    # when endpoints coincide, with distinct adjacent blocks.
    p, div = polynomial(ordinary)
    div *= factorial(left)*factorial(right)
    all_copies = terminal = 0
    for b, val in enumerate(p):
        if not val:
            continue
        for a, va in pieces(left):
            for d, vd in pieces(right):
                m = b+a+d
                z = a if same else d
                minus_one = factorial(m-1) if m else 0
                total = factorial(m+1)-(a+z)*factorial(m)+a*(z-int(same))*minus_one
                end = factorial(m)-a*minus_one
                all_copies += val*va*vd*total
                terminal += val*va*vd*end
    assert all_copies % div == terminal % div == 0
    return all_copies//div, (all_copies-terminal)//div


@cache
def frequency(ns, counts, pattern):
    # Distinct symbols in pattern are numbered by first appearance.
    remaining = list(ns)
    for i, n in enumerate(counts):
        if n < pattern.count(i):
            return 0, 0
        remaining.remove(n)
    delta = [n-pattern.count(i) for i, n in enumerate(counts)]
    last = pattern[-1]
    remaining.extend(x for i, x in enumerate(delta) if i not in (0,last) and x)
    return marked(tuple(sorted(remaining)), delta[0], delta[last] if last else 0, last==0)


def pair_counts(a, b, label_a, label_b):
    ca, cb = Counter(a), Counter(b)
    na, nb = tuple(sorted(ca.values())), tuple(sorted(cb.values()))
    den = count(na)*count(nb)
    # Group letters only when both multiplicities and tag roles coincide.
    types = Counter((ca[x], cb[x], int(x == label_a)+2*int(x == label_b)) for x in ca.keys()|cb.keys())
    words = {2: [(0,1)], 3: [(0,1,0), (0,1,2)]}
    ans = {}
    for k, shapes in words.items():
        total = either = other = 0
        for word in shapes:
            distinct = max(word)+1
            options = [[t for t in types if min(t[:2]) >= word.count(i)] for i in range(distinct)]
            for chosen in product(*options):
                left = types.copy()
                mult = 1
                for t in chosen:
                    mult *= left[t]
                    left[t] -= 1
                if mult == 0:
                    continue
                ac = tuple(x for x, y, tag in chosen)
                bc = tuple(y for x, y, tag in chosen)
                ri = frequency(na, ac, word)[1]
                rj = frequency(nb, bc, word)[1]
                total += mult*ri*rj
                # A continuation is a previous symbol or one unsampled symbol.
                nxt = [(i, t, 1) for i, t in enumerate(chosen) if i != word[-1]]
                nxt.extend((distinct, t, n) for t, n in left.items() if n and (t[2] or min(t[:2])))
                for z, (x, y, tag), copies in nxt:
                    pat = word+(z,)
                    fi = frequency(na, ac+(x,) if z == distinct else ac, pat)[0]
                    fj = frequency(nb, bc+(y,) if z == distinct else bc, pat)[0]
                    ways = mult*copies
                    total -= ways*fi*fj
                    if tag:
                        i_hit = ways*fi*(rj-fj)
                        j_hit = ways*fj*(ri-fi)
                        either += i_hit+j_hit
                        other += i_hit if tag == 2 else j_hit
        ans["forks"+str(k)] = total
        ans["either"+str(k)] = either
        ans["other"+str(k)] = other
    return den, ans


def admissible(seq):
    return all(i != j for i, j in zip(seq,seq[1:]))


def tiny():
    cases = [(0,1,2), (0,0,1,2), (0,1,2,1,2), (0,1,0,1,0,2),
             (0,1,0,1,2,3), (0,1,2,3,3,3,3), (2,1,0,1,2,0,3)]
    known = []
    nw = 0
    for case in cases:
        c = Counter(case)
        ns = tuple(sorted(c.values()))
        legal = [v for v in set(permutations(case)) if admissible(v)]
        assert count(ns) == len(legal)
        known.append(legal)
        for k in range(2,5):
            f, r = Counter(), Counter()
            for v in legal:
                f.update(v[j:j+k] for j in range(len(v)-k+1))
                r.update(v[j:j+k] for j in range(len(v)-k))
            for w in product(c, repeat=k):
                if admissible(w):
                    new = tuple(dict.fromkeys(w))
                    pat = tuple(new.index(x) for x in w)
                    assert frequency(ns,tuple(c[x] for x in new),pat) == (f[w],r[w])
                    nw += 1
    matched = 0
    for k, a in enumerate(cases):
        j = (k+2)%len(cases)
        ids = k%4, (k+1)%4
        den, expected = pair_counts(a, cases[j], *ids)
        tally = Counter()
        for u, v in product(known[k], known[j]):
            matched += 1
            for x, y, n in forks.diagonal(u,v):
                for t in ["2", "3"][:n-1]:
                    tally["forks"+t] += 1
                    tally["either"+t] += int(u[x] in ids)+int(v[y] in ids)
                    tally["other"+t] += int(u[x] == ids[1])+int(v[y] == ids[0])
        assert den == len(known[k])*len(known[j])
        assert tally == Counter(expected)
    return dict(words=nw, panel_pairs=matched, multisets=len(cases))


if __name__ == "__main__":
    start = time.perf_counter()
    out = dict(tiny=tiny())
    print(out, flush=True)
    total = Counter()
    w = forks.inputs()
    out["pairs"] = {}
    for i,j in forks.PAIRS:
        den, nums = pair_counts(w[i],w[j],forks.LABELS[i],forks.LABELS[j])
        out["pairs"][forks.IDS[i]+"-"+forks.IDS[j]] = dict(denominator=den,numerators=nums)
        total.update({key:Fraction(val,den) for key,val in nums.items()})
    total["long"] = total.pop("forks3")
    total["exactly2"] = total.pop("forks2")-total["long"]
    sim = json.loads((forks.OUT / "background.json").read_text())["columns"]
    out["means"] = {k:dict(exact=float(t),sim=sim[k]["mean"],
                           difference_se=(sim[k]["mean"]-float(t))/sim[k]["se"]) for k,t in total.items()}
    out["seconds"] = time.perf_counter()-start
    print(out["means"],out["seconds"])
    forks.write("expect.json",out)
