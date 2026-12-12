"""Enumerate the complete ending permutation orbit using only ranks and equality."""
import json,time,hashlib
from itertools import permutations, product
from collections import defaultdict
from screen import OUT,load,plant
from replay import strings,tag,read

# Each tuple gives the columns of the named returns in this order:
# (I,P), (I1,I2,P), (I,L,M,S,Ä), (S,Ä).
def patterns(k):
    return [x for x in permutations(range(5),[2,3,5,2][k]) if k!=1 or x[0]<x[1]]

PATS = list(map(patterns,range(4)))
ACTUAL = ((4,1),(2,4,3),(1,2,3,0,4),(0,3))
IDX = [dict(zip(g,range(len(g)))) for g in PATS]

def mask(v):
    return sum(1<<x for x in set(v))

def placements(v,signs,exclude,k,only):
    # Intervals between anchors must supply private signs in increasing order.
    loc = [[i for i,c in enumerate(v) if c==x] for x in signs]
    distinct = set()
    for pos in product(*loc):
        if k==1 and pos[0]>pos[1]:
            continue
        order = sorted(range(len(pos)),key=pos.__getitem__)
        cuts = [-1]+sorted(pos)+[len(v)]
        pools = [mask(v[l+1:h])&~exclude for l,h in zip(cuts,cuts[1:])]
        for cols in ([ACTUAL[k]] if only else PATS[k]):
            if any(cols[i]>cols[j] for i,j in zip(order,order[1:])):
                continue
            marks = [-1]+sorted(cols)+[5]
            parts = []
            for p,l,h in zip(pools,marks,marks[1:]):
                n = h-l-1
                if n>0:
                    if bin(p).count('1')<n:
                        break
                    parts.extend([p]*n)
            else:
                distinct.add((IDX[k][cols],tuple(sorted(parts))))
    return distinct

def fit(pools,taken):
    # Augmenting paths on anonymous cells. Sorting each block's chosen signs
    # by first available occurrence recovers its required order.
    owner = {}
    def place(i):
        nonlocal seen
        choices = pools[i]&~taken
        while choices&~seen:
            x = choices&~seen
            bit = x&-x
            seen |= bit
            if bit not in owner or place(owner[bit]):
                owner[bit] = i
                return True
        return False
    for i in range(len(pools)):
        seen = 0
        if not place(i):
            return False
    return True

def options(v,a,banned,only):
    halves = [defaultdict(set),defaultdict(set)]
    for p in (set(v[0])&set(v[1]))-banned:
        omit = mask(banned|{p})
        z = placements(v[0],(a[4],p),omit,0,only)
        if z:
            y = placements(v[1],(a[4],a[6],p),omit,1,only)
            for (i,u),(j,t) in product(z,y):
                halves[0][i*30+j].add((1<<p,u+t))
    if halves[0]:
        for s,e in permutations(sorted((set(v[2])&set(v[3]))-banned),2):
            omit = mask(banned|{s,e})
            z = placements(v[3],(s,e),omit,3,only)
            if z:
                y = placements(v[2],(a[4],a[2],a[3],s,e),omit,2,only)
                for (i,u),(j,t) in product(y,z):
                    halves[1][i*20+j].add(((1<<s)|(1<<e),u+t))
    return halves

def combine(halves,good):
    for l,left in halves[0].items():
        for r,right in halves[1].items():
            code = 2400*l+r
            if good[code]:
                continue
            for (x,u),(y,t) in product(left,right):
                if not x&y and fit(u+t,x|y):
                    good[code]=1
                    break

def packets(w,bounds,b):
    for ps,a,interval in bounds:
        v = [w[p][l:h] for p,(l,h) in zip(ps,interval)]
        for t in (sorted(set.intersection(*map(set,v))-set(a)) if b else [None]):
            yield [x[x.index(t)+1:] if b else x for x in v],a,set(a)|({t} if b else set())

def orbit(w,bounds,b,only=False):
    good = bytearray(1440000)
    n = 0
    for v,a,ban in packets(w,bounds,b):
        if all(len(x)>=5 for x in v):
            n+=1
            combine(options(v,a,ban,only),good)
    return good,n

def index(pat):
    i,j,k,l = [m[t] for m,t in zip(IDX,pat)]
    return ((i*30+j)*120+k)*20+l

def controls(head):
    for i in range(24):
        w,_,d,b,order = plant(head,i)
        a = w[order[0]][d:d+11]
        spec = [(order,a,[(d+11,d+16+b)]*4)]
        assert orbit(w,spec,b)[0].count(1)==2 and orbit(w,spec,b,True)[0][index(ACTUAL)]
        p = order[3]
        j = d+14+b
        y = next(x for x in range(83) if x not in set().union(*(set(w[q][d:d+16+b]) for q in order)))
        w[p] = w[p][:j]+(y,)+w[p][j+1:]
        assert not any(orbit(w,spec,b)[0])

def main():
    tic = time.monotonic()
    head,w = load()
    controls(head)
    raw = read()
    hits = json.loads((OUT/'exact.json').read_text())['stats']
    bounds = json.loads((OUT/'bounds.json').read_text())['bounds']
    joint = bytearray(1440000)
    stats = []
    for b in (0,1):
        ps = hits[b]['best']['panels']
        paths = hits[b]['best']['paths']
        y = [raw[p][j] for p,z in zip(ps,paths) for j in z]
        t = [x for s in strings(b) for x in tag(s)]
        assert [y.index(x) for x in y]==[t.index(x) for x in t]
        opt = max(z[-1]-z[0]-15-b for z in paths)
        for limit in sorted({opt-1,opt,83}):
            g,n = orbit(w,bounds[str(limit+16+b)],b,only=limit!=83)
            assert g[index(ACTUAL)]==(limit>=opt)
            if limit==83:
                joint = bytearray(x|y for x,y in zip(joint,g))
            row = dict(space=b,bound=limit,frames=len(bounds[str(limit+16+b)]),tails=n,
                       actual=g[index(ACTUAL)],orbit=g.count(1) if limit==83 else None)
            print(row,time.monotonic()-tic,flush=True)
            stats.append(row)
    data = dict(stats=stats,count=joint.count(1),hash=hashlib.sha256(joint).hexdigest(),
                seconds=time.monotonic()-tic)
    print(data)
    (OUT/'orbit.json').write_text(json.dumps(data)+'\n')

if __name__=='__main__':
    main()
