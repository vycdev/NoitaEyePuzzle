"""Local necessary differences. No full order or keystream search."""
from itertools import product, permutations
from functools import lru_cache
import json
from time import perf_counter
from trial import OUT,read,book,route,SIZES
def pop(x):
    return bin(x).count("1")



@lru_cache(None)
def options(n,w,a):
    # Starts of short column a, long column a and long successor b.
    # Place each other column in one of three gaps around a and b.
    b = (a+1)%w
    sizes = [len(range(i,n,w)) for i in range(w)]
    plus = [len(range(i,n+1,w)) for i in range(w)]
    others = [i for i in range(w) if i not in (a,b)]
    result = set()
    for before in (False,True):  # b before a
        if before:
            states = {(1,0,sizes[b],plus[b],0)}
        else:
            states = {(0,1,0,0,plus[a])}
        for j in others:
            new = states.copy()
            for u,v,x,y,z in states:
                new.add((u+1,v+1,x+sizes[j],y+plus[j],z+plus[j]))
                if before:
                    new.add((u+1,v,x+sizes[j],y+plus[j],z))
                else:
                    new.add((u,v+1,x,y,z+plus[j]))
            states = new
        result.update(states)
    return result


@lru_cache(None)
def audit_options(n,w,a):
    # Enumerate local predecessor sets directly without ordering within them.
    b = (a+1)%w
    others = [i for i in range(w) if i not in (a,b)]
    def starts(mask,N):
        q,r = divmod(N,w)
        return q*pop(mask)+pop(mask&((1<<r)-1))
    result = set()
    for gaps in product(range(3),repeat=len(others)):
        left = sum(1<<j for j,g in zip(others,gaps) if g==0)
        both = sum(1<<j for j,g in zip(others,gaps) if g<2)
        for U,V in [(left,both|(1<<a)),(both|(1<<b),left)]:
            result.add((pop(U),pop(V),starts(U,n),starts(U,n+1),starts(V,n+1)))
    return result


def charges(short,long,w,a,x,y,z,r,s):
    n = len(short)
    b = (a+1)%w
    first = short[x:x+len(range(a,n,w))][::r]
    same = long[y:y+len(range(a,n+1,w))][::r]
    after = long[z:z+len(range(b,n+1,w))][::s][int(b==0):]
    assert len(same)>=len(first) and len(after)>=len(first)
    def bad(u,v):
        return 30<=abs(u-v)<=53
    cost = sum(map(bad,first,after))
    arr = [cost]
    for i,c in enumerate(first):
        cost += bad(c,same[i])-bad(c,after[i])
        arr.append(cost)
    return arr


def audit_charges(short,long,w,a,x,y,z,r,s):
    # Independent addresses and population counts of bad prefix/suffix masks.
    n = len(short)
    def addr(j,N,off,d):
        h,i = divmod(j,w)
        return off+(h if d==1 else (N-1-i)//w-h)
    failure = [0,0]
    for j in range(a,n,w):
        val = short[addr(j,n,x,r)]
        for t,(pos,step) in enumerate(((y,r),(z,s))):
            other = long[addr(j+t,n+1,pos,step)]
            if min((val-other)%83,(other-val)%83)>29:
                failure[t] |= 1<<(j//w)
    return [pop(failure[0]&((1<<i)-1))+pop(failure[1]>>i)
            for i in range((n-1-a)//w+2)]


def local(short,long,w,audit=True):
    n = len(short)
    assert len(long)==n+1
    roles = {}
    cut = [[n]*(n+1) for _ in range(w)]
    total = 0
    for a in range(w):
        opts = options(n,w,a)
        if audit:
            assert opts==audit_options(n,w,a)
        for u,v,x,y,z in opts:
            for r,s in product([1,-1],repeat=2):
                vec = charges(short,long,w,a,x,y,z,r,s)
                if audit:
                    assert vec==audit_charges(short,long,w,a,x,y,z,r,s)
                total += 1
                key = (a,u,v,r,s)
                if key not in roles:
                    roles[key] = vec
                else:
                    roles[key] = list(map(min,roles[key],vec))
    # A common insertion cell in the longer intermediate grid, with all
    # local positions relaxed except for membership in the short grid.
    for (a,u,v,r,s),vec in roles.items():
        cut[a] = [min(old,vec[(t+w-1-a)//w]) for t,old in enumerate(cut[a])]
    return roles,min(map(sum,zip(*cut))),total


def aggregate(items,w):
    # A valid route covers each original, output and successor ordinal once.
    bins = [[10**6]*w for _ in range(3)]
    for key in items[0]:
        cost = sum(min(q[key]) for q in items)
        for j in range(3):
            bins[j][key[j]] = min(bins[j][key[j]],cost)
    return list(map(sum,bins))


def project(row,order,directions):
    return [row[i] for j in order for i in list(range(j,len(row),len(order)))[::directions[j]]]


def tests():
    count = 0
    for w in [2,3,4]:
        for n in range(w,3*w+1):
            p = [(37*i+9)%83 for i in range(n)]
            q = [(16*i+8)%83 for i in range(n+1)]
            roles,bound,_ = local(p,q,w)
            for order in permutations(range(w)):
                for directions in product([1,-1],repeat=w):
                    x,y = [None]*n,[None]*(n+1)
                    for plain,row in [(x,p),(y,q)]:
                        for i,c in zip(project(range(len(plain)),order,directions),row):
                            plain[i] = c
                    actual = min(sum(30<=abs(u-v)<=53 for u,v in zip(x,y[:t]+y[t+1:])) for t in range(n+1))
                    assert max(bound,*aggregate([roles],w))<=actual
                    count += 1
    for language in ['EN','FI']:
        stream = book(language)
        rows = []
        for n in SIZES:
            p,stream = stream[:n],stream[n:]
            rows.append([(x+i*i+16)%83 for i,x in enumerate(p)])
        for w,arm in [(4,'LZBZ'),(10,'BZLZ')]:
            enc = [[row[i] for i in route(len(row),arm)] for row in rows]
            for i,j in pairs:
                roles,b,_ = local(enc[i],enc[j],w,False)
                assert max(b,*aggregate([roles],w))==0
    return count


pairs = [(3,1),(2,6),(6,7)]


def main():
    start = perf_counter()
    out = dict(tiny=tests())
    rows = read()[2]
    for w in (4,10):
        data = [local(rows[i],rows[j],w) for i,j in pairs]
        singles = [max(h,*aggregate([r],w)) for r,h,_ in data]
        combined = [aggregate([data[0][0],data[k][0]],w) for k in (1,2)]
        result = dict(local_checks=sum(t for _,_,t in data),cut=[h for _,h,_ in data],
                      singles=singles,paired=combined,
                      lower=max(singles[0]+max(singles[1:]),*map(max,combined)))
        out[str(w)] = result
        print(w,result,flush=True)
    out['seconds'] = perf_counter()-start
    print(out['seconds'])
    (OUT/'ragged.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
