"""Contract all the copied cells and certify the prices on actual partitions."""
from bound import np, solve, OUT, t, perf_counter, SCALE
from replay import read
from curve import reps
from study import combinations
import sys
NODES=reps()


def groups(which):
    pairs=[]
    for r in t.load(OUT/(which+'.json'))['records']:
        stages,src,rows=read(r['index'])
        assert len(rows)==r['D']
        _,a=np.unique(src[NODES],return_inverse=True)
        for row in rows:
            _,b=np.unique(row[NODES],return_inverse=True)
            pairs.append((a*27+b).astype(np.int32))
    return np.unique(np.array(pairs),axis=0,return_counts=True)


def save_prices(which,cuts,prices):
    # Cover membership mask encoded little-endian by node index.
    with (OUT/(which+'.tsv')).open('w') as f:
        for (i,cells),p in zip(cuts,prices):
            if p>0:
                mask=sum(1<<int(c) for c in cells)
                print(i,p,hex(mask),sep='\t',file=f)


def audit(which,pairs,w):
    # Directly enumerate every violated edge in each priced graph.
    loads=[0]*len(NODES)
    residual=[int(v)*SCALE for v in w]
    a,b=np.triu_indices(len(NODES),k=1)
    left,right=pairs//27,pairs%27
    with (OUT/(which+'.tsv')).open() as f:
        for line in f:
            i,p,c=[int(v,0) for v in line.split()]
            assert 0<=i<len(w) and p>0 and 0<c<1<<len(NODES)
            bad=(left[i,a]==left[i,b])!=(right[i,a]==right[i,b])
            assert all((c>>int(x))&1 or (c>>int(y))&1 for x,y in zip(a[bad],b[bad]))
            for j in range(len(NODES)):
                loads[j]+=p*((c>>j)&1)
            residual[i]-=p
    slack=sum(max(0,v) for v in residual)
    return (slack+sum(sorted(loads,reverse=True)[:12]))//SCALE


if __name__=='__main__':
    start=perf_counter()
    which=sys.argv[1]
    pairs,w=groups(which)
    if len(sys.argv)>2:
        print(which,audit(which,pairs,w))
    else:
        history=solve(pairs,w,export=lambda c,p:save_prices(which,c,p))
        bound=audit(which,pairs,w)
        assert bound==history[-1]['bounds'][11]
        t.save(OUT/('nodes_'+which+'.json'),dict(D=int(w.sum()),n=len(w),rounds=history,
                     nodes=NODES,verified=bound,seconds=perf_counter()-start))
