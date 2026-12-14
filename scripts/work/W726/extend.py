"""Follow-up 1. Complete depths, cycle witnesses, and shifted schedules."""
import csv
import random
import sys
import time
from inputs726 import w, OUT, atlas, eye, GROUPS, MODES, traces, dump
from closure import Trace
from check726 import Replay
from screen import cycle


def surplus(tr,p,d,mode):
    # Compare identical sequences of d+1 events. Remove aliases before
    # taking the graph rank via explicit component labels on clocks.
    labels = [i if p[i]==i else None for i in range(len(p))]
    for i in range(len(p)):
        if labels[i] is None:
            labels[i] = labels[p[i]]
    cover = [set([i]) for i in range(tr.nclock)]
    seen = {}
    count = ties = 0
    for i in tr.leaders:
        h = tuple(labels[i-min(tr.t[i],d):i+1])
        u = tr.t[i]
        if h in seen:
            count += 1
            v = seen[h]
            if mode=='T' and v not in cover[u]:
                ties += 1
                both = cover[u] | cover[v]
                for a in both:
                    cover[a] = both
        seen[h] = u
    return count-ties


def boundary(top,conflict):
    lo,hi = -1,top+1
    while hi>lo+1:
        mid = (hi+lo)//2
        if conflict(mid):
            lo = mid
        else:
            hi = mid
    assert (lo<0 or conflict(lo)) and (hi>top or not conflict(hi))
    return hi


def extension(m,at):
    out = []
    for tag,z,y in traces(m):
        tr = Trace(y,z)
        ref = Replay(y,z)
        raw = Replay(y,z,prefix=False)
        for k,g in {**GROUPS,'R':(19,20)}.items():
            pairs = sum((at[i] for i in g),[])
            p = tr.bind(pairs)
            for mode in MODES:
                first = forest = None
                cert = '-'
                residual = last_surplus = 0
                for d in range(tr.nclock+1):
                    proof = []
                    r,i,n,e,t,h = tr.solve(p,d,mode,proof)
                    s = surplus(tr,p,d,mode)
                    bad,j,v,q = ref.solve(pairs,d,mode)
                    assert (bool(r),i,n)==(bool(bad),j,v)
                    if not s and forest is None:
                        forest = d
                    if r:
                        assert first is None
                        path = cycle(tr,proof[-1][0],mode,r)
                        def point(a):
                            panel,c = tr.coords[a]
                            return w.SHORT[panel]+'.'+str(c)
                        cert = ' '.join(f'{point(a)}-{point(b)}' for a,b in path)
                        residual = r
                        last_surplus = s
                        iters = i
                    else:
                        assert t==q
                        if first is None:
                            first = d
                            stats = (e,t,h,n)
                assert first is not None
                for depth in (first-1,first):
                    if depth>=0:
                        assert bool(raw.solve(pairs,depth,mode)[0])==(depth<first)
                out.append((tag,mode,k,first,forest,*stats,last_surplus,residual,iters if first else 0,cert))
        print(tag,flush=True)
    with (OUT/'extended.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('trace k set first forest edges ties hist inverse surplusBefore residual round cycle'.split())
        wr.writerows(out)


def shifts(m,at):
    rng = random.Random(726)
    use = [set() for _ in m]
    for pairs in at.values():
        for pair in pairs:
            for i,c in pair:
                use[i].add(c)
    ranges = [(25-min(v),len(m[i])-1-max(v)) if v else (0,0) for i,v in enumerate(use)]
    ranges[0] = (max(ranges[0][0],ranges[1][0]),min(ranges[0][1],ranges[1][1]))
    joint = [s for s in range(-150,151) if all(25<=c+s<len(m[i]) for i in [0,1] for c in use[i])]
    assert joint==list(range(ranges[0][0],ranges[0][1]+1))
    for _ in range(99):
        while True:
            s = [rng.randint(a,b) if a!=b and i!=1 else a for i,(a,b) in enumerate(ranges)]
            s[1] = s[0]
            if any(s):
                break
        yield s,{j:[((a,c+s[a]),(b,u+s[b])) for (a,c),(b,u) in pairs]
                 for j,pairs in at.items()}


def shifted(m,at):
    out = []
    tests = [(name,Trace(y,z),Replay(y,z)) for name,z,y in traces(m)]
    for i,(s,other) in enumerate(shifts(m,at)):
        for k in ('A','B','HR'):
            pairs = sum((other[j] for j in GROUPS[k]),[])
            for tag,tr,ref in tests:
                p = tr.bind(pairs)
                a = boundary(tr.nclock,lambda d:tr.solve(p,d,'T')[0])
                b = boundary(tr.nclock,lambda d:surplus(tr,p,d,'T'))
                for d in (a-1,a):
                    if 0<=d<=tr.nclock:
                        assert bool(ref.solve(pairs,d,'T')[0]) == (d<a), (i,k,s,tag,a,d,b,tr.solve(p,d,'T'),ref.solve(pairs,d,'T'))
                out.append((i,','.join(map(str,s)),tag,k,a if a<=tr.nclock else -1,b if b<=tr.nclock else -1))
        if i%10==0:
            print(i,flush=True)
    with (OUT/'shifted.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('i shifts trace set first forest'.split())
        wr.writerows(out)


if __name__=='__main__':
    t = time.monotonic()
    key = sys.argv[1]
    {'extended':extension,'shifted':shifted}[key](eye(),atlas())
    dump(key+'.json',{'seconds':round(time.monotonic()-t,3)})
