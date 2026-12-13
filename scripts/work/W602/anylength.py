from common import *
from time import perf_counter
import ordered

lib=c.CDLL(str(TMP/'any.dylib'))

def scan(z,ends,lens,tags,threshold=12):
    stats=(c.c_longlong*3)()
    hits=ints([0]*20000)
    count=lib.scan(len(z),z,len(ends),ints(ends),ints(lens),ints(tags),threshold,stats,hits,10000)
    assert count<=10000
    return stats[:],[(hits[i],hits[i+1]) for i in range(0,2*count,2)]

def small():
    rand=rng('arbitrary',0)
    count=0
    for i in range(250):
        z=bytes(rand.sample([0,1,2,3,4,0,1,2,3,4,0,1,2,3],14))
        tags=ids([rand.choice('ABCDEF') for _ in range(13)])
        lens=[3]*13
        stats,hits=scan(z,[13],lens,tags,4)
        # Repeated words must fit. One-off words consume at least one sign.
        ordered.lib.init_wire(len(z),z)
        for a in range(13):
            for b in range(a+1,14):
                sub=tags[a:b]
                d=Counter(sub)
                if d[sub[0]]<2 or d[sub[-1]]<2 or sum(v>=2 for v in d.values())<3 or len(sub)-len(d)<4:continue
                if ordered.solve(z,sub,4)[0]:
                    count+=1
                    assert (a,b) in hits
    assert count
    return count

def run():
    start=perf_counter()
    positive=small()
    print('small',positive,flush=True)
    _,eye,_=eyes()
    data=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        for mode,keys in enumerate(b.keys):
            for d in [1,-1]:
                for p,y in enumerate(eye):
                    z=y[::d]
                    stats,hits=scan(z,b.ends,b.lengths,keys)
                    revends=list(accumulate(map(len,b.runs[::-1])))
                    replay,other=scan(z[::-1],revends,b.lengths[::-1],keys[::-1])
                    assert stats[:2]==replay[:2] and set(hits)=={(b.n-j,b.n-i) for i,j in other}
                    data.append([stats,replay,hits])
                    print(lang,mode,d,p,stats,len(hits),perf_counter()-start,flush=True)
            save('anylength.json',dict(positive=positive,data=data,seconds=perf_counter()-start))
if __name__=='__main__':run()
