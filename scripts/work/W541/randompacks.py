"""Enumerate maximum disjoint near-pair packings, independently count, and sample."""
from screen import *
from functools import lru_cache
from bisect import bisect_left


def enumerate_sets(p):
    def starts(t,k):
        if not k:
            yield ()
        else:
            for u in range(t,len(S[p])):
                a=S[p][u]
                if a+12*k>len(E[p]):
                    break
                for z in starts(bisect_left(S[p],a+12),k-1):
                    yield (a,)+z

    def pair(t):
        if not t:
            yield ()
        else:
            for j in range(1,len(t)):
                if G[p].get((t[0],t[j]),99)<=3:
                    for m in pair(t[1:j]+t[j+1:]):
                        yield ((t[0],t[j]),)+m

    for t in starts(0,2*len(packs[p])):
        yield from pair(t)


def count(p):
    # independently choose each next start as skipped, open or closing a pair.
    @lru_cache(None)
    def f(i,pending):
        if i+12>len(E[p]):
            return (-999,0) if pending else (0,1)
        if pending and R[p][i]>pending[0]+3:
            return -999,0
        vals=[f(i+1,pending)]
        if all(j not in A[p] for j in range(i,i+12)):
            vals.append(f(i+12,pending+(R[p][i],)))
            for t,r in enumerate(pending):
                if 1<=R[p][i]-r<=3:
                    k,n=f(i+12,pending[:t]+pending[t+1:])
                    vals.append((1+k,n))
        best=max(k for k,n in vals)
        return best,sum(n for k,n in vals if k==best)
    return f(24,())


def exposure(placement):
    return [sum(i==24 for z in placement for i,j in z),
            sum(j-i==12 for z in placement for i,j in z)]


if __name__=='__main__':
    start=time.monotonic()
    lists=[]
    out={'sizes':{},'first':exposure(packs)}
    for p,name in enumerate(PANELS):
        z=list(enumerate_sets(p))
        k,n=count(p)
        assert k==len(packs[p]) and n==len(z) and list(min(z))==packs[p]
        print(name,k,n,flush=True)
        lists.append(z)
        out['sizes'][name]=[k,n]
    for arm,h in [('tail',3),('center',1)]:
        trials=[]
        for c in range(24):
            rand=rng('placement-'+arm,c)
            placement=[rand.choice(z) for z in lists]
            packet=plant(shuffle(E,0,rand),h,rand,placement)
            res=trial(packet,'placement-'+arm+str(c),199)
            masks={(p,i,j):m for p,i,j,m in res['matrix']}
            assert all(masks[p,i,j]<8 and masks[p,i,j] & (4 if h==3 else 2)
                       for p,z in enumerate(placement) for i,j in z)
            res['placement']=placement
            res['exposure']=exposure(placement)
            trials.append(res)
        out[arm]=trials
        print(arm,sum(r['call'] for r in trials),flush=True)
    out['seconds']=time.monotonic()-start
    print(out['seconds'])
    (OUT/'placement.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
