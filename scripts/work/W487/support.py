"""Path counts, one-vertex projection supports, and deterministic error floors."""
from itertools import product,permutations
from distributed import packet
from screen import *

def determinant(a):
    # Fraction-free elimination. Reduced Euler Laplacian has positive pivots.
    prev=1
    for i in range(len(a)):
        curr=a[i][i]
        assert curr>0
        for j in range(i+1,len(a)):
            for k in range(i+1,len(a)):
                v=a[j][k]*curr-a[j][i]*a[i][k]
                assert v%prev==0
                a[j][k]=v//prev
        prev=curr
    return prev

def count(w):
    e=edges(w)
    n=Counter(w[:-1])
    nodes=sorted(set(w)-{w[-1]})
    tau=determinant([[n[x]*(x==y)-e[x,y] for y in nodes] for x in nodes])
    a=tau*math.prod(math.factorial(k-(x!=w[-1])) for x,k in n.items())
    b=math.prod(math.factorial(k) for k in e.values())
    assert a%b==0
    return a//b

def connected(E,root):
    adj=defaultdict(set)
    for x,y in E:
        adj[x].add(y)
        adj[y].add(x)
    reach={root}
    todo=[root]
    while todo:
        for x in adj[todo.pop()]:
            if x not in reach:
                todo.append(x)
                reach.add(x)
    return len(reach)==len(adj)

def each(w):
    e=edges(w)
    neighbors=defaultdict(set)
    for x,y in e:
        neighbors[x].add(y)
    def visit(path):
        if len(path)==len(w):
            yield path
            return
        x=path[-1]
        for y in neighbors[x]:
            if e[x,y]:
                e[x,y]-=1
                if len(path)==len(w)-1 or connected([k for k,v in e.items() if v],y):
                    yield from visit(path+(y,))
                e[x,y]+=1
    yield from visit(w[:1])

def table(pairs,d):
    return tuple(sorted(5*ZERO[x][d]+DIG[y][1] for x,y in pairs if min(x,y)>=0))

def possible(w,m,d):
    # Complete to a circuit via -1. Contract all visits to m into transitions.
    aug=(-1,)+w+(-1,)
    E=list(zip(aug,aug[1:]))
    left=[x for x,y in E if y==m]
    right=[y for x,y in E if x==m]
    rest=[(x,y) for x,y in E if x!=m and y!=m]
    options=set()
    for order in permutations(right):
        pairs=list(zip(left,order))
        if connected(rest+pairs,-1):
            options.add(table(pairs,d))
    return options

def mistakes(runs):
    by=defaultdict(list)
    for _,_,w in runs:
        for x,m,y in zip(w,w[1:],w[2:]):
            by[m].append((x,y//5%5))
    ans=[]
    for d in range(4):
        errors=0
        for L in by.values():
            if d==3:
                keep=sum(n for y,n in Counter(y for x,y in L).most_common(2))
                check=max(sum(y in (a,b) for x,y in L) for a,b in product(range(5),repeat=2))
            else:
                C=[Counter(y for x,y in L if ZERO[x][d]==z) for z in range(2)]
                keep=sum(max(c.values(),default=0) for c in C)
                check=max(sum(y==ab[int(x//[25,5,1][d]%5==0)] for x,y in L) for ab in product(range(5),repeat=2))
            assert keep==check
            errors+=len(L)-keep
        ans.append(errors)
    return ans

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    held={m for j,_,w in runs if j>=6 for m in w[1:-1]}
    receipts=[]
    for j,a,w in runs:
        assert all(x!=y for x,y in zip(w,w[1:]))
        n=count(w)
        seq=list(each(w)) if n<=10000 else None
        if seq:
            assert len(seq)==n
        record=dict(panel=j,start=a,orders=n,enumerated=seq is not None,features=[])
        for d in range(3):
            active={}
            for m in sorted(set(w)&held):
                opts=possible(w,m,d)
                assert opts
                if seq:
                    assert opts=={table([(x,y) for x,t,y in zip(v,v[1:],v[2:]) if t==m],d) for v in seq}
                if len(opts)>1:
                    active[m]=len(opts)
            record['features'].append(dict(active=active,limit=min(n,math.prod(active.values()))))
        receipts.append(record)
        print(j,a,n,[f['limit'] for f in record['features']])
    for i in range(24):
        p,c,target=packet(chart,runs,i)
        assert mistakes(p)[i%3]==0
    res=dict(mistakes=mistakes(runs),held_middles=len(held),records=receipts,seconds=time.monotonic()-start)
    print(res['mistakes'],len(held))
    (OUT/'support.json').write_text(json.dumps(res,indent=2)+'\n')
