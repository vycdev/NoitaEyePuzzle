"""Finite local obstructions only. Keys may vary between intervals."""
from pathlib import Path
import sys
import time
from itertools import product
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import ticket
from physical import rebuild


def transitions(n):
    # For each observed residue, collect a mask of pairs for every legal edge.
    edges = [dict() for _ in range(82)]
    reverse = [[] for _ in range(82)]
    for p in range(n):
        for a,b in product(range(1,9),range(8)):
            j = (a*p+b)%40
            u = 2*j+1+2*(j>=20)
            bit = 1 << (8*(a-1)+b)
            for x in range(n):
                e = edges[(x*u)%82]
                e[p,x] = e.get((p,x),0)|bit
    for b,a in product(range(8),range(8,0,-1)):
        for p in range(n):
            mult = g.audit.TABLES[(b+p*a)%40]
            for z in range(82):
                x = mult.index(z)
                if x<n:
                    reverse[z].append((x,p,1 << (8*b+8-a)))
    return [[(p,x,m) for (p,x),m in e.items()] for e in edges],reverse


def scan(w,n,trans):
    forward,reverse = trans
    bad = set()
    ok = (1<<64)-1
    for i in range(len(w)-1):
        reach = [ok]*n if i else [ok]+[0]*(n-1)
        for t in range(i+1,min(i+17,len(w))):
            r = (w[t]-(w[t]>w[t-1])-17*t)%82
            nxt = [0]*n
            for p,x,m in forward[r]:
                nxt[x] |= reach[p]&m
            if not any(nxt):
                bad.update((i,k) for k in range(t,min(i+17,len(w))))
                break
            reach = nxt
    other = set()
    for j in range(1,len(w)):
        reach = [ok]*n
        for t in range(j,max(j-16,0),-1):
            pool = list(range(83))
            pool.remove(w[t-1])
            z = (pool.index(w[t])-17*t)%82
            nxt = [0]*n
            for x,p,m in reverse[z]:
                nxt[p] |= reach[x]&m
            if not (any(nxt) if t>1 else nxt[0]):
                other.update((i,j) for i in range(max(j-16,0),t))
                break
            reach = nxt
    assert bad==other
    return bad


def pack(bad):
    chosen = []
    for i,j in sorted(bad,key=lambda e:(e[1],-e[0])):
        if not chosen or chosen[-1][1]<i:
            chosen.append((i,j))
    # A cover with exactly as many points proves optimality.
    cover = []
    for i,j in sorted(bad,reverse=True):
        if not cover or cover[-1]>j:
            cover.append(i)
    assert len(cover)==len(chosen)
    assert all(any(i<=c<=j for c in cover) for i,j in bad)
    return dict(obstructions=len(bad),packed=chosen,cover=cover)


def tiny():
    n = 3
    trans = transitions(n)
    for w in ([66,17,34,51,68],[66,58,75,10,27],[66,18,40,52,68]):
        bad = scan(w,n,trans)
        for i in range(4):
            for j in range(i+1,5):
                possible = False
                for letters in product(range(n),repeat=j-i+1):
                    if i==0 and letters[0]!=0:
                        continue
                    for a,b in product(range(1,9),range(8)):
                        if all(g.audit.CHART[w[t-1]][(17*t+g.audit.TABLES[
                                (a*letters[t-i-1]+b)%40][letters[t-i]])%82]==w[t]
                               for t in range(i+1,j+1)):
                            possible = True
                            break
                    if possible:
                        break
                assert ((i,j) in bad)!=possible
        pack(bad)


def main():
    global g
    g,_,_ = ticket.check()
    start = time.process_time()
    tiny()
    data = {}
    for n in (29,30):
        trans = transitions(n)
        for a,b in product(range(1,9),range(8)):
            p = [0,1,2,n-1,4,0,9,1,4]
            w = g.audit.forward([p],(a,b,0))[0]
            assert not scan(w,n,trans)
            p[4] = 41
            altered = g.audit.forward([p],(a,b,0))[0]
            assert (3,4) in scan(altered,n,trans)
        wire,_,_ = rebuild()
        assert g.digest(g.dumps(wire))==g.read(ticket.OUT/'start.json')['wire']
        rows = [pack(scan(w,n,trans)) for w in wire]
        data[n] = rows
        print(n,sum(d['obstructions'] for d in rows),[len(d['packed']) for d in rows],
              sum(len(d['packed']) for d in rows))
    g.write(ticket.OUT/'windows.json',dict(utc=g.utc(),rows=data,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
