"""Minimax skipped run length for otherwise arbitrary interleaving."""
import time,json
from itertools import product
from functools import lru_cache
from screen import OUT,load,plant
from join import check

def cost(z):
    return max(y-x-1 for x,y in zip(z,z[1:]))

@lru_cache(None)
def stems(v,a):
    def visit(path):
        j = len(path)
        if j==11:
            yield path
            return
        i = path[-1]+1 if path else 0
        while True:
            try:
                i = v.index(a[j],i,len(v)-15+j)
            except ValueError:
                return
            yield from visit(path+(i,))
            i+=1
    return tuple(visit(()))

def cases():
    _,w = load()
    for ps,k in json.loads((OUT/'gaps.json').read_text())['surviving']:
        for a,pos,o in k:
            yield [w[ps[i]] for i in o],tuple(a),[ps[i] for i in o]

def same_mask(rows,a):
    rel = [set(tuple(x-z[0] for x in z) for z in stems(v,a)) for v in rows]
    valid = set.intersection(*rel)
    # Independent lockstep intersection by trying all starts then shifting masks.
    bit = [{x:sum(1<<j for j,y in enumerate(v) if y==x) for x in a} for v in rows]
    starts = [[j for j,y in enumerate(v[:-15]) if y==a[0]] for v in rows]
    exists = False
    for z in product(*starts):
        left = 0
        for x in a[1:]:
            m = (1<<min(len(v)-j-5 for v,j in zip(rows,z)))-1
            for t,j in zip(bit,z):
                m &= t[x]>>j
            m >>= left+1
            if not m:
                break
            left+=(m&-m).bit_length()
        else:
            exists = True
            break
    assert bool(valid)==exists
    return bool(valid)

def returns_only(rows,a,b,bound):
    # Backward dynamic program retaining all positions from which a relaxed
    # suffix is reachable. No shared P, S, Ä or space restrictions here.
    need = [[None]*4+[a[4]],[None,None,a[4],None,a[6]],
            [None,a[4],a[2],a[3],None],[None]*5]
    for v,z in zip(rows,need):
        initial = list(a)+[None]*b+z
        allowed = (1<<len(v))-1
        for c in reversed(initial):
            if c is not None:
                allowed &= sum(1<<j for j,x in enumerate(v) if x==c)
            if not allowed:
                return False
            prop = 0
            for k in range(1,bound+2):
                prop |= allowed>>k
            allowed = prop
    return True

def bases(rows,a,b,bound):
    ends = []
    for v in rows:
        reachable = {}
        for z in stems(v,a):
            if cost(z)<=bound:
                reachable[z[-1]] = z
        if not reachable:
            return
        ends.append(reachable)
    if not b:
        yield ends,set(a)
        return
    sep = []
    for v,idx in zip(rows,ends):
        choices = {}
        for j,z in idx.items():
            for t in range(j+1,min(j+bound+2,len(v)-5)):
                if v[t] not in a:
                    choices.setdefault(v[t],{})[t] = z+(t,)
        sep.append(choices)
    for x in sorted(set.intersection(*map(set,sep))):
        yield [d[x] for d in sep],set(a)|{x}

def bounded(rows,a,b,d):
    from replay import tag,strings
    tags = [tag(s) for s in strings(b)]
    order = [2,1,0,3]
    for ends,used in bases(rows,a,b,d):
        # Equality classes among constrained cells, propagated to all suffixes.
        cells = [(i,j) for i in order for j in range(5)]
        labels = [t[-5:] for t in tags]
        fixed = {t:rows[0][j] for t,j in zip(tags[0][:-5],next(iter(ends[0].values())))}
        suffix = [[] for _ in rows]
        def possible(i):
            prev = set(suffix[i][-1:]) if suffix[i] else set(ends[i])
            v = rows[i]
            for t in labels[i][len(suffix[i]):]:
                prev = {j for j,x in enumerate(v) if (fixed[t]==x if t in fixed else x not in used)
                        and any(0<j-k<=d+1 for k in prev)}
                if not prev:
                    return False
            return True
        def walk(k):
            if k==20:
                return True
            i,j = cells[k]
            t = labels[i][j]
            fresh = t not in fixed
            v = rows[i]
            prior = suffix[i][-1:] if j else ends[i]
            for h,x in enumerate(v):
                if (x in used if fresh else x!=fixed[t]) or not any(0<h-u<=d+1 for u in prior):
                    continue
                suffix[i].append(h)
                if fresh:
                    fixed[t]=x
                    used.add(x)
                if all(possible(q) for q in order if len(suffix[q])<5) and walk(k+1):
                    return True
                if fresh:
                    del fixed[t]
                    used.remove(x)
                suffix[i].pop()
            return False
        if all(possible(i) for i in order) and walk(0):
            return [list(next(z for j,z in e.items() if 0<seq[0]-j<=d+1)+tuple(seq)) for seq,e in zip(suffix,ends)]

def controls(head):
    for i in range(24):
        w,_,d,b,order = plant(head,i)
        a = w[order[0]][d:d+11]
        rows = [w[p][d:d+16+b] for p in order]
        assert same_mask(rows,a)
        # One identical inserted sign in each panel, outside the stem inventory.
        y = next(x for x in range(83) if x not in set().union(*map(set,rows)) and x!=head)
        gap = i%(15+b)+1
        z = [v[:gap]+(y,)+v[gap:] for v in rows]
        path = bounded(z,a,b,1)
        assert path and max(map(cost,path))==1 and same_mask(z,a)
        check(z,a,b,path)
        assert not bounded(z,a,b,0)
        broken = z[:]
        new = next(x for x in range(83) if x not in z[1] and x!=head)
        broken[1] = z[1][:-1]+(new,)
        assert not bounded(broken,a,b,1)

def main():
    tic = time.monotonic()
    head,_ = load()
    controls(head)
    tests = list(cases())
    common = sum(same_mask(v,a) for v,a,ps in tests)
    stats = []
    for b in (0,1):
        for d in range(120):
            n = 0
            for v,a,ps in tests:
                if not all(any(cost(z)<=d for z in stems(r,a)) for r in v):
                    continue
                if not returns_only(v,a,b,d):
                    continue
                n+=1
                path = bounded(v,a,b,d)
                if path:
                    check(v,a,b,path)
                    assert max(map(cost,path))==d
                    stats.append(dict(space=b,minimum=d,panels=ps,paths=path))
                    break
            else:
                print(b,d,n,flush=True)
                continue
            break
    assert len(stats)==2
    below = [sum(returns_only(v,a,r['space'],r['minimum']-1) for v,a,ps in tests) for r in stats]
    assert below==[0,0]
    data = dict(common=common,returns_below=below,results=stats,seconds=time.monotonic()-tic)
    print(data)
    (OUT/'jumps.json').write_text(json.dumps(data)+'\n')

if __name__=='__main__':
    main()
