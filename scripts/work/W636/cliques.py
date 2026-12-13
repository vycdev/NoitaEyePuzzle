"""Small local lower-bound certificates without an upper length limit."""
from itertools import chain, combinations, combinations_with_replacement, product
from collections import Counter
import json
from time import perf_counter

from run636 import lists, eyes, save, OUT
from wheels import measure


def conflicts(rows,a,b,d):
    p,i = a
    q,j = b
    if p == q and abs(i-j) < d:
        return True
    return any(rows[p][i+h] != rows[q][j+h]
               for h in range(-min(i,j),min(len(rows[p])-i,len(rows[q])-j)))


def compatible(rows,groups):
    # Quotient every cell by demanded equalities. Enforce both predecessor
    # and successor functionality to a fixed point.
    nodes = [(p,i) for p,r in enumerate(rows) for i in range(len(r))]
    parent = {u:u for u in nodes}
    def root(u):
        while parent[u] != u:
            u = parent[u]
        return u
    todo = [(g[0],v) for g in groups for v in g[1:]]
    while todo:
        a,b = todo.pop()
        x,y = root(a),root(b)
        if x == y:
            continue
        if rows[x[0]][x[1]] != rows[y[0]][y[1]]:
            return False
        parent[y] = x
        for step in (1,-1):
            pairs = {}
            for p,i in nodes:
                if (p,i+step) in parent:
                    u,v = root((p,i)),root((p,i+step))
                    if u in pairs and pairs[u]!=v:
                        todo.append((pairs[u],v))
                    pairs[u] = v
    # A closed component could absorb other components through further
    # identifications. It must already spell all the lists in that case.
    succ = {root((p,i)):root((p,i+1)) for p,i in nodes if (p,i+1) in parent}
    for start in succ:
        seq = []
        u = start
        while u in succ:
            seq.append(rows[u[0]][u[1]])
            u = succ[u]
            if u == start:
                if any(bytes(r) not in bytes(seq)*(1+len(r)) for r in rows):
                    return False
                break
    return True


def certify(rows,label,limit):
    d = len(set(chain.from_iterable(rows)))
    vs = [(p,i) for p,r in enumerate(rows) for i,x in enumerate(r) if x==label]
    edges = {(a,b) for a,b in combinations(vs,2) if conflicts(rows,a,b,d)}
    clique = next(c for k in range(len(vs),0,-1) for c in combinations(vs,k)
                  if all(pair in edges for pair in combinations(c,2)))
    assert len(clique) <= limit

    def coloring(k,propagate):
        groups = []
        def place(i):
            if i == len(vs):
                return not propagate or compatible(rows,groups)
            v = vs[i]
            for g in groups:
                if not any((u,v) in edges for u in g):
                    g.append(v)
                    if place(i+1):
                        return True
                    g.pop()
            if len(groups)<k:
                groups.append([v])
                if place(i+1):
                    return True
                groups.pop()
            return False
        return place(0)
    color = next(k for k in range(len(clique),limit+1) if coloring(k,False))
    bound = next(k for k in range(color,limit+1) if coloring(k,True))
    return dict(clique=clique, color=color, bound=bound, upper=limit)


def tiny():
    for q,limit in [(2,3),(3,2)]:
        universe = [r for l in range(limit+1) for r in product(range(q),repeat=l)]
        for rows in combinations_with_replacement(universe,3):
            labels = set(chain.from_iterable(rows))
            counts = Counter(measure(rows)['word'])
            for x in labels:
                cert = certify(rows,x,counts[x])
                for k in range(len(labels),sum(map(len,rows))+1):
                    for w in product(labels,repeat=k):
                        if w.count(x) < cert['bound']:
                            assert not all(bytes(r) in bytes(w)*(limit+1) for r in rows)


def main():
    start = perf_counter()
    tiny()
    packet = eyes()
    for t,name in enumerate(('body','payload')):
        answers = json.loads((OUT/(name+'.json')).read_text())
        output = []
        for x,rows in enumerate(lists(packet,t)):
            coords = [[j for j in range(t,len(p)-1) if p[j]==x] for p in packet]
            data = {}
            for y,n in sorted(Counter(answers[x]['word']).items()):
                cert = certify(rows,y,n)
                positions = [(p,coords[p][i]) for p,i in cert.pop('clique')]
                # Check directly from the panels rather than row offsets.
                contexts = []
                for p,j in positions:
                    assert packet[p][j+1] == y
                    centers = [q for q in range(t,len(packet[p])-1) if packet[p][q]==x]
                    contexts.append({a-centers.index(j):packet[p][v+1] for a,v in enumerate(centers)})
                for u,v in combinations(range(len(positions)),2):
                    a,b = contexts[u],contexts[v]
                    assert (positions[u][0] == positions[v][0] and
                            abs(min(a)-min(b)) < answers[x]['support']) or any(
                                a[h]!=b[h] for h in a.keys() & b.keys())
                data[y] = dict(positions=positions,**cert)
            output.append(data)
        print(name,Counter((len(c['positions']),c['color'],c['bound'],c['upper'])
                           for row in output for c in row.values()))
        print('gaps',[(x,y,c) for x,row in enumerate(output) for y,c in row.items()
                      if len(c['positions']) < c['upper']])
        save('cliques'+str(t),output)
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
