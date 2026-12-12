"""Existence of a disjoint prefix and obligatory follower class."""
from collections import defaultdict
from itertools import product
import random
import time
from screen import eyes, digest, write, NAMES


def components(packet):
    graph = defaultdict(set)
    pins = set()
    for y in packet:
        pins.update((~y[0],y[-1]))
        for a,b in zip(y,y[1:]):
            graph[a].add(~b)
            graph[~b].add(a)
    seen = set()
    rows = []
    for node in sorted(graph):
        if node in seen:
            continue
        stack = [node]
        c = set()
        while stack:
            a = stack.pop()
            if a not in c:
                c.add(a)
                stack.extend(graph[a]-c)
        seen |= c
        l = {x for x in c if x>=0}
        r = {~x for x in c if x<0}
        rows.append((l,r,c & pins))
    return rows


def seeds(packet):
    edges = [(x,y) for row in packet for x,y in zip(row,row[1:])]
    valid = set()
    for z in {x for x,y in edges}:
        must = {z}
        while True:
            after = {y for x,y in edges if x in must}
            before = {x for x,y in edges if y in after}
            if must==before:
                break
            must = before
        if after.isdisjoint(must) and all(y[0] not in after and y[-1] not in must for y in packet):
            valid.add(z)
    return valid


def solve(packet):
    rows = components(packet)
    allowed = set().union(*(l for l,r,p in rows if not p and not l&r))
    assert allowed==seeds(packet)
    return [len(allowed),len(rows),sum(bool(p) for l,r,p in rows),
            sum(bool(l&r) for l,r,p in rows)]


def tiny():
    count = 0
    for n in range(2,8):
        for y in product(range(3),repeat=n):
            # 0 other, 1 prefix, 2 escaped value
            possible = set()
            for f in product(range(3),repeat=3):
                if f[y[0]]==2 or f[y[-1]]==1:
                    continue
                if all((f[a]==1)==(f[b]==2) for a,b in zip(y,y[1:])):
                    possible.update(a for a in y if f[a]==1)
            assert seeds([y])==possible
            assert solve([y])[0]==len(possible)
            count+=1
    return count


def controls():
    for i in range(24):
        rng = random.Random(int(digest(f'W544|graph|{i}'.encode()),16))
        a,b,c,d,e = rng.sample([x for x in range(83) if x!=66],5)
        yes = [[a,c,b,d,e]*20,[b,c,e,a,d]*20]
        # All six directed pairs. Pad to length with a legal alternating tail.
        no = [[a,b,c,a,c,b,a]+[b,c]*46]
        assert all(x!=z for y in yes+no for x,z in zip([66]+y,y))
        assert {a,b}<=seeds(yes) and solve(yes)[0]>=2 and solve(no)[0]==0


if __name__=='__main__':
    tic = time.perf_counter()
    controls()
    tests = tiny()
    ys = eyes()
    rows = {}
    minimal = []
    for m in range(1,512):
        packet = [y for i,y in enumerate(ys) if m>>i&1]
        rows[m] = solve(packet)
        if not rows[m][0] and not any(m&k==k for k in minimal):
            minimal.append(m)
    print(tests,rows[511],[rows[1<<i] for i in range(9)],minimal,time.perf_counter()-tic)
    write('graph',dict(tiny=tests,panels=NAMES,subsets=rows,minimal=minimal))
