"""Two-column projections. No compatible orders are sought or retained."""
from itertools import product, permutations
from time import perf_counter
import json
from trial import ABC, OUT, SIZES, read, book, encode
from replay import SHIFTS

PUNCT = ",.?!:;-'\""
SETS = [set(range(30)),{i for i,c in enumerate(ABC) if c.isalpha() or c==' '},
        {i for i,c in enumerate(ABC) if c.isalpha() or c in ' '+PUNCT}]
FLAGS = [[int(v not in allowed) for v in range(83)] for allowed in SETS]
PACK = [sum(x<<(11*i) for i,x in enumerate(vals)) for vals in zip(*FLAGS)]


def local(w,a,lens,inverse):
    # For every possible predecessor set and direction map the cells of
    # a single column. Verify against independent list-based enumeration.
    for mask in range(1<<w):
        if mask&(1<<a):
            continue
        prev = [j for j in range(w) if mask>>j&1]
        for direction in [1,-1]:
            links = []
            offset = 0
            for n in lens:
                q,r = divmod(n,w)
                h = q+(a<r)
                start = len(prev)*q+sum(j<r for j in prev)
                pairs = [(a+w*y,start+(y if direction==1 else h-y-1)) for y in range(h)]
                before = sum(len(range(j,n,w)) for j in prev)
                alt = list(zip(list(range(a,n,w))[::direction],range(before,before+h)))
                assert sorted(alt)==pairs
                links.extend((offset+j,offset+i) if inverse else (offset+i,offset+j) for i,j in pairs)
                offset += n
            yield links


def split(x):
    return [(x>>(11*i))&2047 for i in range(3)]


def project(rows,w,v,audit=True):
    lens = list(map(len,rows))
    flat = sum(rows,[])
    assert len(flat)<2048
    shifts = [SHIFTS[i%30] for n in lens for i in range(n)]
    # For the independent test store bit masks of forbidden shifts per wire rank.
    bad = [[sum(1<<x for x in set(SHIFTS) if (y-x)%83 not in allowed)
            for y in range(83)] for allowed in SETS]
    # Group first links by intermediate column.
    cols = [i%v for n in lens for i in range(n)]
    first = []
    for a in range(w):
        states = []
        for links in local(w,a,lens,True):
            parts = [[] for _ in range(v)]
            for j,i in links:
                parts[cols[j]].append((j,shifts[i]))
            states.append(parts)
        first.append(states)
    second = []
    for b in range(v):
        states = []
        for links in local(v,b,lens,False):
            states.append({j:flat[i] for j,i in links})
        second.append(states)
    # Condition on the state of one original column and relax each partner
    # separately. The three source sets retain separate minima throughout.
    A = [[[0]*3 for _ in states] for states in first]
    B = [[[0]*3 for _ in states] for states in second]
    loose = [0]*3
    checked = 0
    for a,states in enumerate(first):
        for b,other in enumerate(second):
            low = [[2048]*3 for _ in other]
            by_pair = [2048]*3
            for idx,parts in enumerate(states):
                entries = parts[b]
                best = [2048]*3
                for pos,data in enumerate(other):
                    totals = split(sum(PACK[(data[j]-s)%83] for j,s in entries))
                    if audit:
                        # Independent contribution as forbidden-shift tests.
                        check = [sum((fail[data[j]]>>s)&1 for j,s in entries) for fail in bad]
                        assert totals==check
                    checked += 1
                    for k in range(3):
                        if totals[k]<best[k]:
                            best[k] = totals[k]
                        if totals[k]<low[pos][k]:
                            low[pos][k] = totals[k]
                for k in range(3):
                    A[a][idx][k] += best[k]
                    by_pair[k] = min(by_pair[k],best[k])
            for k in range(3):
                loose[k] += by_pair[k]
                for pos,x in enumerate(low):
                    B[b][pos][k] += x[k]
    def bound(group):
        return [sum(min(t[k] for t in col) for col in group) for k in range(3)]
    p,q = bound(A),bound(B)
    assert all(x<=min(y,z) for x,y,z in zip(loose,p,q))
    return dict(checks=checked,pair=loose,first=p,second=q,lower=list(map(max,p,q)))


def tiny():
    cases = 0
    for w,v in [(2,3),(3,2),(3,3)]:
        rows = [[(n*8+i*31)%83 for i in range(n)] for n in [7,10,14,15]]
        result = project(rows,w,v)
        def orders(n):
            return list(product(permutations(range(n)),product([1,-1],repeat=n)))
        def reverse(xs,order,directions):
            plain = [None]*len(xs)
            start = 0
            for j in order:
                idx = list(range(j,len(xs),len(order)))[::directions[j]]
                for i in idx:
                    plain[i] = xs[start]
                    start += 1
            return plain
        for first,last in product(orders(w),orders(v)):
            ranks = [(x-SHIFTS[i])%83 for row in rows
                     for i,x in enumerate(reverse(reverse(row,*last),*first))]
            for k,allowed in enumerate(SETS):
                assert sum(x not in allowed for x in ranks)>=result['lower'][k]
            cases += 1
    return cases


def controls():
    tested = 0
    for lang in ['EN','FI']:
        stream = book(lang)
        for w,v,a in [(4,10,'BDLZ'),(10,4,'LZBZ')]:
            rows = []
            start = 0
            for n in SIZES:
                rows.append(encode(stream[start:start+n],a))
                start += n
            assert project(rows,w,v,False)['lower']==[0,0,0]
            tested += 1
    return tested


def main():
    start = perf_counter()
    out = dict(tiny=tiny(),controls=controls())
    print(out,flush=True)
    for w,v in [(4,10),(10,4)]:
        out[str(w)] = project(read()[2],w,v)
        print(w,out[str(w)],flush=True)
    out['seconds'] = perf_counter()-start
    print(out['seconds'])
    (OUT/'projection.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
