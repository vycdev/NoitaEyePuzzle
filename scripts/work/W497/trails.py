"""Constrain Euler paths by the running key in forward and reverse order."""
import time
from itertools import product
from collections import Counter, defaultdict
from draws import *

def paths(row,s,reverse,start=24):
    suffix = row[start:]
    edges = Counter(zip(suffix,suffix[1:]))
    adj = defaultdict(list)
    for a,b in edges:
        adj[b if reverse else a].append(a if reverse else b)
    path = [row[-1] if reverse else row[start]]
    visits = 0
    hits = set()

    def rec():
        nonlocal visits
        visits += 1
        if visits>1000000 or time.process_time()>deadline:
            raise TimeoutError
        if len(path)==len(suffix):
            candidate = tuple(path[::-1] if reverse else path)
            assert candidate[0]==suffix[0] and candidate[-1]==suffix[-1]
            hits.add(candidate)
            return
        prev = path[-1]
        for c in adj[prev]:
            a,b = (c,prev) if reverse else (prev,c)
            if not edges[a,b]:
                continue
            if reverse:
                if (audit.CHART[a].index(b)-s[len(row)-len(path)-1])%82>=29:
                    continue
            elif (b-(b>a)-s[start+len(path)-1])%82>=29:
                continue
            edges[a,b] -= 1
            path.append(c)
            rec()
            path.pop()
            edges[a,b] += 1
    rec()
    return hits,visits


def tiny():
    groups = defaultdict(list)
    for row in product([0,13,35,70],repeat=6):
        if all(a!=b for a,b in zip(row,row[1:])):
            groups[row[0],tuple(sorted(zip(row,row[1:])))].append(row)
    for rows in groups.values():
        for k in [(0,0,0),(41,41,0),(13,22,0)]:
            wanted = {r for r in rows if max(audit.invert([r],k)[0])<29}
            for rev in [False,True]:
                assert paths(rows[0],running.clock(*k[:2]),rev,0)[0]==wanted
    return len(groups)*3


def analyze(case):
    wire = case['wire']
    r = running.ranks([b[:25] for b in wire])
    keys = [divmod(i,82) for i,x in enumerate(running.census(r)) if x==0]
    assert keys==[divmod(i,82) for i in range(6724)
                  if all(max(b)<29 for b in audit.invert([b[:25] for b in wire],(*divmod(i,82),0)))]
    result = []
    for key in keys:
        lengths,visits,witness = [],[],[]
        for b in wire:
            f,n = paths(b,running.clock(*key),False)
            g,m = paths(b,audit.shift(key),True)
            assert f==g
            visits.append([n,m])
            lengths.append(len(f))
            if not f:
                break
            w = max(f,key=lambda x:(sum(a!=c for a,c in zip(x,b[24:])),x))
            witness.append(b[:24]+list(w))
        if len(witness)==9:
            text = audit.invert(witness,(*key,0))
            assert max(sum(text,[]))<29 and emit(text,(*key,0))==witness
            for b,c in zip(wire,witness):
                assert Counter(zip(b,b[1:]))==Counter(zip(c,c[1:]))
            dist = hamming(wire,witness)
        else:
            dist = None
        result.append(dict(key=key,trails=lengths,visits=visits,maximum=dist))
    return result


if __name__=='__main__':
    start = time.process_time()
    deadline = start+300
    checks = tiny()
    data = [analyze(case) for case in generate(samples.load_books(),'development',False)]
    print(data)
    write(OUT/'trails.json',dict(tiny=checks,data=data,cpu=time.process_time()-start))
