"""Dense conditional effect spread over the 83-rank chart."""
from screen import *

def restore(u,w):
    slots=defaultdict(list)
    for x,y in zip(u,u[1:]):
        slots[x].append(y)
    path=[u[0]]
    for y in w[1:]:
        slots[path[-1]].remove(y)
        path.append(y)
    assert not any(slots.values()) and tuple(path)==w and u[-1]==path[-1]
    return tuple(path)

def packet(chart,runs,i):
    R=rng('distributed-source',i)
    rule={m:R.sample(range(5),2) for m in chart}
    d=i%3
    plant,control=[],[]
    for j,a,w in runs:
        seq=[R.choice(chart)]
        while len(seq)<len(w):
            m=seq[-1]
            y=rule[m][ZERO[seq[-2]][d]] if len(seq)>1 else None
            seq.append(R.choice([t for t in chart if t!=m and (y==None or DIG[t][1]==y)]))
        u=walk(tuple(seq),R)
        v=restore(u,tuple(seq))
        assert edges(u)==edges(v)
        for x,m,t in zip(v,v[1:],v[2:]):
            assert t//5%5==rule[m][int(x//[25,5,1][d]%5==0)]
        plant.append((j,a,v))
        control.append((j,a,u))
    return plant,control,{m:r[1] for m,r in rule.items()}

def support(runs,d):
    g=groups(runs)
    return dict(mixed=sum(len(b) for p,b,*_ in g if len({ZERO[x][d] for x in p})==2),
                unseen=sum(len(b) for p,b,*_ in g if not p),
                ranks=len({x for _,_,w in runs for x in w}))

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    pairs=[]
    for i in range(24):
        p,c,target=packet(chart,runs,i)
        s=evaluate(p,target,i,'distributed')
        s.update(support(p,i%3))
        pairs.append([s,evaluate(c,target,i,'distributed-null')])
    res=dict(pairs=pairs,eye_support=[support(runs,d) for d in range(3)],seconds=time.monotonic()-start)
    (OUT/'distributed.json').write_text(json.dumps(res,indent=2)+'\n')
