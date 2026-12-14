"""Simultaneous exact search over 83^2 affine hold schedules on shared cells."""

from functools import lru_cache
import time

from base import A, P, S, Budget, LIMIT, save, forward
from audit import audit, SIZES
from geometry import TRIANGLE, splitter, point

N = 83
FULL = (1<<(N*N))-1
CONST = (1<<N)-1
UNIT = (CONST<<N)|(CONST<<(82*N))
GROUPS = {'fixed':CONST,'step1':UNIT,'other':FULL^(CONST|UNIT)}


@lru_cache(None)
def holds(j,h,n=N):
    return sum(1<<(n*v+((h-j*v)%n)) for v in range(n))


def sizes(mask):
    return {g:bin(mask&m).count('1') for g,m in GROUPS.items()}


def extract(x,n,pt,k,offset,index,p=P,mult=A):
    """For a given final predecessor and schedule the forward path is unique."""
    v,u = divmod(index,n)
    seed = x*pow(mult,-offset,p)%p
    start = seed
    rows = []
    for j in reversed(range(k)):
        h = (u+v*j)%n
        end,d,order = forward(start,n,pt,1,h,p,mult)
        rows.append(dict(length=d,hold=h,predecessor=start))
        start = end
    assert start == x and sum(r['length'] for r in rows) == offset
    rows.reverse()
    if p == P:
        physical = audit(seed,n,pt,rows,True,x)
    else:
        physical = None
    return dict(u=u,v=v,depth=k,point=list(map(str,pt)),backwards=rows,check=physical)


class Search:
    def __init__(self,budget,x=S,n=N,p=P,mult=A,depth=82,want=None):
        self.b = budget
        self.x,self.n,self.p,self.mult,self.depth = x,n,p,mult,depth
        self.inv = pow(mult,-1,p)
        self.divide = splitter(p)
        self.masks = [0]*(depth+1)

        self.best = {}
        self.max_f = 0
        self.longest = 0
        self.want = (1<<(n*n))-1 if want is None else want
        self.masks[0] = self.want
        self.checkpoint = 0


    def run(self,poly=TRIANGLE):
        self.b.check(1)
        self.visit(poly,self.x,0,list(range(self.n)),[-1]*self.n,{},{0:self.want})
        return self.masks

    def visit(self,poly,x,f,order,last,live,waiting):
        n = self.n
        # A schedule proved at maximum depth already has every shorter suffix.
        # Its further paths cannot add a new depth or schedule.
        if self.masks[-1]:
            possible = self.want ^ self.masks[-1]
            if not any(mask & possible for g in [waiting,*live.values()] for mask in g.values()):
                return
        if self.b.nodes // 20000 > self.checkpoint:
            self.checkpoint = self.b.nodes // 20000
            print('progress',self.b.report(),sizes(self.masks[-1]),flush=True)
        if self.b.nodes > 1200000 or time.process_time()-self.b.start > 1300:
            raise TimeoutError('reserved budget')
        while True:
            q,r = divmod((n-1)*x,self.p)
            for flag,child in self.divide(poly,x,self.p-r):
                val = q+flag
                if child is not poly:
                    self.b.check(1)
                    self.step(child,x,f,val,order.copy(),last.copy(),live.copy(),waiting,True)
                else:
                    waiting = self.step(child,x,f,val,order,last,live,waiting,False)
            if child is not poly or (not live and not waiting):
                self.max_f = max(self.max_f,f+1)
                self.b.check()
                return
            x = x*self.inv%self.p
            f += 1

    def step(self,poly,x,f,val,order,last,live,waiting,branch):
        order.remove(val)
        order.append(val)
        live.pop(last[val],None)
        if waiting:
            live[f] = waiting
        last[val] = f
        # The oldest bin can no longer be a legal terminal at this or any later cutoff.
        live.pop(last[order[0]],None)
        if f >= LIMIT and f-LIMIT in live:
            raise TimeoutError('unresolved beyond 4096 draws')
        out = {}
        for pos in (1,2):
            e = last[order[pos]]
            if e not in live:
                continue
            self.longest = max(self.longest,f+1-e)
            for j,mask in live[e].items():
                pair = holds(j,order[0],self.n)|holds(j,order[1],self.n)
                sig = mask & (pair if pos==2 else ~pair)
                sig &= ~self.masks[-1]
                if not sig:
                    continue
                k = j+1
                if k < self.depth:
                    out[k] = out.get(k,0) | sig
                if sig & ~self.masks[k]:
                    if self.p == P and (k in SIZES or k <= 3):
                        for name,g in GROUPS.items():
                            hit = sig & g
                            if hit and (name not in self.best or k>self.best[name]['depth']):
                                idx = (hit & -hit).bit_length()-1
                                self.best[name] = extract(self.x,self.n,point(poly),k,f+1,idx)
                                print('new',name,k,divmod(idx,self.n),f+1,self.b.report(),flush=True)
                    self.masks[k] |= sig
        if branch and (out or live):
            self.visit(poly,x*self.inv%self.p,f+1,order,last,live,out)
        return out

    def report(self):
        end = len(self.masks)-1
        while end>0 and self.masks[end]==self.masks[end-1]:
            end -= 1
        return dict(masks=[hex(m) for m in self.masks[:end+1]], final_mask_repeats_to=self.depth,
                    counts=[sizes(m) for m in self.masks[:end+1]],best=self.best,
                    horizon=self.max_f,max_row_lag=self.longest)


def run():
    b = Budget()
    t = Search(b)
    try:
        t.run()
        status = 'complete'
    except TimeoutError as e:
        status = 'UNKNOWN '+str(e)
    assert all(not (next_ & ~curr) for curr,next_ in zip(t.masks,t.masks[1:]))
    row = t.report()
    save('affine',dict(status=status,**row,resources=b.report()))
    print(row['counts'],t.max_f,b.report())


if __name__ == '__main__':
    run()
