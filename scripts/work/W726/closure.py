"""Necessary congruences only. No assignment of free clock digits or letter names."""


class Clock:
    """w[i] = k[i] - k[parent[i]]."""
    def __init__(self,n,mode,m):
        self.p = list(range(n)) if mode=='T' else [0]*n
        self.w = [0]*n
        self.m = m
        self.ties = 0

    def find(self,i):
        j = self.p[i]
        if i != j:
            self.p[i],v = self.find(j)
            self.w[i] = (self.w[i]+v)%self.m
        return self.p[i],self.w[i]

    def add(self,i,j,rhs):
        a,u = self.find(i)
        b,v = self.find(j)
        r = (rhs-u+v)%self.m
        if a==b:
            return r
        self.p[a],self.w[a] = b,r
        self.ties += 1
        return 0


def root(p,i):
    while p[i] != i:
        p[i] = p[p[i]]
        i = p[i]
    return i


def join(p,i,j):
    a,b = root(p,i),root(p,j)
    if a==b:
        return 0
    p[max(a,b)] = min(a,b)
    return 1


class Trace:
    def __init__(self,rows,first=0,m=82):
        self.m = m
        self.first = first
        self.y = []
        self.t = []
        self.coords = []
        self.index = {}
        self.starts = []
        self.leaders = []
        # Prefix of y determines prefix of plaintext by induction (all clocks shared).
        trie = {}
        for i,row in enumerate(rows):
            self.starts.append(len(self.y))
            prev = -1
            for t,y in enumerate(row):
                e = len(self.y)
                loc = (i,t+first)
                self.index[loc] = e
                self.y.append(y)
                self.t.append(t)
                self.coords.append(loc)
                prev = trie.setdefault((prev,y),e)
        self.nclock = max(self.t)+1
        self.leaders = list(trie.values())
        self.base = []
        for off,row in zip(self.starts,rows):
            prev = -1
            for y in row:
                prev = trie[prev,y]
                self.base.append(prev)

    def bind(self,pairs):
        p = self.base.copy()
        for a,b in pairs:
            join(p,self.index[a],self.index[b])
        return p

    def solve(self,initial,d,mode,proof=None):
        """Forward equalities, then simultaneous inverse merges. Rebuild clocks
        from all forward equalities each round (which contain all earlier ones).
        Compact tuple: residual, round, #inverse unions, #forward edges,
        #independent clock ties, #all history comparisons (spanning counts).
        Edge counts on failing rounds are partial. Prefix aliases cost no rows.
        """
        p = initial.copy()
        y,t,m = self.y,self.t,self.m
        round_no = extra = 0
        while True:
            round_no += 1
            for i in range(len(p)):
                p[i] = root(p,i)
            cl = Clock(self.nclock,mode,m)
            hist = {}
            n = 0
            log = []
            for i in self.leaders:
                # A short tuple means left-pad to length d, special pad distinct.
                h = tuple(p[i-min(d,t[i]):i])
                hist.setdefault(h,[]).append(i)
            multi = [v for v in hist.values() if len(v)>1]
            nh = sum(len(v)-1 for v in multi)
            for block in multi:
                seen = {}
                for i in block:
                    j = seen.setdefault(p[i],i)
                    if i != j:
                        n += 1
                        if proof is not None:
                            log.append((i,j))
                        res = cl.add(t[i],t[j],y[i]-y[j])
                        if res:
                            if proof is not None:
                                proof.append((log,[],res))
                            return res,round_no,extra,n,cl.ties,nh
            merges = []
            for block in multi:
                seen = {}
                for i in block:
                    a,v = cl.find(t[i])
                    j = seen.setdefault((a,(y[i]-v)%m),i)
                    if i != j and join(p,i,j):
                        merges.append((i,j))
            if proof is not None:
                proof.append((log,merges,0))
            if not merges:
                return 0,round_no,extra,n,cl.ties,nh
            extra += len(merges)
