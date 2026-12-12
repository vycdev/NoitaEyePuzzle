"""Exact max tail by conditional product tables + a 3D cumulative count."""
from bisect import bisect_left
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from screen import *

def read():
    path=Path('generated/work_W487/project.json')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==json.load(open(OUT/'projection.json'))['sha256']
    P={}
    for i,M,c in json.loads(path.read_text()):
        P[i]=[({(d,m):tuple(V[k][d]) for k,m in enumerate(M) for d in range(3)},v) for V,v in c]
    return P

def records(runs):
    rows=defaultdict(lambda:defaultdict(list))
    for i,(_,a,w) in enumerate(runs):
        for x,m,y in zip(w,w[1:],w[2:]):
            for d in range(3):
                rows[d,m][i].append(5*ZERO[x][d]+DIG[y][1])
    return {k:{i:tuple(sorted(v)) for i,v in L.items()} for k,L in rows.items()}

@lru_cache(None)
def prob(tr,ts):
    r=F(1)
    for k in ts:
        n=sum(x//5==k//5 for x in tr)
        p=F(1+sum(x%5==k%5 for x in tr),len(tr)+5)
        r*=(tr.count(k)/p+5)/(n+5)
    return r

def factors(P,runs):
    T=records(runs)
    def local(row):
        tr=tuple(x for i,v in row.items() if runs[i][0]<6 for x in v)
        ts=tuple(x for i,v in row.items() if runs[i][0]>=6 for x in v)
        return prob(tr,ts)
    base=[math.prod((local(v) for (a,m),v in T.items() if a==d),start=F(1)) for d in range(3)]
    acts=defaultdict(dict)
    for i,C in P.items():
        for key in C[0][0]:
            values={row[key] for row,v in C}
            assert T[key].get(i,()) in values
            if len(values)>1:
                acts[key][i]=values
    tables=[]
    for key,by in sorted(acts.items()):
        table={}
        for vals in product(*by.values()):
            table[vals]=local({**T[key],**dict(zip(by,vals))})/local(T[key])
        tables.append((key,tuple(by),table))
    return base,tables

def pieces(P,tables,indices):
    local=[]
    interface=[]
    for key,idx,tab in tables:
        inc=set(idx).intersection(indices)
        if not inc:
            continue
        if len(inc)==len(idx):
            local.append((key,idx,tab))
        else:
            interface.extend((i,key) for i in sorted(inc))
    parts=defaultdict(Counter)
    for C in product(*(P[i] for i in indices)):
        vals={i:row for i,(row,v) in zip(indices,C)}
        u=[F(1)]*3
        for key,idx,tab in local:
            u[key[0]]*=tab[tuple(vals[i][key] for i in idx)]
        k=tuple((i,key,vals[i][key]) for i,key in interface)
        parts[k][tuple(u)]+=math.prod(v for row,v in C)
    return parts

def join(A,keyB,mixed):
    S=Counter()
    for keyA,counts in A.items():
        vals={(i,k):x for i,k,x in keyA+keyB}
        u=[F(1)]*3
        for key,idx,tab in mixed:
            u[key[0]]*=tab[tuple(vals[i,key] for i in idx)]
        for (x,y,z),n in counts.items():
            S[x*u[0],y*u[1],z*u[2]]+=n
    return S

def cube(C):
    axes=[sorted(set(v)) for v in zip(*C)]
    maps=[{v:i+1 for i,v in enumerate(a)} for a in axes]
    X,Y,Z=[len(a)+1 for a in axes]
    arr=[[[0]*Z for _ in range(Y)] for _ in range(X)]
    for (x,y,z),n in C.items():
        arr[maps[0][x]][maps[1][y]][maps[2][z]]+=n
    for i in range(1,X):
        for j in range(1,Y):
            for k in range(1,Z):
                arr[i][j][k]+=arr[i-1][j][k]
    for i in range(1,X):
        for j in range(1,Y):
            for k in range(1,Z):
                arr[i][j][k]+=arr[i][j-1][k]
                # z prefix applied separately below
    for i in range(1,X):
        for j in range(1,Y):
            for k in range(1,Z):
                arr[i][j][k]+=arr[i][j][k-1]
    assert arr[-1][-1][-1]==sum(C.values())
    return axes,arr

def indexed(c):
    axes=[sorted(set(v)) for v in zip(*c)]
    maps=[{v:i for i,v in enumerate(a)} for a in axes]
    return axes,[(maps[0][x],maps[1][y],maps[2][z],n) for (x,y,z),n in c.items()]

@lru_cache(maxsize=500000)
def cutoff(d,x,y):
    # All products below threshold must be separated by > 1e-10 log units.
    t=thresholds[d]/(x*y)
    i=bisect_left(Caxes[d],t)
    if i:
        assert Caxes[d][i-1]*5000000001<t*5000000000
    return i

def below(A,B,arr):
    X,L=indexed(A)
    Y,R=indexed(B)
    maps=[[[cutoff(d,x,y) for x in X[d]] for y in Y[d]] for d in range(3)]
    count=0
    for i,j,k,n in R:
        a,b,c=maps[0][i],maps[1][j],maps[2][k]
        count+=n*sum(w*arr[a[x]][b[y]][c[z]] for x,y,z,w in L)
    return count

if __name__=='__main__':
    start=time.monotonic()
    P=read()
    chart,runs=inputs()
    base,tables=factors(P,runs)
    verify([[math.log(x)] for x in base],[[sum(v)] for v in replay(runs)])
    thresholds=[max(base)/x for x in base]
    left=(0,8,9)
    right=(11,18)
    third=(7,10,12)
    assert sorted(P)==sorted(left+right+third)
    A=pieces(P,tables,left)
    B=pieces(P,tables,right)
    D=pieces(P,tables,third)
    assert list(D)==[()]
    C=D[()]
    Caxes,arr=cube(C)
    mixed=[t for t in tables if set(t[1])&set(left) and set(t[1])&set(right)]
    print('components',len(A),len(B),len(C),list(map(len,Caxes)),flush=True)
    total=math.prod(x['orders'] for x in json.load(open(OUT/'support.json'))['records'])
    active=math.prod(sum(v for row,v in c) for c in P.values())
    fail=0
    for k,(keyB,group) in enumerate(B.items()):
        L=join(A,keyB,mixed)
        fail+=below(L,group,arr)
        print(k,len(L),len(group),fail,flush=True)
    assert total%active==0 and 0<=fail<=active
    tail_count=(active-fail)*(total//active)
    result=dict(total=total,ge=tail_count,p=tail_count/total,base=list(map(str,base)),
                active=active,interfaces=[len(A),len(B)],axes=list(map(len,Caxes)),seconds=time.monotonic()-start)
    print(result)
    (OUT/'euler.json').write_text(json.dumps(result,indent=2)+'\n')
