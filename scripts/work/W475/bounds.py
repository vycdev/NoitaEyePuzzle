"""Independent carrier and partition replay, plus exact erasure certificates."""
import itertools
import json
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'results/work/W475'


def source():
    note = (ROOT/'notes/gather/GATHER_2218.md').read_text()
    row = next(s for s in note.splitlines() if s.startswith('| F2218-15 |'))
    words = re.findall('[A-Z]+',row.split('"')[1].upper())
    s = ''.join(words)
    assert words[0:2]==['YOU','NOW'] and words[-1]=='DEAL'
    return words,s


def physical():
    data = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    texts, seams = {}, {}
    for key,m in data.items():
        rows = m['rows']
        raw = []
        seams[key] = {0,1,2}
        for a,b in zip(rows[::2],rows[1::2]):
            if raw:
                seams[key].add(len(raw)-1)
            for i in range(0,len(a),3):
                raw.append(int(f'{a[i]}{a[i+1]}{b[i]}',5))
                if i+2<len(b):
                    raw.append(int(f'{b[i+2]}{b[i+1]}{a[i+2]}',5))
        assert raw==m['values']
        texts[key] = raw[1:]
    return texts,seams


def tag(s):
    x = [0,0]+[ord(c)-65 for c in s]
    return [3*c+(b+2*a)%3 for a,b,c in zip(x,x[1:],x[2:])]


def replay(panels,seams,s):
    p = json.loads((OUT/'primary.json').read_text())
    assert len(s)==p['length'] and s.index('SECRETS')+7==p['cut']
    for k,y in panels.items():
        assert sorted(i for i in seams[k] if i+len(s)<=len(y))==p['starts'][k]
    seen = set()
    for arm,k,i,n,j,cause in p['rows']:
        x = s if arm=='plain' else tag(s)
        y = panels[k][i:i+len(s)]
        pairs = [(b,a,'split' if x[a]==x[b] else 'merge')
                 for b in range(len(s)) for a in range(b)
                 if (x[a]==x[b]) != (y[a]==y[b])]
        assert min(pairs,default=(len(s),None,None))==(n,j,cause)
        seen.add((arm,k,i))
    assert len(seen)==2*sum(map(len,p['starts'].values()))
    return len(seen)


def assignment(cost):
    """Minimum rectangular assignment, one row per observed glyph."""
    n,m = len(cost),len(cost[0])
    u,v = [0]*(n+1),[0]*(m+1)
    owner = [0]*(m+1)
    for i in range(1,n+1):
        owner[0] = i
        j = 0
        dist,via = [10**6]*(m+1),[0]*(m+1)
        used = set()
        while owner[j]:
            used.add(j)
            r = owner[j]
            delta = 10**6
            for k in range(1,m+1):
                if k in used:
                    continue
                d = cost[r-1][k-1]-u[r]-v[k]
                if d<dist[k]:
                    dist[k],via[k] = d,j
                if dist[k]<delta:
                    delta,h = dist[k],k
            for k in used:
                u[owner[k]] += delta
                v[k] -= delta
            for k in range(1,m+1):
                dist[k] -= delta
            j = h
        while j:
            owner[j] = owner[via[j]]
            j = via[j]
    return [(r-1,k) for k,r in enumerate(owner[1:]) if r],u[1:],v[1:]


def loss(x,y,cap):
    cols = list(dict.fromkeys(x))
    rows = list(dict.fromkeys(y))
    w = Counter(zip(x,y))
    slots = [c for c in cols for _ in range(min(cap,len({g for t,g in zip(x,y) if t==c})))]
    slots += [None]*max(0,len(rows)-len(slots))
    matrix = [[-w[c,g] for c in slots] for g in rows]
    pairs,u,v = assignment(matrix)
    assert sorted(i for i,j in pairs)==list(range(len(rows)))
    assert len(set(j for i,j in pairs))==len(pairs)
    retained = {(slots[j],rows[i]) for i,j in pairs if matrix[i][j]<0}
    assert max(Counter(c for c,g in retained).values())<=cap
    assert len({g for c,g in retained})==len(retained)
    count = sum(z in retained for z in zip(x,y))
    assert max(v)<=0 and all(a+b<=d for a,row in zip(u,matrix) for b,d in zip(v,row))
    assert sum(u)+sum(v)==-count
    if cap>=len(x):
        by = defaultdict(Counter)
        for t,g in zip(x,y):
            by[g][t]+=1
        assert count==sum(max(h.values()) for h in by.values())
    return len(x)-count


def brute(x,y,cap):
    for d in range(len(x)+1):
        for sites in itertools.combinations(range(len(x)),len(x)-d):
            edges = {(x[i],y[i]) for i in sites}
            if len({g for t,g in edges})==len(edges) and all(
                    sum(c==t for c,g in edges)<=cap for t in set(x)):
                return d


def main():
    start = time.monotonic()
    checks = 0
    for x in itertools.product(range(2),repeat=4):
        for y in itertools.product(range(3),repeat=4):
            for cap in (1,2,4):
                assert loss(x,y,cap)==brute(x,y,cap)
                checks+=1
    assert loss('AAABBB','123456',3)==0 and loss('AAABBB','123451',3)==1
    assert loss('AAAA','1234',3)==1
    words,s = source()
    panels,seams = physical()
    report = dict(tiny=checks,replay=replay(panels,seams,s),panels={})
    modes = [('plain',s,1),('tag',tag(s),1),('free3',s,3),('free',s,len(s))]
    for k,y in panels.items():
        report['panels'][k] = {name:[loss(x,y[i:i+len(s)],cap)
                                      for i in range(len(y)-len(s)+1)] for name,x,cap in modes}
    report['seconds'] = time.monotonic()-start
    (OUT/'bounds.json').write_text(json.dumps(report,indent=2)+'\n')
    print(checks,report['replay'],report['seconds'])
    for name,_,_ in modes:
        a = [(d,k,i) for k,p in report['panels'].items() for i,d in enumerate(p[name])]
        print(name,len(a),min(a),max(a),[min(p[name]) for p in report['panels'].values()],
              min(r for r in a if r[2] in seams[r[1]]))

if __name__=='__main__':
    main()
