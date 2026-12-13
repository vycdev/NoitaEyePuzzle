"""Outer bounds on shared bijective numbering. No key enumeration or selection."""
import itertools, json, time, random
from functools import lru_cache
from trial import OUT, inputs, encode, SIZE, MENU
ALL=(1<<83)-1

@lru_cache(None)
def possibilities(n,w):
    q,r=divmod(n,w)
    height=[0]*n
    end=[0]*n
    for used in range(w):
        for long in range(max(0,used-w+r),min(used,r)+1):
            t=q*used+long
            for h in (q,q+1):
                if (h==q and used-long==w-r) or (h>q and long==r):
                    continue
                for pos in range(t,t+h):
                    height[pos]|=1<<(h%83)
                    end[pos]|=1<<((t+h)%83)
    return height,end

def verify_options(n,w):
    # Work from the other end. Try each last chunk of a viable prefix.
    q=n//w
    sizes={n}
    H=[set() for _ in range(n)]
    C=[set() for _ in range(n)]
    for left in reversed(range(w)):
        nxt=set()
        for stop in sizes:
            for start in range(stop-q-1,stop-q+1):
                if q*left<=start<=(q+1)*left:
                    nxt.add(start)
                    for i in range(start,stop):
                        H[i].add((stop-start)%83)
                        C[i].add(stop%83)
        sizes=nxt
    assert sizes=={0}
    assert tuple([sum(2**z for z in v) for v in table] for table in (H,C))==possibilities(n,w)

@lru_cache(None)
def mask(options,sign,size):
    ok=0
    rest=options
    while rest:
        bit=rest&-rest
        rest-=bit
        shift=(sign*(bit.bit_length()-1)-(size-30))%83
        block=((1<<size)-1)<<shift
        ok|=(block|(block>>83))&ALL
    bad=ALL^ok
    # Second implementation by literal set arithmetic.
    direct=set(range(83))
    for h in range(83):
        if options>>h&1:
            direct.difference_update((a+sign*h)%83 for a in range(30-size,30))
    assert bad==sum(1<<j for j in direct)
    return int.from_bytes(bytes(int(j in direct) for j in range(83)),'little')

def costs(rows,w,law,sign,size):
    packed=[0]*83
    for row in rows:
        H,C=possibilities(len(row),w)
        for g,h,c in zip(row,H,C):
            packed[g]+=mask((h,c,h|c)[law],sign,size)
    # No byte can carry because every glyph occurs <256 times.
    return [v.to_bytes(83,'little') for v in packed]

def dual(cost):
    # Feasible u_i+v_j <= c_ij. Start either side, make each
    # coordinate maximal holding the other side fixed.
    def raise_one(mat,prices):
        return [min(x-p for x,p in zip(row,prices)) for row in mat]
    T=list(zip(*cost))
    u=[min(row) for row in cost]
    v=raise_one(T,u)
    a=[min(col) for col in T]
    b=raise_one(cost,a)
    if sum(a)+sum(b)>sum(u)+sum(v):
        u,v=b,a
    assert all(x+y<=z for x,row in zip(u,cost) for y,z in zip(v,row))
    return sum(u)+sum(v)

def main():
    start=time.monotonic()
    rng=random.Random(630)
    for n in SIZE:
        for w in range(1,136):
            verify_options(n,w)
    chart=list(range(83))
    rng.shuffle(chart)
    cases=0
    for k in MENU:
        for sign in (-1,1):
            p=[bytes(rng.randrange(30) for _ in range(n)) for n in SIZE]
            wire=[bytes(chart[(sign*y)%83] for y in encode(row,k)) for row in p]
            if sign==-1:
                wire=[bytes(chart[(-y)%83] for y in encode(bytes((-z)%83 for z in row),k)) for row in p]
            assert max(b''.join(wire).count(g) for g in range(83))<256
            for law in (int(k[3]),2):
                cost=costs(wire,k[0],law,sign,30)
                assert all(cost[g][j]==0 for j,g in enumerate(chart))
                assert dual(cost)==0
                cases+=1
    rows=inputs()[1]
    assert max(b''.join(rows).count(g) for g in range(83))<256
    cols=list(itertools.product((1,-1),(30,45),range(3)))
    table=[[dual(costs(rows,w,*[law,sign,size])) for sign,size,law in cols] for w in range(1,136)]
    elapsed=time.monotonic()-start
    print(cases,elapsed)
    for w in (5,6,11,15,22,33):
        print(w,table[w-1])
    for key,col in zip(cols,zip(*table)):
        print(key,min(col),[i+1 for i,c in enumerate(col) if not c][:30],col.count(0))
    (OUT/'chart.json').write_text(json.dumps(dict(columns=cols,lower=table,seconds=elapsed,plants=cases)))
if __name__=='__main__':
    main()
