"""Contract maximal forced paths, then peel sinks on the free-state graph."""
import ctypes as ct
from collections import deque,Counter
import json,time
from agree import edges,realize,short,MENU,OUT
from trial import BULK

lib = ct.CDLL(str(BULK/'segment.dylib'))
lib.init.restype = ct.c_int64
Int = ct.c_int


def origin(d,t):
    return (0,0,d,t,t*(2*d+t)%83)


def expand(code):
    p,z,v = code//6889,code//83%83,code%83
    return (p,-z*v%83,z,0,v)


def segment(state):
    n = Int()
    dst = lib.chain(*state,ct.byref(n))
    assert dst!=-2
    return n.value,dst


def finite(state,remaining):
    # Separate direct depth-limited walker, no native code or contraction.
    return remaining==0 or any(finite(s,remaining-1) for s in edges(state))


def solve(starts):
    pending = {j for n,j in starts if j>=0}
    graph,reverse,dead = {},{},{}
    ends,lens = (Int*83)(),(Int*83)()
    while pending:
        b = pending.pop()
        lib.branch(b,ends,lens)
        graph[b] = []
        dead[b] = (0,None)
        for w,(j,n) in enumerate(zip(ends,lens)):
            if j==-2:
                raise RuntimeError('step cap')
            if j==-1:
                dead[b] = max(dead[b],(1+n,w))
            else:
                graph[b].append((j,1+n,w))
                reverse.setdefault(j,[]).append(b)
                if j not in graph:
                    pending.add(j)
    degree = {i:len(a) for i,a in graph.items()}
    sinks = deque(i for i in degree if not degree[i])
    lifetime = {}
    while sinks:
        i = sinks.popleft()
        lifetime[i] = max([dead[i]]+[(lifetime[j][0]+n,w) for j,n,w in graph[i]])
        for src in reverse.get(i,[]):
            degree[src]-=1
            if degree[src]==0:
                sinks.append(src)
    choice = {i:(lifetime[i][1] if i in lifetime else
                 next(w for j,n,w in a if j not in lifetime)) for i,a in graph.items()}
    print('free nodes',len(graph),'edges',sum(map(len,graph.values())),'steps',lib.init(),flush=True)
    lengths = [2+n if j<0 else (2+n+lifetime[j][0] if j in lifetime else -1)
               for n,j in starts]
    return lengths,choice,len(graph)-len(lifetime)


def witness(pair,life,choice):
    d,t = pair
    s = origin(d,t)
    seen,z = {},[]
    while True:
        if s[3]:
            s = next(edges(s))
        elif (s[1]+s[2]*s[4])%83:
            assert life==len(z)+2
            break
        else:
            code = (s[0]*83+s[2])*83+s[4]
            assert expand(code)==s
            if code in seen:
                assert life==-1
                break
            seen[code] = len(z)
            s = list(edges(s))[choice[code]]
        z.append(s[2])
    if life==-1:
        cycle = z[seen[code]:]
        z += cycle*max(3,1+134//len(cycle))
    for k in MENU:
        for dec in [True,False]:
            assert realize(d,t,z,k,dec)==len(z)+2
    return dict(d=d,t=t,life=life,checked=len(z)+2,
                cycle=len(cycle) if life==-1 else None,
                transient=seen[code] if life==-1 else None)


def main():
    start = time.perf_counter()
    assert lib.init()==0
    pairs = [(d,t) for d in range(83) for t in range(1,83)]
    starts = [segment(origin(*p)) for p in pairs]
    life,choice,residual = solve(starts)
    for (d,t),l in zip(pairs,life):
        s = origin(d,t)
        assert short(d,t)==[(a[2],[b[2] for b in edges(a)]) for a in edges(s)]
        for n in (4,24,134):
            assert finite(s,n-2)==(l<0 or l>=n)
    witnesses = [witness(pairs[life.index(v)],v,choice) for v in sorted(set([min(life),max(life)]))]
    report = dict(steps=lib.init(),free=len(choice),residual=residual,
                  surviving={n:sum(x<0 or x>=n for x in life) for n in (4,24,134)},
                  infinite=life.count(-1),longest_finite=max(life),witnesses=witnesses,
                  seconds=time.perf_counter()-start)
    print(report)
    report['lifetimes']=life
    (OUT/'contract.json').write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
