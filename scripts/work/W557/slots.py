"""Necessary counts only. No sign naming."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product,groupby
from time import perf_counter
from prepare557 import D,O,read,V,tags,eyes,names

def bounds(qs,k=8):
    counts=Counter(x for q in qs for x in q)
    preds=defaultdict(set)
    for q in qs:
        for a,b in zip(q,q[1:]):preds[b].add(a)
    d=len(counts)
    multi=sum(len(preds[x])>1 for x in counts)
    first=sum(not preds[x] for x in counts)
    cap=defaultdict(int)
    for x,f in counts.items():
        if len(preds[x])==1:
            a=next(iter(preds[x]))
            cap[a]=max(cap[a],f)
    mass=sorted((f+cap.get(x,0) for x,f in counts.items()),reverse=True)
    b=max(multi,(d+1)//2,d-first-len(cap))
    return d,multi,first,len(cap),b,min(sum(counts.values()),sum(f for x,f in counts.items() if not preds[x])+sum(mass[:k]))

def audit(qs,k=8):
    items=sorted((x,-1 if j==0 else q[j-1]) for q in qs for j,x in enumerate(q))
    f={};singles=[];u=v=miss=0
    for x,it in groupby(items,lambda a:a[0]):
        vals=[a for _,a in it]
        f[x]=len(vals)
        ys=[a for a in vals if a>=0]
        if not ys:u+=1;miss+=len(vals)
        elif ys[0]!=ys[-1]:v+=1
        else:singles.append((ys[0],len(vals)))
    extra=sorted(singles,reverse=True)
    bonus={a:next(it)[1] for a,it in groupby(extra,lambda a:a[0])}
    sizes=sorted(f[x]+bonus.get(x,0) for x in f)
    d=len(f)
    return d,v,u,len(bonus),d-min(d//2,len(singles)+u,u+len(bonus)),min(len(items),miss+sum(sizes[-k:]))

def covers(b,c):
    ok={i for i in b if b[i][4]<=8+3*c}
    @lru_cache(None)
    def split(i):
        if not i:return 0
        if i in ok:return 1
        return min([99]+[1+split(i^j) for j in ok if j&i==j and j&(i&-i)])
    # Second route by unions of possibly overlapping subsets.
    reach={0}
    for l in range(10):
        if 511 in reach:break
        reach|={i|j for i in reach for j in ok}
    assert split(511)==(99 if 511 not in reach else l)
    return len(ok),split(511)

def tests(runs):
    for line in (D/'plants').read_text().splitlines():
        m,r,a,n,j,*both=map(int,line.split())
        q=both[:n]
        z=list(tags(runs[r],None if not m else [0]*len(runs[r])))[a:a+n]
        b=bounds([q])
        assert b==audit([q]) and b[4]<=len(set(x for x,_ in z))
        assert b[5]>=sum(x[0] in V for x,_ in z)
    count=0
    for s in product(range(3),repeat=7):
        z=[]
        for x in s:z.append(2*x+int(bool(z) and z[-1]==2*x))
        for a in range(3):
            qs=[z[a:4],z[4:]]
            b=bounds(qs,1)
            assert b==audit(qs,1) and b[4]<=len(set(s[a:])) and b[5]>=max(Counter(s[a:]).values()), (s,a,qs,b,audit(qs,1))
            count+=1
    print(count,'tiny cases')

def main():
    start=perf_counter()
    runs=read();tests(runs)
    _,ys=eyes()
    b={}
    with (O/'slots.tsv').open('w') as f:
        print('mask panels distinct multiple no_pred partners plain_slots vowel_upper min_C',file=f)
        for mask in range(1,512):
            qs=[q for i,q in enumerate(ys) if mask>>i&1]
            z=b[mask]=bounds(qs)
            assert z==audit(qs)
            print(mask,len(qs),*z,max(0,(z[4]-6)//3),file=f)
    for c in [12,18,19,20,21,22]:print(c,covers(b,c))
    with (O/'vowels.tsv').open('w') as f:
        print('name ceiling minimum passes',file=f)
        for i,q in enumerate(ys):
            hi=b[1<<i][5];lo=999;ok=0;n=len(q)
            for run in runs:
                s=''.join(run)
                v=[0]
                for x in s:v.append(v[-1]+int(x in V))
                for j in range(len(s)-n+1):
                    d=v[j+n]-v[j]
                    lo=min(lo,d);ok+=d<=hi
                # Independently slide counts with consonants as the complement.
                a=sum(x not in V for x in s[:n])
                for j in range(n,len(s)+1):
                    if j>n:a+=(s[j-1] not in V)-(s[j-1-n] not in V)
                    assert n-a==v[j]-v[j-n]
            print(names[i],hi,lo,ok,file=f)
    print(perf_counter()-start)
if __name__=='__main__':main()
