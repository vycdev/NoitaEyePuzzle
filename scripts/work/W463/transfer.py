"""Transfer under hypothetical separate inventories. No selection for scoring."""
from sharing import bodies,partitions
from flex import draws
from replay import *
from itertools import combinations
from time import process_time

options = [(p,[(i,j) for i,j in combinations(bodies,2) if p[bodies.index(i)]==p[bodies.index(j)]])
           for p in partitions()]


def base(ids):
    # Within each body, every null just renames the original symbols.
    adj = defaultdict(list)
    for k in ids:
        a,b = coords[k]
        u,v = (a[0],glyph[a]),(b[0],glyph[b])
        d = (a[1]^b[1])%2
        adj[u].append((v,d))
        adj[v].append((u,d))
    col = {}
    n = 0
    for i,t in sites:
        v = (i,glyph[i,t])
        if v in col:
            continue
        queue = [v]
        col[v] = n,0
        for a in queue:
            for b,d in adj[a]:
                val = n,col[a][1]^d
                if b not in col:
                    col[b] = val
                    queue.append(b)
                assert col[b]==val
        n+=1
    return n,{p:col[p[0],glyph[p]] for p in sites}


train = base(odd)
full = base(range(246))


def merges(g,col):
    names = defaultdict(dict)
    for p in sites:
        entry = names[p[0]]
        assert entry.setdefault(g[p],col[p])==col[p]
    result = {}
    for i,j in combinations(bodies,2):
        joins = set()
        for v in names[i].keys()&names[j].keys():
            a,x = names[i][v]
            b,y = names[j][v]
            if a==b and x!=y:
                joins = None
                break
            if a!=b:
                joins.add((a,b,x^y))
        result[i,j] = joins
    return result


def combine(n,links,parts):
    if any(links[p] is None for p in parts):
        return None
    roots = list(range(n))
    bits = [0]*n
    def walk(v):
        x = 0
        while roots[v]!=v:
            x ^= bits[v]
            v = roots[v]
        return v,x
    for p in parts:
        for i,j,d in links[p]:
            a,x = walk(i)
            b,y = walk(j)
            if a==b:
                if x^y!=d:
                    return None
            else:
                roots[a] = b
                bits[a] = x^y^d
    return walk


def direct(p):
    # Separate traversal restricted to odd windows.
    owner = dict(zip(bodies,p))
    v = {s:(owner[s[0]],glyph[s]) for s in sites}
    graph = defaultdict(list)
    for k in odd:
        a,b = coords[k]
        d = int(rows[k]['offset'])%2
        graph[v[a]].append((v[b],d))
        graph[v[b]].append((v[a],d))
    seen = {}
    for u in v.values():
        if u in seen:
            continue
        q = [u]
        seen[u] = (u,0)
        for a in q:
            for b,d in graph[a]:
                target = (u,seen[a][1]^d)
                if b not in seen:
                    seen[b] = target
                    q.append(b)
                if seen[b]!=target:
                    return None
    return {k:seen[v[a]][1]^seen[v[b]][1] for k in hold for a,b in [coords[k]]
            if v[a]!=v[b] and seen[v[a]][0]==seen[v[b]][0]}


def scan(g,real=False):
    tr,fu = [merges(g,labels) for n,labels in (train,full)]
    train_count,full_count,max_forced = Counter(),Counter(),Counter()
    log = {}
    for p,joins in options:
        m = 1+max(p)
        visit = combine(train[0],tr,joins)
        if real:
            forecasts = direct(p)
            assert (forecasts is None)==(visit is None)
        if visit is None:
            continue
        train_count[m]+=1
        if combine(full[0],fu,joins) is None:
            continue
        full_count[m]+=1
        forced = {}
        owner = dict(zip(bodies,p))
        for k in hold:
            a,b = coords[k]
            if owner[a[0]]==owner[b[0]] and g[a]==g[b]:
                continue
            u,x = train[1][a]
            v,y = train[1][b]
            r,z = visit(u)
            s,t = visit(v)
            if r==s:
                forced[k] = x^y^z^t
                assert forced[k]==int(rows[k]['offset'])%2
        if real:
            assert forecasts==forced
            log[''.join(map(str,p))] = sorted(forced)
        max_forced[m] = max(max_forced[m],len(forced))
    lo = min(full_count)
    return dict(train=train_count,full=full_count,best=max_forced,minimum=lo,
                survivors=full_count[lo],maximum=max(max_forced.values()),log=log)


if __name__=='__main__':
    obs = scan(glyph,True)
    prior = json.loads((out/'sharing.json').read_text())
    assert set(obs['log'])=={p for ps in prior['feasible'].values() for p in ps}
    print({k:v for k,v in obs.items() if k!='log'},flush=True)
    stats = defaultdict(Counter)
    for g in draws():
        row = scan(g)
        for key in ('minimum','survivors','maximum'):
            stats[key][row[key]]+=1
        for key in ('train','full','best'):
            for j in range(1,8):
                stats[key+str(j)][row[key][j]]+=1
    print(stats['minimum'],stats['maximum'])
    (out/'transfer.json').write_text(json.dumps(dict(observed=obs,null=stats),indent=1)+'\n')
