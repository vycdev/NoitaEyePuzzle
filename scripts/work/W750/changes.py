"""Minimum changed draws at the adversarial threshold. Exact mask DP."""
from itertools import product
from model import S, P, M, Budget, base, save, pm, sha, holds, MENU, rewind, pop_shuffle
from radius_check import offers
D=18566772


class Paths:
    def __init__(self,n,r):
        self.cache={}
        self.v=[]
        self.nominal=[]
        self.x=S
        self.n,self.r=n,r
        self.peak=0
        self.length=0
        self.edges=0

    def extend(self,e):
        while e>=len(self.v):
            self.v.append(offers(self.x,self.n,self.r,D))
            self.nominal.append(((self.n-self.r)*self.x+self.r*(P//2))//P)
            self.x=rewind(self.x)

    def prior(self,e,f,h):
        key=e,f,h
        if key in self.cache:
            return self.cache[key]
        self.extend(e)
        options={}
        need=81-f
        for t in self.v[e]:
            if t==h:
                continue
            dp={0:int(self.nominal[e]!=t)}
            for d in range(e+1,e+4097):
                self.length=max(self.length,d-e)
                self.peak=max(self.peak,len(dp))
                self.extend(d)
                nxt={}
                for mask,cost in dp.items():
                    if mask.bit_count()==need and cost<options.get(d,(10000,))[0]:
                        options[d]=(cost,t)
                    for v in self.v[d]:
                        if v==t:
                            continue
                        k=mask if v==h else mask|1<<v
                        price=cost+(self.nominal[d]!=v)
                        if k.bit_count()<=need and price<nxt.get(k,10000):
                            nxt[k]=price
                if not nxt:
                    break
                dp=nxt
            else:
                raise TimeoutError('window')
        self.cache[key]=options
        self.edges+=len(options)
        return options

    def solve(self,k,pol,f,g,b):
        costs={g:0}
        history=[]
        for h in reversed(holds(k,pol)):
            scores={}
            parents={}
            for e,c in costs.items():
                for d,(price,t) in self.prior(e,f,h).items():
                    if c+price<scores.get(d,100000):
                        scores[d]=c+price
                        parents[d]=e,t,price
            b.report()
            if not scores:
                break
            history.append(parents)
            costs=scores
        if len(history)<k:
            return [len(history),None,None]
        d=min(costs,key=costs.get)
        best=costs[d]
        path=[]
        for row in reversed(history):
            e,t,price=row[d]
            path.append([d,e,t,price])
            d=e
        assert d==g and sum(x[-1] for x in path)==best
        return [k,best,path]


def verify(i,path):
    a,k,pol,r,f,m,s=MENU[i]
    n=82+(pol!='plain')
    d=path[0][0]
    seed=S*pow(M,-d,P)%P
    x=seed
    orders=[]
    changed=[]
    for (d,e,t,cost),h in zip(path,holds(k,pol),strict=True):
        opts=[]
        nominal=[]
        for j in range(d-1,e-1,-1):
            x=pm(x)
            opts.append(offers(x,n,r,D))
            nominal.append(((n-r)*x+r*(P//2))//P)
        for word in product(*opts):
            if word[-1]!=t or t in word[:-1] or t==h:
                continue
            if len(set(word)-{h})!=82-f:
                continue
            flips=[[d-1-j,old,v] for j,(old,v) in enumerate(zip(nominal,word)) if old!=v]
            if len(flips)==cost:
                changed+=flips
                order=list(dict.fromkeys(v for v in word if v!=h))
                if f:
                    u,=set(range(n))-set(order)-{h}
                    order.append(u)
                orders.append(bytes(order))
                break
        else:
            raise AssertionError('no word')
    assert pop_shuffle(x,m,s)[0]==S and base.deal(S)[2][74:]==base.check_deal()['c0']
    return dict(seed=seed,changed=changed,raw_sha256=sha(b''.join(orders)))


def run():
    b=Budget()
    engines={(n,r):Paths(n,r) for n,r in product((82,83),range(2))}
    depths=[]
    successes=[]
    for i,(a,k,h,r,f,m,s) in enumerate(MENU):
        engine=engines[82+(h!='plain'),r]
        depth,cost,hist=engine.solve(k,h,f,m-1+s,b)
        depths.append(depth)
        if hist:
            ex=verify(i,hist)
            assert [180,63,62] in ex['changed']
            successes.append(dict(id=i,cost=cost,path=hist,**ex))
            print(i,cost,len(engine.cache),engine.edges,b.report(),flush=True)
    stats=[[n,r,len(v.cache),v.length,v.peak,v.edges] for (n,r),v in engines.items()]
    save('changes',dict(depths=depths,hits=successes,stats=stats,time=b.report()))
    print(stats,b.report())


if __name__=='__main__':
    run()
