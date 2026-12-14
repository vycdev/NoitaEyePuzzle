"""Pair leftover demands, then color the resulting triangle multiset."""
from sparse import cpu, triangles, load, rng, save, verify, rows, Counter
from pack import OUT
from support import color
import json


def matching(rem,degree,k,rand):
    mates = {}
    needed = {x:d-k for x,d in degree.items() if d>k}
    for x in sorted(needed,key=needed.get,reverse=True):
        for _ in range(needed[x]):
            options = [(a,b) for a in rem if a[1]==x and a not in mates
                       for b in rem if b[0]==x and b not in mates and a[0]!=b[1]]
            if not options:
                return
            a,b = rand.choice(options)
            mates[a],mates[b] = b,a
    free = sorted(set(rem)-mates.keys())
    adj = {a:[b for b in free if (a[1]==b[0])!=(a[0]==b[1])] for a in free}
    # Search short alternating paths. Success checked directly.
    def augment(a,seen,depth):
        if depth==0:
            return False
        for b in adj[a]:
            if b not in seen and b not in mates:
                mates[a],mates[b] = b,a
                return True
        for b in adj[a]:
            if b not in seen and mates[b] not in seen:
                seen.update([b,mates[b]])
                if augment(mates[b],seen,depth-1):
                    mates[a],mates[b] = b,a
                    return True
        return False
    for a in sorted(free,key=lambda a:len(adj[a])):
        if a not in mates:
            augment(a,{a},1)
    for _ in range(5):
        if len(mates)==len(rem):
            break
        for v in adj.values():
            rand.shuffle(v)
        for a in free:
            if a not in mates:
                augment(a,{a},100)
    if len(mates)!=len(rem):
        return
    assert all(mates[b]==a for a,b in mates.items())
    return [(u,v,w) for (u,v),(x,w) in mates.items() if v==x]


def main():
    for t in (0,1):
        arcs = {(x,y) for b in load() for x,y in zip(b[t:],b[t+1:])}
        T = triangles(arcs)
        take = json.loads((OUT/f'fold{t}.json').read_text())['take']
        base = [tuple(x for x,y in T[i]) for i in take]
        rem = sorted(arcs-{a for i in take for a in T[i]})
        degree = Counter(x for e in rem for x in e)
        degree.update(x for tri in base for x in tri)
        for k in (19,27,30):
            start = cpu()
            cap = (331+k-1)//k
            counts = Counter()
            for i in range(1000):
                if cpu()-start>840:
                    break
                rand = rng('pair%d-%d'%(t,k),i)
                extra = matching(rem,degree,k,rand)
                if not extra:
                    counts['match']+=1
                    continue
                groups,steps = color(base+extra+[()]*(k*cap-331),k,rand,cap)
                if not groups:
                    counts['color']+=1
                    continue
                groups = [[a for a in g if a] for g in groups]
                assert sum(map(len,groups))==331 and max(map(len,groups))==cap
                verify(rows(groups,83,False),arcs,83,k,False)
                save('pair%d_%d'%(t,k),dict(triples=groups,cpu=cpu()-start,fails=counts,steps=steps))
                break
            print(t,k,counts,cpu()-start,flush=True)


if __name__=='__main__':
    main()
