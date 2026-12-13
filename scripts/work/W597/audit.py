from pinned import *
from math import isqrt

def primes(bound):
    n=1000000007
    a=1
    while a<=bound:
        if all(n%d for d in range(2,isqrt(n)+1)):
            yield n
            a*=n
        n+=2

def modular(e,end,p):
    # Transposed out-Laplacian minor in sparse representation,
    # no preliminary graph contractions.
    labels=sorted({x for t in e for x in t}-{end})
    rows={x:Counter() for x in labels}
    for x,y in e:
        if x!=end:
            rows[x][x]+=1
            if y!=end:rows[y][x]-=1
    det=1
    for i,k in enumerate(labels):
        if not rows[k][k]%p:
            u=next((x for x in labels[i+1:] if rows[x][k]%p),None)
            if u is None:return 0
            rows[k],rows[u]=rows[u],rows[k]
            det=-det
        d=rows[k][k]%p
        det=det*d%p
        inv=pow(d,-1,p)
        for x in labels[i+1:]:
            r=rows[x]
            if k in r:
                c=-r[k]*inv%p
                for y,a in rows[k].items():
                    v=(r[y]+c*a)%p
                    if v:r[y]=v
                    else:r.pop(y,None)
    return det

def dfs(e,x,end):
    left=defaultdict(Counter)
    for a,b in e:left[a][b]+=1
    def visit(x,n):
        if not n:return int(x==end)
        z=0
        for y in left[x]:
            if left[x][y]:
                left[x][y]-=1
                z+=visit(y,n-1)
                left[x][y]+=1
        return z
    return visit(x,len(e))

def run():
    st=time.perf_counter()
    p=load()
    rows=json.loads((out/'weights.json').read_text())['rows']
    checks=[]
    for r in rows:
        v=p[r['j']][r['l']:r['h']]
        e=list(zip(v,v[1:]))
        # Every nonterminal vertex selects one outgoing labelled exit.
        degrees=Counter(v[:-1])
        cap=prod(d for x,d in degrees.items() if x!=v[-1])
        moduli=list(primes(cap))
        assert prod(moduli)>cap
        for m,w in zip(r['masks'],r['ways']):
            a=orient(e,m)
            numerator=prod(factorial(k) for k in Counter(a).values())
            denominator=prod(factorial(k-1) for k in Counter(v).values())
            trees,rem=divmod(w*numerator,denominator)
            assert rem==0 and 1<=trees<=cap
            assert all(trees%q==modular(a,v[-1],q) for q in moduli)
            if len(v)<=32:assert dfs(a,v[0],v[-1])==w
        checks.append(dict(panel=names[r['j']],start=r['l'],cap=cap,moduli=moduli,
                           orientations=len(r['masks']),dfs=len(v)<=32))
    z=dict(checks=checks,total=sum(r['orientations'] for r in checks),
           dfs=sum(r['orientations'] for r in checks if r['dfs']),seconds=time.perf_counter()-st)
    (out/'audit.json').write_text(json.dumps(z)+'\n')
    print(z['total'],z['dfs'],z['seconds'])
if __name__=='__main__':run()
