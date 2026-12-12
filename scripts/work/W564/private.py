"""Interval certificates for arbitrary private histories."""
from collections import deque
from functools import lru_cache
from itertools import product
from time import perf_counter
import json
from columns import BANKS, MODES, t

SETS = [list(range(27)),list(range(26))+[29],*BANKS]
ALL = (1<<83)-1


def bits(m):
    while m:
        u = m & -m
        yield u.bit_length()-1
        m -= u


def rot(m,k):
    k %= 83
    return ((m<<k)|(m>>(83-k)))&ALL


@lru_cache(maxsize=16384)
def neg(m):
    return sum(1<<(-i%83) for i in bits(m))


@lru_cache(maxsize=16384)
def add(m,n):
    if bin(m).count('1')+bin(n).count('1')>83:
        return ALL
    result = 0
    for j in bits(m):
        result |= rot(n,j)
    return result


def constraints(c,mode,a,b,d=(4,33)):
    eq = []
    for k in range(d[1],len(c)):
        terms = [(k,1)]
        rhs = c[k]
        for j,m,s in zip(d,(a,b),mode):
            if s=='P':
                terms.append((k-j,m))
            else:
                rhs -= m*c[k-j]
        eq.append((terms,rhs%83))
    return eq


def conflict(eq,bank,n):
    domains = [sum(1<<i for i in bank)]*n
    uses = [[] for _ in domains]
    for e,(terms,_) in enumerate(eq):
        for i,_ in terms:
            uses[i].append(e)
    todo = deque(range(len(eq)))
    while todo:
        e = todo.popleft()
        terms,rhs = eq[e]
        for i,m in terms:
            other = 1
            for j,s in terms:
                if i!=j:
                    other = add(other,domains[j] if s<0 else neg(domains[j]))
            mask = rot(other,rhs)
            new = domains[i] & (mask if m>0 else neg(mask))
            if not new:
                return True
            if new!=domains[i]:
                domains[i] = new
                todo.extend(z for z in uses[i] if z!=e)
    return False


def direct(c,mode,a,b,bank,lo,hi,d=(4,33)):
    # Tuple enumeration, no bit operations. Use every observed wire as known.
    dom = {i:set(bank) for i in range(lo,hi)}
    changed = True
    while changed:
        changed = False
        for i in range(hi-1,max(lo,d[1])-1,-1):
            j,k = i-d[0],i-d[1]
            if (mode[0]=='P' and j<lo) or (mode[1]=='P' and k<lo):
                continue
            u = dom[j] if mode[0]=='P' else [c[j]]
            v = dom[k] if mode[1]=='P' else [c[k]]
            supports = [set(),set(),set()]
            for x,y in product(u,v):
                p = (c[i]-a*x-b*y)%83
                if p in dom[i]:
                    supports[0].add(p)
                    supports[1].add(x)
                    supports[2].add(y)
            if not supports[0]:
                return True
            for pos,s,typ in zip((i,j,k),supports,'P'+mode):
                if typ=='P' and dom[pos]!=s:
                    dom[pos] = s
                    changed = True
    return False


def cuts(c,mode,a,b,bank,start,d=(4,33)):
    n = len(c)
    eq = constraints(c,mode,a,b,d)
    def test(lo,hi):
        sub = [(terms,y) for terms,y in eq if terms[0][0]<hi and terms[-1][0]>=lo]
        return conflict(sub,bank,n)
    out = []
    for back in [False,True]:
        lo,hi = start,n
        spans = []
        while test(lo,hi):
            l,r = lo,hi
            while l+1<r:
                mid = (l+r)//2
                if test(mid,hi) if back else not test(lo,mid):
                    l = mid
                else:
                    r = mid
            if back:
                spans.append([l,hi])
                hi = l
            else:
                spans.append([lo,r])
                lo = r
        out.append(spans)
    assert len(out[0])==len(out[1])
    for lo,hi in out[0]+out[1]:
        assert direct(c,mode,a,b,bank,lo,hi,d)
    if mode=='CC':
        expected = sum((c[i]-a*c[i-d[0]]-b*c[i-d[1]])%83 not in bank
                       for i in range(max(start,d[1]),n))
        assert len(out[0])==expected
    return out[0]


def check():
    tiny = [0,1,29]
    tally = [0,0,0]
    for case in range(256):
        rd = t.rng('Tiny',case)
        mode = MODES[case%4]
        a,b = list(product((-1,1),repeat=2))[case//4%4]
        c = [rd.randrange(83) for _ in range(6)]
        if case%2 == case//16%2:
            p = rd.choices(tiny,k=6)
            for i in range(3,6):
                c[i]=(p[i]+a*(p if mode[0]=='P' else c)[i-1]+b*(p if mode[1]=='P' else c)[i-3])%83
        eq = constraints(c,mode,a,b,(1,3))
        bad = conflict(eq,tiny,len(c))
        assert bad==direct(c,mode,a,b,tiny,0,6,(1,3))
        feasible = any(all(sum(p[i]*m for i,m in terms)%83==y for terms,y in eq)
                       for p in product(tiny,repeat=6))
        assert not bad or not feasible
        tally[0 if feasible else (1 if bad else 2)] += 1
    texts = list(t.base558.verse())
    for i in range(32):
        rd = t.rng('Private',i)
        mode = MODES[i%4]
        a,b = list(product((-1,1),repeat=2))[i//4%4]
        text = texts[i//16]
        pos = 0
        for n in t.base558.LENS:
            while True:
                p = text[pos:pos+n-1]
                pos += 1
                assert len(p)==n-1
                c = []
                hist = rd.choices(range(83),k=33)
                for k,v in enumerate(p):
                    for delay,sgn,typ in zip((4,33),(a,b),mode):
                        src = c if typ=='C' else p
                        v += sgn*(src[k-delay] if k>=delay else hist[k-delay])
                    c.append(v%83)
                if t.base558.legal(c):
                    break
            pos += n-2
            assert not conflict(constraints(c,mode,a,b),BANKS[0],len(c))
    return tally


def main():
    start = perf_counter()
    tally = check()
    print('tiny',tally,flush=True)
    data = {}
    x = t.base558.packet()[2]
    for mode in MODES:
        results = []
        for a,b in product((-1,1),repeat=2):
            rows = []
            for bank in SETS:
                rows.append([[cuts(c,mode,a,b,bank,k) for c in x] for k in [0,66]])
            results.append(rows)
            print(mode,a,b,[(sum(map(len,f)),sum(bool(v) for v in f),sum(map(len,g))) for f,g in rows],flush=True)
        data[mode] = results
    secs = perf_counter()-start
    print(secs)
    (t.DEST/'intervals.json').write_text(json.dumps(dict(metrics=data,tiny=tally,seconds=secs),separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
