"""Certified lower bounds on fixed-position glyph substitutions at the matching stops."""
from collections import defaultdict, Counter
from functools import lru_cache
from itertools import combinations
from random import Random
from time import process_time, monotonic
import traces as T
import difference as D
from cycles import trim
from main import palette


def ends(p, t):
    # Zero-based linear code for a potentially editable wire position.
    return (9*t+p,9*(t-1)+p) if t else (p,)


def bad(groups, C):
    # For each problematic edge and each translation, which panels must be hit?
    allowed = [set((x+d)%82 for x in C) for d in range(82)]
    needed = defaultdict(list)
    reserved = set()
    for (g,v), group in groups.items():
        if len(set(z for p,z in group))<=1:
            continue
        masks = {sum(1<<p for p,z in group if z not in translated) for translated in allowed}
        if 0 in masks:
            continue
        t = v-83
        needed[t].append([x for x in masks if not any(y!=x and (x&y)==y for y in masks)])
        for p,z in group:
            reserved.update(ends(p,t))
    return needed,reserved


def dp(needed):
    # No optimal edit is outside the endpoints of some failing group.
    candidates = defaultdict(int)
    for t, reqs in needed.items():
        for masks in reqs:
            for m in masks:
                candidates[t] |= m
                if t:
                    candidates[t-1] |= m
    prev = {0:0}
    for t in range(max(needed,default=-1)+1):
        possible = {x for x in range(512)
                    if all(any((x & m)==m for m in masks) for masks in needed.get(t,[]))}
        nxt = {}
        for m in range(512):
            if m & ~candidates[t]:
                continue
            best = min((score for last,score in prev.items() if last|m in possible),default=None)
            if best is not None:
                nxt[m] = best+m.bit_count()
        prev = nxt
    return min(prev.values())


def clauses(back,C):
    # Independent route. Every inclusion-minimal non-translatable observation
    # subset gives one hyperedge on the glyphs which could affect that subset.
    signatures = {z:{(z-x)%82 for x in C} for z in range(82)}
    out = []
    reserve = set()
    for t in reversed(range(max(map(len,back)))):
        row = defaultdict(list)
        for p,seq in enumerate(back):
            if t<len(seq):
                g,z = seq[t]
                row[g].append((p,z))
        for group in row.values():
            if set.intersection(*(signatures[z] for p,z in group)):
                continue
            for p,z in group:
                reserve.add(9*t+p)
                if t>0:
                    reserve.add(9*t+p-9)
            # At a given clock, the same panel index occurs at most once.
            minimal = []
            for n in range(2,len(group)+1):
                for sub in combinations(group,n):
                    panels = {p for p,z in sub}
                    if any(s<=panels for s in minimal):
                        continue
                    if not set.intersection(*(signatures[z] for p,z in sub)):
                        minimal.append(panels)
                        out.append(frozenset(9*i+p for i in [t-1,t] if i>=0 for p in panels))
    return out,reserve


def hitting(edges):
    # Complete recursion, branching only on distinct coverage masks.
    cover = defaultdict(int)
    for i,e in enumerate(edges):
        for x in e:
            cover[x] |= 1<<i
    @lru_cache(None)
    def cost(left):
        if not left:
            return 0
        e = edges[next(D.members(left))]
        return 1+min(cost(tail) for tail in {left & ~cover[x] for x in e})
    return cost((1<<len(edges))-1)


def pack(groups,blocked,C,deadline,nmax):
    masks = [D.bits((z-x)%82 for x in C) for z in range(82)]
    certs = []
    reason = 'count'
    for _ in range(nmax):
        graph,events = {},{}
        for e,group in groups.items():
            t = e[1]-83
            # One representative per distinct unmasked value suffices.
            reps = {z:p for p,z in group if blocked.isdisjoint(ends(p,t))}
            if not reps:
                continue
            b = T.ALL
            for z in reps:
                b &= masks[z]
            assert b
            graph[e] = b
            events[e] = [9*t+p for z,p in reps.items()]
        # No branching here. A path contradiction is sufficient but optional.
        s = D.Solver(82,limit=0,seconds=deadline-process_time())
        try:
            sol,proof = s.solve(graph)
        except D.Cap:
            reason = 'no_path_proof' if process_time()<deadline else 'time'
            break
        if sol is not None:
            reason = 'no_path_proof'
            break
        assert proof[1]=='empty'
        steps,used = trim(proof[0])
        coords = sorted(x for e in used if e in graph for x in events[e])
        certs.append([coords,steps])
        for x in coords:
            blocked.update(ends(x%9,x//9))
    return certs,reason


def verify(certs,reserve,back,C):
    # Recreate the proof from event coordinates, without the producer's grouping.
    pool = set(reserve)
    for coords,steps in certs:
        edges = {}
        for x in reversed(coords):
            assert x not in pool and (x<9 or x-9 not in pool)
            t,p = divmod(x,9)
            g,z = back[p][t]
            edges.setdefault((g,t+83),set(range(82))).intersection_update(
                d for d in range(82) if (z-d)%82 in C)
        D.verify(82,edges,None,(steps,'empty',None))
        pool.update(coords)
        pool.update(x-9 for x in coords if x>=9)


def bound(ev,back,C,deadline,nmax=40):
    groups = T.grouped(ev)
    needed,blocked = bad(groups,C)
    conflicts,reserve = clauses(back,C)
    local = dp(needed)
    assert blocked==reserve and hitting(conflicts)==local
    certs,reason = pack(groups,blocked,C,deadline,nmax)
    verify(certs,reserve,back,C)
    return dict(local=local,cycles=len(certs),bound=local+len(certs),
                minimal_conflicts=len(conflicts),stop=reason),certs


def controls():
    rng = Random(746)
    stats = Counter()
    for _ in range(96):
        C = list(range(rng.randrange(12,40)))
        ev = [[(rng.randrange(2),rng.randrange(82)) for t in range(3)] for p in range(3)]
        needed,blocked = bad(T.grouped(ev),C)
        conflicts,reserve = clauses(ev,C)
        exact = min(len(s) for n in range(10) for s in combinations([9*t+p for t in range(3)
                    for p in range(3)],n) if all(not e.isdisjoint(s) for e in conflicts))
        assert exact==dp(needed)==hitting(conflicts) and reserve==blocked
        stats['tiny']+=1
    # Deliberately change 24 distinct wire positions without making any doubles.
    for conf in T.configs():
        st = conf[1]
        B,fp,F,_,_ = T.material(conf,max(T.LENGTHS)-st)
        for lang,rule in T.CELLS:
            C = palette(lang,rule)
            text = T.book(lang)
            h = [rng.randrange(82) for _ in B]
            k = [rng.randrange(82) for _ in F]
            wires = []
            for p,n in enumerate(T.LENGTHS):
                w = [T.L.C0[p],66,5][:st]
                prev = fp
                a = rng.randrange(len(text)-n)
                for t,c in enumerate(text[a:a+n-st]):
                    z = C[T.L.ALPHA[lang].index(c)]+h[prev]+k[t]
                    prev = [x for x in B if x!=prev][int(F[t,z%82])]
                    w.append(prev)
                wires.append(w)
            coords = [(p,i) for p,w in enumerate(wires) for i in range(st,len(w))]
            for p,i in rng.sample(coords,24):
                w = wires[p]
                forbidden = {w[i], w[i-1], w[i-1] if i>st else fp}
                if i+1<len(w):
                    forbidden.add(w[i+1])
                w[i] = rng.choice([x for x in B if x not in forbidden])
            ev,back = T.trace(conf,wires)
            # Short control cap. Only a proved lower bound can fail this check.
            result,certs = bound(ev,back,C,process_time()+.20,nmax=2)
            assert result['bound']<=24
            stats['perturbed']+=1
            stats['plant_local']+=result['local']
            stats['plant_cycles']+=len(certs)
    return dict(stats)


def run():
    begin, wall = process_time(),monotonic()
    report = dict(controls=controls(),cells={})
    print(report,flush=True)
    wires = T.inputs()
    proofs = {}
    for conf in T.configs():
        ev,back = T.trace(conf,wires)
        for lang,rule in T.CELLS:
            key = '/'.join((T.label(conf),lang,rule))
            start = process_time()
            deadline = start+(1470-(start-begin))/(48-len(proofs))
            result,certs = bound(ev,back,palette(lang,rule),deadline)
            result.update(cpu=process_time()-start)
            print(key,result,flush=True)
            report['cells'][key] = result
            proofs[key] = certs
    report.update(cpu=process_time()-begin,wall=monotonic()-wall)
    assert report['cpu']<1500
    T.save('robust',report)
    for i,chunk in enumerate((list(proofs)[:24],list(proofs)[24:])):
        T.save('robust_proofs'+str(i),{k:proofs[k] for k in chunk})


if __name__ == '__main__':
    run()
