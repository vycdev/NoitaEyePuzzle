"""Larger family and self-contained translation obstructions."""
from collections import defaultdict, deque
import csv
import json
import math
import time
from circle import names, code, check, decide, eyes, out, partitions


def routes(n):
    for a in range(1,n):
        if math.gcd(n,a)==1:
            for b in range(n):
                yield a,b,[(a*i+b)%n for i in range(n)]


def proof(t,d):
    # Find short paths for BOTH endpoints of a collision on distinct signs.
    n = len(t)
    graph = [set() for _ in t]
    for i,x in enumerate(t):
        for j in range(i):
            if t[j]==x:
                for k in (0,d):
                    u,v = (i+k)%n,(j+k)%n
                    graph[u].add(v)
                    graph[v].add(u)
    paths = []
    for i in range(n):
        best = {i:[i]}
        queue = deque([i])
        while queue:
            u = queue.popleft()
            for v in sorted(graph[u]):
                if v not in best:
                    best[v] = best[u]+[v]
                    queue.append(v)
        paths.append(best)
    return min(([p,paths[(i+d)%n][(j+d)%n]] for i in range(n)
                for j,p in paths[i].items() if j>i and t[i]!=t[j]
                and (j+d)%n in paths[(i+d)%n]),key=lambda x: (sum(map(len,x)),x))


def replay():
    raw = defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            if int(row['index'])>=2:
                raw[row['message']].append(int(row['value']))
    cert = json.loads((out/'paths.json').read_text())
    for name in names:
        t = raw[('east' if name[0]=='E' else 'west')+name[1]]
        n = len(t)
        assert sorted(map(int,cert[name]))==list(range(1,n))
        for key,(p,q) in cert[name].items():
            d = int(key)
            assert t[p[0]] != t[p[-1]]
            assert q[0]==(p[0]+d)%n and q[-1]==(p[-1]+d)%n
            for path in (p,q):
                assert all(0<=i<n for i in path)
                for u,v in zip(path,path[1:]):
                    assert t[u]==t[v] or t[u-d]==t[v-d]


def main():
    start = time.perf_counter()
    tiny = 0
    for n in range(2,7):
        patterns = list(partitions(n))
        for a,b,route in routes(n):
            pos = {code((x[i],x[j]) for i,j in enumerate(route)) for x in patterns}
            for t in patterns:
                assert (check([(t,route)])[1] is None)==(t in pos)
                tiny += 1
    tapes = eyes()
    full = decide(tapes,lambda n,d: True)
    (out/'translations.json').write_text(json.dumps(full)+'\n')
    cert, affine = {}, {}
    for name,t in zip(names,tapes):
        n = len(t)
        cert[name] = {d:proof(t,d) for d in full['panels'][name]['collisions']}
        good, count, free = set(), 0, 0
        for a,b,route in routes(n):
            count += 1
            if check([(t,route)])[1] is None:
                good.add((a,b))
                free += all(i!=j for i,j in enumerate(route))
        assert good == {(pow(a,-1,n),-b*pow(a,-1,n)%n) for a,b in good}
        assert sorted(b for a,b in good if a==1)==full['panels'][name]['passed']
        affine[name] = dict(tested=count, accepted=sorted(good), no_fixed=free)
        print(name,count,len(good),free,flush=True)
    (out/'affine.json').write_text(json.dumps(dict(tiny=tiny,panels=affine))+'\n')
    (out/'paths.json').write_text(json.dumps(cert)+'\n')
    if all(len(cert[k])==len(t)-1 for k,t in zip(names,tapes)):
        replay()
    print(tiny,time.perf_counter()-start)


if __name__=='__main__':
    main()
