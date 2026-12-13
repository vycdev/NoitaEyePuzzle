import json,sys,time
from collections import Counter
from common import OUT,TMP,wire,data,clean,rng
from main import invoke,plant
from matched import masks

def compute(s,p,m,lo,hi,back):
    header=f'{p} {m} {int(back)} {lo} {hi}\n'
    rows,t=invoke('trim',header+wire(s))
    row,=rows
    assert len(row)==3*(m+1)*(m+2)//2+41
    cut=row[:-41]
    e,g,u,v=[row[-41+9*i:-32+9*i] for i in range(4)]
    assert sum(e)==(m+1)*(m+2)//2*(hi-lo)*p*p
    assert sum((j+1)*x for j,x in enumerate(g))==9*sum(e)
    assert sum(u)==sum(v)==(m+1)*(m+2)//2
    l,r,a,b,h=row[-5:]
    top=max(cut[1::3])
    ends=[]
    for seq in s:
        k=h
        for x in seq[l:len(seq)-r][::(-1 if back else 1)]:
            k=pow(k-a*x-b,pow(3,-1,p-1),p) if back else (k**3+a*x+b)%p
        ends.append(k)
    assert max(Counter(ends).values())==top
    return dict(cells=cut,E1=e,groups=g,anchor=u,any=v),t

def brute(s,p,m):
    E=[0]*9
    G=[0]*9
    U=[0]*9
    V=[0]*9
    cells=[]
    for l in range(m+1):
        for r in range(m-l+1):
            high=anchor=count=0
            for a in range(1,(p+1)//2):
                for b in range(p):
                    for h in range(p):
                        ends=[]
                        for seq in s:
                            k=h
                            for x in seq[l:len(seq)-r]:k=(k**3+a*x+b)%p
                            ends.append(k)
                        z=ends.count(ends[0])
                        E[z-1]+=1
                        anchor=max(z,anchor)
                        for n in Counter(ends).values():
                            G[n-1]+=1
                            if n>high:high,count=n,0
                            count+=n==high
            U[anchor-1]+=1
            V[high-1]+=1
            cells.extend([anchor,high,count])
    return dict(cells=cells,E1=E,groups=G,anchor=U,any=V)

def controls():
    r=rng('trim',0)
    for p in (5,11):
        s=[[r.randrange(p) for j in range(6+i)] for i in range(9)]
        ref=brute(s,p,4)
        for back in (False,True):
            assert compute(s,p,4,1,(p+1)//2,back)[0]==ref
    for i in [1,3,5,7]:
        (_,_,_,a,*_),s=plant(i)
        a=min(a,83-a)
        s=[[r.randrange(83) for _ in range(2)]+v+[r.randrange(83) for _ in range(3)] for v in s]
        for back in (False,True):
            ans,t=compute(s,83,5,a,a+1,back)
            assert ans['cells'][14*3+1]==9 # 6+5+3
    print('trim controls passed')

def sensitivity(s,top,rev):
    fixed=masks()
    # Enumerate original candidates afresh, early stop only upon a certified bound.
    for a in range(1,42):
        for b in range(83):
            ends=[]
            for row in s:
                v=list(range(83))
                for x in row:v=[(h**3+a*x+b)%83 for h in v]
                ends.append(v)
            for h,ys in enumerate(zip(*ends)):
                if len(set(ys))>10-top:continue
                for y,n in Counter(ys).items():
                    if n!=top:continue
                    options=[]
                    for j,seq in enumerate(s):
                        if ys[j]==y:continue
                        inv=y
                        need=[]
                        for x in reversed(seq):
                            need.append(inv)
                            inv=pow(inv-a*x-b,55,83)
                        k=h
                        ways=0
                        for z,x in enumerate(seq):
                            value=(need.pop()-k**3-b)*pow(a,-1,83)%83
                            pos=len(seq)-1-z if rev else z
                            if pos not in fixed[j] and value!=x:
                                t=seq.copy()
                                t[z]=value
                                if clean(t):
                                    check=h
                                    for w in t:check=(check**3+a*w+b)%83
                                    assert check==y
                                    ways+=1
                            k=(k**3+a*x+b)%83
                        options.append(ways)
                    if all(options):return sorted(options)
    raise RuntimeError('lower bound not attained')

if __name__=='__main__':
    if sys.argv[1]=='controls':
        controls()
    else:
        rev=int(sys.argv[1])
        mode=sys.argv[2]
        s=[v[::(-1 if rev else 1)] for v in data()]
        if mode=='repair':
            start=time.monotonic()
            ans=json.loads((OUT/f'trim{rev}_0.json').read_text())
            w=sensitivity(s,ans['cells'][1],rev)
            receipt=dict(ways=w,seconds=time.monotonic()-start)
            print(receipt)
        else:
            receipt,t=compute(s,83,96,1,42,int(mode))
            receipt['seconds']=t
            print(rev,mode,t,receipt['any'],receipt['cells'][:3],flush=True)
        (OUT/f'trim{rev}_{mode}.json').write_text(json.dumps(receipt)+'\n')
