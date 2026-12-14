"""Synthetic only. How much of a known planted order is forced by supplied text?"""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from types import SimpleNamespace
import time

from shared import IDS, L, base, book, cell, rng, save, validate_deal
from constraints import graph, match, rotate, bits, masks, forward_table, join, forward
from screen import physical


def projected(c, M, xs, ys, arm, target, banned):
    # S: remove one unary value. F: remove one possible difference to the
    # anchor. This adds an edge even if they were previously disconnected.
    n = c.A
    full = (1<<n)-1
    unary, edges = {}, {}
    root = xs[0][0]
    if arm=='S':
        unary[target] = full ^ (1<<banned)
    else:
        a,b = sorted((root,target))
        d = banned if a==root else (-banned)%n
        edges[a,b] = (full ^ 1) & ~(1<<d)
    for t in range(1,max(map(len,xs))):
        obs = {}
        for x,y in zip(xs,ys):
            if t < len(x):
                i = x[t-1]
                obs[i] = obs.get(i,full) & M[y[t]][x[t]]
        if arm=='S':
            for i,rs in obs.items():
                unary[i] = unary.get(i,full) & rotate(rs,-c.tape[t],n)
        elif len(obs)==2:
            i,j = sorted(obs)
            diff = 0
            for v in bits(obs[i]):
                diff |= rotate(obs[j],-v,n)
            edges[i,j] = edges.get((i,j),full^1) & diff
    ans = match(unary) if arm=='S' else graph(n,edges)
    if ans is None:
        return None
    if arm=='F':
        ans = {i:(v-ans[root])%n for i,v in ans.items()}
    rest = list(set(range(n))-set(ans.values()))
    return [ans[i] if i in ans else rest.pop() for i in range(n)]


def explicit(c, tab, xs, ys, arm, target, banned):
    # Distinct implementation. Expose a digit and actual row choices for
    # each shared clock, commit bindings, and check all unbound images.
    n = c.A
    assigned = {xs[0][0]:0} if arm=='F' else {}
    used = set(assigned.values())
    todo = []
    for t in range(1,max(map(len,xs))):
        roles = [(x[t-1],[r for r in tab[x[t]][y[t]] if r < n])
                 for x,y in zip(xs,ys) if t<len(x)]
        if arm=='F' and (len(roles)==1 or roles[0][0]==roles[1][0]):
            assert set(roles[0][1]) & set(roles[-1][1])
            continue  # choose digit after resolving the order
        names, options = zip(*roles)
        todo.append((t,names,list(product(*options))))

    def solve(left):
        # Always branch within the pinned component while still possible.
        chosen, weight = None, None
        for e in left:
            t, names, options = e
            zeros = sum(i not in assigned for i in names)
            priority = (zeros, target not in names, len(options))
            if chosen is None or priority < weight:
                weight, chosen = priority, e
        if chosen is None:
            free = set(range(n)) - used
            if target not in assigned:
                if not free-{banned}:
                    return None
                u = min(free-{banned})
                free.remove(u)
                end = {target:u}
            else:
                end = {}
            v = assigned.copy()
            v.update(end)
            return [v[i] if i in v else free.pop() for i in range(n)]
        t,names,options = chosen
        tail = [e for e in left if e is not chosen]
        bound = next((h for h,a in enumerate(names) if a in assigned),None)
        unique = set()
        for rows in options:
            if arm=='S':
                digits = [c.tape[t]]
            elif bound is None:
                digits = range(n)
            else:
                digits = [(rows[bound]-assigned[names[bound]])%n]
            for k in digits:
                ext = {}
                for i,r in zip(names,rows):
                    v = (r-k)%n
                    if i==target and v==banned:
                        break
                    if i in assigned:
                        if assigned[i] != v:
                            break
                    elif i in ext:
                        if ext[i] != v:
                            break
                    elif v not in used and v not in ext.values():
                        ext[i]=v
                    else:
                        break
                else:
                    # Future clocks cannot depend on this digit once the
                    # images are bound. Merge identical extensions.
                    key = tuple(ext.items())
                    if key in unique:
                        continue
                    unique.add(key)
                    assigned.update(ext)
                    used.update(ext.values())
                    out = solve(tail)
                    if out is not None:
                        return out
                    for i in ext:
                        used.remove(assigned.pop(i))
        return None
    return solve(todo)


def verify(c,xs,ys,arm,order,first,target,banned):
    assert order[target]!=banned
    if arm=='F':
        assert order[xs[0][0]]==0
    k = [c.tape[0]]
    for t in range(1,max(map(len,xs))):
        opts = [c.tape[t]] if arm=='S' else range(c.A)
        k.append(next(v for v in opts if all(
            t>=len(x) or c.Q[(order[x[t-1]]+v)%c.A][c.C[x[t]]]==y[t] for x,y in zip(xs,ys))))
    physical(c,xs,ys,arm,(first,order,k))


def forced(c,M,tab,xs,ys,arm,order,first):
    seen = set(xs[0][:-1]) | set(xs[1][:-1])
    if arm=='F':
        seen.remove(xs[0][0])
    fixed = set()
    for i in sorted(seen):
        banned = order[i] if arm=='S' else (order[i]-order[xs[0][0]])%c.A
        p = projected(c,M,xs,ys,arm,i,banned)
        q = explicit(c,tab,xs,ys,arm,i,banned)
        assert (p is None)==(q is None)
        if p is None:
            fixed.add(i)
        else:
            for v in (p,q):
                verify(c,xs,ys,arm,v,first,i,banned)
    return seen,fixed


def tiny():
    r = rng('project','tiny')
    checks = Counter()
    for _ in range(240):
        n = r.randrange(2,5)
        m = n+1
        q = [r.sample(range(m),m) for _ in range(n+1)]
        d = [[row.index(y) if row.index(y)<n else -1 for y in range(m)] for row in q]
        c = SimpleNamespace(A=n,Q=q,C=list(range(n)),D=d,tape=r.choices(range(n),k=4))
        M,tab = masks(c),forward_table(c)
        xs = [r.choices(range(n),k=r.randrange(2,5)) for _ in range(2)]
        order = r.sample(range(n),n)
        first = r.randrange(n+1)
        for arm in 'SF':
            k = c.tape if arm=='S' else r.choices(range(n),k=4)
            ys = [L.emit_y(c,first,order,k,x) for x in xs]
            seen,fixed = forced(c,M,tab,xs,ys,arm,order,first)
            choices = []
            for p in permutations(range(n)):
                if arm=='F' and p[xs[0][0]] != 0:
                    continue
                tapes = [c.tape] if arm=='S' else product([0],range(n),range(n),range(n))
                if any(all(L.emit_y(c,first,p,v,x)==y for x,y in zip(xs,ys)) for v in tapes):
                    choices.append(p)
            assert choices
            assert fixed == {i for i in seen if len({p[i] for p in choices})==1}
            checks[arm] += len(seen)
    return checks


def transposed(c, r, xs, ys, first, order, k):
    letters = sorted(set(xs[0][:-1]) & set(xs[1][:-1]))
    legal = []
    for a,b in combinations(letters,2):
        second = order.copy()
        second[a],second[b] = second[b],second[a]
        if all((i==j)==(order[i]==second[j]) for i,j in zip(xs[0][:-1],xs[1][:-1])):
            altered = L.emit_y(c,first,second,k,xs[1])
            if altered!=ys[1]:
                legal.append(altered)
    return r.choice(legal) if legal else None


def cohort():
    src = book()
    words = [i for i in range(len(src)-63) if i==0 or src[i-1]==29]
    same = defaultdict(list)
    for i in words:
        same[src[i:i+2]].append(i)
    for cid in IDS:
        c = cell(cid)
        for arm in 'SF':
            for rep in range(16):
                r = rng('project',cid,arm,rep)
                while True:
                    i = r.choice(words)
                    if c.frame==3:
                        j = r.choice(words)
                        while src[i]==src[j]:
                            j = r.choice(words)
                        break
                    poss = [j for j in same[src[i:i+2]] if src[i+2]!=src[j+2]]
                    if poss:
                        j = r.choice(poss)
                        break
                texts = [src[o:o+64] for o in (i,j)]
                order = r.sample(range(30),30)
                first = r.randrange(31)
                k = c.tape if arm=='S' else r.choices(range(30),k=64)
                wires = [L.encode_wire(c,[base.C0[p],66,5][:c.frame],first,order,k,x)
                         for p,x in zip((0,6),texts)]
                target = [L.trace(c,w) for w in wires]
                changed = transposed(c,r,texts,target,first,order,k)
                yield c,arm,rep,texts,order,first,k,wires,target,changed


def main():
    validate_deal()
    checks = tiny()
    print(checks,flush=True)
    t0 = time.process_time()
    results = []
    for c,arm,rep,texts,order,first,k,wires,target,changed in cohort():
        cid = c.cid
        M,tab = masks(c),forward_table(c)
        stages = []
        for ns in [(24,20),(40,40),(64,64)]:
            xs = [x[:n] for x,n in zip(texts,ns)]
            ys = [y[:n] for y,n in zip(target,ns)]
            for hit in (join(c,M,xs,ys,arm)[0],forward(c,tab,xs,ys,arm)):
                physical(c,xs,ys,arm,hit,wires)
            seen,fixed = forced(c,M,tab,xs,ys,arm,order,first)
            row = dict(observed=len(seen),fixed=len(fixed),unused=30-len(seen)-(arm=='F'))
            if changed is not None:
                neg = [ys[0],changed[:ns[1]]]
                row['altered'] = neg!=ys
                for x,y in zip(xs,neg):
                    for hit in (join(c,M,[x],[y],arm)[0], forward(c,tab,[x],[y],arm)):
                        physical(c,[x],[y],arm,hit)
                hit,why = join(c,M,xs,neg,arm)
                alt = forward(c,tab,xs,neg,arm)
                assert (alt is None)==(hit is None)
                if hit is not None:
                    for ans in (hit,alt):
                        physical(c,xs,neg,arm,ans)
                else:
                    assert row['altered']
                row['status']=why
            stages.append(row)
        results.append(dict(cid=cid,arm=arm,rep=rep,stages=stages))
        assert time.process_time()-t0 < 1500
        if rep==15 and arm=='F':
            print(cid,time.process_time()-t0,flush=True)
    save('power',dict(tiny=checks,cpu=time.process_time()-t0,rows=results))


if __name__ == '__main__':
    main()
