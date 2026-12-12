"""Same lengths, much more repeated synthetic paths to sanity check power."""
from screen import *

def pair(runs,i):
    R=rng('hub-source',i)
    d=i%3
    plant,control=[],[]
    for j,a,w in runs:
        seq=[]
        y=R.randrange(2)
        while len(seq)<len(w):
            leaf=[R.randrange(1,3) if k!=d and k!=1 else None for k in range(3)]
            leaf[1]=y
            if d!=1:
                leaf[d]=R.randrange(2)
            y=int(leaf[d]==0)
            seq.append(25*leaf[0]+5*leaf[1]+leaf[2])
            if len(seq)<len(w):
                seq.append(82)
        u=walk(tuple(seq),R)
        assert edges(u)==edges(seq) and u[-1]==seq[-1]
        exits=defaultdict(list)
        for x,t in zip(u,u[1:]):
            exits[x].append(t)
        priorities=defaultdict(list)
        for x,t in zip(seq,seq[1:]):
            priorities[x].append(t)
        for x,L in exits.items():
            assert sorted(L)==sorted(priorities[x])
            L[:]=priorities[x][::-1]
        v=[u[0]]
        while len(v)<len(w):
            v.append(exits[v[-1]].pop())
        assert v==seq and all(ZERO[x][d]==DIG[t][1] for x,t in zip(v[::2],v[2::2]))
        plant.append((j,a,tuple(v)))
        control.append((j,a,u))
    return plant,control

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    target=dict.fromkeys(chart,1)
    pairs=[]
    for i in range(24):
        p,c=pair(runs,i)
        pairs.append([evaluate(p,target,i,'hub'),evaluate(c,target,i,'hub-null')])
    res=dict(pairs=pairs,seconds=time.monotonic()-start)
    (OUT/'hub.json').write_text(json.dumps(res,indent=2)+'\n')
