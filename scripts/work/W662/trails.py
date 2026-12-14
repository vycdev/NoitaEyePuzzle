"""Directed Euler trails, constrained by chained decoding from either end."""
from collections import Counter, defaultdict
from itertools import permutations
import time
from draws import *


class Cap(Exception):
    pass


def enumerate_body(row,pair,cut,reverse,limit=29):
    n = len(row)
    hist = Counter()
    best = None
    nodes = 0
    links = defaultdict(Counter)
    path = row[:cut]+[None]*(n-cut)
    path[cut],path[-1] = row[cut],row[-1]
    for x,y in zip(row[cut:],row[cut+1:]):
        if reverse:
            links[y][x]+=1
        else:
            links[x][y]+=1
    a,b = pair
    ranks = running.ranks([row])[0]
    def reverse_ok(t):
        # t is first available odd tick. The pair beginning at t+2 now
        # has both carry components. Check t too on reaching the prefix.
        for k in ([t,t+2] if t==cut+1 else [t+2]):
            if k>=n:
                continue
            def z(j):
                return (audit.CHART[path[j-1]].index(path[j])-17*j)%82
            u,v = z(k-2),z(k-1)
            r = z(k)
            if k+1==n:
                if (r-u-a*v)%82>=limit:
                    return False
            else:
                s = z(k+1)
                if ((1+a*b)*r-a*s-u)%82>=limit or (s-b*r-v)%82>=limit:
                    return False
        return True

    def visit(i,dist):
        nonlocal nodes,best
        nodes+=1
        if nodes>2_000_000:
            raise Cap
        if i==(cut if reverse else n-1):
            hist[dist]+=1
            tag = (dist,tuple(path))
            best = max(tag,best or tag)
            return
        j = i-1 if reverse else i+1
        edges = links[path[i]]
        for x,multiplicity in edges.items():
            if not multiplicity or j in (cut,n-1) and x!=row[j]:
                continue
            path[j] = x
            if reverse:
                if i%2 and not reverse_ok(i):
                    continue
            else:
                ranks[j-1]=(x-(x>path[i])-17*j)%82
                if j%2==0 or j==n-1:
                    k = j-1 if j%2 else j-2
                    if max(running.restore(ranks[k:j],pair,ranks[k-2:k]))>=limit:
                        continue
            edges[x]-=1
            visit(j,dist+(x!=row[j]))
            edges[x]+=1
    try:
        visit(n-1 if reverse else cut,0)
    except Cap:
        return nodes,None,None
    return nodes,hist,best


def tiny():
    rng = rng_for('W662','tiny')
    nontrivial = 0
    for _ in range(240):
        n = rng.randint(6,10)
        pair = rng.choice(running.PAIRS)
        row = [66]
        while len(row)<n:
            x = rng.randrange(4)
            if x!=row[-1]:
                row.append(x)
        limit = rng.choice((29,50,74,82))
        hist = Counter()
        for p in set(permutations(row[3:-1])):
            new = row[:3]+list(p)+row[-1:]
            if Counter(zip(new,new[1:]))!=Counter(zip(row,row[1:])):
                continue
            if max(audit.invert([new],(*pair,0))[0][3:])<limit:
                hist[hamming([row],[new])]+=1
        for direction in [True,False]:
            assert enumerate_body(row,pair,2,direction,limit)[1]==hist
        nontrivial+=max(hist,default=0)>0
    return nontrivial


def main():
    start = time.process_time()
    positive = tiny()
    cases = generate(samples.load_books(),'development',False)
    rows = []
    for i,c in enumerate(cases):
        for p in running.PAIRS:
            w = emit(c['plain'],(*p,c['key'][2]))
            if not samples.full(w):
                continue
            fixed = [row[:25] for row in w]
            for q in running.PAIRS:
                if max(map(max,audit.invert(fixed,(*q,0))))>=29:
                    continue
                nodes = 0
                packet = Counter({0:1})
                witness = []
                for row in w:
                    f,hist,best = enumerate_body(row,q,24,False)
                    r,check,other = enumerate_body(row,q,24,True)
                    nodes+=f+r
                    if hist is None or check is None:
                        packet = None
                        break
                    assert (hist,best)==(check,other)
                    product = Counter()
                    for x,m in hist.items():
                        for y,n in packet.items():
                            product[x+y]+=m*n
                    packet = product
                    if best:
                        witness.append(list(best[1]))
                if packet:
                    assert max(packet)==hamming(w,witness)
                    assert max(map(max,audit.invert(witness,(*q,0))))<29
                    if max(packet)>=199:
                        samples.check_null(w,witness)
                rows.append(dict(case=i,key=p,trial=q,hist=packet,nodes=nodes))
    print(len(rows),positive,Counter(max(r['hist'],default=-1) if r['hist'] is not None else -2 for r in rows))
    write(OUT/'trails.json',dict(tiny_positive=positive,rows=rows,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
