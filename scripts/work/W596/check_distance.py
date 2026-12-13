"""Independent extrema with a heavy-edge subset search and unweighted matching."""
import time, itertools, json
from collections import Counter,defaultdict
from screen import inputs,menu,OUT,plants


def optimum(t,x):
    edges = Counter(zip(t,x))
    row,col = defaultdict(set),defaultdict(set)
    heavy = []
    for (a,b),w in edges.items():
        row[a].add(b)
        col[b].add(a)
        if w>1:
            heavy.append((a,b,w))
    # Enumerate a subset forced to earn their full weight. Ordinary
    # matching on the remaining graph earns 1 per edge, even if heavy.
    def cover(pinned):
        taken = {a for a,b,w in pinned}
        used = {b for a,b,w in pinned}
        if len(used)!=len(pinned) or len(taken)!=len(pinned):
            return 0
        owner = {}
        def grow(a,seen):
            for b in row[a]:
                if b not in seen and b not in used:
                    seen.add(b)
                    if b not in owner or grow(owner[b],seen):
                        owner[b] = a
                        return True
            return False
        return sum(w for a,b,w in pinned)+sum(grow(a,set()) for a in row if a not in taken)
    value = max(cover(z) for k in range(len(heavy)+1) for z in itertools.combinations(heavy,k))
    return (len(t)-value,
            len(t)-sum(max(edges[a,b] for b in row[a]) for a in row),
            len(t)-sum(max(edges[a,b] for a in col[b]) for b in col))


def windows(xs,n,skip=0):
    for p,x in enumerate(xs):
        for i in range(1,len(x)-n+1):
            yield p,i,x[i:i+n-skip]


def check():
    start = time.monotonic()
    xs = inputs()
    records = {}
    for line in (OUT/'distance.txt').read_text().splitlines():
        arm,phase,metric,best,p,i,q,j,mask,*rest = line.split()
        records[arm,phase,int(metric)] = (int(best),tuple(map(int,[p,i,q,j])),mask,dict(tuple(map(int,z.split(':'))) for z in rest))
    checked = {}
    for arm,a,b,h in menu():
        for phase,t in [('A',a),('B',b),('B0',b[:-7]),('train',a+b[h:-7]),('full',a+b[h:])]:
            test = [records[arm,phase,k] for k in range(3)]
            skipped = 7 if phase in ['B0','train'] else 0
            def cases():
                if phase in ('A','B','B0') or h:
                    for p,i,x in windows(xs,len(t)+skipped,skipped):
                        yield (p,i,p,i+len(a)-h) if h and phase in ('train','full') else (p,i,-1,-1), x
                else:
                    left = list(windows(xs,len(a)))
                    right = list(windows(xs,len(b),skipped))
                    for p,i,x in left:
                        for q,j,y in right:
                            if p!=q:
                                yield (p,i,q,j),x+y
            # A row can retain only 1 unless some rank is repeated within it.
            # Add one for every duplicate edge, an upper bound even at ties.
            lim = len(t)-len(set(t))-test[0][0]
            vals = Counter()
            tried = 0
            for z,x in cases():
                for k,(_,at,mask,_) in enumerate(test):
                    if z==at:
                        keep = [i for i,v in enumerate(mask) if v=='1']
                        assert len(keep)==len(t)-test[k][0]
                        for i,j in itertools.combinations(keep,2):
                            assert (k==2 or t[i]!=t[j] or x[i]==x[j])
                            assert (k==1 or x[i]!=x[j] or t[i]==t[j])
                        assert optimum(t,x)[k]==test[k][0]
                if len(t)-len(set(zip(t,x)))<lim:
                    continue
                tried += 1
                d = optimum(t,x)[0]
                vals[d] += 1
            assert min(vals)==test[0][0] and vals[min(vals)]==test[0][-1][min(vals)]
            checked[arm+' '+phase]=tried
    # Inject one fresh symbol on a repeated token and one collision on
    # a singleton. The former preserves inverse consistency, the latter forward.
    packets = []
    plants(xs,packets)
    for y,(arm,(p,i,q,j),_) in zip(packets,json.loads((OUT/'screen.json').read_text())['plants']):
        _,a,b,h = next(z for z in menu() if z[0]==arm)
        t = a+b[h:]
        x = list(y[p][i:i+len(a)]+y[q][j+h:j+len(b)])
        assert optimum(t,x)==(0,0,0)
        x[-1] = next(v for v in range(83) if v not in x)
        assert optimum(t,x)==(1,1,0)
        x[-1] = x[t.index('S')]
        x[-7] = x[t.index('N')]
        assert optimum(t,x)==(1,0,1)
    print(checked,time.monotonic()-start)


if __name__ == '__main__':
    check()
