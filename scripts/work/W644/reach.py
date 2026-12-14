"""Project prefix and initial history away. No unknown seed variables in the search."""
import time, random, hashlib, json
from itertools import product
from collections import Counter
import subprocess
from local import BULK, candidates, Cap, rows, A, B, OUT, physical, load_books

def reduce(matrix,columns):
    m=[r.copy() for r in matrix]
    row=0
    for j in columns:
        pivot=next((k for k in range(row,len(m)) if m[k][j]),None)
        if pivot is None:continue
        m[row],m[pivot]=m[pivot],m[row]
        scale=pow(m[row][j],-1,83)
        base=m[row]=[v*scale%83 for v in m[row]]
        for k,r in enumerate(m):
            if k!=row and r[j]:
                c=r[j]
                m[k]=[(v-c*b)%83 for v,b in zip(r,base)]
        row+=1
    return m[:row],m[row:]

def from_system(u,v,s,y,n,h):
    # Unknowns ordered from position -h through the last cell.
    m=[]
    for i,z in enumerate(y):
        r=[0]*(h+len(y))+[z]
        for j,c in [(i,1),(i-u[i%5]-1,1),(i-v[i%5]-1,s)]:
            r[h+j]=(r[h+j]+c)%83
        m.append(r)
    cut=h+len(y)-n
    _,rem=reduce(m,range(cut))
    assert all(not any(r[:cut]) for r in rem)
    return [r[cut:] for r in rem]

def from_impulses(u,v,s,y,n,h):
    # Independent route using affine responses to h basis impulses.
    def simulate(k):
        a=[int(j==k) for j in range(h)]
        for t,z in enumerate(y):
            a.append((z-a[-1-u[t%5]]-s*a[-1-v[t%5]])%83)
        return a[-n:]
    base=simulate(-1)
    columns=[[(b-z)%83 for b,z in zip(simulate(k),base)] for k in range(h)]
    # Left kernel vectors of the response matrix by incremental column basis.
    piv={}
    eq=[]
    for i,vector in enumerate(zip(*columns)):
        w=list(vector)+[int(j==i) for j in range(n)]
        for j in range(h):
            if not w[j]:continue
            if j not in piv:
                piv[j]=[z*pow(w[j],81,83)%83 for z in w]
                break
            w=[(z-w[j]*b)%83 for z,b in zip(w,piv[j])]
        else:
            eq.append(w[h:]+[sum(v*z for v,z in zip(w[h:],base))%83])
    return eq

ALL=(1<<83)-1
def add(a,b):
    if not (a and b):return 0
    if a==ALL or b==ALL:return ALL
    result=0
    while a and result!=ALL:
        i=(a&-a).bit_length()-1
        result|=((b<<i)&ALL)|(b>>(83-i))
        a&=a-1
    return result

def feasible(equations,n,w,reverse):
    relations=[]
    for r in equations:
        terms=[(i,tuple((z*v)%83 for v in range(w))) for i,z in enumerate(r[:-1]) if z]
        relations.append((r[-1],terms))
    nodes=0
    def dfs(dom):
        nonlocal nodes
        nodes+=1
        if nodes>100000: raise Cap
        dirty=True
        while dirty:
            dirty=False
            for z,terms in relations:
                prefix=[1]
                values=[]
                for i,c in terms:
                    m=sum(1<<c[v] for v in dom[i])
                    values.append(m)
                    prefix.append(add(prefix[-1],m))
                if not (prefix[-1]>>z&1):return False
                suffix=1
                for k in range(len(terms)-1,-1,-1):
                    i,c=terms[k]
                    if len(dom[i])>1:
                        other=add(prefix[k],suffix)
                        if other!=ALL:
                            keep=[v for v in dom[i] if other>>((z-c[v])%83)&1]
                            if not keep:return False
                            if len(keep)<len(dom[i]):
                                dom[i]=keep
                                dirty=True
                    suffix=add(suffix,values[k])
        # Entirely unconstrained coordinates can stay free.
        indices={i for _,terms in relations for i,_ in terms if len(dom[i])>1}
        if not indices:return True
        i=min(indices,key=lambda j:(len(dom[j]),-j if reverse else j))
        for v in dom[i]:
            trial=dom.copy()
            trial[i]=[v]
            if dfs(trial):return True
        return False
    try:
        return dfs([list(reversed(range(w))) if reverse else list(range(w)) for _ in range(n)]),nodes
    except Cap:
        return None,nodes

def compiled(eq,n,w,reverse):
    print(n,w,int(reverse),len(eq),file=worker.stdin)
    for row in eq:
        print(*row,file=worker.stdin)
    worker.stdin.flush()
    k,nodes=map(int,worker.stdout.readline().split())
    ans=(None if k<0 else bool(k),nodes)
    if n<=4:
        assert feasible(eq,n,w,reverse)==ans
    return ans

def check(a,b,s,y,n,h,w,known=None):
    left=from_system(a,b,s,y,n,h)
    right=from_impulses(a,b,s,y,n,h)
    l=reduce(left,range(n))[0]
    assert l==reduce(right,range(n))[0] and len(l)==len(left)==len(right)
    r=reduce(right,reversed(range(n)))[0]
    if known is not None:
        assert all(sum(x*v for x,v in zip(known,r))%83==r[-1] for r in left+right)
    x,nx=compiled(left+l+r,n,w,False)
    z,nz=compiled(right+r+l,n,w,True)
    if None not in (x,z):assert x==z
    return x,z,nx,nz,n-len(l)

def controls():
    rng=random.Random(int(hashlib.sha256(b'W644|reach|1').hexdigest(),16))
    result=Counter()
    for _ in range(120):
        h=rng.choice([1,2])
        a,b=([rng.randrange(h) for i in range(5)] for _ in range(2))
        s=rng.choice([-1,1])
        y=[rng.randrange(83) for i in range(rng.randrange(4,9))]
        n=rng.randrange(2,5)
        def trial(seed):
            seq=list(seed)
            for i,z in enumerate(y):
                seq.append((z-seq[i+h-1-a[i%5]]-s*seq[i+h-1-b[i%5]])%83)
            return max(seq[-n:])<8
        truth=any(trial(seed) for seed in product(range(83),repeat=h))
        assert check(a,b,s,y,n,h,8)[:2]==(truth,truth)
        result[str(truth)]+=1
    for book in load_books().values():
        for i in range(12):
            a,b=rng.choice(rows(A)),rng.choice(rows(B))
            s=rng.choice([-1,1])
            seq=[rng.randrange(83) for _ in range(12)]+list(book[i+1][:45])
            y=[(seq[j+12]+seq[j+11-a[j%5]]+s*seq[j+11-b[j%5]])%83 for j in range(45)]
            pair=check(a,b,s,y,30,12,30,seq[-30:])[:2]
            assert False not in pair
            result['K'+str(pair)]+=1
    return result

def main():
    start=time.monotonic()
    ctrl=controls()
    print(ctrl,flush=True)
    windows=candidates()
    panels=Counter(j for j,i in {(j,i) for j,i,t,c in windows})
    assert sum(k>=3 for k in panels.values())==3
    pkt=physical()[0]
    results=[]
    for j,i,t,(u,v,s,y,w) in windows:
        if panels[j]<3:continue
        a,b=(r[-(t%5):]+r[:-(t%5)] for r in (u,v))
        assert (a,b,s)==list((aa,bb,1 if m==0 else -1) if m!=2 else (bb,aa,-1)
                             for aa,bb,m in product(rows(A),rows(B),range(3)))[j]
        x,z,n1,n2,d=check(a,b,s,pkt[i][:t+30],30,12,30)
        results.append(dict(group=sorted(k for k in panels if panels[k]>=3).index(j),
                            panel=i,offset=t,verdict=[x,z],nodes=[n1,n2],dimension=d))
        print(results[-1],flush=True)
    (OUT/'reach.json').write_text(json.dumps(dict(controls=ctrl,windows=results,
                                  seconds=time.monotonic()-start),indent=2)+'\n')
if __name__=='__main__':
    with subprocess.Popen([BULK/'project'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as worker:
        main()
        worker.stdin.close()
        assert worker.wait()==0
