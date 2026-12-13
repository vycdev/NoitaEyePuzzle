from common import *
from inventory import inventory,independent
from main import plant
from itertools import combinations
from functools import lru_cache
from time import perf_counter

def cap_bound(freq,cap):
    # For the Eyes, only two-sign pairs (each appearing twice)
    # improve over singleton assignments.
    assert max(cap)==1 or (max(cap)==2 and max(cap[2])==1)
    excess=[x-1 for x in freq]
    pairs=min(excess.count(1),len(cap.get(2,[])))
    if excess.count(1)>=pairs and all(x<=y for x,y in zip(excess,cap[1])) and len(excess)-pairs<=len(cap[1]):
        return sum(excess)+pairs
    return 0

def replay_bound(freq,cap):
    # Exact maximum-weight injection into intervals ignoring cross-class overlap.
    bags=[(l,v+1) for l,c in cap.items() for v in c]
    @lru_cache(None)
    def search(i,singles,pairs):
        if i==len(freq):return 0
        best=-10000
        for l,index in [(1,singles),(2,pairs)]:
            avail=[k for length,k in bags if l==length]
            if index<len(avail) and avail[index]>=freq[i]:
                best=max(best,(freq[i]-1)*l+search(i+1,singles+(l==1),pairs+(l==2)))
        return best
    return max(0,search(0,0,0))

def patterns(keys):
    for i,j,_ in keys[1]:
        tags=keys[0][i:j]
        freq=tuple(sorted((v for v in Counter(tags).values() if v>=2),reverse=True))
        yield i,j,tags,freq

def go():
    start=perf_counter()
    head,eye,_=eyes()
    info=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        totals,sizes,keys,windows=b.windows()
        for t,win in enumerate(windows):
            a,p=divmod(t,9)
            cap=inventory(eye[p])[0]
            assert cap==independent(eye[p])[0]
            hist=Counter()
            cache={}
            for i,j,tags,freq in patterns((keys[a],win)):
                if freq not in cache:
                    best=cap_bound(freq,cap)
                    assert best==replay_bound(freq,cap)
                    cache[freq]=best
                hist[cache[freq]]+=1
            info.append(hist)
            print(lang,t,max(hist),sum(v for k,v in hist.items() if k>=12),flush=True)
    save('capacity.json',dict(data=info,seconds=perf_counter()-start))
if __name__=='__main__':go()
