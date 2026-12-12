"""Generate candidates by exact quotient support before adding parity constraints."""
import time
from collections import defaultdict
from draws import *


class Graph:
    def __init__(self,b,x):
        self.b,self.x = b,x
        edges = sorted(set(zip(b[24:],b[25:])))
        self.lookup = {}
        self.q = defaultdict(set)
        self.nxt,self.prev = defaultdict(set),defaultdict(set)
        self.front,self.back = {24:{b[24]}},{len(b)-1:{b[-1]}}
        for t in range(25,len(b)):
            for a,z in edges:
                y = (audit.CHART[a].index(z)-17*t)%82
                self.lookup[t,a,z] = y
                self.q[t,y//2].add((a,z))
                self.nxt[a].add(z)
                self.prev[z].add(a)
            self.front[t] = set.union(*(self.nxt[a] for a in self.front[t-1]))
        for t in range(len(b)-2,23,-1):
            self.back[t] = set.union(*(self.prev[z] for z in self.back[t+1]))

    def candidates(self,L):
        n = len(self.b)
        for t in range(25,n-L+1):
            for s in range(1,n-L+1):
                reach = self.front[t-1]
                for j in range(L):
                    reach = {z for a,z in self.q[t+j,self.x[s+j]//2] if a in reach}
                    if not reach:
                        break
                else:
                    if reach & self.back[t+L-1]:
                        yield t,s

    def possible(self,t,s,d,L,edges=False):
        first,last = t+min(d,0),t+max(d,0)+L
        reach = self.front[first-1]
        arcs = []
        for j in range(first,last):
            steps = [(a,z) for a in reach for z in self.nxt[a]]
            if t<=j<t+L:
                steps = [(a,z) for a,z in steps if (a,z) in self.q[j,self.x[s+j-t]//2]]
            if t+d<=j<t+d+L:
                steps = [(a,z) for a,z in steps if self.lookup[j,a,z]%2==self.x[s+j-t-d]%2]
            if not steps:
                return False
            reach = {z for a,z in steps}
            arcs.append(steps)
        if not reach & self.back[last-1]:
            return False
        return arcs if edges else True

    def routes(self,L,diff):
        n = len(self.b)
        for t,s in self.candidates(L):
            for d in range(-15,16):
                if d==diff:
                    continue
                low = max(0,-d,t+L+15-n)
                high = min(15,15-d,t-25)
                if low<=high and self.possible(t,s,d,L):
                    yield t,s,d,low,high


if __name__=='__main__':
    start=time.process_time()
    checks=[]
    for c,r in zip(generate(samples.load_books(),'development',False),read(OUT/'spans.json')['cases']):
        u,v = c['key'][0]
        graphs=[Graph(b,x) for b,x in zip(c['wire'],c['plain'])]
        for L in [r['upper'],r['upper']+1]:
            support = defaultdict(set)
            for i,g in enumerate(graphs):
                for t,s,d,lo,hi in g.routes(L,u-v):
                    for j in range(lo,hi+1):
                        support[d+j,j].add(i)
            for a in r['data']:
                assert support[tuple(a['pair'])]=={j for j,h in enumerate(a['high']) if h>=L}
            checks.append([L,sum(len(x)>=3 for x in support.values())])
            print(checks[-1],flush=True)
    write(OUT/'spancheck.json',dict(cpu=time.process_time()-start,checks=checks))
