"""Measure necessary erasures and exhaust an independent edit per source half."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from time import monotonic
import json
from screen import A, B, MODES, OUT, inputs, pattern, tags, pairs, placements
from blocks import physical

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ_'


def erasures(p,q):
    # Every unequal predicate is a conflict edge. Either drop v, or
    # retain v and drop every neighbor.
    adj = [0]*len(p)
    for i,j in pairs(p)^pairs(q):
        adj[i] |= 1<<j
        adj[j] |= 1<<i

    @lru_cache(None)
    def cover(mask):
        candidates = [(bin(a&mask).count('1'),i) for i,a in enumerate(adj) if a&mask and mask>>i&1]
        if not candidates:
            return 0
        degree,i = max(candidates)
        rest = mask^(1<<i)
        return min(1+cover(rest),degree+cover(rest&~adj[i]))
    return cover((1<<len(p))-1)


def distance(p,q):
    # Weighted matching by subset recursion, dropping expired columns.
    rows = defaultdict(Counter)
    for x,y in zip(p,pattern(q)):
        rows[x][y] += 1
    matrix = sorted(rows.values(),key=len)
    active = [0]*(len(matrix)+1)
    for i in reversed(range(len(matrix))):
        active[i] = active[i+1] | sum(1<<j for j in matrix[i])

    @lru_cache(None)
    def retain(i,used):
        if i==len(matrix):
            return 0
        vals = [retain(i+1,used&active[i+1])]
        for j,w in matrix[i].items():
            if not used>>j&1:
                vals.append(w+retain(i+1,(used|1<<j)&active[i+1]))
        return max(vals)
    return len(p)-retain(0,0)


def edits(t,alphabet=ALPHABET):
    pool = {t}
    for i in range(len(t)+1):
        pool.update(t[:i]+x+t[i:] for x in alphabet)
        if i<len(t):
            pool.add(t[:i]+t[i+1:])
            pool.update(t[:i]+x+t[i+1:] for x in alphabet)
    return sorted(pool)


def construct(a,b,mode):
    track = Counter()
    result = []
    for word in (a,b):
        if mode=='restart':
            track.clear()
        for x in word:
            result.append((x,track[x]%2 if mode!='plain' else 0))
            track[x]+=1
    return result


def group(seq,mode):
    data = defaultdict(lambda:defaultdict(list))
    for t in seq:
        v = construct(t,'',mode)
        # Compare an independent pair definition using letter counts in slices.
        assert pairs(v)=={(i,j) for i,j in pairs(t) if mode=='plain' or t[i:j].count(t[i])%2==0}
        data[len(t)][pattern(v)].append(t)
    return data


def candidates(left,right,mode,v,seam):
    total = retained = 0
    hits = []
    for i,ls in left.items():
        b = seam or 1+i
        for j,rs in right.items():
            if b-i<1 or b+j>len(v):
                continue
            total += sum(map(len,ls.values()))*sum(map(len,rs.values()))
            x,y = v[b-i:b],v[b:b+j]
            def local(pool,w):
                key = pattern(w)
                test = pairs(w)
                assert [z for z in pool if pairs(z)==test] == ([key] if key in pool else [])
                return pool.get(key,())
            for a,c in product(local(ls,x),local(rs,y)):
                retained+=1
                t = construct(a,c,mode)
                bound = sum(k in t[:i] for k in t[i:])
                assert (pattern(t)==pattern(x+y)) == (pairs(t)==pairs(x+y))
                if bound>=4 and pattern(t)==pattern(x+y):
                    hits.append((a,c,b))
    return total,retained,sorted(hits)


def checks():
    for m in MODES:
        p = pattern(tags(A,m))
        n = 0
        for i in range(31):
            for j in set(p)|{83}:
                w = list(p)
                w[i] = j
                if pattern(w)!=p:
                    assert erasures(p,w)==distance(p,w)==1
                    n+=1
        assert n>0
        a,b = A+'_',B[:-1]
        v = [66]+list(pattern(construct(a,b,m)))
        # Retain deletion and insertion variants in a small cross product.
        l = [A,a,A[1:],A.replace('H','X',1)]
        r = [B,b,'_'+B,'I'+B[1:]]
        for seam in (None,1+len(a)):
            hits = candidates(group(l,m),group(r,m),m,v,seam)[2]
            direct = []
            for u,w in product(l,r):
                k = seam or len(u)+1
                if k-len(u)<1 or k+len(w)>len(v):
                    continue
                z = construct(u,w,m)
                if pairs(z)==pairs(v[k-len(u):k+len(w)]) and sum(x in z[:len(u)] for x in z[len(u):])>=4:
                    direct.append((u,w,k))
            assert hits==sorted(direct) and (a,b,1+len(a)) in hits


def main():
    start = monotonic()
    checks()
    bodies,seams = physical()
    assert (bodies,seams)==inputs()
    sites = placements(bodies,seams)
    result = {}
    for m in MODES:
        left,right = group(edits(A),m),group(edits(B),m)
        costs = []
        total,retained,hits = 0,0,[]
        for n,i in sites:
            v = bodies[n]
            p,q = pattern(tags(A,m)),v[i:i+31]
            d = erasures(p,q)
            assert d==distance(p,q)
            costs.append([n,i,d])
            size,count,passed = candidates(left,right,m,v,None if i==1 else i+13)
            total += size
            retained += count
            hits.extend((n,*x) for x in passed)
        # The five omitted seams lack more than one warning cell.
        assert all(len(bodies[n])-b<17 for n in bodies for b in seams[n] if (n,b-13) not in sites)
        result[m] = dict(costs=costs,total=total,retained=retained,hits=hits)
        print(m,total,retained,len(hits),Counter(d for _,_,d in costs),flush=True)
    result['seconds'] = monotonic()-start
    result['edits'] = [len(edits(t)) for t in (A,B)]
    print(result['seconds'],result['edits'])
    (OUT/'errors.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
