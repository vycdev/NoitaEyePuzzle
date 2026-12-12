"""Upper bounds by relaxing Euler paths to independent vertex routings."""
import itertools as it
from screen import *

def paths(w):
    remain=edges(w)
    out=defaultdict(set)
    for x,y in remain:
        out[x].add(y)
    def visit(a):
        if len(a)==len(w):
            assert a[-1]==w[-1]
            yield a
        for y in out[a[-1]]:
            k=(a[-1],y)
            if remain[k]:
                remain[k]-=1
                yield from visit(a+(y,))
                remain[k]+=1
    return list(visit(w[:1]))

def audit(runs):
    held=[paths(w) for j,a,w in runs if j>=6]
    checks=[]
    for i,w in enumerate([(0,1,0,2,0,3,0),(0,1,0,1,2,0,2,1),(0,1,2,1,0,2,0,1,2)]+
                          [L[0] for L in held if len(L)>1]):
        values=paths(w)
        R=rng('audit',i)
        n=20000
        expected=n/len(values)
        c=Counter(walk(w,R) for _ in range(n))
        assert set(c)==set(values)
        z=max(abs(x-expected) for x in c.values())/math.sqrt(expected*(1-1/len(values)))
        assert z<6
        checks.append([w,len(values),min(c.values()),max(c.values()),z])
    return [len(L) for L in held],checks

def routes(w,m,d):
    inc=[ZERO[w[i-1]][d] if i else None for i,x in enumerate(w) if x==m]
    out=[DIG[w[i+1]][1] if i+1<len(w) else None for i,x in enumerate(w) if x==m]
    ans=set()
    for perm in it.permutations(out):
        ans.add(tuple(sorted(5*z+y for z,y in zip(inc,perm) if z!=None and y!=None)))
    return ans

def choices(runs,m,d,which):
    s={()}
    for j,a,w in runs:
        if which(j) and m in w:
            opts=routes(w,m,d)
            s={tuple(sorted(left+right)) for left in s for right in opts}
    return s

def gains(train):
    n=Counter(train)
    s=[sum(n[t] for t in range(i,i+5)) for i in [0,5]]
    return [math.log((n[k]*(5+len(train))/(1+n[k%5]+n[k%5+5])+5)/(s[k//5]+5)) for k in range(10)]

def bounds(chart,runs,d):
    parts={}
    for m in chart:
        train=choices(runs,m,d,lambda j:j<6)
        test=[choices(runs,m,d,lambda j:j==k) for k in (6,7,8)]
        rows=[]
        for r in train:
            g=gains(r)
            u=[max(sum(g[k] for k in v) for v in panel) for panel in test]
            rows.append(u+[sum(u)])
        parts[m]=list(map(max,zip(*rows)))
    return parts

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    support,checks=audit(runs)
    parts=[bounds(chart,runs,d) for d in range(3)]
    ceilings=[list(map(sum,zip(*p.values()))) for p in parts]
    result=dict(held=support,audit=checks,by_value=parts,ceilings=ceilings,seconds=time.monotonic()-start)
    print(support,checks,ceilings)
    (OUT/'bounds.json').write_text(json.dumps(result)+'\n')
