"""Independent W561 physical read and integer mismatch tally, including control draws."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import product, combinations
import json
from pathlib import Path
import time
import numpy as np

ROOT = Path("results/work/W561")
ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
N = [98,102,117,101,136,123,118,119,113]


def recover():
    # Visit individual physical cells, sending each to a triangle and digit slot.
    m = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    wires, triples = [], {}
    with open("data/derived/trigrams.csv") as f:
        csv_rows = csv.DictReader(f)
        for j, length in enumerate(N):
            name = ("west" if j%2 else "east")+str(j//2+1)
            parts = {}
            for y,row in enumerate(m[name]["rows"]):
                for x,d in enumerate(row):
                    side,slot = (((0,0),(0,1),(1,2)), ((0,2),(1,1),(1,0)))[y%2][x%3]
                    p = parts.setdefault((y//2,x//3,side), [None]*3)
                    assert p[slot] is None
                    p[slot] = str(d)
            assert len(parts) == length+1
            w = []
            for i, key in enumerate(sorted(parts)):
                t = "".join(parts[key])
                v = int(t,5)
                r = next(csv_rows)
                assert [name,str(i),str(key[0]),("up","down")[key[2]],t,str(v)] == list(r.values())
                if i:
                    triples[v] = t
                    w.append(v)
            assert w[0] == 66
            wires.append(w)
        assert not list(csv_rows)
    assert sorted(triples) == list(range(83))
    return wires, triples


def edges(triples):
    lookup = {v:k for k,v in triples.items()}
    e1, e3 = set(), set()
    for i, t in triples.items():
        changes = [sorted(set("01234")-{c}) for c in t]
        for k in range(3):
            for x in changes[k]:
                j = lookup.get(t[:k]+x+t[k+1:], -1)
                if i < j:
                    e1.add((i,j))
        for p in product(*changes):
            j = lookup.get("".join(p), -1)
            if i < j:
                e3.add((i,j))
    return [sorted(e1),sorted(set(combinations(range(83),2))-e1-e3),sorted(e3)]


def random(arm, case):
    return np.random.default_rng(int(sha256(f"W561|{arm}|{case}".encode()).hexdigest(),16))


def draw(case):
    g = random("wire",case)
    while True:
        result = []
        for n in N:
            line = [66]
            for i in g.integers(0,82,n-1):
                line.append((list(range(line[-1]))+list(range(line[-1]+1,83)))[i])
            result.append(line)
        if len(set().union(*result)) == 83:
            return result


def code(s):
    return np.array([1 if x in "AOU" else 2 if x in "YÖÄ" else 3 if x in "IE" else 4
                     for x in s],dtype=np.int64)


def hash_scores(a):
    return sha256(b"".join(int(x).to_bytes(8,"little",signed=True) for x in a)).hexdigest()


def verify(wires, rec, graph, case=None):
    f = Counter(x for w in wires for x in w[1:])
    assert [f[i] for i in range(83)] == rec["counts"]
    assert all(len(w)==n and w[0]==66 and all(a!=b for a,b in zip(w,w[1:]))
               for w,n in zip(wires,N))
    bins = sorted(range(83),key=lambda i:(f[i],i))
    groups = [bins[i:i+21] for i in range(0,83,21)]
    left, right, weights = [],[],[]
    for e in graph:
        left.append([x for x,y in e])
        right.append([y for x,y in e])
        weights.append([f[x]*f[y] for x,y in e])
    a,b = sum(weights[0]),sum(weights[2])

    def tally(x):
        def dif(k):
            return np.sum((x[:,left[k]] != x[:,right[k]]) * weights[k], axis=1)
        return a*dif(2)-b*dif(0)

    def permutations(arm,n):
        g = random(arm,case or 0)
        return [g.permutation(29) for _ in range(n)]

    if case is None:
        assert groups == rec["bins"]
        check = [("eye",ABC,999)]
        for k,edges_ in enumerate(graph):
            same = lambda x,y: code(ABC)[x%29] == code(ABC)[y%29]
            assert rec["pairs"][str(k+1)] == [
                len(edges_),sum(x%29==y%29 for x,y in edges_),sum(weights[k]),
                sum(f[x]*f[y] for x,y in edges_ if x%29==y%29),
                sum(f[x]*f[y] for x,y in edges_ if same(x,y))]
    else:
        strings = ["".join(ABC[i] for i in p) for p in permutations("tables",256)]
        scores = tally(np.array([code((x*3)[:83]) for x in strings]))
        assert hash_scores(scores) == rec["candidates"]
        winner = list(scores).index(max(scores))
        assert winner == rec["best"]
        check = [("pos",strings[winner],199),("neg",strings[0],199)]
    for arm,s,n in check:
        r = rec[arm]
        obs = tally(code((s*3)[:83])[None])[0]
        assert s == r["table"] and obs == r["numerator"] and a*b == r["denominator"]
        letters = np.array([np.resize(code(s)[p],83) for p in permutations(arm+"-letter",n)])
        q = np.tile(code((s*3)[:83]),(n,1))
        g = random(arm+"-bin",case or 0)
        for group in groups:
            for row in q:
                row[group] = g.permutation(row[group])
        results = [tally(letters),tally(q)]
        assert list(map(hash_scores,results)) == r["hashes"]
        exceed = [sum(x >= obs) for x in results]
        assert exceed == r["exceed"]
        tail = [(x+1)/(n+1) for x in exceed]
        assert (obs>0 and max(tail)<=.05 and min(tail)<=.025) == r["call"]


if __name__ == "__main__":
    start = time.perf_counter()
    rec = json.loads((ROOT/"screen.json").read_text())
    wires, triples = recover()
    graph = edges(triples)
    verify(wires,rec,graph)
    for i,case in enumerate(rec["cases"]):
        verify(draw(i),case,graph,i)
    print("Physical cells, score hashes and calls verified",list(map(len,graph)),time.perf_counter()-start)
