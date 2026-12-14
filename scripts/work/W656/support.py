"""One or more measured steps in every triangle, pointwise unique actions."""
from collections import Counter
from time import process_time as cpu
from pack import OUT, rng, save, verify, rows
from minimum import load, strict


def blocks(arcs,removed,k,rand):
    rem = set(arcs)
    used = set()
    groups = []
    # Number of demanded arc identifications still required.
    budget = len(rem)-27*k
    deg = Counter(x for pair in arcs for x in pair)
    while budget:
        # Saturated endpoint benefits from pairing an incoming and outgoing arc.
        peak = max(deg.values())
        if removed in rem:
            u,v = removed
        else:
            top = [a for a in sorted(rem) if max(map(deg.get,a))==peak]
            if not top:
                return
            u,v = rand.choice(top)
        choices = []
        for x,y,z in ((u,v,w) for w in range(83) if w not in (u,v)):
            if (y,z) in used or (z,x) in used:
                continue
            gain = int((y,z) in rem)+int((z,x) in rem)
            if not 0<gain<=budget:
                continue
            delta = Counter(i for a in [(x,y),(y,z),(z,x)] if a in rem for i in a)
            delta.subtract([x,y,z])
            score = sum(d*(1000*max(0,deg[i]-k+1)+deg[i]) for i,d in delta.items())
            choices.append((score,rand.random(),z,delta))
        if not choices:
            return
        _,__,w,delta = max(choices)
        deg.subtract(delta)
        tri = {(u,v),(v,w),(w,u)}
        budget -= len(tri&rem)-1
        used.update(tri)
        rem -= tri
        groups.append((u,v,w))
    if max(deg.values())>k:
        return
    return groups+sorted(rem),used|rem


def color(units,k,rand,cap=27):
    """Balanced rows by random swaps minimizing repeated sites."""
    counts = [[0]*83 for _ in range(k)]
    order = sorted(units,key=lambda a:(-len(a),rand.random()))
    groups = [[] for _ in range(k)]
    for a in order:
        r = min((sum(counts[r][x] for x in a),len(g),rand.random(),r)
                for r,g in enumerate(groups) if len(g)<cap)[-1]
        groups[r].append(a)
        for x in a:
            counts[r][x]+=1
    bad = {i for i,c in enumerate(counts) if max(c)>1}
    for step in range(4000):
        if not bad:
            return groups,step
        r = rand.choice(sorted(bad))
        g = groups[r]
        i = rand.choice([i for i,a in enumerate(g) if any(counts[r][x]>1 for x in a)])
        a = g[i]
        best = None
        for _ in range(80):
            s = rand.randrange(k)
            if s==r:
                continue
            j = rand.randrange(cap)
            b = groups[s][j]
            delta = (sum(counts[s][x]-counts[r][x]+1 for x in a if x not in b)
                    +sum(counts[r][x]-counts[s][x]+1 for x in b if x not in a))
            if best is None or delta<best[0]:
                best = (delta,s,j)
            if delta<0:
                break
        delta,s,j = best
        if delta>0 and rand.random()>.02:
            continue
        b = groups[s][j]
        groups[s][j],g[i] = a,b
        for t,old,new in [(s,b,a),(r,a,b)]:
            for x in old:
                counts[t][x]-=1
            for x in new:
                counts[t][x]+=1
            if max(counts[t])>1:
                bad.add(t)
            else:
                bad.discard(t)
    return None,4000


def complete(groups,used,rand,distinct_fixed=True):
    used = used.copy()
    bank = []
    for row in sorted(groups,key=lambda g:-sum(len(a)==3 for a in g)):
        ready = [a for a in row if len(a)==3]
        singles = [a for a in row if len(a)==2]
        pool = sorted(set(range(83))-{x for a in row for x in a})
        rand.shuffle(pool)
        adj = [[w for w in pool if (v,w) not in used and (w,u) not in used]
               for u,v in singles]
        if distinct_fixed:
            adj += [[w for w in pool if (w,w) not in used]]*2
        owner = {}
        def augment(i,seen):
            for w in adj[i]:
                if w not in seen:
                    seen.add(w)
                    if w not in owner or augment(owner[w],seen):
                        owner[w] = i
                        return True
            return False
        for i in sorted(range(len(adj)),key=lambda i:len(adj[i])):
            if not augment(i,set()):
                return
        for w,i in owner.items():
            if i>=len(singles):
                used.add((w,w))
            else:
                u,v = singles[i]
                ready.append((u,v,w))
                used.update(((v,w),(w,u)))
        bank.append(ready)
    return bank


def supported(bank,arcs):
    return all(any(a in arcs for a in ((x,y),(y,z),(z,x)))
               for g in bank for x,y,z in g)


def main():
    packet = load()
    arcs,pay = [set((x,y) for b in packet for x,y in zip(b[t:],b[t+1:])) for t in (0,1)]
    removed, = arcs-pay
    for k in (31,27,30,29,28,26,25,24,23,22,21,20,19):
        start = cpu()
        fails = Counter()
        for i in range(128):
            if cpu()-start>890:
                break
            rand = rng('support'+str(k),i)
            b = blocks(arcs,removed,k,rand)
            if b is None:
                fails['merge']+=1
                continue
            units,used = b
            groups,steps = color(units,k,rand)
            if not groups:
                fails['color']+=1
                continue
            bank = complete(groups,used,rand)
            if not bank:
                fails['fill']+=1
                continue
            p = rows(bank,83,False)
            strict(p)
            verify(p,arcs,83,k,True)
            assert supported(bank,pay)
            sole = next(c for g in bank for x,y,z in g
                        for c in [{(x,y),(y,z),(z,x)}&pay] if len(c)==1)
            assert not supported(bank,pay-sole)
            save('support'+str(k),dict(triples=bank,steps=steps,fails=fails,cpu=cpu()-start))
            break
        print(k,dict(fails),cpu()-start,flush=True)


if __name__=='__main__':
    main()
