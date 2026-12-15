"""Minimum extra equalities after 14,15,3. No new phase traversal."""
from collections import defaultdict
from functools import lru_cache
from exception import closure,move
from witness import size
from robust import *

def edges(spans):
    return [((p,a+i),(q,b+i)) for p,a,q,b,n in spans for i in range(n)]

def as_runs(pairs):
    return closure([(p,a,q,b,1) for (p,a),(q,b) in pairs])['runs']

def components(links):
    groups={}
    for x,y in links:
        s=groups.get(x,{x}) | groups.get(y,{y})
        for v in s: groups[v]=s
    return sorted(set(tuple(sorted(s)) for s in groups.values()))

def indices(m):
    while m:
        yield (m&-m).bit_length()-1
        m&=m-1

def minima(items):
    result=[]
    for x in sorted(set(items),key=lambda x:(size(x),x)):
        if not any(z&x==z for z in result):result.append(x)
    return result

class Prices:
    def __init__(self,extras):
        fixed=dict((y,x) for x,y in edges(SEQ[:3]))
        def pair(x,y):
            return tuple(sorted((fixed.get(x,x),fixed.get(y,y))))
        self.pair=pair
        dedup={pair(*edge):edge for edge in extras}
        self.bits={}
        self.blocks=[]
        self.prices=[]
        self.group={}
        for k,component in enumerate(components(dedup)):
            links=[e for e in dedup if e[0] in component]
            pairs=list(it.combinations(component,2))
            offset=len(self.bits)
            for i,e in enumerate(pairs):
                self.bits[e]=1<<(offset+i)
                self.group[i+offset]=k
            choices={}
            # A local truth table: for any conjunction of required links,
            # take the cheapest subset connecting their endpoint pairs.
            for n in range(len(links)+1):
                for sub in it.combinations(links,n):
                    reached=0
                    for group in components(sub):
                        for e in it.combinations(group,2):
                            reached|=self.bits[e]
                    need=reached
                    while True:
                        choices.setdefault(need,tuple(dedup[e] for e in sub))
                        if not need:break
                        need=(need-1)&reached
            assert len(choices)==1<<len(pairs)
            self.prices.append(choices)
            self.blocks.append(((1<<len(pairs))-1)<<offset)
    def bit(self,x,y):
        a,b=self.pair(x,y)
        return 0 if a==b else self.bits[a,b]
    def blocks_used(self,mask):
        while mask:
            block=self.group[(mask&-mask).bit_length()-1]
            yield block,mask&self.blocks[block]
            mask &= ~self.blocks[block]
    def pick(self,mask):
        return [e for k,s in self.blocks_used(mask) for e in self.prices[k][s]]
    def cost(self,mask):
        return sum(len(self.prices[k][s]) for k,s in self.blocks_used(mask))
    def lower(self,mask):
        return sum(1<<k for k,s in self.blocks_used(mask))

def make_trials():
    wire=f.inputs()
    out=[]
    for (key,h),*_ in read('ties')['forced']['witnesses']:
        cell=CELLS.index(key)
        B=f.DECKS[9 if cell<2 else 82]
        traces=[]
        for stop,start,d in aliases(cell,h):
            z=move(wire,B,h,cell%2,start)
            raw=b''.join((bytes([255])*start+bytes(row)).ljust(160,b'\xff') for row in z)
            assert all(direct(r) for r in rows_of(raw,SEQ[:3]))
            traces.append(raw)
        assert all([r[33:] for r in (v[p*160:p*160+160] for p in range(9))]==
                   [traces[0][p*160+33:p*160+160] for p in range(9)] for v in traces)
        out.append((key,h,traces))
    assert len(out)==11
    return out

def conditions(full,trials,prices):
    # Forbid a candidate if one interval of required, possibly implied,
    # links contains a pair whose equalities disagree.
    rules=[]
    for _,_,values in trials:
        options=set()
        for row in rows_of(values[0],full):
            for i,(_,_,a,b) in enumerate(row):
                mask=0
                for j in range(i,len(row)):
                    u,v,x,y=row[j]
                    mask|=prices.bit(divmod(u,160),divmod(v,160))
                    if (a==x)!=(b==y):
                        assert mask
                        options.add(mask)
                        break
        rules.append(minima(options))
    return rules

def solve(rules,price,bound):
    # Branch on the unsatisfied setting with fewest affordable violations.
    @lru_cache(None)
    def cost(m):return price(m)
    steps=Counter()
    def descend(m,limit):
        steps['states']+=1
        best=None
        for r in rules:
            if any(m&x==x for x in r):continue
            nxt={m|x for x in r if cost(m|x)<=limit}
            if not nxt:return None
            if best is None or len(nxt)<len(best):best=nxt
        if best is None:return m
        for s in sorted(best,key=lambda q:(cost(q),q)):
            found=descend(s,limit)
            if found is not None:return found
    for limit in range(bound+1):
        m=descend(0,limit)
        if m is not None:
            assert cost(m)==limit
            return m,limit,steps['states']
    return None,None,steps['states']

def run(trials,panels):
    more=[r for r in SEQ[3:] if r[0] in panels and r[2] in panels]
    extra=edges(more)
    prices=Prices(extra)
    full=closure(SEQ[:3]+more)['runs']
    rules=conditions(full,trials,prices)
    print('options',list(map(len,rules)),flush=True)
    if not all(rules):
        return dict(unexcluded=[trials[i][:2] for i,r in enumerate(rules) if not r])
    bound=sum(min(prices.cost(m) for m in r) for r in rules)
    need,cost,nodes=solve(rules,prices.cost,bound)
    chosen=prices.pick(need)
    print('optimum',cost,nodes,chosen,flush=True)
    check=as_runs(edges(SEQ[:3])+chosen)
    assert all(not all(direct(row) for row in rows_of(raw,check))
               for _,_,traces in trials for raw in traces)
    lower=[minima(prices.lower(x) for x in r) for r in rules]
    _,floor,n=solve(lower,size,cost)
    print('component floor',floor,n,flush=True)
    return dict(panels=panels,extra=len(extra),blocks=len(prices.blocks),runs=full,
                options=list(map(len,rules)),minimum=cost,nodes=nodes,chosen=chosen,
                check=check,floor=floor,floor_nodes=n)
if __name__=='__main__':
    tic=time.monotonic()
    t=make_trials()
    results=[run(t,p) for p in (list(range(9)),[1,2,7,8])]
    dump('core_size',dict(results=results,seconds=time.monotonic()-tic))
