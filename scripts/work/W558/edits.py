"""Minimum edit cost in a relaxation that forgets the list at each edit."""
import json,time
from itertools import product
from functools import lru_cache
import returns as U
import trial as T
import replay as R


def obstacles(x,k,b,r,S,m=83):
    # For each offset collect forbidden unchanged intervals.
    rows=[]
    subs=[]
    for h in range(len(k)):
        key=k[h:]+k[:h]
        bad=[]
        relaxed=0
        for i,j in U.pairs(x):
            d=U.domain(x,i,j,key,b,r,m)
            if d.isdisjoint(S):
                bad.append((i,j))
                if r or all(((m-1)*b+(1-2*b)*v-key[j%len(k)])%m not in S for v in range(j-i)):
                    relaxed+=1
        rows.append(bad)
        subs.append((relaxed+2)//3)
    return rows,subs


def backward(n,rows):
    # h is the phase at payload t minus t. Value applies immediately after a break.
    L=len(rows)
    end=[[n]*L for _ in range(n+1)]
    for h,row in enumerate(rows):
        for i,j in row:
            end[i][h]=j
    value=[[0]*L for _ in range(n+1)]
    for i in reversed(range(n)):
        for h in range(L):
            last=end[i][h]=min(end[i][h],end[i+1][h])
            if last==n:
                continue
            # Edit at any boundary j up to and including first forbidden endpoint.
            value[i][h]=1+min(min(value[j+1][h-1],value[j+1][h],value[j][(h+1)%L] if j>i else n)
                              for j in range(i,last+1))
        # One or more insertions before i
        for _ in range(2):
            for h in reversed(range(L)):
                value[i][h]=min(value[i][h],1+value[i][(h+1)%L])
    return value[0]


def forward(x,k,b,r,S,m,free):
    # Shortest edited prefix ending in a break, then extend that prefix without edits.
    n,L=len(x),len(k)
    cost=[[n+1]*L for _ in range(n+1)]
    cost[0]=[0 if free else h for h in range(L)]
    earliest=[0]*L
    for i in range(n+1):
        reach=[min(cost[a][h] for a in range(earliest[h],i+1)) for h in range(L)]
        if i==n:
            return min(reach)
        # Repeated insertions at the same boundary.
        for h in range(L):
            cost[i][h]=min(cost[i][h],min(reach[h-z]+z for z in range(1,L+1)))
        for h in range(L):
            cost[i+1][h]=1+min(reach[h],reach[(h+1)%L],cost[i][h],cost[i][(h+1)%L])
        if x[i] not in x[:i]:
            continue
        d=x[i-1::-1].index(x[i])+1
        for h in range(L):
            if r:
                shift=sum(k[(i-a+h)%L] for a in range(d+1))
                loc=range(m-d,m) if b else range(d)
            else:
                shift=k[(i+h)%L]
                q=len(set(x[i-d+1:i]))
                loc=[m-1-q if b else q]
            if not any((y-shift)%m in S for y in loc):
                earliest[h]=max(earliest[h],i-d+1)


def solve(x,k,b,r,S,m=83):
    rows,subs=obstacles(x,k,b,r,S,m)
    values=backward(len(x),rows)
    assert values[0]==forward(x,k,b,r,S,m,False)
    assert min(values)==forward(x,k,b,r,S,m,True)
    return [subs[0],min(subs),values[0],min(values)]


def tiny():
    m=4
    k=(1,3,2)
    S={0,1}
    n=0
    for b,r in product(range(2),repeat=2):
        for x in product(range(m),repeat=4):
            bound=solve(x,k,b,r,S,m)
            # All one-edit variants of a real clean wire, if x itself is clean.
            d=list(range(m))
            for t,c in enumerate(x):
                z=k[t%3]
                if (d.index(c)-z)%m not in S:
                    break
                d.remove(c)
                d.insert(3*b,c)
                if r:
                    d=d[z:]+d[:z]
            else:
                assert bound==[0]*4
                for i in range(5):
                    for ch in range(m):
                        y=x[:i]+(ch,)+x[i:]
                        assert solve(y,k,b,r,S,m)[2]<=1
                        n+=1
                        if i<4:
                            y=x[:i]+(ch,)+x[i+1:]
                            assert max(solve(y,k,b,r,S,m))<=1
                            n+=1
                    if i<4:
                        assert solve(x[:i]+x[i+1:],k,b,r,S,m)[2]<=1
                        n+=1
    return n


def main():
    start=time.monotonic()
    report={'tiny':tiny(),'settings':[]}
    print(report)
    xs=R.inputs()
    for h,(key,e,r) in enumerate(T.menu(T.KEYS)):
        b=int(e=='back')
        k=tuple(map(T.A.index,key))
        for p in T.verse():
            x=next(q for i in range(len(p)-134) if T.legal(q:=T.cipher(p[i:i+135],key,e,r,encrypt=True)))
            assert solve(x,k,b,r,U.SETS[0])==[0]*4
            assert max(solve(T.damage(x,60),k,b,r,U.SETS[0]))<=1
        row=[]
        for S in U.SETS:
            vals=[solve(x,k,b,r,S) for x in xs]
            row.append(vals)
        print(h,[[(sum(col),min(col)) for col in zip(*v)] for v in row])
        report['settings'].append(row)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (T.DEST/'edits.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__':
    main()
