"""Count legal free strings with prescribed flanks using bond inclusion-exclusion."""
from collections import Counter, defaultdict
from functools import lru_cache
from math import comb, prod
import itertools as it
import json
from screen import OUT, inputs, WALL


def blocks(c, forbidden):
    # Glue consecutive occurrences in occurrence order. Then force an
    # inclusion-exclusion subset of forbidden ends and remove those blocks.
    if not c:
        yield 0, 1
        return
    for b in range(1,c+1):
        for f in range(min(forbidden,b)+1):
            yield b-f, (-1)**(c-b+f)*comb(c-1,b-1)*comb(forbidden,f)


@lru_cache(None)
def terms(count, left, right):
    poly = Counter()
    for i in range(count+1):
        for a,x in blocks(i,left):
            for b,y in blocks(count-i,right):
                poly[i,a,b] += x*y
    return [(i,a,b,z) for (i,a,b),z in poly.items() if z]


def counter(m,n):
    # State tracks tiles on left and free blocks on both sides.
    @lru_cache(120)
    def visit(types):
        if not types:
            return {(0,0,0):1}
        total = sum(t[0] for t in types)
        cur = defaultdict(int)
        for i,a,b,z in terms(*types[-1]):
            for (j,u,v), ways in visit(types[:-1]).items():
                if i+j <= m and total-i-j <= n:
                    cur[i+j,u+a,v+b] += ways*z*comb(u+a,a)*comb(v+b,b)
        return cur

    @lru_cache(None)
    def value(types):
        return sum(visit(types).values())

    def count(bag, prev, last, first):
        assert sum(bag.values()) == m+n
        # If both left endpoints are forbidden the same label, a single
        # fused block could cover both ends only on a monochrome interval.
        assert n and m and (prev != last or bag[prev] < m)
        types = [(c, int(k==prev)+int(k==last), int(k==first))
                 for k,c in bag.items() if c]
        return value(tuple(sorted(types,key=lambda t:(sum(t[1:]),t[0]))))
    return count


def controls():
    tested = 0
    for word in ("0011223","0011234","0123456","0001112","0122223"):
        m,n = 5,2
        words = set(it.permutations(map(int,word)))
        valid = [x for x in words if all(x[i]!=x[i+1] for i in (0,1,2,3,5))]
        count = counter(m,n)
        for a,b,c in it.product([0,1,2,9],repeat=3):
            assert count(Counter(map(int,word)),a,b,c) == sum(
                x[0]!=a and x[4]!=b and x[5]!=c for x in valid)
            tested += 1
    return tested


def offset(core,v):
    return core.index(v) if v in core else -1


def distribution(x,s):
    core = x[s:s+28]
    free = Counter(x[25:s]+x[s+28:])
    count = counter(s-26,len(x)-s-29)
    hist = Counter()
    for l,r in it.product(free,repeat=2):
        if l==core[0] or r==core[-1] or (l==r and free[l]<2):
            continue
        remaining = free-Counter([l,r])
        ways = count(remaining,x[24],l,r)
        assert ways >= 0
        hist[offset(core,l),offset(core,r)] += ways
    return hist


def edits(data,starts,alphabet,rows):
    groups = []
    cores = [data[p][s:s+28] for p,s in zip(WALL,starts)]
    for side in range(2):
        bins = []
        current = []
        for i,(p,s) in enumerate(zip(WALL,starts)):
            k = s+(-1 if not side else 28)
            x = data[p]
            current.append(offset(cores[i],x[k]))
            bucket = Counter()
            row = rows[4*side+i]
            assert row["index"]==k and row["frequency"]==cores[i].count(x[k])
            joint,legal,pairs = [],[],Counter()
            for v in alphabet:
                if v in (x[k-1],x[k+1]):
                    continue
                bucket[offset(cores[i],v)] += 1
                if v == x[k]:
                    continue
                legal.append(v)
                break_joint = False
                for j,q in enumerate(WALL):
                    if i==j:
                        continue
                    w = data[q][starts[j]+(-1 if not side else 28)]
                    relation = set(zip(cores[i],cores[j])) | {(v,w)}
                    ok = len(relation)==len(dict(relation))==len(dict((b,a) for a,b in relation))
                    pairs[q] += int(ok)
                    if not ok:
                        break_joint = True
                if not break_joint:
                    joint.append(v)
            assert legal==row["legal"] and joint==row["joint"] and pairs==row["pairs"]
            bins.append(bucket)
        distances = Counter()
        for o in set.intersection(*map(set,bins)):
            for bits in it.product([0,1],repeat=4):
                weights = [int(c==o) if not b else d[o]-int(c==o)
                           for c,d,b in zip(current,bins,bits)]
                distances[sum(bits)] += prod(weights)
        groups.append(dict(current=current, by_edits=distances, total=prod(sum(d.values()) for d in bins)))
    return groups


def law(tables, hits, mode):
    # Collapse the E4/W4 pair first. For graph matching, exclude each
    # E3/E5 collision with the pair and with each other.
    out = Counter()
    def feature(pair):
        return (int(pair[0] in hits),int(pair[1] in hits))
    def summarize(table):
        hist = Counter()
        for key,n in table.items():
            hist[feature(key)] += n
        return hist
    def add(a,b):
        return tuple(x+y for x,y in zip(a,b))
    def combine(t,u):
        h = Counter()
        for a,n in t.items():
            for b,m in u.items():
                h[add(a,b)] += n*m
        return h
    a,b,c,d = tables
    if mode=="N":
        return combine(combine(summarize(a),summarize(b)),combine(summarize(c),summarize(d)))
    for key in b.keys() & c.keys():
        weight = b[key]*c[key]
        if mode=="pair":
            rest = combine(summarize(a),summarize(d))
        else:
            rest = Counter()
            for x,n in a.items():
                if any(i==j for i,j in zip(key,x)):
                    continue
                for y,m in d.items():
                    if all(len({i,j,k})==3 for i,j,k in zip(key,x,y)):
                        rest[add(feature(x),feature(y))] += n*m
        for z,n in rest.items():
            out[add(add(feature(key),feature(key)),z)] += weight*n
    return out


def summary(hist):
    total = sum(hist.values())
    return dict(total=total, p=sum(n for (l,r),n in hist.items() if r-l>=2)/total,
                zero_left=sum(n for (l,r),n in hist.items() if l==0)/total,
                counts={f"{l},{r}":n for (l,r),n in sorted(hist.items())})


if __name__=="__main__":
    print(controls(),"checks")
    _,data,alphabet,_ = inputs()
    starts = [63,72,75,73]
    groups = edits(data,starts,alphabet,json.loads((OUT/"screen.json").read_text())["edits"])
    print(groups)
    tables = [distribution(data[p],s) for p,s in zip(WALL,starts)]
    hits = {1,12,18}
    result = {k:summary(law(tables,hits,k)) for k in ("N","pair","graph")}
    for k,row in result.items():
        print(k,row["p"],row["zero_left"],row["total"]/result["N"]["total"])
    result["extensions"] = groups
    result["tables"] = [{f"{i},{j}":v for (i,j),v in t.items()} for t in tables]
    (OUT/"exact.json").write_text(json.dumps(result,sort_keys=True)+'\n')
