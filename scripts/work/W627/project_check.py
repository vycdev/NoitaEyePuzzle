"""Independent forward DP for the strongest projected clean-segment bounds."""
from trial import OUT,load
from windows import BANKS
import itertools,json,time

def check(rows,bank,ids,miss):
    # Every current vector can begin with score one (or zero for a
    # supported clock). Use a separate table of bonus lengths for paths
    # with more than a single unsupported position.
    alpha=sorted(bank)
    best=0
    N=len(alpha)
    prev=bytearray(N**len(ids))
    for t,bad in enumerate(miss):
        pairs=[[(i,alpha.index((rows[j][t]-v)%83)) for i,v in enumerate(alpha)
                if (rows[j][t]-v)%83 in bank] for j in ids]
        old=prev[:]
        for path in itertools.product(*pairs):
            a=b=0
            for i,j in path:
                a=N*a+i;b=N*b+j
            val=max(old[b],old[a]+bad)
            if val>prev[b]:prev[b]=val
        if bad:
            # Even vectors without an admissible predecessor can start a path.
            if best==0:prev=prev.translate(bytes([1]+list(range(1,256))))
        best=max(prev)
    return best

def run():
    start=time.perf_counter()
    rows=[v[1:98] for v in load().values()]
    ref=json.loads((OUT/'reach.json').read_text())
    lines=(OUT/'project.txt').read_text().splitlines()
    for bank in BANKS:
        k=str(len(bank))
        a=[l.split()[1:] for l in lines if l.split()[0]==k]
        counts=ref[k]['counts']
        assert list(map(int,a[0][1:]))==counts
        vals={int(m):int(x) for m,x in a[1:]}
        for v in ref[k]['bounds']:
            for x,g in v:assert vals[sum(1<<j for j in g)]==x
        for dim in [3,4]:
            best,mask=min((x,m) for m,x in vals.items() if bin(m).count('1')==dim)
            idx=[j for j in range(9) if mask>>j&1]
            score=check(rows,bank,idx,[int(x==0) for x in counts])
            print(k,dim,idx,best,score,flush=True)
            assert score==best
    print(time.perf_counter()-start)
if __name__=='__main__':run()
