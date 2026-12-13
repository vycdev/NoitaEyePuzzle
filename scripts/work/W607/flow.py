"""First signs. Anonymous follower capacities by residual max flow."""
from trial import OUT,src
from audit import wire
from local import matching,plant
from collections import defaultdict,deque
from itertools import chain
import json,time
def solve(Y):
    masks=[(1<<83)-1 for _ in range(83)]
    for y in Y:
        seen=0
        for r in y:
            masks[r]&=seen
            seen|=1<<r
    g=[{} for _ in range(168)]
    start=166;end=167
    def arc(x,y,cap):
        g[x][y]=cap
        g[y][x]=0
    for i,b in enumerate(masks):
        arc(start,i,1);arc(i+83,end,3)
        for j in range(83):
            if b>>j&1 and j!=i: arc(i,83+j,84)
    total=0
    while True:
        parent={start:-1}
        q=deque([start])
        while q and end not in parent:
            u=q.popleft()
            for v,w in g[u].items():
                if w and v not in parent:
                    parent[v]=u
                    q.append(v)
        if end not in parent:break
        v=end
        while v!=start:
            u=parent[v]
            g[u][v]-=1
            g[v][u]+=1
            v=u
        total+=1
    followers=[i for i in range(83) if i in parent]
    leaders=[i for i in range(83) if 83+i in parent]
    assert 83-len(followers)+3*len(leaders)==total
    # Certify the cut without the residual graph.
    assert sorted({x for r in followers for x in range(83) if x!=r and
                  all(r not in y or x in y[:y.index(r)] for y in Y)})==leaders
    return total,followers,leaders
if __name__=='__main__':
    tic=time.perf_counter()
    for m in range(4):
        for i in range(1,25):
            a=iter(map(int,plant(m,i).split()))
            assert next(a)==m
            Y=[[next(a) for _ in range(next(a))] for j in range(9)]
            assert solve(Y)[0]>=60
    Y=wire()[1]
    result=[]
    for mask in range(1,512):
        Z=[y for j,y in enumerate(Y) if mask>>j&1]
        val,followers,leaders=solve(Z)
        assert matching(Z)['size']==val
        result.append(val)
    bysize=[]
    for k in range(1,10):
        w=[v for i,v in enumerate(result,1) if bin(i).count('1')==k]
        bysize.append([sum(v>=60 for v in w),min(w),max(w)])
    print(bysize,leaders,len(followers),time.perf_counter()-tic)
    (OUT/'flow.json').write_text(json.dumps(dict(subsets=result,summary=bysize,
                         followers=followers,leaders=leaders)))
