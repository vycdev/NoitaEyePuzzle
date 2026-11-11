"""Independent direct-sum statistic replay; no public puzzle input access."""
from pp1293_common import *

def run():
    clock('statistic_verification_before')
    rng=random.Random(1293999999999);ct=[[rng.randrange(N) for _ in range(n)] for n in L]
    got=statistics(ct);mods=[];powers=[];maxes=[]
    cells=[]
    for b,n in enumerate(L):
        for t in range(n):
            if any(i<b and t<d for i,j,d in PAIRS if j==b):continue
            cells.append((b,t))
    assert set(cells)==set(CELLS) and len(cells)==918
    for w in WINDOWS:
        events=[(ct[b][t],t) for b,t in cells if t<w]
        counts=collections.Counter(y for y,t in events)
        for m in range(2,8):
            ex=collections.Counter(t%m for y,t in events);chi=0
            for g,ng in counts.items():
                obs=collections.Counter(t%m for y,t in events if y==g)
                for r in range(m):
                    expected=ng*ex[r]/len(events);chi+=(obs[r]-expected)**2/expected
            mods.append(chi)
        vals=[]
        for k in range(1,42):
            mu=sum(complex(math.cos(2*math.pi*k*t/N),-math.sin(2*math.pi*k*t/N)) for y,t in events)/len(events)
            power=0
            for g,ng in counts.items():
                z=sum(complex(math.cos(2*math.pi*k*t/N),-math.sin(2*math.pi*k*t/N))-mu for y,t in events if y==g)
                power+=abs(z)**2/ng/(1-abs(mu)**2)
            vals.append(power)
        powers+=vals;maxes.append(max(vals))
    direct=np.array(mods+powers+maxes);error=float(max(abs(direct-got)))
    assert error<1e-9
    perm=rng.sample(range(N),N);renamed=[[perm[y] for y in row] for row in ct]
    assert max(abs(statistics(renamed)-got))<1e-9
    dump('STATISTIC_CHECK',dict(passed=True,features=len(got),independent_direct_sum_max_error=error,opening_nodes=len(CELLS),opening_dedup_independently_equal=True,glyph_relabelling_invariant=True,synthetic_matrix_only=True))
    clock('statistic_verification_complete')
if __name__=='__main__':run()
