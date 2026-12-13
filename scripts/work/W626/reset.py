from fold import *
from trim import arr,CDLL,c_int
lib=CDLL(str(TMP/'reset.dylib'))

def cost(x,y,cuts):
    left=[0]
    for j in range(len(x)):
        if codes(x[left[-1]:j+1])!=codes(y[left[-1]:j+1]):
            i=max(i for i in cuts if i<=j)
            if i<=left[-1] or codes(x[i:j+1])!=codes(y[i:j+1]):return []
            left.append(i)
    return left

def dp(x,y,cuts):
    a=[0]+[999]*len(x)
    for j in range(1,len(a)):
        for i in cuts:
            if i<j and all((x[k]==x[l])==(y[k]==y[l]) for k in range(i,j) for l in range(k,i-1,-1)):
                a[j]=min(a[j],a[i]+1)
    return a[-1] if a[-1]<999 else 0

def check(x,y,b):
    n,m=len(x),len(y)
    z=[0]*(2*max(0,n-m+1))
    a=arr(z)
    p=arr([0]*(2*m))
    args=[n,arr(codes(x)),arr([int(i in b) for i in range(n+1)]),m,arr(y)]
    lib.resets(*args,a,p)
    c=arr(z)
    q=arr([0]*m)
    lib.backward(*args,c,q)
    assert a[:]==c[:]
    end=0
    for j in range(m):
        while end<m and end+1-p[2*end]<=j:end+=1
        assert q[j]==end-j
    return a,p

def tiny():
    count=0
    for x in product(range(2),repeat=5):
        for y in product(range(2),repeat=5):
            for mask in range(16):
                b={0,5}|{i+1 for i in range(4) if mask>>i&1}
                a,_=check(x,y,b)
                for k,cut in enumerate([range(6),b]):
                    assert a[k]==dp(x,y,cut)==len(cost(x,y,cut))
                    count+=1
    return count

def flexible(longest):
    m=len(longest)
    f=[0]+[999]*m
    paid=[0]+[999]*m
    for j in range(m):
        k=j+1-longest[j][0]
        f[j+1]=1+min(f[k:j+1])
        paid[j+1]=0 if k==0 else 1+min(paid[k-1:j+1])
    spans=[]
    start=0
    for j,v in enumerate(longest):
        if j+1-v[0]>start:
            spans.append([start,j+1])
            start=j+1
    assert len(spans)==paid[m]
    parts=[]
    end=m
    while end:
        v=longest[end-1]
        parts.append([end-v[0],end,*v[1:]])
        end-=v[0]
    assert len(parts)==f[m]
    return dict(edits=spans,parts=parts[::-1])

def main():
    start=perf_counter()
    count=tiny()
    _,yy,_=eyes()
    longest=[[[0] for _ in y] for y in yy]
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        for s,r,d in product(range(2),repeat=3):
            key=f'{lang}-{s}{r}{d}'
            hist=[[Counter(),Counter()] for _ in yy]
            best=[[[999],[999]] for _ in yy]
            for h,words in enumerate(vv,1):
                x,b=stream(words,s,r)
                if d:x,b=x[::-1],{len(x)-j for j in b}
                for k,y in enumerate(yy):
                    a,p=check(x,y,b)
                    for j in range(len(y)):
                        if p[2*j]>longest[k][j][0]:
                            longest[k][j]=[p[2*j],key,h,p[2*j+1]]
                    for t in (0,1):
                        z=a[t::2]
                        hist[k][t].update(z)
                        score=min((v for v in z if v),default=999)
                        if score<best[k][t][0]:
                            best[k][t]=[score,h,z.index(score)]
            for k,y in enumerate(yy):
                for t in (0,1):
                    box=best[k][t]
                    if box[0]==999:continue
                    score,h,i=box
                    x,b=literal(vv[h-1],s,r)
                    if d:x,b=x[::-1],{len(x)-j for j in b}
                    cuts={0}|{v-i for v in b if i<v<i+len(y)} if t else set(range(len(y)))
                    w=cost(x[i:i+len(y)],y,cuts)
                    assert len(w)==score
                    box.append(w)
            rows[key]=dict(hist=hist,best=best)
            print(key,[[v[0] for v in p] for p in best],flush=True)
    split=list(map(flexible,longest))
    for k,y in enumerate(yy):
        for lo,hi,key,h,i in split[k]['parts']:
            s,r,d=map(int,key[-3:])
            x=literal(verse(key[:2])[h-1],s,r)[0]
            if d:x=x[::-1]
            assert codes(x[i:i+hi-lo])==codes(y[lo:hi])
    save('reset',dict(tiny=count,elapsed=perf_counter()-start,split=split,rows=rows,
                      lengths=[[v[0] for v in p] for p in longest]))
if __name__=='__main__':
    main()
