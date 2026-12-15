"""Follow-up 3. Existence for each supplied-prefix length with free spaces."""
from base import *
import math,sys

mask=C.CDLL(str(TMP/'spacing.dylib'))
mask.tree.argtypes=[ptr,ip,ip,ip,ip]
mask.tree.restype=vp
mask.release.argtypes=[vp]
mask.release.restype=None
mask.masked.argtypes=[vp,ip,ptr,ptr,ptr,ip,ip,ip,ptr,vp,C.c_double]
mask.masked.restype=ip

class Stripped:
    def __init__(self,book,N,route,limit=None):
        self.route,self.N=route,N
        self.ptr=mask.tree(book,len(book),limit or len(book),N,route)
    def __del__(self):
        if getattr(self,'ptr',None):
            mask.release(self.ptr)
    def run(self,m,w,seconds):
        v=(C.c_uint64*(self.N+1))()
        if mask.masked(self.ptr,self.route,m.b,m.s,m.q,len(m.b),*m.steps,w,v,seconds):
            raise TimeoutError
        return list(v)

def control():
    rand=rng('free_spaces')
    total=hits=0
    for _ in range(24):
        n,a,N=4,3,5
        b,s,q=[bytes(rand.sample(range(n),n)) for _ in range(3)]
        m=Model('',b,s,q,rand.choice([(1,2),(-1,1)]))
        book=bytes(rand.choices(range(a-1),k=7))
        trees=[Stripped(book,N,r) for r in (0,1)]
        obs=set()
        moves=m.moves()
        for pattern in itertools.product((0,1),repeat=N):
            count=pattern.count(0)
            for i in range(len(book)-count+1 if count else 1):
                u=iter(book[i:i+count])
                t=[a-1 if z else next(u) for z in pattern]
                for r in itertools.permutations(range(n),a):
                    for steps in itertools.product([0,1],repeat=count):
                        deck=b
                        d=iter(steps)
                        row=[]
                        for x in t:
                            row.append(deck[r[x]])
                            deck=bytes(deck[j] for j in moves[2 if x==a-1 else next(d)])
                        obs.add(bytes(row))
        for w in itertools.product(range(n),repeat=N):
            w=bytes(w)
            u,v=[ix.run(m,w,3) for ix in trees]
            assert u==v and bool(u[-1])==(w in obs)
            hits+=w in obs
            total+=1
    pos=0
    for a,(book,_,_) in books().items():
        raw=book.replace(bytes([a-1]),b'')
        for m in menu()[0]*2:
            steps=m.moves()
            off=rand.randrange(0,len(raw)-64)
            x=iter(raw[off:off+64])
            letters=bytes(a-1 if rand.random()<.35 else next(x) for _ in range(64))
            r=rand.sample(range(83),a)
            deck=m.b
            w=[]
            for j in letters:
                w.append(deck[r[j]])
                deck=bytes(deck[i] for i in steps[2 if j==a-1 else rand.randrange(2)])
            u,v=[Stripped(raw[off:off+64],64,h).run(m,bytes(w),3) for h in (0,1)]
            assert u==v and u[-1]
            pos+=1
    return dict(total=total,hits=hits,pos=pos)

def run(N):
    tic=time.process_time()
    data={'controls':control()}
    data['practice_cpu']=time.process_time()-tic
    print(data,flush=True)
    data['packets']={}
    rows,_=old.common.messages()
    rem=[[250.,250.],[400.,400.]]
    trees={}
    for tag,rr,head in packets(rows):
        clock=int(tag in ('matched','full'))
        before=rem[clock][:]
        cells={}
        for a,(book,starts,_) in books().items():
            raw=book.replace(bytes([a-1]),b'')
            full=tag=='full'
            if (a,full) not in trees:
                ix=[]
                for r in range(2):
                    start=time.process_time()
                    ix.append(Stripped(raw,N,r,None if full else 1000))
                    rem[clock][r]-=time.process_time()-start
                trees[a,full]=ix
                if full:
                    data[str(a)]=dict(L=len(raw),masks=1+sum((len(raw)-j+1)*math.comb(N,j) for j in range(1,N+1)))
            for m in menu()[0]:
                if head is not None:
                    m=m._replace(b=bytes(m.b[j] for j in head)+m.b[74:])
                for f in (1,3):
                    name=f'{a}/{m.name}/c{f}'
                    w=rr[0][f:f+N]
                    paths=[]
                    for r,tree in enumerate(trees[a,full]):
                        start=time.process_time()
                        paths.append(tree.run(m,w,rem[clock][r]))
                        rem[clock][r]-=time.process_time()-start
                        assert rem[clock][r]>0
                    u,v=paths
                    assert u==v
                    k=max(i for i,c in enumerate(u) if c)
                    cells[name]=[k,u[k],sum(u)]
        cpu=[x-y for x,y in zip(before,rem[clock])]
        data['packets'][tag]=dict(cpu=cpu,cells=cells)
        print(tag,cpu,max(c[0] for c in cells.values()),sum(c[2] for c in cells.values()),flush=True)
        save('spacing'+str(N),data)

if __name__=='__main__':
    run(int(sys.argv[1]))
