"""Exploratory W508 tests conditional on the contents of every row."""
from collections import Counter
import bisect
import itertools
import math
import time
from screen import inputs, scores, design, OUT, save, rng, EPS, MODES
from replay import physical


def stats(des,deltas):
    terms=[0.]*4
    counts=[0]*4
    for (held,odd,den),z in zip(des,deltas):
        terms[held*2+odd]+=z/den
        if abs(z)>EPS:
            counts[z<0]+=1
            counts[2+((z<0)^odd)]+=1
    a,b,c,d=terms
    u=(a+b,-a-b,a-b,b-a)
    v=(c+d,-c-d,c-d,d-c)
    win=next(i for i,t in enumerate(u) if t>=max(u)-EPS)
    return max(counts),v[win],max((4*x+3*y)/7 for x,y in zip(u,v))


def adjust(obs,dist):
    n=len(dist)
    tails=[]
    for col in zip(*dist):
        ordered=sorted(col)
        tails.append({v:n-bisect.bisect_left(ordered,v-EPS) for v in set(col)})
    ranks=[t[v] for t,v in zip(tails,obs)]
    minimum=sorted(min(t[v] for t,v in zip(tails,row)) for row in dist)
    return dict(n=n,obs=obs,tail=ranks,raw=[r/n for r in ranks],
                adjusted=[bisect.bisect_right(minimum,r)/n for r in ranks],
                bonf=[min(1,r*3/n) for r in ranks],
                count_hist=dict(sorted(Counter(row[0] for row in dist).items())))


def flip_test(rows,delta,des,panel):
    keys=list(dict.fromkeys(p if panel else (p,j) for p,j in rows))
    ids=[keys.index(p if panel else (p,j)) for p,j in rows]
    dist=[stats(des,[v*signs[i] for i,v in zip(ids,delta)])
          for signs in itertools.product((1,-1),repeat=len(keys))]
    # Independently convolve signed even/odd margins of the available blocks.
    orbit=Counter({(0,0):1})
    for i in range(len(keys)):
        pair=[sum((z>EPS)-(z<-EPS) for k,(p,j),z in zip(ids,rows,delta)
                  if k==i and j%2==r) for r in (0,1)]
        nxt=Counter()
        for (u,v),freq in orbit.items():
            for s in (-1,1):
                nxt[u+s*pair[0],v+s*pair[1]]+=freq
        orbit=nxt
    hist=Counter()
    for (a,b),freq in orbit.items():
        hist[(sum(abs(z)>EPS for z in delta)+abs(a)+abs(b))//2]+=freq
    assert hist==Counter(v[0] for v in dist)
    return adjust(dist[0],dist)


def random_tests(rows,s,whole,des,obs,mode):
    blocks={}
    for (p,j),g in rows.items():
        idx=sum(g,[])
        a,b=idx[0][1],idx[-1][1]+1
        blocks.setdefault(p,[]).append((a,b,len(g[0]),[s[k] for k in idx],
                                        whole[p][a:b]))
    dist=[obs]
    trials=Counter()
    for i in range(19999):
        r=rng(mode,i)
        deltas=[]
        for p,block in blocks.items():
            while True:
                trials[p]+=1
                v=whole[p].copy()
                local=[]
                for a,b,n,bits,labels in block:
                    perm=list(range(b-a))
                    if mode=='rotate':
                        k=r.randrange(b-a)
                        perm=perm[k:]+perm[:k]
                    else:
                        r.shuffle(perm)
                    v[a:b]=[labels[k] for k in perm]
                    assert sorted(v[a:b])==sorted(labels)
                    local.append((sum(bits[k] for k in perm[:n])-
                                  sum(bits[k] for k in perm[-n:]))/n)
                if all(a!=b for a,b in zip(v,v[1:])):
                    deltas.extend(local)
                    break
        dist.append(stats(des,deltas))
    return dict(adjust(obs,dist),trials=dict(trials))


if __name__=='__main__':
    start=time.perf_counter()
    x,rows,_=inputs()
    s=scores(x)
    whole,_,_=physical()
    des=design(rows)
    delta=[sum(s[k] for k in a)/len(a)-sum(s[k] for k in c)/len(c)
           for a,b,c in rows.values()]
    obs=stats(des,delta)
    report={k:flip_test(rows,delta,des,panel) for k,panel in [('row',False),('panel',True)]}
    for mode in ('rotate','permute'):
        report[mode]=random_tests(rows,s,whole,des,obs,mode)
    for k,v in report.items():
        print(k,v)
    save('agreement',report)
    print(time.perf_counter()-start)
