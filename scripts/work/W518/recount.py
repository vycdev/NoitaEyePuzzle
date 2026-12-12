"""Recombine projected counts by single-run effects on full contingency tables."""
from replay import *
from math import lcm

def cells(words):
    c=defaultdict(Counter)
    for w in words:
        for i in range(1,len(w)-1):
            b=int(w[i+1]//5%5==0)
            for d,f in enumerate((25,5,1)):
                x=int(w[i-1]//f%5==0)
                c[w[i],d][x,b]+=1
    return c

def effect(c):
    a,b,u,v=[c[k] for k in product((1,0),repeat=2)]
    n=a+b+u+v
    return (F(a*v-b*u,n),F((a+b)*(u+v)*(a+u)*(b+v),n*n*(n-1)) if n>1 else F(0))

def dist(rr):
    total=cells(w for w,M,L in rr)
    scale=lcm(*(i.denominator for c in total.values() for i in effect(c)),
              *(n*n*max(1,n-1) for n in (sum(c.values()) for c in total.values())))
    base=[0]*6
    def add(dest,d,c,sign):
        for i,x in enumerate(effect(c)):
            assert scale%x.denominator==0
            dest[2*d+i]+=sign*int(scale*x)
    for (m,d),c in total.items(): add(base,d,c,1)
    weights=Counter({tuple(base):1})
    varying=set()
    for w,M,L in rr:
        if not M: continue
        change=Counter()
        own=cells([w])
        var=set()
        for row,v in L:
            delta=[0]*6
            for m,tab in zip(M,row):
                for d,(x,y,h) in enumerate(tab):
                    c=own[m,d]
                    n=sum(c.values())
                    new=Counter({(1,1):h,(1,0):x-h,(0,1):y-h,(0,0):n-x-y+h})
                    if new==c: continue
                    if x!=c[1,0]+c[1,1] or y!=c[0,1]+c[1,1]:
                        var.add((m,d))
                    merged=total[m,d].copy()
                    merged.subtract(c)
                    merged.update(new)
                    assert min(merged.values())>=0
                    add(delta,d,total[m,d],-1)
                    add(delta,d,merged,1)
            change[tuple(delta)]+=v
        assert not varying & var
        varying.update(var)
        res=Counter()
        for a,p in weights.items():
            for b,q in change.items(): res[tuple(x+y for x,y in zip(a,b))]+=p*q
        weights=res
    mult=math.prod(L[0][1] for w,M,L in rr if not M)
    for vec,v in weights.items():
        yield [(F(r*abs(r),scale*k) if k else F(0)) for r,k in zip(vec[::2],vec[1::2])],v*mult

def replay(ref,runs,P,g):
    def group(b):
        return dist([(w,M,L) for (j,a,w),(M,L) in zip(runs,P) if (j in g)==b])
    choices=Counter()
    for z,v in group(False):
        d=max(range(3),key=lambda d:abs(z[d]))
        choices[d,-1 if z[d]<0 else 1]+=v
    T=Counter()
    for z,v in group(True):
        for (d,s),p in choices.items(): T[s*z[d]]+=p*v
    n=sum(T.values())
    assert n==math.prod(count(w) for j,a,w in runs)
    if ref is None:
        e=json.load(open(OUT/'exact.json'))
        assert {F(q):v for q,t,v,p in e['tails']}==T
        assert choices=={(d,s):v for d,s,v in e['winners']}
    else:
        assert len(ref)==len(T)
        tail=0
        for (v,p),q in zip(ref,sorted(T,reverse=True)):
            tail+=T[q]
            assert tail/n==p and abs(v*abs(v)-float(q))<EPS
    return len(T)

def trials(mode,runs):
    data=json.load(open(OUT/(mode+'.json')))
    refs=json.load(open(OUT/'refs.json'))
    n=0
    for arm in ['positive','blank']:
        for i,rows in enumerate(data[arm]):
            rr=euler(runs,rng(mode+'-'+arm,i),i%3 if arm=='positive' else None)
            for g,r in zip(data['groups'],rows):
                tr=[w for w in rr if w[0] not in g]
                te=[w for w in rr if w[0] in g]
                Z=[tables(tr,d)[0]['z'] for d in range(3)]
                d=max(range(3),key=lambda j:round(abs(Z[j]),10))
                s=-1 if Z[d]<-EPS else 1
                t=s*tables(te,d)[0]['z']
                assert (d,s)==(r['d'],r['s']) and abs(t-r['t'])<EPS
                panels=sum(s*tables([w for w in te if w[0]==j],d)[0]['r']>EPS for j in g)>=2
                assert panels==r['panels']
                if mode=='split':
                    ref=refs['refs'][refs['groups'].index(g)]
                    assert r['E']==max(p for val,p in ref if val>=t-EPS)
                a,b=sorted([r['E'],r['N']])
                assert (panels and a<=.025 and b<=.05)==r['passed']
                if arm=='positive':
                    assert (r['passed'] and d==i%3 and Z[d]>EPS and t>EPS)==r['detected']
                n+=1
    return n

if __name__=='__main__':
    start=time.monotonic()
    runs=source()
    mode=sys.argv[1]
    if mode=='mass':
        P=json.load(open(OUT/'projection.json'))['P']
        L=json.load(open(OUT/'refs.json'))
        ans=dict(primary=replay(None,runs,P,[6,7,8]),designs=[replay(ref,runs,P,g) for ref,g in zip(L['refs'],L['groups'])])
    else:
        ans=dict(trials=trials(mode,runs))
    ans['seconds']=time.monotonic()-start
    print(ans)
    (OUT/('recount-'+mode+'.json')).write_text(json.dumps(ans)+'\n')
