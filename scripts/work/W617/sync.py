"""Infinite synchronization and finite checks by two routes."""
from collections import Counter
import itertools
import json
import time
from marker import LENGTHS, MENU, OUT, save


def descendants(d,phase,recursive):
    # Edges point from parent phase to child phase.
    edges = [[] for _ in range(4)]
    for child,digit in enumerate(d):
        lag = 8-int(digit)
        edges[(child-lag)%4].append(lag)
    def visit(i,path):
        if i in path:
            return None
        tail = [0]
        for lag in edges[i]:
            sub = visit((i+lag)%4,path+[i]) if recursive else 0
            if sub is None:
                return None
            tail.append(lag+sub)
        return max(tail)
    last = visit(phase,[])
    return last,None if last is None else (last if recursive else 0)+8


def simulate(d,phase,recursive):
    q = [0]*7
    seen,changed = {},[]
    for i in itertools.count():
        addr = (phase+i)%4
        key = (tuple(q),addr)
        if i and not any(q):
            return changed[-1],i,None
        if key in seen:
            assert any(t>=seen[key] for t in changed)
            return None,None,[seen[key],i-seen[key]]
        seen[key] = i
        b = int(i==0)
        value = (b-q[int(d[addr])-1])%83
        if value:
            changed.append(i)
        q = q[1:]+[value if recursive else b]


def predict(m):
    _,f,d = m
    hits = Counter()
    for n in LENGTHS:
        nodes = [set() for _ in range(n-1)]
        for t in range(n-1):
            u = t-8+int(d[t%4])
            if u>=0:
                nodes[u].add(t)
        for t in reversed(range(n-1)):
            if f=='x':
                for child in list(nodes[t]):
                    nodes[t].update(nodes[child])
            last = max(nodes[t]|{t})-t
            join = (last if f=='x' else 0)+8
            hits[1+len(nodes[t]),last,join if join<=n-1-t else 0] += 1
    return [[*k,v] for k,v in sorted(hits.items())]


def main():
    start = time.perf_counter()
    rows = []
    for _,f,d in MENU[:48]:
        for phase in range(4):
            a = simulate(d,phase,f=='x')
            assert a[:2]==descendants(d,phase,f=='x')
            rows.append([f,d,phase,*a])
    save('sync.json',rows)
    for f in 'yx':
        print(f,Counter(r[3] for r in rows if r[0]==f),[r for r in rows if r[1]=='1234' and r[0]==f])
    for lang,j,obs in json.loads((OUT/'effects.json').read_text()):
        assert obs==predict(MENU[j])
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
