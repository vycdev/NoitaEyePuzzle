from paths import *
import math

def unordered(v):
    return Counter((min(a,b),max(a,b)) for a,b in zip(v,v[1:]))

def walk(v,m):
    i=0
    q=[]
    while True:
        q.append(v[i//2])
        t=m[i]
        if t==2*len(v)-1:break
        i=t+1 if t%2 else t-1
    if len(q)==len(v):return q

def groups(v):
    g=defaultdict(list)
    for i,x in enumerate(v):g[x].extend([2*i,2*i+1])
    return list(g.values())

def pairings(a):
    if not a:
        yield []
    else:
        for i in range(1,len(a)):
            for rem in pairings(a[1:i]+a[i+1:]):
                yield [(a[0],a[i])]+rem

def check(v):
    matches=Counter()
    for setting in product(*(list(pairings(a)) for a in groups(v))):
        m=[None]*(2*len(v))
        for pairs in setting:
            for a,b in pairs:m[a]=b;m[b]=a
        q=walk(v,m)
        if q:matches[tuple(q)]+=1
    raw=unordered(v)
    options={(v[0],)+s+(v[-1],) for s in permutations(v[1:-1])}
    legal={t for t in options if unordered(t)==raw}
    assert matches.keys()==legal
    assert set(matches.values())=={math.prod(math.factorial(k) for k in raw.values())}
    return [len(legal),sum(matches.values())]

class Run:
    def __init__(self,v):
        self.v=v
        self.raw=unordered(v)
        self.m=[i^1 for i in range(2*len(v))]
        self.g=[a for a in groups(v) if len(a)>2]
        self.attempts=0

    def draw(self,r):
        if not self.g:return self.v
        for n in range(100000):
            for a in self.g:
                b=a.copy()
                r.shuffle(b)
                for i,j in zip(b[::2],b[1::2]):
                    self.m[i]=j
                    self.m[j]=i
            q=walk(self.v,self.m)
            if q:
                assert q[0]==self.v[0] and q[-1]==self.v[-1] and unordered(q)==self.raw
                self.attempts=max(self.attempts,n+1)
                return q
        raise RuntimeError('trail cap')

def main():
    t=perf_counter()
    checks=[check(list(s)) for s in ['aba','abcabca','abacabad','abcdcbad','abacbcacb']]
    p=load()
    observed=trial(p)+(diag(p),)
    samplers=[(j,l,h,Run(v[l:h])) for j,v in enumerate(p) for l,h in runs[j]]
    null=Counter()
    rank=Counter()
    for i in range(9999):
        r=rng('trail',i)
        q=[v.copy() for v in p]
        for j,l,h,obj in samplers:q[j][l:h]=obj.draw(r)
        verify(p,q)
        cells,s=details(q)
        assert s[0]==s[21]==diag(q)
        rank[sum(x>=s[0] for x in s)]+=1
        null[trial(q)+(s[0],)]+=1
    tails=[1+sum(y for x,y in null.items() if x[k]>=v) for k,v in enumerate(observed)]
    result=dict(observed=observed,tails=tails,adjusted=holm(tails,9999),den=10000,
                rank=rank,checks=checks,maxtry=max(a.attempts for *_,a in samplers),seconds=perf_counter()-t)
    print(result)
    (out/'trail.json').write_text(json.dumps(dict(result,counts=sorted(null.items())))+'\n')

if __name__=='__main__':main()
