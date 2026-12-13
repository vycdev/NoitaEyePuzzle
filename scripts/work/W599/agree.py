"""Find the longest invisible suffix after a single edit, over the whole field."""
import time, json
from collections import Counter,deque
from trial import OUT,MENU,run,setup


def edges(state):
    p,q,z,u,v = state
    rhs = (-q-(z+u)*v)%83
    if u:
        options = [rhs*pow(u,-1,83)%83]
    elif rhs:
        options = []
    else:
        options = range(83)
    for w in options:
        yield (q,u,w,v,(p+v*(2*w+v))%83)


def build():
    nodes = [(0,0,d,t,t*(2*d+t)%83) for d in range(83) for t in range(1,83)]
    ids = {x:i for i,x in enumerate(nodes)}
    adj = []
    for state in nodes:
        links = []
        for child in edges(state):
            if child not in ids:
                ids[child] = len(nodes)
                nodes.append(child)
                if len(nodes)>2000000:
                    raise RuntimeError('graph cap')
            links.append(ids[child])
        adj.append(links)
    return nodes,adj


def solve(adj):
    # Repeatedly remove sinks. The residual is exactly the set
    # reaching cycles, including any transient paths leading to them.
    incoming = [[] for _ in adj]
    for i,links in enumerate(adj):
        for j in links:
            incoming[j].append(i)
    degree = list(map(len,adj))
    queue = deque(i for i,n in enumerate(degree) if n==0)
    lengths = [None]*len(adj)
    while queue:
        i = queue.popleft()
        lengths[i] = 1+max((lengths[j] for j in adj[i]),default=-1)
        for j in incoming[i]:
            degree[j]-=1
            if not degree[j]:
                queue.append(j)
    return lengths


def short(d,t):
    # Check all possible next clean entries by taking the two absolute
    # state products. After the first three matching outputs, enumerate
    # the next entry again and check lag 4 directly.
    alt = (d+t)%83
    answers = []
    for e in range(83):
        f = (e+alt**2-d**2)%83
        if d*e%83!=alt*f%83:
            continue
        answers.append((e,[g for g in range(83) if (d+e*g-alt-f*(g+f*f-e*e))%83==0]))
    return answers


def realize(d,t,z,k,dec):
    # Directly choose two inputs to reach C=0, D=d then drive
    # the clean path to the specified entries. Last two choices are free.
    (a,b,c,h),s = setup(k)
    inputs = []
    for goal in [0,d]+z+[0,0]:
        feed = (goal-a-h*h)%83
        r = (feed-(-s if dec else s)*(a+b*c))%83 if (k[2]=='x')==dec else feed
        inputs.append(r)
        a,b,c,h = b,c,h,goal
    other = inputs[:]
    other[1] = (other[1]+t)%83
    x,end = run(inputs,k,dec)
    y,last = run(other,k,dec)
    assert (y[1]-x[1])%83==t and x[:1]+x[2:]==y[:1]+y[2:]
    assert last!=end
    return len(x)-2


def main():
    start = time.perf_counter()
    nodes,adj = build()
    lengths = solve(adj)
    n = 83*82
    for i,(_,_,d,t,_) in enumerate(nodes[:n]):
        brute = short(d,t)
        table = [(nodes[j][2],[nodes[l][2] for l in adj[j]]) for j in adj[i]]
        assert table==brute
    life = [2+x if x is not None else -1 for x in lengths[:n]]
    best = life.index(-1 if -1 in life else max(life))
    path,seen = [],{}
    i = best
    while i not in seen:
        seen[i] = len(path)
        path.append(i)
        if not adj[i]:
            break
        if lengths[i] is None:
            i = next(j for j in adj[i] if lengths[j] is None)
        else:
            i = max(adj[i],key=lambda j:lengths[j])
    cycle = seen[i] if lengths[i] is None else None
    d,t = nodes[best][2:4]
    z = [nodes[j][2] for j in path[1:]]
    if cycle is not None:
        period = [nodes[j][2] for j in path[cycle:]]
        z.extend(period*max(3,1+134//len(period)))
    for k in MENU:
        for dec in [True,False]:
            assert realize(d,t,z,k,dec)==len(z)+2
    report = dict(nodes=len(nodes),degree=Counter(map(len,adj)),
                  residual=lengths.count(None),starts=n,
                  surviving={k:sum(v<0 or v>=k for v in life) for k in (4,24,134)},
                  infinite=life.count(-1),longest_finite=max(life),d=d,t=t,
                  path_nodes=len(path),cycle_start=cycle,checked=len(z)+2,
                  seconds=time.perf_counter()-start)
    print(report)
    report['lifetimes']=life
    (OUT/'agree.json').write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
