"""Checked bounds on source exceptions. All rounding inflates edit capacity."""
from collections import Counter
import itertools
import time
from marker import A, LENGTHS, MENU, books, data, fifo, save
from collections import defaultdict

SCALE = 1000000


def ceil(a,b):
    return (a+b-1)//b


def observations(w,d):
    for i,row in enumerate(w):
        for t,y in enumerate(row):
            u = t-8+int(d[t%4])
            if u>=0:
                yield (i,u),(i,t),row[u],y


def cover_x(edges,labels,width):
    # All labels outside the sumset must be covered at every occurrence.
    counts = Counter(y for _,_,x,y in edges)
    degree = Counter(pos for u,v,_,_ in edges for pos in (u,v))
    needed = sum(sorted(counts[i] for i in labels)[:max(0,len(labels)-width)])
    return [needed,ceil(needed,max(degree.values())),cut(degree.values(),needed)]


def cut(charges,need):
    if need<=0:
        return 0
    for i,q in enumerate(sorted(charges,reverse=True)):
        need -= q
        if need<=0:
            return i+1
    raise AssertionError()


def charge_rows(edges,width,buckets=False):
    count = Counter((x,y) for _,_,x,y in edges)
    groups = defaultdict(set)
    for x,y in count:
        groups[x].add(y)
    paths = defaultdict(lambda:defaultdict(list))
    for x,G in groups.items():
        for i,j in itertools.permutations(sorted(G),2):
            paths[i][j].append(x)
    out = {}
    for i,g in paths.items():
        need = len(g)+1-width
        if need<=0:
            continue
        row = Counter()
        for j,ps in g.items():
            total = sum(1 if buckets else count[x,i]*count[x,j] for x in ps)
            for x in ps:
                mass = 1 if buckets else count[x,i]*count[x,j]
                for y in [i,j]:
                    row[x,y] += ceil(SCALE*mass,total*count[x,y])
        out[i] = need*SCALE,[(k,s) for k,s in enumerate(row[x,y] for _,_,x,y in edges) if s]
    return out


def verify(edges,width,rows):
    # Destroying one ordered endpoint must contribute at least SCALE.
    # Rebuild the inequalities by enumerating the actual pairs of child cells.
    idx = defaultdict(lambda:defaultdict(list))
    for k,(_,_,x,y) in enumerate(edges):
        idx[y][x].append(k)
    for i,(target,weights) in rows.items():
        calc = Counter()
        degree = 0
        for j in idx:
            ps = idx[i].keys() & idx[j].keys()
            if i==j or not ps:
                continue
            degree += 1
            paths = [pair for p in ps for pair in itertools.product(idx[i][p],idx[j][p])]
            for p in ps:
                left,right = idx[i][p],idx[j][p]
                # Check both weighting rules via cumulative edge capacities below.
                for k in left+right:
                    calc[k] += ceil(SCALE*sum(k in pair for pair in paths),len(paths))
        assert target==(degree+1-width)*SCALE
        assert calc==dict(weights)


def optimize(edges,rows,steps):
    if not rows:
        return 0,0,{}
    charges = [0]*len(edges)
    use = Counter()
    best,certificate = 0,{}
    need = 0
    # Repeatedly raise a violated anchor inequality for a putative k-edit cover.
    for t in range(steps+1):
        active = rows.keys() if t==0 else [pivot]
        for j in active:
            demand,cost = rows[j]
            use[j] += 1
            need += demand
            for k,v in cost:
                charges[k] += v
        bound = cut(charges,need)
        if t==0:
            baseline = bound
        if bound>best:
            best,certificate = bound,dict(use)
        top = set(sorted(range(len(edges)),key=charges.__getitem__,reverse=True)[:best])
        def slack(j):
            demand,cost = rows[j]
            return demand-sum(v for k,v in cost if k in top)
        pivot = max(rows,key=slack)
        if slack(pivot)<=0:
            break
    # Verify integer certificate by direct summation, separately from selection.
    mass = Counter()
    goal = 0
    for j,c in certificate.items():
        goal += c*rows[j][0]
        for k,v in rows[j][1]:
            mass[k] += v*c
    assert sum(v for _,v in mass.most_common(best-1))<goal
    return baseline,best,certificate


def tests():
    for _,_,d in MENU[:24]:
        edges = list(observations([[0,1,1,2,3,4,0,2,3,1,1,2,3,4]],d))
        for mode in [True,False]:
            rows = charge_rows(edges,3,mode)
            bound = optimize(edges,rows,10)[1]
            for k in range(bound):
                for drop in itertools.combinations(range(len(edges)),k):
                    active = [(x,y) for j,(_,_,x,y) in enumerate(edges) if j not in drop]
                    assert any(len({v for a,b in active for c,v in active if a==c and b==y})>3
                               for x,y in active)
    for _,texts in books():
        x = [list(map(A.index,s[:n-1])) for s,n in zip(texts,LENGTHS)]
        for m in MENU[:48]:
            w = [fifo(m,b,True) for b in x]
            edges = list(observations(w,m[2]))
            if m[1]=='x':
                assert cover_x(edges,range(83),59)==[0,0,0]
            else:
                assert not charge_rows(edges,59)


def main():
    start = time.perf_counter()
    tests()
    w = data()[2]
    result = []
    for _,_,d in MENU[:24]:
        edges = list(observations(w,d))
        x = cover_x(edges,range(83),59)
        cases = []
        for mode in [False,True]:
            rows = charge_rows(edges,59,mode)
            if not mode:
                verify(edges,59,rows)
            cases.append(optimize(edges,rows,150))
        result.append([d,x,*cases])
    save('exceptions.json',result)
    print(result[0][1],[r[:2] for r in result[0][2:]])
    print('min x',min(r[1][2] for r in result),'min y',min(max(r[2][1],r[3][1]) for r in result))
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
