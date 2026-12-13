"""Sharp suffix-agreement bounds for both A30 paths under no-double wires."""
import json,time
from agree import edges
from contract import origin
from trial import OUT,setup,run,rng,MENU


def force(k,state,w):
    a,b,c,d = state
    mask = (a+b*c)*(1 if k[1]=='+' else -1)
    f = (w-a-d*d)%83
    x = f if k[2]=='x' else (f-mask)%83
    return x,(x+mask)%83


def paths(k,state,z,prior=None):
    # When j>=4, setting z[j+2] forces the plaintext at lag j-1.
    # z starts at z2. Each additional successful equality leaves
    # the last two inputs free, so every node with |z|>=4 is a candidate.
    if len(z)>=4:
        yield z
    for s in edges(state):
        w = s[2]
        y = prior
        if len(z)>=4:
            x,y = force(k,z[-4:],w)
            if x>=30 or y==prior:
                continue
        yield from paths(k,s,z+(w,),y)


def prefix(k,z,t):
    _,d,e,f = z[:4]
    nextwire = force(k,z[:4],z[4])[1] if len(z)>4 else None
    sign = 1 if k[1]=='+' else -1
    for b in range(83):
        x2,y2 = force(k,(b,0,d,e),f)
        if x2>=30 or y2==nextwire:
            continue
        for a in range(83):
            x1,y1 = force(k,(a,b,0,d),e)
            if x1>=30 or y1==y2:
                continue
            for r in range(30):
                if (r+t)%83>=30:
                    continue
                if k[2]=='x':
                    ys = [(r+sign*(d-r+a*b))%83]
                elif sign==1:
                    ys = [(r+d+a*b)*42%83]
                else:
                    ys = range(83) if (r-d-a*b)%83==0 else []
                for y in ys:
                    if y1 in (y,(y+t)%83):
                        continue
                    p = (d-(r if k[2]=='x' else y))%83
                    return (p,a,b,0),r,y


def optimum(k):
    candidates = []
    for d in range(83):
        for t in range(1,83):
            if min(t,83-t)>29:
                continue
            for z in paths(k,origin(d,t),(0,d)):
                candidates.append((len(z),t,z))
    for index,(length,t,z) in enumerate(sorted(candidates,reverse=True)):
        start = prefix(k,z,t)
        if start is not None:
            # z2 through z[length+1] fix lag 1 through length-2.
            return dict(bound=length,t=t,z=z,start=start,candidates=len(candidates),
                        checked=index+1)
    raise RuntimeError('No feasible suffix of length >=4')


def advance(k,state,x):
    a,b,c,d = state
    y = (x+(1 if k[1]=='+' else -1)*(a+b*c))%83
    new = (a+(x if k[2]=='x' else y)+d*d)%83
    return (b,c,d,new),y


def attain(k,bound):
    t,z = bound['t'],bound['z']
    target,r,y = bound['start']
    rand = rng('reach',MENU.index(k))
    assert len(z)+5<=135
    for attempt in range(5000000):
        state = setup(k)[0]
        prev = 66
        xs = []
        for j in range(min(8,135-len(z)-5)):
            choices = list(range(30))
            rand.shuffle(choices)
            for x in choices:
                ns,w = advance(k,state,x)
                if w!=prev:
                    state,prev = ns,w
                    xs.append(x)
                    break
        for goal in target:
            x,w = force(k,state,goal)
            if x>=30 or w==prev:
                break
            state,prev = advance(k,state,x)
            xs.append(x)
        else:
            assert state==target
            if prev not in (y,(y+t)%83):
                break
    else:
        return None
    edit = len(xs)
    xs.append(r)
    state,prev = advance(k,state,r)
    assert prev==y and state[2:]==z[:2]
    for goal in z[2:]:
        x,w = force(k,state,goal)
        assert x<30 and w!=prev
        state,prev = advance(k,state,x)
        xs.append(x)
    for _ in range(2):
        x = next(i for i in range(30) if advance(k,state,i)[1]!=prev)
        state,prev = advance(k,state,x)
        xs.append(x)
    alt = xs[:]
    alt[edit] = (r+t)%83
    wires = []
    for x in [xs,alt]:
        assert max(x)<30 and len(x)<=135
        w,end = run(x,k,False)
        assert all(a!=b for a,b in zip((66,)+w,w))
        assert run(w,k)==(tuple(x),end)
        wires.append(w)
    assert [i for i,(a,b) in enumerate(zip(*wires)) if a!=b]==[edit]
    assert len(xs)-edit-1==bound['bound']
    return dict(attempts=attempt+1,x=xs,edit=edit,y=wires[0])


if __name__=='__main__':
    start = time.perf_counter()
    report = {}
    for k in MENU[:4]:
        b = optimum(k)
        for key in [k,'R'+k[1:]]:
            w = attain(key,b)
            print(key,b,w and w['attempts'],flush=True)
            report[key] = dict(relaxation=b,witness=w)
    report['seconds'] = time.perf_counter()-start
    print(report['seconds'])
    (OUT/'restrict.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
