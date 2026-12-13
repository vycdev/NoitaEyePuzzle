from variable import *
from collections import defaultdict
lib=c.CDLL(str(TMP/'variable.dylib'))
lib.init_wire.restype=None
lib.search.restype=c.c_longlong

def validate(z,tags,starts,threshold):
    assert starts[0]==0 and len(starts)==len(tags)
    tags=ids(tags)
    bags=[]
    mass=0
    for i,(a,b) in enumerate(zip(starts,starts[1:]+[len(z)])):
        assert a<b
        bags.append(bytes(sorted(z[a:b])))
        if tags[i] in tags[:i]:mass+=b-a
    assert mass>=threshold and ids(bags)==tags

def solve(z,tags,t=12):
    ans=ints([0]*len(tags))
    work=lib.search(len(tags),ints(ids(tags)),t,ans)
    if work>0:
        validate(z,tags,ans[:],t)
        return ans[:],work
    return None,-work

def tiny():
    rand=rng('order',0)
    count=0
    for i in range(600):
        z=bytes(rand.randrange(3) for _ in range(10))
        m=rand.randrange(3,8)
        tags=ids([rand.randrange(4) for _ in range(m)])
        lib.init_wire(len(z),z)
        hit,_=solve(z,tags,i%5)
        ok=False
        for sl in combinations(range(1,len(z)),m-1):
            try:validate(z,tags,[0]+list(sl),i%5)
            except AssertionError:continue
            ok=True
            break
        assert ok==(hit is not None)
        count+=ok
    return count

def run():
    start=perf_counter()
    yes=tiny()
    head,eye,_=eyes()
    data=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        totals,sizes,keys,windows=b.windows()
        for i in range(h,24,2):
            pos,neg,coords=plant(b,windows,head,i)
            for p,(r,u,m,*_) in enumerate(coords):
                lo=([0]+b.ends)[r-1]+u
                tags=b.keys[0][lo:lo+m]
                lib.init_wire(len(pos[p]),pos[p])
                assert solve(pos[p],tags)[0]
        print('plants',lang,perf_counter()-start,flush=True)
        for t,win in enumerate(windows):
            a,p=divmod(t,9)
            cap=inventory(eye[p])[0]
            z=eye[p]
            lib.init_wire(len(z),z)
            hits=[]
            n=nodes=0
            seen={}
            for i,j,tags,freq in patterns((keys[a],win)):
                if cap_bound(freq,cap)<12:continue
                n+=1
                code=bytes(ids(tags))
                if code not in seen:
                    starts,cost=solve(z,tags)
                    nodes+=cost
                    seen[code]=starts
                if seen[code]:hits.append([i,j,seen[code]])
            data.append([n,len(seen),nodes,hits])
            print(lang,t,n,len(seen),nodes,len(hits),perf_counter()-start,flush=True)
    save('ordered.json',dict(tiny=yes,data=data,seconds=perf_counter()-start))

if __name__=='__main__':run()
