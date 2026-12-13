"""Anonymous phase capacity under special-sign actions. No letter assignment."""
from trial import OUT,src,rng
from audit import wire
from collections import defaultdict,Counter
from itertools import product
from functools import lru_cache
import time,subprocess,json
def rotations(c):
    return sorted(set(c[i:]+c[:i] for i in range(4)))
@lru_cache(None)
def fit(cs):
    def dfs(i,b):
        if i==len(cs):return True
        for r in rotations(cs[i]):
            z=tuple(x+y for x,y in zip(b,r))
            if max(z)<=20 and dfs(i+1,z):return True
        return False
    # Singletons can always fill the remaining cells.
    v=dfs(0,(0,)*4)
    if cs and max(cs[0])>20:return False
    # Reachable tuples of loads in reverse order. Stop as soon as one
    # assignment of the largest groups fits, filling smaller ones by recursion.
    @lru_cache(None)
    def back(i,b):
        if i<0:return True
        c=cs[i]
        for j in range(4):
            rem=tuple(x-c[(k-j)%4] for k,x in enumerate(b))
            if min(rem)>=0 and back(i-1,rem):return True
        return False
    assert v==back(len(cs)-1,(20,)*4)
    return v

def check(edges):
    # All unconnected nodes have unit mass. Check a potential by traversal.
    adj=defaultdict(list)
    for x,y,w in edges:
        adj[x].append((y,w))
        adj[y].append((x,-w))
    val={}
    groups=[]
    for r in adj:
        if r in val:continue
        val[r]=0
        q=[r]; c=[0]*4
        for x in q:
            c[val[x]]+=1
            for y,d in adj[x]:
                a=(val[x]+d)%4
                if y not in val:
                    val[y]=a;q.append(y)
                elif val[y]!=a:return -1
        if sum(c)>1: groups.append(min(rotations(tuple(c))))
    key=tuple(sorted(groups,key=lambda c:(max(c),sum(c),c),reverse=True))
    if any(max(c)>20 for c in key):return 0
    return int(fit(key))

def replay(edges):
    # Independently merge residue histograms along a reversed edge list.
    parent=list(range(83)); shift=[0]*83
    def top(x):
        h=0
        while x!=parent[x]:
            h+=shift[x];x=parent[x]
        return x,h
    for a,b,w in reversed(edges):
        x,i=top(a);y,j=top(b)
        if x==y:
            if (w+i-j)%4:return -1
        else:parent[x]=y;shift[x]=(j-i-w)%4
    counts=defaultdict(lambda:[0]*4)
    for r in range(83):
        x,v=top(r);counts[x][v%4]+=1
    key=tuple(sorted([min(rotations(tuple(c))) for c in counts.values() if sum(c)>1],
                     key=lambda c:(max(c),sum(c),c),reverse=True))
    return int(all(max(c)<=20 for c in key) and fit(key))

def links(Y,s,law):
    # Context following an ordinary sign is (physical predecessor, sign).
    # At panel starts shifts impose nothing. A reset overrides all earlier history.
    table=defaultdict(list)
    for y in Y:
        prev=66;ctx=None;d=0
        for r in y:
            if r in s:
                if isinstance(law,str):
                    ctx=('reset',r if law=='own' else -1)
                else:d+=law[s.index(r)]
            else:
                if ctx is not None:table[ctx].append((r,d))
                ctx=(prev,r);d=0
            prev=r
    return [(v[0][0],y,(d-v[0][1])%4) for v in table.values() for y,d in v[1:]]

def batch(Y,s):
    # Second construction from successive ordinary locations, collapsed to
    # constraints linear in the three shifts. A gap with no ordinary predecessor
    # gives no condition for the additive laws.
    by=defaultdict(list)
    for y in Y:
        idx=[i for i,r in enumerate(y) if r not in s]
        for a,b in zip(idx,idx[1:]):
            key=(y[a-1] if a else 66,y[a])
            by[key].append((y[b],tuple(y[a+1:b].count(t) for t in s)))
    fixed=[];var=[]
    for row in by.values():
        for (x,a),(y,b) in zip(row,row[1:]):
            delta=tuple(j-i for i,j in zip(a,b))
            if any(delta):var.append((x,y,*delta))
            else:fixed.append((x,y,0))
    return fixed,var

def plants():
    for law in ('same','own','add','counter'):
        for i in range(1,25):
            g=rng(law,i)
            chart=g.sample(range(83),83)
            s=chart[80:]
            f=g.choices(range(4),k=83*83)
            w=tuple(g.choices(range(4),k=3))
            Y=[]
            for n in src.lens:
                y=[];v=g.randrange(4)
                counter=[0]*20
                for _ in range(n):
                    x=g.randrange(23)
                    if x>=20:
                        y.append(s[x-20])
                        if law=='add':v=(v+w[x-20])%4
                        else:v=w[0 if law=='same' else x-20]
                        counter=[0]*20
                    elif law=='counter':
                        y.append(chart[4*x+counter[x]])
                        counter[x]=(counter[x]+1)%4
                    else:
                        r=chart[4*x+v]
                        v=f[83*(y[-1] if y else 66)+r]
                        y.append(r)
                Y.append(y)
            if law=='counter':
                for a in range(0,80,4):
                    Q=chart[a:a+4]
                    assert all(next((r for r in y if r in Q),Q[0])==Q[0] for y in Y)
                continue
            edges=links(Y,s,w if law=='add' else law)
            assert check(edges)==replay(edges)==1
            if law=='add':
                u,t=batch(Y,s)
                assert check(u+[(x,y,a*w[0]+b*w[1]+c*w[2]) for x,y,a,b,c in t])==1

if __name__=='__main__':
    tic=time.perf_counter()
    plants()
    Y=wire()[1]
    data=' '.join(map(str,[x for y in Y for x in [len(y)]+y]))
    rows=subprocess.check_output(['generated/work_W607/special'],input=data,text=True).splitlines()
    first=rows.pop()
    assert len(rows)==892
    print(first,flush=True)
    total=Counter()
    for i,line in enumerate(rows):
        s=tuple(map(int,line.split()))
        for law in ('same','own'):
            e=links(Y,s,law)
            z=check(e)
            assert z==replay(e)
            total[law]+=z==1
        fixed,var=batch(Y,s)
        wins=0
        for a,b,c in product(range(4),repeat=3):
            e=fixed+[(x,y,a*p+b*q+c*r) for x,y,p,q,r in var]
            z=check(e)
            assert z==replay(links(Y,s,(a,b,c)))
            if not (a or b or c): assert z==0
            total['add'+str(z)]+=1
            wins+=z==1
        total['any']+=wins>0
    print(total,time.perf_counter()-tic)
    (OUT/'special.json').write_text(json.dumps(dict(first=first,counts=total)))
