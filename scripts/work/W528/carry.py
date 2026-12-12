"""Inspect seam state, using the same charge for an unfinished phrase."""
from itertools import product
from statistics import median
import time
from replay import parse, rebuild, generate
from screen import save


def cost(a,b,flush,prune):
    words = set()
    cur = b''
    charges = hits = 0
    for x in a:
        cur += bytes([x])
        if cur not in words:
            words.add(cur)
            cur = b''
    charges = len(words)
    if flush:
        charges += bool(cur)
        cur = b''
    if prune:
        words = {w for w in words if len(w)==1 or cur.startswith(w)}
    old = words.copy()
    for x in b:
        cur += bytes([x])
        if cur not in words:
            words.add(cur)
            charges += 1
            cur = b''
        elif len(cur)>1 and cur in old:
            hits += 1
    return charges+bool(cur),hits


def independent(a,b,flush,prune):
    trie = {}
    node = trie
    n = 0
    for x in a:
        if x in node:
            node = node[x]
        else:
            node[x] = {}
            n += 1
            node = trie
    if flush and node is not trie:
        n += 1
        node = trie
    old = set()
    def visit(d):
        if d is node and prune and d is not trie:
            d.clear()
        needed = d is node
        for x in list(d):
            keep = visit(d[x])
            if prune and not keep and d is not trie:
                del d[x]
            else:
                old.add(id(d[x]))
            needed |= keep
        return needed
    visit(trie)
    hits = 0
    for x in b:
        if x in node:
            hits += node is not trie and id(node[x]) in old
            node = node[x]
        else:
            n += 1
            node[x] = {}
            node = trie
    return n+int(node is not trie),hits


def audit(a,b):
    separate = parse(a)+parse(b)
    values = []
    for f,p in [(0,0),(1,0),(1,1),(0,1)]:
        v,h = cost(a,b,f,p)
        assert (v,h)==independent(a,b,f,p)
        values.append(separate-v)
        if not (f or p):
            hits = h
            assert v==parse(a+b)
    pairs = len(set(zip(a,a[1:]))&set(zip(b,b[1:])))
    if not hits:
        assert values[0]==values[3]
    if not pairs:
        assert values[1]==values[2]
    return values+[hits,pairs]


def group(rows):
    real = [audit(a[-32:],b[:32]) for a,b in zip(rows,rows[1:])]
    interior = [[audit(s[i-32:i],s[i:i+32]) for i in range(32,len(s)-31)] for s in rows]
    flat = sum(interior,[])
    wins = [sum(x[k]<median(v[k] for v in bank) for x,bank in zip(real,interior)) for k in range(4)]
    def describe(data):
        return dict(n=len(data),totals=list(map(sum,zip(*data))),hits=sum(x[4]>0 for x in data),
                    pairs=sum(x[5]>0 for x in data),changed=[sum(x[0]!=x[i] for x in data) for i in range(1,4)])
    return dict(real=real,joins=describe(real),interior=describe(flat),wins=wins)


if __name__=='__main__':
    t = time.perf_counter()
    count = 0
    for n in range(2,11):
        for v in product(range(2),repeat=n):
            s = bytes(v)
            for i in range(1,n):
                audit(s[:i],s[i:])
                count += 1
    result = dict(binary=count,eye=group(rebuild()))
    for arm in ['continuous','recoded']:
        result[arm] = group(generate(arm,0))
    print(result)
    save('carry',result,t)
