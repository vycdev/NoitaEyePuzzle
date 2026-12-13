from sensitivity import *
from math import factorial

def brute(v):
    def pairs(xs):
        if not xs:yield [];return
        for i in range(1,len(xs)):
            for rem in pairs(xs[1:i]+xs[i+1:]):
                yield [(xs[0],xs[i])]+rem
    g=defaultdict(list)
    for i,x in enumerate(v):g[x].extend([2*i,2*i+1])
    counts=Counter()
    for setting in product(*(pairs(a) for a in g.values())):
        m={}
        for w in setting:
            for a,b in w:m[a]=b;m[b]=a
        z=''
        i=0
        while True:
            z+=v[i//2]
            k=m[i]
            if k==2*len(v)-1:break
            i=k+1 if k%2 else k-1
        if len(z)==len(v):counts[z]+=1
    def edges(s):return Counter(tuple(sorted(w)) for w in zip(s,s[1:]))
    possible={v[0]+''.join(t)+v[-1] for t in permutations(v[1:-1])}
    assert counts.keys()=={w for w in possible if edges(w)==edges(v)}
    assert set(counts.values())=={prod(factorial(k) for k in edges(v).values())}
    return [len(counts),sum(counts.values())]

def signs(p):
    z=[]
    for i in range(512):
        q=[v.copy() for v in p]
        for j,rs in enumerate(runs):
            if (i>>j)&1:
                for l,h in rs:q[j][l:h]=q[j][l:h][::-1]
        z.append(verify(q,p,1)[0])
    assert z==z[::-1]
    return dict(scores=z,single=[z[1<<j] for j in range(9)],min=min(z),max=max(z),
                eq=z.count(z[0]),le=sum(v<=z[0] for v in z))

if __name__=='__main__':
    st=time.perf_counter()
    p=load()
    observed=measure(p)[0]
    z={'brute':{v:brute(v) for v in ('aba','abcbac','abacaba','abcaacb'.replace('aa','ada'),'ababcbac','abcbadca')}}
    z['signs']=s=signs(p)
    print({k:v for k,v in s.items() if k!='scores'},flush=True)
    orb=json.loads((out/'orbit.json').read_text())
    ps={'panels':s['le']/512,'runs':orb['le'][0]/orb['n']}
    solo={}
    for mode,arm in enumerate(['trail','fliptrail']+[f'solo-{j}' for j in range(9)],4):
        rows=generate(p,mode,arm,49999 if mode<=5 else 9999,128)
        z[arm]=r=tail(observed,[w[0] for w in rows])
        if mode<=5:ps[arm]=r['p']
        else:solo[arm]=r['p']
        print(arm,r['mean'],r['p'],flush=True)
    z['adjusted']=holm(ps)
    z['solo']=holm(solo)
    z['seconds']=time.perf_counter()-st
    (out/'direction.json').write_text(json.dumps(z)+'\n')
    print(z['adjusted'],z['solo'],z['seconds'])
