from common import *
from main import permute
from time import perf_counter

def run():
    start=perf_counter()
    lib=c.CDLL(str(TMP/'nearcheck.dylib'))
    lib.auditnear.restype=None
    head,eye,_=eyes()
    packets=[eye]+[permute(eye,head,rng('N',i)) for i in range(199)]
    books=[Book(verse(l)) for l in BOOKS]
    base=[b.windows() for b in books]
    obs=[[[0]*9 for _ in range(4)] for _ in packets]
    sums=[[0]*4 for _ in range(199)]
    for h,b in enumerate(books):
        sizes=ints(b.lengths)
        tags=list(map(ints,b.keys))
        rows=[[ints([x for i,j,f in base[h][-1][p+9*a] for x in (i,j)]) for a in range(2)] for p in range(9)]
        for r in range(-1,199):
            if r>=0:
                rand=rng('priority',r)
                for other in books[:h+1]:
                    arr=[]
                    for run in other.runs:
                        a=list(range(len(run)))
                        rand.shuffle(a)
                        arr+=a
                pr=ints(arr)
            else:pr=None
            for p,width in enumerate(W):
                group=packets if r<0 else [eye]
                z=b''.join(y[p] for y in group)
                out=ints([0]*len(group))
                for a in range(2):
                    v=rows[p][a]
                    lib.auditnear(b.n,width,len(group),z,tags[a],sizes,len(v)//2,v,pr,out)
                    if r<0:
                        for i,cost in enumerate(out):obs[i][2*h+a][p]=cost
                    else:sums[r][2*h+a]+=out[0]
            if r%40==0:print(h,r,perf_counter()-start,flush=True)
    save('nearcheck.json',dict(obs=obs,sums=sums,seconds=perf_counter()-start))
if __name__=='__main__':run()
