"""Exact length frontier of the one-reader relaxation."""
from base import *
mod=C.CDLL(str(TMP/'frontier.dylib'))
mod.masks.argtypes=[ptr,vp,ip,ip,ip]
mod.masks.restype=vp
mod.close_masks.argtypes=[vp];mod.close_masks.restype=None
mod.frontier.argtypes=[vp,ptr,vp,ip,ptr,ptr,ptr,ptr,ip,ip,ip,ip,ip,ip,vp,C.c_double]
mod.frontier.restype=ip
class Masks:
    def __init__(self,a,book,starts,N):
        self.a,self.book,self.N=a,book,N
        self.off=(ip*len(starts))(*starts)
        self.ptr=mod.masks(book,self.off,len(starts),a,N)
    def __del__(self):
        if getattr(self,'ptr',None):
            mod.close_masks(self.ptr)
    def get(self,m,w,rem):
        out=[]
        for r in range(2):
            tic=time.process_time()
            best=C.create_string_buffer(len(m.b))
            n=mod.frontier(self.ptr,self.book,self.off,len(self.off),w,m.b,m.s,m.q,len(m.b),
                           self.a,*m.steps,self.N,r,best,rem[r])
            rem[r]-=time.process_time()-tic
            if rem[r]<=0 or n<0: raise TimeoutError
            out.append((n,best.raw))
        assert out[0]==out[1]
        return out[0]

def tiny():
    tic=time.process_time()
    rand=rng('frontier')
    total=0
    for _ in range(250):
        n=rand.randint(3,8)
        m=Model('',*[bytes(rand.sample(range(n),n)) for _ in range(3)],rand.choice([(1,2),(-1,1)]))
        L=rand.randint(2,8)
        book=bytes(rand.choices(range(2),k=L+4))
        w=bytes(rand.choices(range(n),k=L))
        starts=list(range(5))
        peak=[0]*n
        moves=m.moves()
        for i in starts:
            t=book[i:i+L]
            for assignment in itertools.product((0,1),repeat=t.count(0)):
                d=iter(assignment)
                slot=None
                deck=m.b
                for j,(b,c) in enumerate(zip(t,w)):
                    if b:
                        r=deck.index(c)
                        if slot is not None and slot!=r: break
                        slot=r
                    deck=bytes(deck[x] for x in moves[2 if b else next(d)])
                    for x in range(n) if slot is None else [slot]:
                        peak[x]=max(peak[x],j+1)
                total+=1
        size,got=Masks(2,book,starts,L).get(m,w,[10.,10.])
        assert got==bytes(peak) and size==len({book[i:i+L] for i in starts})
    return dict(cases=250,assignments=total,cpu=time.process_time()-tic)

def run():
    data={'practice':tiny(),'packets':{}}
    print(data['practice'],flush=True)
    ref=load('only')['packets']
    rows,_=old.common.messages()
    rem=[[90.,90.],[110.,150.]]
    cache={}
    for tag,rr,head in packets(rows):
        clock=int(tag in ('matched','full'))
        full=tag=='full'
        for loose in (False,True):
            before=rem[clock][:]
            cells={}
            maxima=Counter()
            for a,(book,starts,_) in books().items():
                key=a,loose,full
                if key not in cache:
                    tic=time.process_time()
                    subset=range(len(book)-63) if loose else starts
                    cache[key]=Masks(a,book,subset if full else subset[:1000],64)
                    rem[clock][0]-=time.process_time()-tic
                ix=cache[key]
                for m in menu()[0]:
                    if head is not None:
                        m=m._replace(b=bytes(m.b[j] for j in head)+m.b[74:])
                    for f in (1,3):
                        name=f'{a}/{m.name}/c{f}'
                        x,y=[ix.get(m,rr[i][f:f+64],rem[clock]) for i in (0,6)]
                        front=max(map(min,x[1],y[1]))
                        counts=[sum(u>=l and v>=r for u,v in zip(x[1],y[1])) for l,r in TIERS]
                        if not loose:
                            oldcell=ref[tag]['cells'][name]
                            assert bool(oldcell.get('any'))==bool(counts[-1])
                            for j,v in enumerate([x,y]):
                                assert bool(oldcell['free'+str(j)])==(max(v[1])==64)
                        maxima[front]+=1
                        assert x[0]==y[0]
                        cells[name]=[x[0],front,counts,sha(x[1]+y[1])]
            cpu=[x-y for x,y in zip(before,rem[clock])]
            arm=tag+('/any' if loose else '/word')
            print(arm,cpu,min(maxima),max(maxima),sum(v[2][-1] for v in cells.values()),flush=True)
            data['packets'][arm]=dict(cpu=cpu,dist=maxima,cells=cells)
            save('frontier',data)

def load(k): return json.loads((OUT/(k+'.json')).read_text())
if __name__=='__main__': run()
