"""Common-history compatibility, projected entirely into window coordinates."""
import reach
from reach import reduce, compiled
from local import candidates, physical, OUT, BULK, load_books, rows, A, B
from itertools import product, combinations
import random, hashlib, subprocess, json, time

def joint(a,b,s,ys,n,h,w):
    size=n*len(ys)
    cut=h+sum(map(len,ys))-size
    mat=[]
    pos=h
    for j,y in enumerate(ys):
        pre=len(y)-n
        def col(t):
            if t<0:return h+t
            if t<pre:return pos+t
            return cut+j*n+t-pre
        for t,z in enumerate(y):
            row=[0]*(cut+size)+[z]
            for i,c in [(t,1),(t-a[t%5]-1,1),(t-b[t%5]-1,s)]:
                k=col(i)
                row[k]=(row[k]+c)%83
            mat.append(row)
        pos+=pre
    _,rem=reduce(mat,range(cut))
    direct=[r[cut:] for r in rem]
    # One impulse response matrix on all coordinates rather than one per panel.
    def response(k):
        vector=[]
        for y in ys:
            seq=[int(i==k) for i in range(h)]
            for t,z in enumerate(y):
                seq.append((z-seq[-1-a[t%5]]-s*seq[-1-b[t%5]])%83)
            vector.extend(seq[-n:])
        return vector
    base=response(-1)
    columns=[[(v-z)%83 for v,z in zip(response(i),base)] for i in range(h)]
    basis,_=reduce(columns,range(size))
    pivots=[next(i for i,v in enumerate(r) if v) for r in basis]
    dual=[]
    for i in range(size):
        if i in pivots:continue
        row=[0]*size
        row[i]=1
        for j,r in zip(pivots,basis):
            row[j]=(-r[i])%83
        dual.append(row+[sum(v*z for v,z in zip(row,base))%83])
    l=reduce(direct,range(size))[0]
    r=reduce(dual,reversed(range(size)))[0]
    assert len(l)==len(direct)==len(dual) and l==reduce(dual,range(size))[0]
    x,nx=compiled(direct+l+r,size,w,False)
    y,ny=compiled(dual+r+l,size,w,True)
    if None not in (x,y):assert x==y
    # Compare zero-history cancellation and differences of affine offsets.
    bad=[]
    for i,j in combinations(range(len(ys)),2):
        delta=[0]*h
        for t,(z,v) in enumerate(zip(ys[i],ys[j])):
            diff=(z-v-delta[h+t-1-a[t%5]]-s*delta[h+t-1-b[t%5]])%83
            delta.append(diff)
            if t>=max(len(ys[i]),len(ys[j]))-n:
                ii=i*n+t+n-len(ys[i])
                jj=j*n+t+n-len(ys[j])
                assert (base[ii]-base[jj])%83==diff
                if min(diff,83-diff)>=w:
                    bad.append([i,j,t,diff])
    if bad:assert True not in (x,y)
    return dict(bad=bad,verdict=[x,y],nodes=[nx,ny],dimension=len(basis))

def controls():
    rng=random.Random(int(hashlib.sha256(b'W644|shared|1').hexdigest(),16))
    positives=0
    for case in range(120):
        h=1+case%2
        a,b=([rng.randrange(h) for _ in range(5)] for _ in range(2))
        s=rng.choice([-1,1])
        seed=[rng.randrange(83) for _ in range(h)]
        ys=[]
        for j in range(3):
            seq=seed+[rng.randrange(8) for _ in range(3+j)]
            ys.append([(seq[t+h]+seq[t+h-1-a[t%5]]+s*seq[t+h-1-b[t%5]])%83
                       for t in range(3+j)])
        if case%3:ys[-1][-1]=(ys[-1][-1]+rng.randrange(1,83))%83
        def good(init):
            for y in ys:
                x=list(init)
                for t,z in enumerate(y):
                    x.append((z-x[h+t-1-a[t%5]]-s*x[h+t-1-b[t%5]])%83)
                if max(x[-2:])>=8:return False
            return True
        truth=any(good(init) for init in product(range(83),repeat=h))
        positives+=truth
        assert joint(a,b,s,ys,2,h,8)['verdict']==[truth,truth]
    for book in load_books().values():
        for sign in (-1,1):
            seed=[rng.randrange(83) for _ in range(12)]
            ys=[]
            for j in range(3):
                seq=seed+list(book[j+1][:45+j])
                ys.append([(seq[t+12]+seq[t+11-A[t%5]]+sign*seq[t+11-B[t%5]])%83
                           for t in range(45+j)])
            assert joint(A,B,sign,ys,30,12,30)['verdict']==[True,True]
    return positives

def main():
    start=time.monotonic()
    positives=controls()
    print('tiny positives',positives,flush=True)
    windows=candidates()
    idx=sorted(j for j in {r[0] for r in windows} if len({i for k,i,t,c in windows if k==j})>=3)
    prev=json.loads((OUT/'reach.json').read_text())['windows']
    pkt=physical()[0]
    triples=[]
    for g,j in enumerate(idx):
        subset=[r for r in prev if r['group']==g and r['verdict']!=[False,False]]
        panels=sorted({r['panel'] for r in subset})
        if len(panels)<3:continue
        for combo in product(*[[r['offset'] for r in subset if r['panel']==i] for i in panels]):
            ys=[pkt[i][:t+30] for i,t in zip(panels,combo)]
            a,b,m=list(product(rows(A),rows(B),range(3)))[j]
            if m==2:a,b=b,a
            result=joint(a,b,-1 if m else 1,ys,30,12,30)
            triples.append(dict(panels=panels,starts=combo,**result))
    assert len(triples)==3
    report=dict(tiny_yes=positives,tiny_no=120-positives,K=4,triples=triples,
                seconds=time.monotonic()-start)
    print(report)
    (OUT/'shared.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    with subprocess.Popen([BULK/'project'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as worker:
        reach.worker=worker
        main()
        worker.stdin.close()
        assert worker.wait()==0
