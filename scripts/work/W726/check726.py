"""Independent route: raw panel locations, set coalescence and sparse field rows.

The pivots are in descending column order. Each starts as k_i - k_j = b,
or 0 = b. Normalize and eliminate separately, even after a failure in one field.
The final reduction of a unit vector gives that digit's free part and offset.
"""


class Partition:
    def __init__(self,vertices):
        self.block = {v:{v} for v in vertices}

    def combine(self,a,b):
        x,y = self.block[a],self.block[b]
        if x is y:
            return False
        if len(x)<len(y):
            x,y = y,x
        x.update(y)
        for v in y:
            self.block[v] = x
        return True

    def labels(self):
        return {v:min(g) for v,g in self.block.items()}


def eliminate(eqs,p):
    pivots = {}
    for a,b,rhs in eqs:
        row = {a:1,b:p-1} if a!=b else {}
        while row:
            u = max(row)
            c = row.pop(u)
            if u not in pivots:
                inv = pow(c,-1,p)
                pivots[u] = ({v:z*inv%p for v,z in row.items()},rhs*inv%p)
                break
            prev,value = pivots[u]
            rhs -= value*c
            for v,z in prev.items():
                h = (row.get(v,0)-z*c)%p
                if h:
                    row[v] = h
                else:
                    row.pop(v,None)
        else:
            if rhs%p:
                return None
    return pivots


def forms(ms,n,p):
    ans = []
    for u in range(n):
        if u not in ms:
            ans.append((u,0))
        else:
            row,rhs = ms[u]
            # Every nonzero row remains a difference after substitution.
            (v,c), = row.items()
            assert c == p-1 and v<u
            basis,offset = ans[v]
            ans.append((basis,(rhs+offset)%p))
    return ans


class Replay:
    def __init__(self,rows,first=0,primes=(2,41),prefix=True):
        self.ps = primes
        self.n = max(map(len,rows))
        self.pts = [(i,t+first) for i,r in enumerate(rows) for t in range(len(r))]
        self.yy = {(i,c):rows[i][c-first] for i,c in self.pts}
        self.tt = {a:a[1]-first for a in self.pts}
        self.rows = [[(i,first+t) for t in range(len(r))] for i,r in enumerate(rows)]
        self.reset = []
        if prefix:
            for i,left in enumerate(rows):
                for j,right in enumerate(rows[:i]):
                    for t,(a,b) in enumerate(zip(left,right)):
                        if a!=b:
                            break
                        self.reset.append(((i,t+first),(j,t+first)))

    def solve(self,pairs,d,mode):
        sets = Partition(self.pts)
        for a,b in self.reset:
            sets.combine(a,b)
        for a,b in pairs:
            sets.combine(a,b)
        niter = new = 0
        while True:
            niter += 1
            color = sets.labels()
            current = {}
            groups = {}
            eqs = [(u,0,0) for u in range(1,self.n)] if mode=='C' else []
            for row in self.rows:
                # Explicit pad slots. No trie or event quotient.
                words = [None]*d+[color[a] for a in row]
                for t,a in enumerate(row):
                    h = tuple(words[t:t+d])
                    groups.setdefault(h,[]).append(a)
                    key = (h,color[a])
                    if key in current:
                        b = current[key]
                        eqs.append((t,self.tt[b],self.yy[a]-self.yy[b]))
                    current[key] = a
            reduced = [eliminate(eqs,p) for p in self.ps]
            bad = [p for p,mat in zip(self.ps,reduced) if mat is None]
            if bad:
                return bad,niter,new,None
            vectors = [forms(mat,self.n,p) for mat,p in zip(reduced,self.ps)]
            delta = 0
            for block in groups.values():
                if len(block) < 2:
                    continue
                names = {}
                for a in block:
                    sig = tuple((basis,(self.yy[a]-v)%p)
                                for vec,p in zip(vectors,self.ps)
                                for basis,v in (vec[self.tt[a]],))
                    if sig in names:
                        delta += sets.combine(names[sig],a)
                    names[sig] = a
            new += delta
            if not delta:
                return [],niter,new,len(reduced[0]) if mode=='T' else 0
