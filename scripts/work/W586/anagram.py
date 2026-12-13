"""Count pooled spelling possibilities with exact flag parity."""
from collections import Counter,defaultdict
from itertools import permutations
from time import perf_counter
from math import factorial,prod
import json
from list_test import NOUNS,MODES,ORDERS,OUT,data,lines,plant
from replay import raw,spell


def menu(p):
    for m in MODES:
        for i,o in enumerate(ORDERS):
            parts = lines(NOUNS,m,o)
            t = ''.join(v[:-len(NOUNS[k])]+'?'*len(NOUNS[k]) for k,v in zip(o,parts))
            for j,x in enumerate(p):
                for a in range(1,len(x)-len(t)+1):
                    yield (m,i,0,j,a),t,x[a:a+len(t)]
            for j in range(6):
                for a in range(1,14):
                    yield (m,i,1,j,a),t,b''.join(p[j+l][a:a+len(v)] for l,v in enumerate(parts))


def project(t,x):
    seen = {}
    counts = Counter(x)
    for k,v in zip(t,x):
        if k!='?' and (seen.setdefault(v,k)!=k or k.isdigit() and counts[v]>1):
            return
    ids = {}
    conditions = []
    for i,k in enumerate(t):
        if k=='?':
            v = x[i]
            name = seen.get(v)
            if name is None and counts[v]>1:
                name = ids.setdefault(v,len(ids))
            conditions.append((t[i-1],name))
    return tuple(conditions)


def crosscheck(t,x):
    # independent occurrence classes
    where = defaultdict(list)
    for c,v in zip(t,x):
        where[v].append(c)
    for row in where.values():
        fixed = set(row)-{'?'}
        if len(fixed)>1 or len(row)>1 and any(z.isdigit() for z in fixed):
            return False
    return True


def census(p):
    total = Counter()
    freq = Counter()
    locations = {}
    for key,t,x in menu(p):
        cond = project(t,x)
        assert (cond is not None)==crosscheck(t,x)
        if cond is None:
            continue
        total[(key[0],key[2])]+=1
        freq[cond]+=1
        locations.setdefault(cond,key)
    return total,freq,locations

from functools import lru_cache
from itertools import product,combinations

POOL = Counter(''.join(NOUNS))
TOTAL = factorial(16)//prod(factorial(n) for n in POOL.values())


def count(seq,bag=POOL):
    # Assign all linked cells to raw letters. Sum over anonymous singletons
    # after checking parity for the letters with multiplicity > 1.
    many = sorted(c for c,n in bag.items() if n>1)
    groups = sorted({c for _,c in seq if isinstance(c,int)})
    ans = 0
    for choices in product(many,repeat=len(groups)):
        lut = dict(zip(groups,choices))
        assigned = [lut.get(c,c) for _,c in seq]
        remaining = bag-Counter(assigned)
        if sum(remaining.values())!=assigned.count(None):
            continue
        fixed = [i for i,c in enumerate(assigned) if c and c in many]
        if not fixed:
            ans += factorial(assigned.count(None))//prod(factorial(v) for v in remaining.values())
            continue
        # The flag at a constrained cell depends only on the consecutive
        # same-letter suffix before it. Branch on those free positions only.
        free = set()
        for i in fixed:
            j = i
            while seq[j][0]=='?':
                j -= 1
                if assigned[j] is None:
                    free.add(j)
                elif assigned[j]!=assigned[i]:
                    break
        todo = sorted(free)
        pool = {c:remaining[c] for c in many}
        pool['*'] = sum(remaining.values())-sum(pool.values())
        def recurse(k):
            if k<len(todo):
                j = todo[k]
                val = 0
                for c in pool:
                    if pool[c]:
                        mul = pool[c] if c=='*' else 1
                        assigned[j]=c
                        pool[c]-=1
                        val += mul*recurse(k+1)
                        pool[c]+=1
                        assigned[j]=None
                return val
            flags = {}
            for i in fixed:
                j = i
                while seq[j][0]=='?' and assigned[j-1]==assigned[i]:
                    j -= 1
                flag = (i-j+(seq[j][0]==assigned[i]))%2
                tag = seq[i][1]
                if (isinstance(tag,str) and flag) or flags.setdefault(tag,flag)!=flag:
                    return 0
            return factorial(sum(pool.values()))//prod(factorial(pool[c]) for c in many)
        ans += recurse(0)
    return ans


def dp(seq,bag=POOL):
    # Independent left-to-right automaton. Reserve named singleton letters
    # in advance. Unnamed singleton choices count by factorial at the end.
    res = bag.copy()
    multi = tuple(c for c in res if res[c]>1)
    for _,v in seq:
        if isinstance(v,str) and v not in multi:
            res[v]-=1
            if res[v]<0:
                return 0
    wild = sum(res[c] for c in res if c not in multi)
    @lru_cache(None)
    def walk(i,last,remain,unused,bound):
        if i==len(seq):
            return int(not any(remain) and not unused)
        before,tag = seq[i]
        if before!='?':
            last = before
        if isinstance(tag,str) and tag not in multi:
            return walk(i+1,tag,remain,unused,bound)
        ways = walk(i+1,'*',remain,unused-1,bound) if unused and tag is None else 0
        for j,c in enumerate(multi):
            if not remain[j]:
                continue
            emitted = c.lower() if last==c else c
            b = bound
            if isinstance(tag,str) and tag!=emitted:
                continue
            if isinstance(tag,int):
                if tag==len(b):
                    b += (emitted,)
                elif b[tag]!=emitted:
                    continue
            r = list(remain)
            r[j]-=1
            ways += walk(i+1,emitted,tuple(r),unused,b)
        return ways
    val = walk(0,'',tuple(res[c] for c in multi),wild,())*factorial(wild)
    walk.cache_clear()
    return val


def tiny():
    from list_test import rng
    for i in range(60):
        g = rng('tiny',i)
        s = 'EENDDEN'
        seq = tuple(('E' if k in [0,4] else '?',g.choice([None,None,None,'N','E',0])) for k in range(len(s)))
        brute = 0
        for w in set(permutations(s)):
            seen = set()
            ok = True
            for (prev,tag),c in zip(seq,w):
                if prev!='?':
                    last = prev
                last = c if c!=last else c.lower()
                if tag==0:
                    seen.add(last)
                elif tag and tag!=last:
                    ok = False
            brute += ok and len(seen)<=1
        assert count(seq,Counter(s))==dp(seq,Counter(s))==brute
    impossible = (('#','N'),)*3+(('?',None),)*13
    assert count(impossible)==dp(impossible)==0


def main():
    start = perf_counter()
    tiny()
    p,_ = data()
    assert p==raw()
    for i in range(24):
        q,_,key = plant(p,i)
        m,o,d,j,a = key
        parts = lines(NOUNS,m,ORDERS[o])
        t = ''.join(v[:-len(NOUNS[k])]+'?'*len(NOUNS[k]) for k,v in zip(ORDERS[o],parts))
        x = b''.join(q[j+l][a:a+len(v)] for l,v in enumerate(parts if d else [t]))
        seq = project(t,x)
        assert seq and count(seq)==dp(seq)>0
    total,freq,locations = census(p)
    print(total,len(freq),flush=True)
    records = []
    summary = defaultdict(Counter)
    for seq,n in freq.items():
        a,b = count(seq),dp(seq)
        assert a==b,(a,b,seq)
        m,o,d,j,s = locations[seq]
        stats = summary[str((m,d))]
        stats['rows']+=n
        stats['possible']+=n*(a>0)
        stats['completions']+=n*a
        records.append([locations[seq],n,a])
    print(summary,flush=True)
    (OUT/'anagram.json').write_text(json.dumps(dict(total=TOTAL,summary=summary,records=records,seconds=perf_counter()-start))+'\n')

if __name__=='__main__':
    main()
