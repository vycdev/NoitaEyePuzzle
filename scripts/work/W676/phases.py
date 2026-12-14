"""Universal phase bound. Counts pruned assignments, never stores a solution."""
from itertools import product
from time import perf_counter
import json
from programs import OUT, ROOT
from replay import csv_rows
from walk import heights


def terminal_tables(paths,n):
    # For each terminal v the bit d represents incoming distance d.
    q = n//2
    table = []
    for path in paths:
        h = heights(path,n)
        row = []
        for v in range(n):
            row.append(sum(1<<d for d in range(1,q+1)
                           if h[v]<=d and h[(v-d)%n]<=n-d))
        table.append(row)
    return table


def replay_tables(paths,n):
    # Delete unordered pairs that co-occurrence in the key would contradict.
    # No distance-height computation. Build each individual exclusion arc.
    tables = []
    for path in paths:
        allowed = [[True]*n for _ in range(n)]
        pos = 0
        for d in path:
            arc = [(pos+j)%n for j in range(1,d+1)]
            pos = arc[-1]
            for w in arc[:-1]:
                allowed[w][pos] = allowed[pos][w] = False
        tables.append([sum(2**j for j in range(1,n//2+1) if allowed[(v-j)%n][v])
                       for v in range(n)])
    return tables


def prune_clique(n,terms,edges,limit):
    # Remaining compatibility edges. Removing all their terminals is a cover.
    if len(terms)<=limit:
        return True
    adj = [0]*n
    for v,z in zip(terms,edges):
        while z:
            bit = z & -z
            u = (v-bit.bit_length()+1)%n
            adj[u] |= 1<<v
            adj[v] |= 1<<u
            z ^= bit
    for _ in range(limit):
        v = max(range(n),key=lambda x:bin(adj[x]).count('1'))
        if not adj[v]:
            return True
        old = adj[v]
        adj[v] = 0
        while old:
            b = old & -old
            adj[b.bit_length()-1] ^= 1<<v
            old ^= b
    return not any(adj)


def count_first(tables,n,limit,seconds):
    start = perf_counter()
    levels = len(tables)
    # First filter by occupied terminal masks. When needed inspect only
    # terminals still possible in every row.
    views = [[row[-j:]+row[:-j] for j in range(n)] for row in tables]
    quick = [[sum(1<<i for i,x in enumerate(row) if x) for row in rotations] for rotations in views]
    closed = [0]*levels
    visited = [0]*levels
    class Unknown(Exception):
        pass
    def visit(k,possible,edges):
        for j in range(n if k else 1):
            visited[k]+=1
            if visited[k]&16383==0 and perf_counter()-start>seconds:
                raise Unknown
            z = possible & quick[k][j]
            if bin(z).count('1') <= limit:
                closed[k]+=1
                continue
            row = views[k][j]
            updated = {}
            bits = 0
            while z:
                b = z & -z
                v = b.bit_length()-1
                active = row[v]&edges[v]
                if active:
                    updated[v] = active
                    bits |= b
                z ^= b
            if len(updated)<=limit or (k>=3 and prune_clique(n,list(updated),updated.values(),limit)):
                closed[k]+=1
            elif k+1==levels:
                if not prune_clique(n,list(updated),updated.values(),limit):
                    raise Unknown
                closed[k]+=1
            else:
                visit(k+1,bits,updated)
    try:
        visit(0,(1<<n)-1,[-1]*n)
    except Unknown:
        pass
    return pack(n,visited,closed,start)


def pack(n,visited,closed,start):
    total = n**(len(visited)-1)
    covered = sum(c*n**(len(visited)-i-1) for i,c in enumerate(closed))
    assert 0<=covered<=total
    return dict(visited=visited,closed=closed,covered=covered,total=total,seconds=perf_counter()-start)


def count_second(tables,n,limit,seconds):
    # Pack by distance, rotate the terminal masks and intersect whole
    # compatibility graphs. Replay uses a different message order.
    start = perf_counter()
    levels = len(tables)
    masks = []
    low = (1<<n)-1
    for row in tables:
        planes = [sum(1<<v for v,x in enumerate(row) if x>>d&1) for d in range(1,n//2+1)]
        masks.append([sum((((s<<j)|(s>>(n-j)))&low)<<(n*d) for d,s in enumerate(planes))
                      for j in range(n)])
    shifts = [n*(1<<j) for j in range((n//2-1).bit_length())]
    visited = [0]*levels
    closed = [0]*levels
    def visit(k,current):
        for candidate in masks[k] if k else masks[k][:1]:
            visited[k]+=1
            if visited[k]&16383==0 and perf_counter()-start>seconds:
                return False
            graph = candidate & current
            union = graph
            for b in shifts:
                union |= union>>b
            union &= low
            if bin(union).count('1')<=limit:
                closed[k]+=1
                continue
            if k>=3 or k==levels-1:
                neighbors = [set() for _ in range(n)]
                remaining = graph
                while remaining:
                    bit = remaining & -remaining
                    plane,v = divmod(bit.bit_length()-1,n)
                    u = (v-1-plane)%n
                    neighbors[v].add(u)
                    neighbors[u].add(v)
                    remaining -= bit
                for _ in range(limit):
                    v = max(range(n),key=lambda i:len(neighbors[i]))
                    if not neighbors[v]:
                        break
                    for u in neighbors[v]:
                        neighbors[u].discard(v)
                    neighbors[v].clear()
                if not any(neighbors):
                    closed[k]+=1
                    continue
            if k==levels-1 or not visit(k+1,graph):
                return False
        return True
    visit(0,-1)
    return pack(n,visited,closed,start)


def tiny():
    count = 0
    # Every binary five-slot key, all pairs of binary 3-letter inputs,
    # one explicit differing-start control. Any sound rule must leave
    # the realizable packet unexcluded for k=2.
    for key in product(range(2),repeat=5):
        if len(set(key))!=2:
            continue
        def walk(word,t):
            s = []
            for x in word:
                d = 1
                while key[(t+d)%5]!=x:
                    d += 1
                s.append(d)
                t = (t+d)%5
            return s
        for text in product(range(2),repeat=6):
            paths = [walk(text[:3],0),walk(text[3:],2)]
            first = terminal_tables(paths,5)
            assert first == replay_tables(paths,5)
            for fn in [count_first,count_second]:
                assert fn(first,5,2,1)['covered'] < 5
            count += 1
    for n in [3,5,7]:
        # Repeat a full lap at each endpoint reached by a unit step.
        fixed = [1,n]*n
        for second in product(range(1,n+1),repeat=2):
            paths = [list(second),fixed]
            a = terminal_tables(paths,n)
            assert a==replay_tables(paths,n)
            for fn in [count_first,count_second]:
                assert fn(a,n,n-2,1)['covered']==n
            count += 1
    return count


def main():
    ncontrol = tiny()
    print('tiny',ncontrol,flush=True)
    order = [4,2,5,7,6,8,3,1,0]
    raw = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    rows = [raw[names[i]]['values'] for i in order]
    paths = [[(b-a)%83 for a,b in zip(w[2:],w[3:])] for w in rows]
    assert all(min(p)>0 for p in paths)
    tables = terminal_tables(paths,83)
    same = csv_rows()
    paths2 = []
    for i in order:
        prev = 5
        digits = []
        for v in same[i][3:]:
            digits.append(v-prev if v>prev else v+83-prev)
            prev = v
        paths2.append(digits)
    ref = replay_tables(paths2,83)
    assert ref==tables
    a = count_first(tables,83,8,480)
    print(a,flush=True)
    # Independent representation and event proof. Exchange rows 2 and 3
    # in the check only, leaving the declared primary order intact.
    b = count_second([ref[i] for i in [0,2,1,3,4,5,6,7,8]],83,8,480)
    print(b,flush=True)
    out = dict(tiny=ncontrol,primary=a,check=b)
    (OUT/'phases.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
