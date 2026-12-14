"""Public-input capacity bounds and full-size positive controls."""
from project import *
from decision import brute


def controls(other):
    rng=random.Random(SEED)
    jobs,truth=[],[]
    # Every pair of 3-slot moves, all 5-event strings, width 1,
    # and additional sampled 6-slot cases at m=3/4.
    for p,q in it.product(it.permutations(range(3)),repeat=2):
        c=Cell('tiny','g',1,1,bytes(range(4)),(bytes(p),bytes(q)))
        ref=Reference(c,True)
        for seq in it.product(range(3),repeat=5):
            w=[0]
            for y in seq:w.append(y+(y>=w[-1]))
            truth.append(brute(ref,[w],2,())[0])
            jobs.append(job(c,w,2,1,6,other=other))
    for m in (3,4):
        for i in range(500):
            c=Cell('tiny','g',1,m,bytes(range(7)),tuple(bytes(rng.sample(range(6),6)) for _ in range(2)))
            w=[0]
            for _ in range(24):
                y=rng.randrange(6);w.append(y+(y>=w[-1]))
            truth.append(brute(Reference(c,True),[w],5,())[0])
            jobs.append(job(c,w,5,m,6,other=other))
    results=[]
    for j in range(0,len(jobs),500):
        results.extend(native(jobs[j:j+500],other))
    assert all(v[0]>=t for v,t in zip(results,truth))
    tiny=dict(n=len(truth),true=sum(truth),live=sum(v[0] for v in results))
    jobs=[]
    # Restrict the controls to the first visited prefix. Arrange the known first
    # nineteen bits in the engine's first branch order, then mix both values.
    for c in cells([3,4]):
        for n in (27,30):
            ranks=rng.sample(range(82),n)
            key={i:(r,int(other) if i<19 else rng.randrange(2)) for i,r in enumerate(ranks)}
            message=list(range(19))+[rng.randrange(19) for _ in range(7)]+list(range(19,n))
            message.extend(rng.randrange(n) for _ in range(115))
            wire=encode(c,0,message,key)
            jobs.append(job(c,wire,n,19,6,20,other))
    results=native(jobs,other)
    assert all(v[0]==-1 and v[2]==v[6]==1 for v in results)
    return dict(tiny=tiny,positive=len(results),positive_steps=sum(r[3] for r in results))


def run(other):
    begin=time.perf_counter()
    ct=controls(other)
    print(ct,flush=True)
    name='capacity_audit.json' if other else 'capacity.json'
    stats=dict(controls=ct,records={})
    ws=digits() if other else wires()
    for c in cells([3,4]):
        for n in (30,27):
            t=time.perf_counter()
            row=native([job(c,ws[0],n,19,6,other=other)],other)[0]
            assert row[1]<=CAP
            record=dict(seconds=time.perf_counter()-t,counts=row)
            stats['records'][c.name+'-'+str(n)]=record
            stats['seconds']=time.perf_counter()-begin
            save(name,stats)
            print(c.name,n,record,flush=True)
            if row[0]==0:break


if __name__=='__main__': run('other' in sys.argv)
