"""Find erasure witnesses, then assign replacements using surviving neighbors."""
from bank import degrees, graph, rng
from check import read_csv
from collections import Counter


def options(packet,t,k):
    g = graph(packet,t)
    d = degrees(g)
    high = {i:x-k for i,x in enumerate(d) if x>k}
    choices = {}
    for j,b in enumerate(packet):
        for i in range(max(t,1),len(b)):
            edges = [tuple(sorted(b[a:a+2])) for a in (i-1,i) if t<=a<len(b)-1]
            credits = Counter(x for e in edges if g[e]==1 for x in e if x in high)
            if credits:
                choices[j,i] = credits
    return high,choices


def trial(packet,t,k,m,rep,high,choices):
    rand = rng(f'edit-{t}-{k}',rep)
    erased = []
    remaining = high.copy()
    active = list(choices)
    weights = {x:rand.uniform(.75,1.25) for x in high}
    for _ in range(m):
        def score(loc):
            c = choices[loc]
            return sum(weights[x]*min(n,remaining[x]) for x,n in c.items())+rand.random()*.55
        j,i = max(active,key=score)
        erased.append((j,i))
        for x,n in choices[j,i].items():
            remaining[x] = max(0,remaining[x]-n)
        active = [(a,b) for a,b in active if a!=j or abs(b-i)>1]
    if any(remaining.values()):
        return
    adj = [set() for _ in range(83)]
    for j,b in enumerate(packet):
        for i in range(t,len(b)-1):
            if (j,i) not in erased and (j,i+1) not in erased:
                x,y = b[i:i+2]
                adj[x].add(y)
                adj[y].add(x)
    result = []
    for j,i in erased:
        near = set(packet[j][max(t,i-1):i]+packet[j][i+1:i+2])
        allowed = [x for x in range(83) if x not in near and x!=packet[j][i]
                   and len(adj[x]|near)<=k and all(x in adj[y] or len(adj[y])<k for y in near)]
        if not allowed:
            return
        x = min(allowed,key=lambda v: (len(near-adj[v]),len(adj[v])))
        result.append((j,i,x))
        for y in near:
            adj[x].add(y)
            adj[y].add(x)
    return sorted(result)


def find(packet,t,k,m,tries):
    h,c = options(packet,t,k)
    for rep in range(tries):
        result = trial(packet,t,k,m,rep,h,c)
        if result:
            return rep,result


if __name__ == '__main__':
    packet = [r[1:] for r in read_csv()]
    for t in (0,1):
        for k,m in [(30,1),(29,2),(27,6),(26,8)]:
            for n in range(m,m+4):
                result = find(packet,t,k,n,300)
                print(t,k,n,result)
                if result:
                    break
