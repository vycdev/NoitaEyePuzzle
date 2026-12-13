from common import *
from hard import plant_hard,candidates
from time import perf_counter
from collections import defaultdict
from functools import reduce
from itertools import combinations
lib=c.CDLL(str(TMP/'partial.dylib'))
lib.partial.restype=lib.backward.restype=None

def supports(z):
    sets=defaultdict(list)
    for i in range(len(z)):
        for j in range(i+1,len(z)+1):
            sets[frozenset(z[i:j])].append((i,j))
    equal=sorted((a,b,c,d) for v in sets.values() for (a,b),(c,d) in combinations(v,2) if b<=c)
    # From each start, the kth new sign enters at its first remaining
    # position. Compare the resulting constant-support end ranges.
    groups=defaultdict(list)
    first={}
    for i in reversed(range(len(z))):
        first[z[i]]=i
        events=sorted(first.values())+[len(z)]
        mask=0
        for a,b in zip(events,events[1:]):
            mask|=1<<z[a]
            groups[mask].append((i,a+1,b))
    other=[]
    for group in groups.values():
        for (c,x,y),(a,u,v) in combinations(group,2):
            for b in range(u,min(v,c)+1):
                for d in range(x,y+1):other.append((a,b,c,d))
    assert equal==sorted(other)
    diff=[row for row in equal if Counter(z[row[0]:row[1]])!=Counter(z[row[2]:row[3]])]
    return len(equal),diff

def grade(z,lens,tags):
    d=defaultdict(list)
    k=0
    for l,t in zip(lens,tags):
        d[t].append(Counter(z[k:k+l]))
        k+=l
    assert k==len(z)
    items=[(len(v)-1,sum(v[0].values()),sum(reduce(lambda a,b:a&b,v).values())) for v in d.values() if len(v)>1]
    raw=sum(m*l for m,l,c in items)
    stable=sum(m*c for m,l,c in items)
    active=sum(c>0 for m,l,c in items)
    return (stable if active>=3 else 0),int(len(items)>=3 and raw>=12),int(all(l-c<=1 for m,l,c in items))

def scan(z,ends,lens,tags):
    checks=[]
    for f in (lib.partial,lib.backward):
        v=(c.c_longlong*18)()
        f(len(z),z,len(ends),ints(ends),ints(lens),ints(tags),v)
        for t in (0,7):
            s,active,i,j,a,b=v[t:t+6]
            if s:assert grade(z[a:b],lens[i:j],tags[i:j])[0]==s
        checks.append(v[:])
    x,y=checks
    assert all(x[i]==y[i] for i in (0,7,14,15))
    if x[15]:
        i,j=x[16:]
        assert grade(z,lens[i:j],tags[i:j])[1:]==(1,1)
    return x[:6]+x[7:13]+x[14:]

def tiny():
    rand=rng('partial',0)
    for _ in range(120):
        z=bytes(rand.randrange(3) for _ in range(21))
        tags=[rand.randrange(5) for _ in range(14)]
        lengths=[rand.randint(1,4) for _ in range(5)]
        lens=[lengths[x] for x in tags]
        s=scan(z,[len(tags)],lens,tags)
        a=b=c=d=0
        for i in range(len(tags)):
            for j in range(i+1,len(tags)+1):
                w=sum(lens[i:j])
                for k in range(len(z)-w+1):
                    score,q,ok=grade(z[k:k+w],lens[i:j],tags[i:j])
                    a=max(a,score)
                    if w==len(z):
                        b=max(b,score);c+=q;d+=q*ok
        assert (a,b,c,d)==(s[0],s[6],s[12],s[13])

def run():
    start=perf_counter()
    tiny()
    head,eye,_=eyes()
    equal=[supports(z) for z in eye]
    print('sets',equal,flush=True)
    data=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        ws=b.windows()[-1]
        pools=candidates(b,ws)
        for i in range(h,24,2):
            rand=rng('hard',i)
            for p,z in enumerate(eye):
                pos,bad,_,(r,u,m,*_)=plant_hard(b,pools[p],z,head,rand)
                lo=([0]+b.ends)[r-1]+u
                sl=slice(lo,lo+m)
                tags=ids(b.keys[0][sl])
                for y,score in [(pos,12),(bad,11)]:
                    a=scan(y,[m],b.lengths[sl],tags)
                    assert (a[6],a[12],a[13])==(score,1,1)
                # The changed pair itself has equal support but unequal counts.
                assert supports(bad)[1]
        for mode,keys in enumerate(b.keys):
            for direction in (1,-1):
                rows=[scan(z[::direction],b.ends,b.lengths,keys) for z in eye]
                assert [v[12] for v in rows]==list(map(len,ws[9*mode:9*mode+9]))
                data.append(rows)
                print(lang,mode,direction,[(s[0],s[6],s[13]) for s in rows],perf_counter()-start,flush=True)
    save('partial.json',dict(equal=equal,data=data,seconds=perf_counter()-start))
if __name__=='__main__':run()
