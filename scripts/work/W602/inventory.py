from common import *
from main import plant
from collections import defaultdict
from time import perf_counter

def inventory(y):
    n=len(y)
    groups=defaultdict(list)
    for i in range(n):
        for l in range(1,min(n-i,n//2)+1):
            groups[bytes(sorted(y[i:i+l]))].append(i)
    caps=defaultdict(list)
    witnesses=[]
    for bag,pos in groups.items():
        l=len(bag)
        taken=[]
        for i in pos:
            if not taken or i>=taken[-1]+l:taken.append(i)
        if len(taken)>1:
            caps[l].append(len(taken)-1)
            if l>=2:
                for i in pos:
                    for j in pos:
                        if i+l<=j:witnesses.append((i,j,l))
    return {l:sorted(v,reverse=True) for l,v in caps.items()},sorted(witnesses)

def independent(y):
    n=len(y)
    pairs=[]
    for i in range(n):
        for j in range(i+1,n):
            diff=[0]*83
            for t in range(min(j-i,n-j)):
                diff[y[i+t]]+=1
                diff[y[j+t]]-=1
                if t and not any(diff):pairs.append((i,j,t+1))
    by=defaultdict(set)
    for i,j,l in pairs:
        assert Counter(y[i:i+l])==Counter(y[j:j+l])
        by[tuple(sorted(Counter(y[j:j+l]).items()))].update((i,j))
    cap=defaultdict(list)
    cap[1]=[v-1 for v in Counter(y).values() if v>1]
    for key,places in by.items():
        l=sum(v for _,v in key)
        end=n
        copies=0
        for i in sorted(places,reverse=True):
            if i+l<=end:
                copies+=1
                end=i
        cap[l].append(copies-1)
    return {l:sorted(v,reverse=True) for l,v in cap.items()},pairs

def demand(tags,lens):
    d=defaultdict(list)
    prev={}
    for x,l in zip(tags,lens):
        prev[x]=(l,prev.get(x,(0,0))[1]+1)
    for l,v in prev.values():
        if v>1:d[l].append(v-1)
    return {l:sorted(v,reverse=True) for l,v in d.items()}

def passes(d,cap):
    return all(len(v)<=len(cap.get(l,())) and all(a<=b for a,b in zip(v,cap[l])) for l,v in d.items())

def run():
    start=perf_counter()
    head,eye,_=eyes()
    info=[]
    for y in eye:
        cap,pairs=inventory(y)
        assert independent(y)==(cap,pairs)
        mass=sum(l*sum(v) for l,v in cap.items() if l>1)
        types=sum(len(v) for l,v in cap.items() if l>1)
        k=next((k for k in range(len(cap[1])+1) if mass+sum(cap[1][:k])>=12 and types+k>=3),None)
        info.append(dict(cap=cap,pairs=pairs,mass=mass,types=types,k=k))
        print(cap,pairs,mass,k)
    counts=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        totals,sizes,keys,windows=b.windows()
        by=[]
        for t,win in enumerate(windows):
            a,p=divmod(t,9)
            cap=info[p]['cap']
            ds=[demand(keys[a][i:j],sizes[i:j]) for i,j,_ in win]
            by.append([len(ds),sum(passes(d,cap) for d in ds),min(sum(l*sum(v) for l,v in d.items() if l>1) for d in ds),max(len(d.get(1,[])) for d in ds)])
        print(lang,by)
        counts.append(by)
        for i in range(h,24,2):
            pos,_,coords=plant(b,windows,head,i)
            for y,(r,u,m,*_) in zip(pos,coords):
                lo=([0]+b.ends)[r-1]+u
                cap,_=inventory(y)
                for col in keys:assert passes(demand(col[lo:lo+m],sizes[lo:lo+m]),cap)
    save('inventory.json',dict(info=info,counts=counts,seconds=perf_counter()-start))
if __name__=='__main__':run()
