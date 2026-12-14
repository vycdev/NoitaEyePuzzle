"""Rejection over labelled outgoing orders, independent of Wilson walks."""
from trial663 import Counter, detail, inputs, math, time, save, OUT, json, old, rng, w, gaps
from itertools import product


class Stacks:
    def __init__(self,s):
        self.s=s
        self.adj=[[] for _ in range(83)]
        for a,b in zip(s,s[1:]): self.adj[a].append(b)
        self.total=math.prod(math.factorial(len(row)) for row in self.adj)
        self.edges=sorted(zip(s,s[1:]))
        self.valid=w.support.count(s)*math.prod(math.factorial(n) for n in Counter(self.edges).values())
        self.tries=0
        # The fast early-stop check suppresses vertices with one forced exit,
        # except the start and terminal. Decode accepted ordinals literally.
        keep={u for u in s if len(self.adj[u])!=1}|{s[0],s[-1]}
        def jump(v):
            while v not in keep: v=self.adj[v][0]
            return v
        self.full=[0]*83
        self.tables=[None]*83
        self.n=0
        for u in keep:
            d=len(self.adj[u])
            self.full[u]=(1<<d)-1
            self.n+=d
            self.tables[u]=[[(jump(v),mask^(1<<j)) for j,v in enumerate(self.adj[u]) if mask>>j&1]
                            for mask in range(1<<d)]

    def ok(self,r):
        left=self.full[:]
        u=self.s[0]
        tables=self.tables
        for _ in range(self.n):
            moves=tables[u][left[u]]
            if not moves:return False
            if len(moves)==1:
                v,left[u]=moves[0]
            else:
                r,j=divmod(r,len(moves))
                v,left[u]=moves[j]
            u=v
        assert not r and u==self.s[-1]
        return True

    def decode(self,r):
        out=[row[:] for row in self.adj]
        t=[self.s[0]]
        while out[t[-1]]:
            row=out[t[-1]]
            r,j=divmod(r,len(row))
            t.append(row.pop(j))
        if len(t)!=len(self.s):return None
        assert not r and t[-1]==self.s[-1] and sorted(zip(t,t[1:]))==self.edges
        return tuple(t)

    def draw(self,g):
        for j in range(1,100001):
            r=g.randrange(self.total)
            if self.ok(r):
                self.tries+=j
                t=self.decode(r)
                assert t
                return gaps(t)
        raise OverflowError('draw cap')


def tiny():
    keys={}
    for s in product(range(3),repeat=9):
        if all(a!=b for a,b in zip(s,s[1:])):
            keys[s[0],s[-1],tuple(sorted(zip(s,s[1:])) )]=s
    n=0
    for s in keys.values():
        a=Stacks(s)
        h=Counter()
        for r in range(a.total):
            t=a.decode(r)
            assert a.ok(r)==bool(t)
            if t:h[t]+=1
            n+=1
        exact=old.exact(s)
        assert set(h)==set(exact) and sum(h.values())==a.valid and len(set(h.values()))==1
    return dict(graphs=len(keys),ordinals=n)


def validation(s):
    hist=json.loads((OUT/'reverse.json').read_text())['hist']
    a=Stacks(s)
    n=19999
    g=rng('validate',0)
    h=Counter(a.draw(g) for _ in range(n))
    assert set(h)<=set(dict(hist))
    d=max(abs(sum(v for k,v in hist if k<=t)/sum(dict(hist).values())-
              sum(v for k,v in h.items() if k<=t)/n) for t,_ in hist)
    assert d<math.sqrt(math.log(2000)/(2*n))
    return dict(n=n,h=sorted(h.items()),distance=d,expected=n*a.total/a.valid,tries=a.tries)


def matched(s,left,i):
    g=rng('matched',i)
    row=list(s)
    for count in range(1,10001):
        g.shuffle(row)
        if row[0]==left or any(u==v for u,v in zip(row,row[1:])):continue
        if sorted(len(k) for u,v,k in detail(row))==[2,2]:break
    else: raise OverflowError('shuffle cap')
    sampler=Stacks(row)
    g=rng('stacks',i)
    z=[sampler.draw(g) for _ in range(455)]
    plant=max(z[:256])
    null=gaps(row)
    return dict(M=count,tries=sampler.tries,expected=455*sampler.total/sampler.valid,
                plant=plant,null=null,choice=z.index(plant),
                ge=[sum(v>=t for v in z[256:]) for t in (plant,null)],
                ties=[z[256:].count(t) for t in (plant,null)])


def main():
    start=time.monotonic()
    obs,_,_=inputs()
    s=obs[8]
    x,_,runs=old.load()
    p,a,b=runs[8]
    assert b==len(x[p])
    audit=tiny()
    v=validation(s)
    print(audit,v['distance'],time.monotonic()-start,flush=True)
    rows=[]
    for i in range(1024):
        rows.append(matched(s,x[p][a-1],i))
        if i%128==127: print(i+1,time.monotonic()-start,flush=True)
    delta=math.sqrt(math.log(200)/(2*len(rows)))
    info=dict(calls=[sum(r['ge'][k]<10 for r in rows) for k in range(2)],
              ties=[sum(r['ties'][k]>0 for r in rows) for k in range(2)],
              tries=sum(r['tries'] for r in rows),expected=sum(r['expected'] for r in rows),
              shuffles=sum(r['M'] for r in rows),delta=delta,seconds=time.monotonic()-start)
    save('matched',dict(audit=audit,validation=v,rows=rows,**info))
    print(info)


if __name__=='__main__': main()
