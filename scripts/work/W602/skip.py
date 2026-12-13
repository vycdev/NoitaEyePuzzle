from common import *
from main import plant
from itertools import combinations
from bisect import bisect_right
from time import perf_counter

lib=c.CDLL(str(TMP/'skip2.dylib'))
lib.setup.restype=None

def encode(sizes,tags):
    pos=0
    d={}
    data=[]
    for l,t in zip(sizes,tags):
        if tags.count(t)>=2:
            data.extend([pos,l,d.setdefault(t,len(d))])
        pos+=l
    return [len(data)//3]+data

def witness(z,sizes,tags,answer):
    # Reconstruct a legal subsequence from the returned cumulative skips.
    spans=[]
    start=end=shift=k=0
    for l,t in zip(sizes,tags):
        start=end
        if tags.count(t)>=2:
            assert shift<=answer[k]
            end+=l+answer[k]-shift
            shift=answer[k]
            k+=1
        else:end+=l
        spans.append((start,end))
    assert end<=len(z)
    bags={}
    for t,(a,b) in zip(tags,spans):
        new=Counter(z[a:b])
        bags[t]=bags[t]&new if t in bags else new
    selected=[]
    for l,t,(a,b) in zip(sizes,tags,spans):
        want=Counter(sorted(bags[t].elements())[:l])
        assert sum(want.values())==l
        for i in range(a,b):
            if want[z[i]]:
                want[z[i]]-=1
                selected.append(i)
        assert not +want
    assert valid(bytes(z[i] for i in selected),sizes,tags)
    return sorted(set(range(len(z)))-set(selected))

def valid(z,sizes,tags):
    a=0
    seen={}
    for l,t in zip(sizes,tags):
        bag=sorted(z[a:a+l])
        if seen.setdefault(t,bag)!=bag:return False
        a+=l
    return a==len(z)

def test(z,sizes,tags):
    lib.setup(len(z),z)
    d=len(z)-sum(sizes)
    obj=ints(encode(sizes,tags))
    ans=ints([0]*136)
    stat=c.c_longlong()
    outcomes=[]
    for method in range(2):
        ok=lib.batch(1,obj,d,method,ans,c.byref(stat))==0
        if ok:witness(z,sizes,tags,ans)
        outcomes.append(ok)
    assert outcomes[0]==outcomes[1]
    return outcomes[0]

def tiny():
    rand=rng('deletion',0)
    yes=no=0
    for i in range(1200):
        tags=[0,1,1,0,2,3]
        rand.shuffle(tags)
        sizes=[rand.randrange(1,4) for _ in range(4)]
        lens=[sizes[t] for t in tags]
        z=bytes(rand.randrange(4) for _ in range(sum(lens)+i%5))
        ok=any(valid(bytes(z[x] for x in sl),lens,tags) for sl in combinations(range(len(z)),sum(lens)))
        assert ok==test(z,lens,tags)
        yes+=ok
        no+=not ok
    return [yes,no]

def plants():
    head,_,_=eyes()
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        ws=b.windows()[-1]
        rand=rng('insert',h)
        for i in range(h,24,2):
            pos,neg,coords=plant(b,ws,head,i)
            for p,(r,u,m,*_) in enumerate(coords):
                lo=([0]+b.ends)[r-1]+u
                sl=slice(lo,lo+m)
                z=list(pos[p])
                for _ in range(1+(p+i)%10):
                    x=rand.randrange(len(z)+1)
                    z.insert(x,rand.choice(sorted(set(range(83))-set(([head]+z)[x:x+2]))))
                assert legal(head,z)
                assert test(bytes(z),b.lengths[sl],b.keys[0][sl])
                assert not test(neg[p],b.lengths[sl],b.keys[0][sl])

def run():
    start=perf_counter()
    checks=tiny()
    plants()
    print('validated',checks,perf_counter()-start,flush=True)
    _,eye,_=eyes()
    rows=[]
    for lang in BOOKS:
        b=Book(verse(lang))
        # One window per start. Up to 135 repeated occurrences per window.
        data=(c.c_int*(406*b.n))()
        coord=ints([0]*(2*b.n))
        used=c.c_int()
        sizes=ints(b.lengths)
        ends=ints(b.ends)
        for a,col in enumerate(b.keys):
            tags=ints(col)
            pending=set(range(9))
            cells=[dict(scan=[]) for _ in eye]
            for width in range(max(W),0,-1):
                panels=[p for p in sorted(pending) if width<=W[p]]
                if not panels:continue
                for method in [0,1]:
                    count=lib.windows(len(ends),ends,sizes,tags,width,method,data,coord,c.byref(used))
                    digest=sha256(memoryview(data)[:used.value]).digest()
                    if not method:reference=(count,digest)
                    else:assert (count,digest)==reference
                    for p in panels:
                        y=eye[p]
                        d=len(y)-width
                        stats=c.c_longlong()
                        lib.setup(len(y),y)
                        ans=ints([0]*136)
                        hit=lib.batch(count,data,d,method,ans,c.byref(stats))
                        cell=cells[p]
                        if not method:cell['scan'].append([d,count,hit,stats.value])
                        else:
                            assert cell['scan'][-1][2]==hit
                            cell['scan'][-1].append(stats.value)
                        if hit>=0:
                            i,j=coord[2*hit:2*hit+2]
                            assert len([x for x,v in Counter(col[i:j]).items() if v>=2])>=3
                            assert sum(b.lengths[t] for t in range(i,j) if col[t] in col[i:t])>=12
                            drops=witness(y,b.lengths[i:j],col[i:j],ans)
                            assert len(drops)==d
                            r=bisect_right(b.ends,i)
                            cell['window']=[r+1,i-([0]+b.ends)[r],j-i]
                            cell.setdefault('deletions',[]).append(drops)
                            if method:
                                pending.remove(p)
                                print(lang,a,PANELS[p],d,cell['window'],perf_counter()-start,flush=True)
                if width%10==0:print('width',lang,a,width,len(pending),perf_counter()-start,flush=True)
                if not pending:break
            rows.append(cells)
    save('skip2.json',dict(tiny=checks,data=rows,seconds=perf_counter()-start))
if __name__=='__main__':run()
