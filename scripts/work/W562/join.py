"""Existence and minimax interleaving cost for a fixed common stem."""
from itertools import product, permutations, combinations
import time, json
from collections import Counter
from screen import OUT, load, plant, rng
from gaps import backwards
from replay import read, tag, strings

def candidates(rows,a,b,bound):
    # For each allowed first sign, greedy subsequence consumes the least room.
    options = []
    for v in rows:
        possible = {}
        for start,c in enumerate(v):
            if c!=a[0]:
                continue
            end = min(len(v),start+16+b+bound)
            path = [start]
            try:
                for x in a[1:]:
                    path.append(v.index(x,path[-1]+1,end))
            except ValueError:
                continue
            if end-path[-1]-1>=5+b:
                possible[end] = path
        options.append([(path,end) for end,path in possible.items()])
    for base in product(*options):
        paths,limits = zip(*base)
        if b:
            allowed = set.intersection(*(set(v[z[-1]+1:m]) for v,z,m in zip(rows,paths,limits)))-set(a)
            for x in sorted(allowed):
                yield [z+[v.index(x,z[-1]+1,m)] for v,z,m in zip(rows,paths,limits)],limits
        else:
            yield list(paths),limits

def solve(rows,a,b,bound):
    from intervals import suffix
    for paths,limits in candidates(rows,a,b,bound):
        used = set(rows[0][j] for j in paths[0])
        tails = [v[z[-1]+1:end] for v,z,end in zip(rows,paths,limits)]
        q = suffix(tails,a,used)
        if q:
            return [z+[z[-1]+1+j for j in y] for z,y in zip(paths,q)]

def check(rows,a,b,paths):
    s = strings(b)
    text,wire = [],[]
    for name,v,z in zip(s,rows,paths):
        assert len(name)==len(z) and z==sorted(set(z)) and tuple(v[j] for j in z[:11])==tuple(a)
        text.extend(tag(name))
        wire.extend(v[j] for j in z)
    assert all((text[i]==text[j])==(wire[i]==wire[j]) for i,j in combinations(range(len(text)),2))
    return max(z[-1]-z[0]-15-b for z in paths)

def backwards_filter(rows,a):
    # Last possible returns, no first-use code from forward implementation.
    allowed = []
    for v in rows:
        stop = []
        for pattern in [[None]*4+[a[4]],[None,None,a[4],None,a[6]],
                        [None,a[4],a[2],a[3],None],[None]*5]:
            j = len(v)
            for x in reversed(pattern):
                j-=1
                while j>=0 and x is not None and v[j]!=x:
                    j-=1
            for x in reversed(a):
                j-=1
                while j>=0 and v[j]!=x:
                    j-=1
            stop.append(j>=0)
        allowed.append(stop)
    return [o for o in permutations(range(4)) if all(allowed[p][i] for i,p in enumerate(o))]

def replay(rows,a,b):
    # Independent ending join. P, S and Ä are the new signs shared by two endings.
    v = []
    for r in rows:
        it = iter(range(len(r)))
        for x in a:
            j = next(h for h in it if r[h]==x)
        v.append(r[j+1:])
    for sep in (set.intersection(*map(set,v))-set(a) if b else [None]):
        tails = [r[r.index(sep)+1:] if b else r for r in v]
        forbid = set(a)|{sep}
        pp = (set(tails[0])&set(tails[1]))-forbid
        ss = (set(tails[2])&set(tails[3]))-forbid
        for p,s,e in product(pp,ss,ss):
            if len({p,s,e})!=3:
                continue
            if not (tails[2].index(s)<len(tails[2])-1-tails[2][::-1].index(e)
                    and tails[3].index(s)<len(tails[3])-1-tails[3][::-1].index(e)):
                continue
            plans = [[None,p,None,None,a[4]],[None,None,a[4],p,a[6]],
                     [s,a[4],a[2],a[3],e],[s,None,None,e,None]]
            # Reject an impossible fixed projection before filling any private signs.
            def projection(v,plan,blocked):
                cursor = 0
                for c in plan:
                    if c is None:
                        while cursor<len(v) and v[cursor] in blocked:
                            cursor+=1
                        cursor+=1
                    else:
                        try:
                            cursor = v.index(c,cursor)+1
                        except ValueError:
                            return False
                return cursor<=len(v)
            if not all(projection(v,plan,forbid|{p,s,e}) for v,plan in zip(tails,plans)):
                continue
            def backward(i,j,stop,blocked):
                if not all(projection(tails[k],plans[k],blocked) for k in range(i)):
                    return False
                if j<0:
                    if i==0:
                        return True
                    return backward(i-1,4,len(tails[i-1]),blocked)
                x = plans[i][j]
                r = tails[i]
                if x is not None:
                    for h in range(stop-1,j-1,-1):
                        if r[h]==x:
                            return backward(i,j-1,h,blocked)
                    return False
                # Check that all constrained earlier cells can precede h.
                lower = 0
                for c in plans[i][:j]:
                    if c is not None:
                        try:
                            lower = r.index(c,lower,stop)
                        except ValueError:
                            return False
                    lower+=1
                return any(r[h] not in blocked and backward(i,j-1,h,blocked|{r[h]})
                           for h in range(stop-1,lower-1,-1))
            if backward(3,4,len(tails[3]),forbid|{p,s,e}):
                return True
    return False

def controls(head):
    for i in range(24):
        r = rng('join',i)
        w,_,d,b,order = plant(head,i)
        rows = []
        for p in order:
            z = []
            for x in w[p][d:d+16+b]:
                if z and r.randrange(2):
                    z.append(r.choice([y for y in range(83) if y!=x and y!=z[-1]]))
                z.append(x)
            rows.append(z)
        a = w[order[0]][d:d+11]
        path = solve(rows,a,b,200)
        assert path and replay(rows,a,b)
        check(rows,a,b,path)
        bad = [w[p][d:d+16+b] for p in order]
        bad[1] = bad[1][:-1]+(next(y for y in range(83) if y not in bad[1]),)
        assert not solve(bad,a,b,200) and not replay(bad,a,b)

def main():
    tic = time.monotonic()
    head,w = load()
    controls(head)
    csv = read()
    chart = sorted({66}|set(x for v in csv for x in v))
    assert [tuple(map(chart.index,v)) for v in csv]==w
    info = json.loads((OUT/'gaps.json').read_text())
    target = {(tuple(ps),tuple(a),tuple(o)) for ps,kept in info['surviving'] for a,pos,o in kept}
    back = set()
    for ps in combinations(range(9),4):
        rows = [w[p] for p in ps]
        for a in backwards([v[:-5] for v in rows],11):
            for o in backwards_filter(rows,a):
                back.add((ps,a,o))
    assert target==back
    print('returns',len(back),time.monotonic()-tic,flush=True)
    stats = []
    for b in (0,1):
        costs = Counter()
        best = 200
        example = None
        for ps,a,o in sorted(target):
            panels = [ps[i] for i in o]
            rows = [w[p] for p in panels]
            path = solve(rows,a,b,200)
            assert bool(path)==replay(rows,a,b)
            if not path:
                continue
            hi = check(rows,a,b,path)
            lo = -1
            while hi-lo>1:
                mid = (hi+lo)//2
                q = solve(rows,a,b,mid)
                if q:
                    path = q
                    hi = check(rows,a,b,q)
                    assert hi<=mid
                else:
                    lo = mid
            costs[hi]+=1
            if hi<best:
                best = hi
                example = dict(panels=panels,paths=path)
        stats.append(dict(space=b,cost=costs,best=example))
        print(stats[-1],time.monotonic()-tic,flush=True)
    (OUT/'exact.json').write_text(json.dumps(dict(stats=stats,seconds=time.monotonic()-tic))+'\n')

if __name__=='__main__':
    main()
