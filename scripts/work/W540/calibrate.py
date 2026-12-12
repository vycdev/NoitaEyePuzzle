"""Minimum span of a complete joint-partition subsequence, N1 and N."""
import json
import time
from itertools import combinations
from collections import Counter,defaultdict
from pathlib import Path
from .screen import OUT,eyes,rng,draw,locate,encode
from .replay import pattern
from .gaps import bits

INF = 999


def template(s):
    return sorted([tuple(i for i,v in enumerate(s) if v==t)
                   for t,n in Counter(s).items() if n>1],key=lambda q:(-len(q),q))


def finish(s,w,positions):
    # For each free block the current endpoints bound the next possible cell.
    a = min(positions)
    b = max(positions)
    reserved = {w[v] for v in positions.values()}
    order = [i for i in range(len(s)) if i not in positions]
    def visit(todo):
        if not todo:
            return tuple(positions[i] for i in range(len(s)))
        choices = []
        for i in todo:
            lo = max((v+i-j for j,v in positions.items() if j<i),default=i)
            hi = min((v+i-j for j,v in positions.items() if j>i),default=len(w)-len(s)+i)
            cand = [p for p in range(lo,hi+1) if w[p] not in reserved]
            if not cand:
                return None
            if i<a:
                cand.reverse()
            choices.append((len(cand),i,cand))
        # Choose exterior singletons first, closest to the interior.
        _,i,cand = min(choices,key=lambda z:(a<=z[1]<=b,z[0],z[1]))
        remaining = [j for j in todo if j!=i]
        best = None
        for p in cand:
            positions[i]=p
            reserved.add(w[p])
            result = visit(remaining)
            reserved.remove(w[p])
            del positions[i]
            if result and (not best or result[-1]-result[0]<best[-1]-best[0]):
                best=result
                if a<=i<=b:
                    break
                if best[-1]-best[0]==positions[b]-positions[a]+a+len(s)-1-b:
                    break
        return best
    return visit(order)


def optimize(s,w,groups,by_count):
    domains = []
    for g in groups:
        pool = []
        for pos in by_count[len(g)]:
            if pos[0]<g[0] or len(w)-pos[-1]<len(s)-g[-1]:
                continue
            if all(pos[i]-pos[i-1]>=g[i]-g[i-1] for i in range(1,len(g))):
                pool.append(pos)
        if not pool:
            return None
        domains.append((g,pool))
    domains.sort(key=lambda t:len(t[1]))
    # Reachability masks from each possible bound on an individual position.
    limits = []
    for g,pool in domains:
        same = defaultdict(int)
        fields = {}
        for j,i in enumerate(g):
            ends = [0]*len(w)
            for k,p in enumerate(pool):
                ends[p[j]-i] |= 1<<k
                if not j:
                    same[w[p[0]]] |= 1<<k
            for z in range(1,len(ends)):
                ends[z] |= ends[z-1]
            fields[i]=ends
        limits.append((same,fields))
    def visit(todo,placed):
        if not todo:
            return finish(s,w,placed)
        i = min(todo,key=lambda q:bin(todo[q]).count('1'))
        src,opts = domains[i]
        best = None
        for k in bits(todo[i]):
            p = opts[k]
            nxt = {}
            for j,mask in todo.items():
                if i==j:
                    continue
                same,fields = limits[j]
                mask &= ~same.get(w[p[0]],0)
                for u,v in zip(src,p):
                    diff = v-u
                    for a,vec in fields.items():
                        if a<u:
                            mask &= vec[diff]
                        elif diff:
                            mask &= ~vec[diff-1]
                    if not mask:
                        break
                if not mask:
                    break
                nxt[j] = mask
            else:
                x = visit(nxt,{**placed,**dict(zip(src,p))})
                if x and (not best or x[-1]-x[0]<best[-1]-best[0]):
                    best=x
        return best
    return visit({i:(1<<len(q))-1 for i,(g,q) in enumerate(domains)},{})


def indexes(w,counts):
    by = defaultdict(list)
    for i,c in enumerate(w):
        by[c].append(i)
    return {n:[p for ix in by.values() if len(ix)>=n for p in combinations(ix,n)] for n in counts}


def controls():
    for i in range(200):
        r = rng('opt',i)
        s,w = r.choices(range(4),k=6),r.choices(range(6),k=10)
        g = template(s)
        x = optimize(s,w,g,indexes(w,set(map(len,g))))
        v = min((p[-1]-p[0]+1 for p in combinations(range(10),6)
                 if pattern(s)==pattern([w[j] for j in p])),default=INF)
        assert v==(x[-1]-x[0]+1 if x else INF)


def score(packet,menu):
    best = INF
    witnesses = []
    for name,b in packet.items():
        for step in (1,-1):
            w = b[::step]
            index = indexes(w,(2,3,5))
            for d,k,s,g in menu:
                p = optimize(s,w,g,index)
                if p:
                    assert pattern(s)==pattern([w[j] for j in p])
                    assert all(a<b for a,b in zip(p,p[1:]))
                    span = p[-1]-p[0]+1
                    best = min(span,best)
                    witnesses.append([name,step,d,k,span,[j if step==1 else len(b)-1-j for j in p]])
    return best,witnesses


def mask(bodies):
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    fixed = {name:set() for name in bodies}
    for row in atlas['rows']:
        for short,(a,b) in zip(row['bodies'],row['coordinates']):
            n = ('east' if short[0]=='E' else 'west')+short[1:]
            fixed[n].update(range(a,b))
    assert sum(map(len,fixed.values()))==363
    return {n:sorted(set(range(24,len(x)))-fixed[n]) for n,x in bodies.items()}


def draw_n(bodies,free,i):
    r = rng('N',i)
    result = {}
    for n,b in bodies.items():
        y = b.copy()
        while True:
            vals = [b[j] for j in free[n]]
            r.shuffle(vals)
            for j,v in zip(free[n],vals):
                y[j] = v
            if all(a!=c for a,c in zip(y,y[1:])):
                result[n]=y
                break
    return result


def main():
    controls()
    b,_ = eyes()
    lines, = locate()[1]['quotation']
    menu = [(d,k,s,template(s)) for d in (1,-1) for k in 'LR'
            for s in [encode(lines[::d],k=='R')]]
    free = mask(b)
    obs,paths = score(b,menu)
    print(obs,paths,flush=True)
    out = dict(observed=obs,paths=paths,free={n:len(f) for n,f in free.items()})
    for arm in ['N1','N']:
        vals = []
        for i in range(999):
            packet = draw(b,i) if arm=='N1' else draw_n(b,free,i)
            vals.append(score(packet,menu)[0])
            if i in (9,99,499,998):
                print(arm,i+1,sum(v<=obs for v in vals),sum(v<INF for v in vals),
                      time.perf_counter()-start,flush=True)
        out[arm]=vals
    (OUT/'calibrate.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    start = time.perf_counter()
    main()
    print(time.perf_counter()-start)
