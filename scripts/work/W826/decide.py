"""Two independent finite decisions. Never translate an anonymous solution to letters."""
from functools import lru_cache
from time import process_time


class Cap(Exception):
    pass


class Budget:
    def __init__(self,seconds=600,splits=2_000_000):
        self.end = process_time()+seconds
        self.limit = splits
        self.n = 0

    def check(self):
        if process_time()>=self.end: raise Cap

    def branch(self):
        self.check()
        if self.n>=self.limit: raise Cap
        self.n += 1


def trie(ys):
    nodes = [{}]
    times = [0]
    for seq in ys:
        i = 0
        for t,y in enumerate(seq):
            if y not in nodes[i]:
                nodes[i][y] = len(nodes)
                nodes.append({})
                times.append(t+1)
            i = nodes[i][y]
    return [(t,tuple(d.items())) for t,d in zip(times,nodes)]


@lru_cache(None)
def lift(m,mask):
    """Predecessors of mask when either appended bit is allowed."""
    return sum(1<<h for h in range(1<<m) if mask & (3<<((2*h)%(1<<m))))


class Back:
    def __init__(self,c,ys):
        self.A = c.A
        self.D = c.D
        self.d = c.tape
        self.tree = trie(ys)
        self.starts = [a for a,row in enumerate(c.D) if all(row[y]>=0 for y,_ in self.tree[0][1])]
        self.order = [i for i in reversed(range(1,len(self.tree))) if self.tree[i][1]]
        self.cache = None

    def build(self,m,u):
        # z is the sum of the clock digit and the constant. Bit h is
        # set precisely if the row at (z,h) can emit rank y.
        if self.cache==(m,u): return
        self.cache = (m,u)
        self.H = 1<<m
        self.support = []
        for z in range(self.A):
            rows = [(z+u*h)%self.A for h in range(self.H)]
            maps = []
            for y in range(len(self.D[0])):
                bycol = {}
                for h,r in enumerate(rows):
                    j = self.D[r][y]
                    if j>=0: bycol[j] = bycol.get(j,0)|(1<<h)
                maps.append((sum(bycol.values()),tuple(bycol.items())))
            self.support.append(maps)

    def decide(self,m,u,v,budget,a=None,pre=None):
        budget.check()
        self.build(m,u)
        H = self.H
        bits = [-1]*self.A if pre is None else list(pre)
        possible = [(1<<H)-1]*len(self.tree)
        root = self.tree[0][1]
        resets = self.starts if a is None else [x for x in self.starts if x==a]
        self.empty = None
        self.calls = 0
        def backward(bound):
            self.calls += 1
            for i in self.order:
                t,edges = self.tree[i]
                support = self.support[(self.d[t]+v)%self.A]
                mask = (1<<H)-1
                for y,k in edges:
                    legal,cols = support[y]
                    mask &= legal & lift(m,possible[k])
                    if bound and mask:
                        # Unresolved columns keep both choices. Assigned columns
                        # require the corresponding child state specifically.
                        for j,part in cols:
                            if bits[j]<0 or not mask&part: continue
                            hh = mask&part
                            while hh:
                                bit = hh&-hh
                                h = bit.bit_length()-1
                                if not (possible[k]>>((2*h+bits[j])%H))&1: mask ^= bit
                                hh -= bit
                    if not mask: break
                possible[i] = mask
                if not mask and self.empty is None: self.empty = t
            return all(possible[k]&3 for _,k in root)

        def extend(first):
            # Descend the trie under known bits. Branch only at a first
            # occurrence that has a successor. New assignments restrict all suffixes.
            work = [(0,0)]
            while work:
                i,h = work.pop()
                t,edges = self.tree[i]
                r = first if not t else (self.d[t]+u*h+v)%self.A
                for y,k in edges:
                    j = self.D[r][y]
                    if j<0: return None
                    if not self.tree[k][1]: continue
                    if bits[j]<0:
                        budget.branch()
                        for b in (0,1):
                            bits[j] = b
                            if ((possible[k]>>((2*h+b)%H))&1) and backward(True):
                                ans = extend(first)
                                if ans is not None: return ans
                            bits[j] = -1
                            # The other branch must see the parent's domains.
                            backward(True)
                        return None
                    s = (2*h+bits[j])%H
                    if not (possible[k]>>s)&1: return None
                    work.append((k,s))
            return first,tuple(max(0,x) for x in bits)

        if not resets or not backward(pre is not None): return None
        for first in resets:
            ans = extend(first)
            if ans is not None: return ans
        return None


class Forward:
    """Scan panels independently first. Then enumerate persistent bits in time order."""
    def __init__(self,c,ys):
        self.A = c.A
        self.d = c.d
        self.ys = ys
        self.starts = [i for i,row in enumerate(c.F) if all(s[0] in row for s in ys)]
        self.emit = [{y:x for x,y in enumerate(row)} for row in c.F]

    def decide(self,m,u,v,budget,a=None,pre=None):
        budget.check()
        self.cut = None
        self.panel = None
        self.tried = 0
        starts = [i for i in self.starts if a is None or a==i]
        if not starts: return None
        # Even different histories on panels with identical prefixes are
        # permitted here. A dead panel therefore certifies an entire rectangle.
        limit = (1<<m)-1
        for p,seq in enumerate(self.ys):
            states = {0,1}
            for t in range(1,len(seq)):
                nxt = set()
                for h in states:
                    r = (u*h+v+self.d[t])%self.A
                    if seq[t] in self.emit[r]:
                        even = (h<<1)&limit
                        nxt.add(even)
                        nxt.add(even+1)
                if not nxt:
                    self.cut,self.panel = t,p
                    return None
                states = nxt
        fixed = {} if pre is None else {j:z for j,z in enumerate(pre) if z>=0}
        def go(p,t,h,known):
            self.tried += 1
            while p<len(self.ys):
                seq = self.ys[p]
                while t<len(seq):
                    r = start if t==0 else (v+self.d[t]+u*h)%self.A
                    j = self.emit[r].get(seq[t])
                    if j is None: return None
                    t += 1
                    if t==len(seq): break
                    if j in known:
                        h = ((h<<1)|known[j])&limit
                    else:
                        budget.branch()
                        for z in (1,0):
                            ans = go(p,t,((h<<1)|z)&limit,{**known,j:z})
                            if ans is not None: return ans
                        return None
                p,t,h = p+1,0,0
            return start,tuple(known.get(x,1) for x in range(self.A))
        for start in starts:
            ans = go(0,0,0,fixed)
            if ans is not None: return ans
        return None
