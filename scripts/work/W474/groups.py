"""Outer product of a fixed column mask and a fixed group-ordinal mask."""
import json
import time
from math import comb

from screen import OUT,load,physical
from signed import add,pack,UNIT


def specs():
    for k in (3,4,5):
        for partial in (True,False):
            for mask in range(1,1<<k):
                yield k,partial,mask


def chunks(x,k,partial,mask):
    return [[x[i+r] for r in range(k) if mask>>r&1 and i+r<len(x)]
            for i in range(0,len(x) if partial else len(x)-len(x)%k,k)]


def independent(x,k,partial,mask):
    n = len(x)//k + int(partial and len(x)%k>0)
    out = [[] for _ in range(n)]
    for i,v in enumerate(x):
        j,r = divmod(i,k)
        if j<n and mask & (1<<r):
            out[j].append(v)
    return out


def read(gs,word,alt):
    picked = [v for i,g in enumerate(gs) if word>>i&1 for v in g]
    return (sum(picked)-2*sum(picked[1::2])*alt)%83


def counts(gs,goals):
    # For nested chosen cells the shortest and longest determine all constant counts.
    shortest,longest = min(gs,key=lambda g:sum(map(len,g))),max(gs,key=lambda g:sum(map(len,g)))
    a = list(map(len,shortest))+[0]*(len(longest)-len(shortest))
    b = list(map(len,longest))
    assert all(s<=l for s,l in zip(a,b))
    # Count by multiplicities of eligible group sizes.
    ways = [1]+[0]*66
    for z in range(6):
        copies = sum(x==y==z for x,y in zip(a,b))
        ways = [sum(comb(copies,j)*ways[i-z*j] for j in range(copies+1) if z*j<=i)
                for i in range(67)]
    # Independently impose every observed target by subset DP.
    # A group's entire evolution can be represented by its vector of nine counts.
    if len(gs)==9:
        first = counts(gs[:6],[g[:6] for g in goals])
        if not any(first):
            assert ways[66]==0
            return first
    else:
        first = [1,1]
    stats = []
    for goal,live in zip(goals,first):
        if not live:
            stats.append(0)
            continue
        states = {(0,)*len(gs):1}
        for j in range(max(map(len,gs))):
            delta = [len(g[j]) if j<len(g) else 0 for g in gs]
            nxt = states.copy()
            for vec,num in states.items():
                dest = tuple((v+d)%83 for v,d in zip(vec,delta))
                nxt[dest] = nxt.get(dest,0)+num
            states = nxt
        assert sum(states.values())==1<<max(map(len,gs))
        stats.append(states.get(goal,0))
    assert stats==[0,ways[66]]
    return stats


def value_tables(gs,alt):
    return [[(sum(g)-2*sum(g[1::2])*alt)%83 for g in line] for line in gs]


def halves(cols,flip):
    # Prepend earlier groups. The sign of all later groups flips exactly when
    # a full group contributes an odd number of terms and signs alternate.
    results = [0]
    for col in reversed(cols):
        v = pack(col)
        if flip:
            more = [add(v,83*UNIT-a) for a in results]
        else:
            more = [add(v,a) for a in results]
        results = [b for pair in zip(results,more) for b in pair]
    return results


def first_join(vals,goals,flip):
    n = max(map(len,vals[:4]))
    cols = [[row[j] if j<len(row) else 0 for row in vals[:4]] for j in range(n)]
    h = (n+1)//2
    left,right = halves(cols[:h],flip),halves(cols[h:],flip)
    buckets = {}
    for i,x in enumerate(right):
        old = buckets.get(x)
        if old is None:
            buckets[x] = i
        elif type(old) is int:
            buckets[x] = [old,i]
        else:
            old.append(i)
    answers = []
    for g in goals:
        dest = pack(g[:4])
        found = []
        for u,x in enumerate(left):
            key = add(dest,83*UNIT-x)
            if flip and bin(u).count("1")%2:
                key = add(x,83*UNIT-dest)
            got = buckets.get(key)
            if got is not None:
                for v in (got,) if type(got) is int else got:
                    found.append(u+(v<<h))
        answers.append(found)
    return n,answers


def solve(gs,goals,flip,alt):
    vals = value_tables(gs,alt)
    h,pre = first_join(vals,goals,flip)
    n = max(map(len,gs[:6]))
    assert n==max(map(len,gs))
    results = []
    for hits,g in zip(pre,goals):
        six = []
        for lower in hits:
            assert all(read(gs[i],lower,alt)==g[i] for i in range(4))
            for upper in range(1<<(n-h)):
                word = lower+(upper<<h)
                if word and read(gs[5],word,alt)==g[5] and read(gs[4],word,alt)==g[4]:
                    six.append(word)
        results.append(sorted(six))
    return results


def tuple_solve(gs,goals,flip,alt):
    # Three-panel meet with tuples, extending one panel at a time.
    rows = []
    for line in gs:
        values = []
        for chunk in line:
            z = 0
            for v in reversed(chunk):
                z = v-z if alt else v+z
            values.append(z%83)
        rows.append(values)
    ids = (0,1,3)
    n = max(len(rows[i]) for i in ids)
    h = n//2

    def table(lo,hi):
        a = [(0,0,0,1)]
        for j in range(lo,hi):
            u,v,w = (rows[i][j] if j<len(rows[i]) else 0 for i in ids)
            a += [((x+s*u)%83,(y+s*v)%83,(z+s*w)%83,-s if flip else s)
                  for x,y,z,s in a]
        return a

    lookup = {}
    for m,(x,y,z,_) in enumerate(table(0,h)):
        lookup.setdefault((x,y,z),[]).append(m)
    frontier = [[] for g in goals]
    for upper,(x,y,z,_) in enumerate(table(h,n)):
        for t,g in enumerate(goals):
            for s in ((1,-1) if flip else (1,)):
                need = ((g[0]-s*x)%83,(g[1]-s*y)%83,(g[3]-s*z)%83)
                for lower in lookup.get(need,()):
                    if not flip or (-1)**bin(lower).count("1")==s:
                        frontier[t].append(lower+(upper<<h))
    for j in (2,4,5):
        length = max(n,len(rows[j]))
        extra = {}
        for m in range(1<<(length-n)):
            z = 0
            for i in range(length-1,n-1,-1):
                if m>>(i-n)&1:
                    z = rows[j][i]+(-z if flip else z)
            extra.setdefault(z%83,[]).append(m)
        for t,g in enumerate(goals):
            dest = []
            for word in frontier[t]:
                carry = g[j]
                u = word
                while u:
                    bit = u & -u
                    i = bit.bit_length()-1
                    if i < len(rows[j]):
                        carry -= rows[j][i]
                        if flip:
                            carry = -carry
                    u -= bit
                dest.extend(word+(high<<n) for high in extra.get(carry%83,()))
            frontier[t] = dest
        n = length
    return [sorted(m for m in group if m) for group in frontier]


def plants():
    lengths = [11,14,17,13,22,18,16,19,15]
    xs = [[(j*j+13*i+17*j+3)%83 for j in range(z)] for i,z in enumerate(lengths)]
    cases = 0
    for k,partial,mask in specs():
        gs = [chunks(x,k,partial,mask) for x in xs]
        assert gs==[independent(x,k,partial,mask) for x in xs]
        n = max(map(len,gs))
        for alt in (0,1):
            flip = alt and bin(mask).count("1")%2
            data = [tuple(read(line,m,alt) for line in gs) for m in range(1<<n)]
            plant = 1 | (1<<(n-1))
            goals = [data[plant],data[-1]]
            ref = [[m for m,row in enumerate(data) if m and row[:6]==g[:6]] for g in goals]
            assert solve(gs,goals,flip,alt)==tuple_solve(gs,goals,flip,alt)==ref
            cases += 1
    return cases


def run():
    start = time.perf_counter()
    checks = plants()
    mid = time.perf_counter()
    panels,chart,xs,ws,heads = load()
    px,pw,ph = physical(panels,chart)
    goals = list(zip(*heads))
    report = []
    for k,partial,mask in specs():
        gs = [chunks(x,k,partial,mask) for x in xs]
        replay = [independent(x,k,partial,mask) for x in px]
        assert gs==replay
        rec = dict(k=k,partial=partial,mask=mask,n=max(map(len,gs)),counts=counts(gs,goals))
        for alt,label in enumerate(("sum","alt")):
            flip = bool(alt and bin(mask).count("1")%2)
            six = solve(gs,goals,flip,alt)
            assert six==tuple_solve(replay,list(zip(*ph)),flip,alt)
            nine = []
            for t,words in enumerate(six):
                verified = []
                for word in words:
                    assert all(read(gs[j],word,alt)==heads[j][t] for j in range(6))
                    if all(read(gs[j],word,alt)==heads[j][t] for j in range(6,9)):
                        verified.append(word)
                nine.append(verified)
            rec[label] = [six,nine]
        report.append(rec)
        if mask==(1<<k)-1:
            print(k,partial,round(time.perf_counter()-mid,2),flush=True)
    total = time.perf_counter()-mid
    print(checks,total)
    (OUT/"groups.json").write_text(json.dumps(dict(records=report,plants=checks,
        validation_seconds=mid-start,seconds=total))+"\n")


if __name__=="__main__":
    run()
