"""Follow-up 8. Necessary boundaries even allowing arbitrary per-row held labels."""
import time
from itertools import product
from common import P,A,S,save,pm,rewind

MAX=100000


def direct(target,n,r):
    """The last label must be new. Include every feasible number of other labels."""
    def label(x):
        return ((n-r)*x+r*(P//2))//P
    end = label(target)
    others = set()
    states = set()
    x = target
    for _ in range(MAX):
        x = rewind(x)
        if len(others)>=80:
            states.add(x)
        if label(x)==end:
            return states
        others.add(label(x))
    raise RuntimeError('backward cap')


def explicit(target,n,r):
    """Test each exact exclusion separately using distinct-arrival positions."""
    def label(x):
        return int((n-r)*x/P+r*0.5)
    last = label(target)
    first, pos = {}, {}
    x = target
    for d in range(1,MAX+1):
        x = x*pow(A,-1,P)%P
        j = label(x)
        if j==last:
            break
        first.setdefault(j,d)
    else:
        raise RuntimeError('backward cap')
    for skip in [None]+([] if n==82 else [i for i in range(n) if i!=last]):
        distances = [v for j,v in first.items() if j!=skip]
        for forced in (0,1):
            required = n - (skip is not None) - forced - 1
            if len(distances)<required:
                continue
            start = distances[required-1]+1
            stop = distances[required] if len(distances)>required else d
            for b in range(start,stop+1):
                pos[target*pow(A,-b,P)%P]=b
    return pos


def ends(seed,n,r,skip,force):
    x=seed
    seen=set()
    while len(seen)<n-(skip is not None)-force:
        x=pm(x)
        j=((n-r)*x+r*(P//2))//P
        if j!=skip:
            seen.add(j)
    return x


def run():
    t0=time.perf_counter()
    plants=0
    for n,r,f in product((82,83),(0,1),(0,1)):
        for held in [None]+([] if n==82 else list(range(83))):
            seed=1+plants*131071
            x=ends(seed,n,r,held,f)
            assert seed in direct(x,n,r)==explicit(x,n,r).keys()
            plants+=1
    layers=[]
    layer={S}
    for depth in range(1,28):
        starts={}
        distances=set()
        for x in layer:
            for n,r in product((82,83),(0,1)):
                d=explicit(x,n,r)
                assert direct(x,n,r)==d.keys()
                starts.update(d)
                distances.update(d.values())
                if len(starts)>MAX:
                    raise RuntimeError('layer cap')
        layers.append(dict(depth=depth,previous=len(layer),possible=len(starts),
            local_distances=sorted(distances) if len(distances)<100 else len(distances)))
        layer=set(starts)
        if not layer:
            break
    result=dict(plants=plants,layers=layers,elapsed_s=time.perf_counter()-t0)
    save('held.json',result)
    print(result)


if __name__=='__main__':
    run()
