"""Simultaneous multiplicity cuts. Search size vectors by DP and separately
verify each negative with physical prefix constraints and recursive branching.
"""
from common import *
from assign import Limit
from shared import candidates,fixed_try
from capacity import cap_ok
from collections import Counter

slices=C.CDLL(str(TMP/'slices.so'))
slices.slices.argtypes=[I,I,V,I,V];slices.slices.restype=None
slices.excess.argtypes=[I,I,V];slices.excess.restype=I


class Costs:
    def __init__(self,p,prep):
        self.p=p
        self.fixed,self.req,self.free=prep[:3]
        self.L=len(self.free)
        self.at=[sum(i<v for i in self.free) for v in range(p.n+1)]
        self.cache={}

    def values(self,x,m):
        if (x,m) not in self.cache:
            owned=self.fixed[x]
            if not owned or m==len(owned):
                self.cache[x,m]=bytes(self.L**2)
            else:
                eq=[]
                for a,b,q in self.req[x]:
                    d=sum(i<b for i in owned)-sum(i<a for i in owned)
                    eq.extend([self.at[a],self.at[b],q[m]-d-m*(a>b)])
                buf=C.create_string_buffer(self.L**2)
                slices.slices(self.L,m-len(owned),(I*len(eq))(*eq),len(eq)//3,buf)
                self.cache[x,m]=buf.raw
        return self.cache[x,m]

    def locate(self,active,hist):
        ptrs=[self.values(x,hist[x]) for x in active]
        return slices.excess(self.L,len(ptrs),(C.c_char_p*len(ptrs))(*ptrs))

    def width(self,key):
        i,j=divmod(key,self.L)
        return (j-i)%self.L

    def prove(self,x,m,key):
        bound=self.values(x,m)[key]
        if bound:
            i,j=divmod(key,self.L)
            forbidden=set.union(*self.fixed)-self.fixed[x]
            assert not cap_ok(self.p.n,self.req[x],self.fixed[x],forbidden,m,
                              self.free[i],self.free[j],bound-1)
        return bound


def attempt(config,costs,cuts,lim):
    _,ms,spare,slack,active=config
    assert spare
    capacity=[costs[j].width(key) for j,key in cuts]
    # Keep one minimum-total vector per load tuple. If it is impossible
    # to place, a new necessary cut removes it and the DP starts over.
    hist=[v[0] for v in ms]
    states={(0,)*len(cuts):(0,hist)}
    for x in active:
        keep={}
        for m in ms[x]:
            add=m-ms[x][0]
            vals=[costs[j].values(x,m)[k] for j,k in cuts]
            for used,(prev,partial) in states.items():
                if prev+add>slack:continue
                lim.visit()
                nxt=tuple(a+b for a,b in zip(used,vals))
                if any(a>b for a,b in zip(nxt,capacity)):continue
                if nxt not in keep or keep[nxt][0]>prev+add:
                    trial=partial.copy();trial[x]=m
                    keep[nxt]=prev+add,trial
        states=keep
        if not states:return None
    load,h=min(states.values())
    h[spare[0]]+=slack-load
    return h


def independent(config,costs,cuts,lim):
    _,ms,spare,slack,active=config
    points=[]
    for x in active:
        opts=[]
        for m in ms[x]:
            v=[m-ms[x][0]]+[costs[j].prove(x,m,k) for j,k in cuts]
            if any(all(a<=b for a,b in zip(r,v)) for r in opts):continue
            opts.append(v)
        points.append(opts)
    budget=[slack]+[costs[j].width(k) for j,k in cuts]
    points.sort(key=len)
    def visit(i,room):
        lim.visit()
        if i==len(points):return True
        return any(visit(i+1,[a-b for a,b in zip(room,choice)]) for choice in points[i]
                   if all(a>=b for a,b in zip(room,choice)))
    assert not visit(0,budget)


def resolve(ps,ss,config,lim):
    costs=[Costs(p,prep) for p,prep in zip(ps,config[0])]
    cuts=[]
    while True:
        hist=attempt(config,costs,cuts,lim)
        if hist is None:
            independent(config,costs,cuts,lim)
            return 'excluded',cuts,None
        for j,c in enumerate(costs):
            key=c.locate(config[-1],hist)
            if key!=-1:
                assert (j,key) not in cuts
                cuts.append((j,key))
                break
        else:
            books=[]
            for j,(p,s,prep) in enumerate(zip(ps,ss,config[0])):
                book=fixed_try(p,s,prep,hist,lim)
                if not book:return 'complex',cuts,None
                books.append(book)
            assert Counter(books[0])==Counter(books[1])
            return 'replayed',cuts,books


def main():
    before=time.process_time()
    first=json.loads((OUT/'shared.json').read_text())['cells']
    rows=[]
    for n,(st,gs,ps,ij,ss,cfg,lim) in enumerate(candidates()):
        old=first[n]
        assert old['ij']==ij and old['cell']==label(st)
        lim.nodes+=old['nodes']
        if old['status']=='replayed':continue
        then=lim.nodes
        code,cuts,books=resolve(ps,ss,cfg,lim)
        if books:
            assert old['status']=='pending'
            for book,s,g in zip(books,ss,gs):forward(st,book,s,g)
        rows.append(dict(index=n,status=code,cuts=cuts,nodes=lim.nodes-then))
        if code=='complex':print(n,code,len(cuts),flush=True)
    save('cuts.json',dict(cpu=time.process_time()-before,cells=rows))
    print(Counter(r['status'] for r in rows))


if __name__=='__main__':main()
