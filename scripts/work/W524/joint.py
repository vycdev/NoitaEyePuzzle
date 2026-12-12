"""Forward DP. Pack a bivariate count polynomial into a carry-free integer."""
from replay import *
from itertools import permutations
from collections import defaultdict

def joint(b,d,cut):
    c=Counter(b[j] for j in d)
    forbidden=[{b[k] for k in (j-1,j+1) if 0<=k<len(b) and k not in d and b[k] in c} for j in d]
    # Maximum coefficient is bounded by the ordered permutations of distinct tokens.
    bits=math.factorial(len(d)).bit_length()
    stride=c[66]+1
    distinguished=sorted(({60,66}|set().union(*forbidden))&set(c))
    last={v:max([i for i,f in enumerate(forbidden) if v in f]+
                [i for i,j in enumerate(d) if j<cut and v in (60,66)]) for v in distinguished}
    def hist():
        h=[0]*(max(c.values())+1)
        for v,n in c.items():
            if v not in distinguished: h[n]+=1
        return tuple(h)
    # Positive previous = anonymous sign with that many copies left.
    # Negative previous = -(value+1) for a distinguished sign.
    states={(hist(),tuple(c[v] for v in distinguished),0):1}
    peak=1
    for i,j in enumerate(d):
        after=[v for v in distinguished if last[v]>i]
        reset=i+1==len(d) or d[i+1]!=j+1
        nxt=defaultdict(int)
        def record(h,s,p,w):
            if len(after)<len(distinguished):
                h=list(h); r=[]
                for v,n in zip(distinguished,s):
                    if v in after: r.append(n)
                    else:
                        if n: h[n]+=1
                        if p==-v-1: p=n
                s=tuple(r)
            nxt[tuple(h),s,0 if reset else p]+=w
        for (h,s,p),w in states.items():
            for n in range(1,len(h)):
                m=h[n]-(n==p)
                if m:
                    r=list(h)
                    r[n]-=1
                    if n>1: r[n-1]+=1
                    record(r,s,n-1,m*w)
            for k,v in enumerate(distinguished):
                if s[k] and v not in forbidden[i] and p!=-v-1:
                    delta=(int(v==66)+stride*int(v==60)) if j<cut else 0
                    record(h,s[:k]+(s[k]-1,)+s[k+1:],-v-1,w<<(delta*bits))
        distinguished=after
        states=nxt
        peak=max(peak,len(states))
    result=sum(states.values())
    mask=(1<<bits)-1
    poly=Counter()
    for i in range((c[60]+1)*stride):
        if result&mask: poly[i%stride,i//stride]=result&mask
        result>>=bits
    assert not result
    return poly,peak

def tiny():
    tests=0
    for d in [[1,2,3,4,5,6,7],[1,2,3,5,6,8,9],[1,3,4,5,7,8,9]]:
        for frame in [[60,66,2,4],[4,2,1,1],[1,60,1,66]]:
            b=[0]*(max(d)+2)
            for i,v in zip([j for j in range(len(b)) if j not in d],frame): b[i]=v
            for cut in (2,4,6):
                true=Counter()
                for w in set(permutations([60,60,66,66,1,2,2])):
                    for j,v in zip(d,w): b[j]=v
                    if all(a!=c for a,c in zip(b,b[1:])):
                        x=[b[j] for j in d if j<cut]
                        true[x.count(66),x.count(60)]+=1
                assert joint(b,d,cut)[0]==true
                tests+=1
    return tests
def convolve(ps):
    z={(0,0):1}
    for p in ps:
        r=Counter()
        for (a,b),m in z.items():
            for (x,y),n in p.items(): r[a+x,b+y]+=m*n
        z=r
    return z
def tilt(p,a,b):
    weights={k:n*a**k[0]*b**(10-k[1]) for k,n in p.items()}
    total=sum(weights.values())
    return {k:Fraction(n,total) for k,n in weights.items()}

if __name__=='__main__':
    start=time.monotonic()
    report={'tiny':tiny()}
    print(report,flush=True)
    ref=json.load(open(out/'exact.json'))
    polys=[]
    for i,name in enumerate(names):
        p,peak=joint(bodies[i],D[i],cuts[i])
        if i>=5:
            assert sum(p.values())==ref[name]['total']
            for k,v in enumerate(['66','60']):
                assert sum(n for z,n in p.items() if z[k]==0)==ref[name]['zeros'][v]
        polys.append(p)
        report[name]=dict(peak=peak,counts=[[a,b,n] for (a,b),n in sorted(p.items())])
        print(name,peak,time.monotonic()-start,flush=True)
    for a,b in [(1,1),(3,1),(1,3),(3,3),(9,9)]:
        row=[]
        for g,need in zip(G,[1,2]):
            p=tilt(convolve(polys[i] for i in g),a,b)
            row.append([sum(n for (x,y),n in p.items() if x>=need and (not restrict or y==0))
                        for restrict in [False,True]])
        (u,v),(x,y)=row
        arr=list(map(float,[u*x,v*y,u*y]))
        print(a,b,arr)
        report[f'{a}-{b}']=arr
    (out/'joint.json').write_text(json.dumps(report))
