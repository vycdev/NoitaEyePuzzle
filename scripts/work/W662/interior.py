"""Upper bounds for alphabetic stretches preserved by Euler proposals."""
from collections import Counter,defaultdict
import time,math,itertools
from fractions import Fraction
from draws import *
import euler_support as support


def edges(path):
    return Counter(zip(path,path[1:]))


def trails(graph,start,root,mark=None):
    # The artificial edge is distinguishable even if parallel to an original.
    denom=math.prod(math.factorial(m) for m in graph.values())
    g=graph.copy()
    if mark:
        g[mark]+=1
    out=Counter()
    bal=Counter()
    for (x,y),n in g.items():
        out[x]+=n
        bal[x]+=n
        bal[y]-=n
    bal[start]-=1
    bal[root]+=1
    assert not any(bal.values())
    vs=sorted(set(out)-{root})
    matrix=[[(out[u] if u==v else 0)-g[u,v] for v in vs] for u in vs]
    count=support.bareiss(matrix)
    bound=math.prod(out[u] for u in vs)
    assert 0<=count<=bound
    modulus=1
    for p in support.primes():
        assert support.modular_det(matrix,p)==count%p
        modulus*=p
        if modulus>bound:
            break
    numerator=count*math.factorial(out[root])*math.prod(math.factorial(out[u]-1) for u in vs)
    assert numerator%denom==0
    return numerator//denom


def extensions(row,path,prefix):
    g=edges(row)
    sub=edges(path)
    assert not sub-g
    if prefix:
        assert path[0]==row[0]
        return trails(g-sub,path[-1],row[-1])
    return trails(g-sub,row[0],row[-1],(path[0],path[-1]))


def tiny():
    groups=defaultdict(list)
    for row in itertools.product(range(3),repeat=7):
        if all(x!=y for x,y in zip(row,row[1:])):
            groups[row[0],row[-1],tuple(sorted(edges(row).items()))].append(row)
    n=0
    for rows in groups.values():
        w=rows[0]
        assert len(rows)==trails(edges(w),w[0],w[-1])
        for path in {t[j:j+3] for t in rows for j in range(5)}:
            assert extensions(w,path,False)==sum(t[j:j+3]==path for t in rows for j in range(5))
            if path[0]==w[0]:
                assert extensions(w,path,True)==sum(t[:3]==path for t in rows)
            n+=1
    return n


def walk_bound(w):
    g=edges(w)
    def calc(row,links):
        dp={row[0]:[1]}
        for z in row[1:]:
            m=len(next(iter(dp.values())))
            nxt=defaultdict(lambda:[0]*(m+1))
            for x,y in links:
                if x in dp:
                    target=nxt[y]
                    inc=int(y!=z)
                    for i,t in enumerate(dp[x]):
                        target[i+inc]+=t
            dp=nxt
        return dp[row[-1]]
    forward=calc(w,g)
    assert forward==calc(w[::-1],edges(w[::-1]))
    return forward


def poly(left,right,cut):
    result=[0]*min(len(left)+len(right)-1,cut+1)
    for i,x in enumerate(left):
        for j,y in enumerate(right[:cut+1-i]):
            result[i+j]+=x*y
    return result


def probability(nums,totals):
    # Verify by a disjoint sum over first three successes.
    acc=[1]
    for x,n in zip(nums,totals):
        acc=poly(acc,[n-x,x],9)
    assert sum(acc)==math.prod(totals)
    check=0
    for i,j,k in itertools.combinations(range(9),3):
        check+=math.prod(x if t in (i,j,k) else n-x if t<k else n
                         for t,(x,n) in enumerate(zip(nums,totals)))
    assert check==sum(acc[3:])
    return check


def main():
    start=time.process_time()
    tiny_count=tiny()
    cases=generate(samples.load_books(),'development',False)
    file=BULK/'segments'
    assert read(OUT/'segments.json')['file']==pin(file)
    pending=defaultdict(list)
    for line in file.read_text().splitlines():
        idx,a,b,k,*path=map(int,line.split())
        pending[idx].append((a,b,k,path))
    output=[]
    for i,c in enumerate(cases):
        totals=[]
        near=[1]
        estimates=defaultdict(lambda:[0]*9)
        stats=Counter()
        for j,row in enumerate(c['wire']):
            w=row[24:]
            total=trails(edges(w),w[0],w[-1])
            totals.append(total)
            near=poly(near,walk_bound(w),198)
            for a,b,k,path in pending[9*i+j]:
                prefix=k<=27
                left=max(24,k-3)
                assert len(path)==k+46-left
                # Independently validate the path and its 23 decoded pairs.
                z=[(audit.CHART[x].index(y)-17*t)%82
                   for t,(x,y) in enumerate(zip(path,path[1:]),left+1)]
                if prefix:
                    text=audit.invert([row[:24]+path],(a,b,0))[0][k:]
                else:
                    text=running.restore(z[2:],(a,b),z[:2])
                assert len(text)==46 and max(text)<29
                ways=extensions(w,path,prefix)
                stats[str((prefix,ways>0))]+=1
                estimates[a,b][j]+=ways
        volume=math.prod(totals)
        numerators=[probability(list(map(min,estimates[p],totals)),totals) for p in running.PAIRS]
        risk=min(volume,sum(numerators))
        reject=sum(near)
        record=dict(totals=totals,counts=numerators,near=reject,stats=dict(stats),
                    upper=risk/volume,nonzero=sum(x>0 for x in numerators))
        if reject+1<volume:
            record.update(conditional=min(1,risk/(volume-reject-1)))
        else:
            rng=rng_for('W662','accept',i)
            samplers=[samples.EulerSampler(w[24:]) for w in c['wire']]
            distances=[hamming(c['wire'],[row[:24]+s.draw(rng) for row,s in zip(c['wire'],samplers)])
                       for _ in range(1024)]
            record.update(smallest=min(distances),rejected=sum(d<199 for d in distances))
            if min(distances)>=199:
                record.update(conditional=min(1,(risk/volume)/(.0025**(1/1024)-1/volume)))
        print(i,record['upper'],record.get('conditional'),record.get('smallest'),stats,
              record['nonzero'],reject/volume,time.process_time()-start,flush=True)
        output.append(record)
    write(OUT/'interior.json',dict(tiny=tiny_count,cases=output,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
