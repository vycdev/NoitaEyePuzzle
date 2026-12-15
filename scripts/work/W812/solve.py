"""Two exact searches with supplied letters only."""
import ctypes as ct
from collections import Counter
import time
from common import GEN, W, STAGES, physical

scan = ct.CDLL(str(GEN/'columns.so')).scan
scan.restype = None
scan.argtypes = [ct.c_int, ct.c_char_p, ct.c_int, ct.POINTER(ct.c_int),
                 ct.c_char_p, ct.c_char_p, ct.c_char_p, ct.c_char_p,
                 ct.c_int, ct.c_char_p, ct.POINTER(ct.c_int)]


class Budget:
    def __init__(self, limit):
        self.start = time.process_time()
        self.limit = limit
        self.joins = 0

    def elapsed(self):
        return time.process_time()-self.start

    def check(self, new=False):
        self.joins += new
        if self.joins > 2000000 or self.elapsed() >= self.limit:
            raise TimeoutError('UNKNOWN')


def singles(c, text, offsets, y, first):
    assert len(y) >= 64 and c.A == 30 and 0 < first < 40
    A = ct.c_int * len(offsets)
    off = A(*offsets) if not isinstance(offsets, A) else offsets
    hist = (ct.c_int * 155)()
    flags = ct.create_string_buffer(len(off))
    scan(len(text), text, len(off), off, bytes(y[:64]),
         bytes(j & 255 for row in c.D for j in row),
         bytes(j for row in c.Q for j in row), bytes(c.C), first, flags, hist)
    assert sum(hist[:65]) == len(off)
    out, stages = [], []
    for k, n in enumerate((first, 40, 64)):
        bit = 2 << (2*k)
        st = [off[i] for i, v in enumerate(flags.raw) if v & bit]
        assert k == 0 or set(st) <= set(stages[-1])
        hall = {j+1: v for j,v in enumerate(hist[65+k*30:95+k*30]) if v}
        nl = sum(hist[n:65])
        assert len(st) + sum(hall.values()) == nl
        assert nl == sum(1 for v in flags.raw if v & (bit >> 1))
        out.append(dict(n=n, nonempty=nl, deficient=hall, count=len(st),
                        distinct=len({text[i:i+n] for i in st})))
        stages.append(st)
    return dict(stop=hist[:65], stages=out), stages


def match_or_prove(dom):
    """Return a matching or the deficient set left by a failed augmentation."""
    owners = {}

    def add(a):
        if a in seen:
            return False
        seen.add(a)
        for v in W.bits(dom[a]):
            if v not in owners or add(owners[v]):
                owners[v] = a
                return True
        return False

    for a in sorted(dom, key=lambda a: bin(dom[a]).count('1')):
        seen = set()
        if not add(a):
            return None, seen
    return {a:v for v,a in owners.items()}, None


def complete(n, assigned):
    rest = iter(sorted(set(range(n)) - set(assigned.values())))
    return [assigned[j] if j in assigned else next(rest) for j in range(n)]


class Test:
    def __init__(self, c, budget):
        self.c, self.n, self.budget = c, c.A, budget
        self.M, self.tab = W.masks(c), W.forward_table(c)
        self.full = (1 << c.A)-1
        self.allowed = []
        for v, m in enumerate(self.M):
            for j, r in enumerate(m):
                assert list(W.bits(r)) == self.tab[j][v]
            self.allowed.append(sum(1 << j for j,r in enumerate(m) if r & self.full))
        self.stats = Counter()

    def domain(self, x, y):
        d = {}
        for t, j in enumerate(x):
            opts = self.allowed[y[t]] if t else sum(1<<l for l,r in enumerate(self.M[y[0]]) if r)
            d[j] = d.get(j, self.full) & opts
        return d

    def prepare(self, xs, ys):
        d = {}
        for x,y in zip(xs,ys):
            for j,m in self.domain(x,y).items():
                d[j] = d.get(j,self.full) & m
        return d

    def forward_domains(self, xs, ys):
        # Independent direct enumeration on the forward row table.
        d = {}
        for x,y in zip(xs,ys):
            for t,j in enumerate(x):
                opts = {v for v in range(self.n)
                        if any(not t or r < self.n for r in self.tab[v][y[t]])}
                d[j] = d.get(j, opts) & opts
        return d

    def first(self, xs, ys):
        # Each first row fixes both column images at reset, if available.
        a,b = xs[0][0], xs[1][0]
        for row in self.c.D:
            i,j = row[ys[0][0]], row[ys[1][0]]
            if min(i,j)>=0 and (a==b)==(i==j):
                yield {a:i,b:j}

    def form(self, xs, ys, dom, resets):
        """Fix columns by smallest remaining set, then solve row differences."""
        n, full, M = self.n, self.full, self.M
        steps = {a:[] for a in dom}
        for t in range(1,min(map(len,xs))):
            a,b = xs[0][t],xs[1][t]
            equal = xs[0][t-1] == xs[1][t-1]
            for j,k,h in ((a,b,0),(b,a,1)):
                steps[j].append((k,M[ys[h][t]],M[ys[1-h][t]],equal))

        def partial():
            edges = {}
            for t in range(1,min(map(len,xs))):
                i,j = xs[0][t],xs[1][t]
                if i not in bind or j not in bind:
                    continue
                a,b = xs[0][t-1],xs[1][t-1]
                if a==b:
                    continue
                x,y = M[ys[0][t]][bind[i]]&full, M[ys[1][t]][bind[j]]&full
                if b<a:
                    a,b,x,y = b,a,y,x
                diff = 0
                for r in W.bits(x):
                    diff |= W.rotate(y,-r,n)
                edges[a,b] = edges.get((a,b),full^1) & diff
                if not edges[a,b]:
                    return False
            return W.graph(n,edges) is not None

        def extend(unused):
            self.stats['nodes'] += 1
            if self.stats['nodes'] % 512 == 0:
                self.budget.check()
            if len(bind) == len(dom):
                self.stats['difference'] += 1
                sig = complete(n, bind)
                renamed = [[sig[j] for j in x] for x in xs]
                w, why = W.join(self.c, M, renamed, ys, 'F')
                self.stats['leaf_'+why] += 1
                return (sig,w) if w else None
            _,_,a,opts = min((bin(m & unused).count('1'),-len(steps[a]),a,m & unused)
                             for a,m in dom.items() if a not in bind)
            for v in W.bits(opts):
                bind[a] = v
                for b, left, right, eq in steps[a]:
                    if b in bind:
                        p,q = left[v]&full, right[bind[b]]&full
                        if (not p&q if eq else p==q and not p&(p-1)):
                            break
                else:
                    if len(bind)<len(dom) and not partial():
                        del bind[a]
                        continue
                    w = extend(unused ^ (1<<v))
                    if w:
                        return w
                del bind[a]
            return None

        seen = set()
        for reset in resets:
            key = tuple(sorted(reset.items()))
            if key in seen:
                continue
            seen.add(key)
            bind = {}
            orig = dom
            dom = dom.copy()
            for a,v in reset.items():
                dom[a] &= 1<<v
            if all(dom.values()):
                w = extend(full)
                if w:
                    return w
            dom = orig
        return None

    def replay(self, xs, ys, domains):
        """Enumerate columns without reset indexing, then explicit common digits."""
        n = self.n
        order = sorted(domains, key=lambda a: (len(domains[a]) / sum(x.count(a) for x in xs), a))
        assigned = {}
        occur = [[] for _ in range(n)]
        for t in range(min(map(len,xs))):
            j,h = xs[0][t],xs[1][t]
            for a in {j,h}:
                occur[a].append((t,j,h))

        def valid(a):
            for t,j,h in occur[a]:
                if j not in assigned or h not in assigned:
                    continue
                prev_same = t==0 or xs[0][t-1] == xs[1][t-1]
                if not any((r==s) == prev_same and (not t or max(r,s)<n)
                           for r in self.tab[assigned[j]][ys[0][t]]
                           for s in self.tab[assigned[h]][ys[1][t]]):
                    return False
            return True

        def compatible():
            # Check only clocks with both columns fixed so far. Assign
            # explicit digits, translating once in the entire problem.
            events = []
            for t in range(1,min(map(len,xs))):
                a,b = xs[0][t-1],xs[1][t-1]
                j,h = xs[0][t],xs[1][t]
                if a!=b and j in assigned and h in assigned:
                    ways = [(r,s) for r in self.tab[assigned[j]][ys[0][t]] if r<n
                            for s in self.tab[assigned[h]][ys[1][t]] if s<n and r!=s]
                    events.append((a,b,ways))
            p = {}
            def visit(left):
                if not left:
                    return True
                idx = min(range(len(left)),key=lambda i:
                          ((left[i][0] not in p)+(left[i][1] not in p),len(left[i][2])))
                a,b,ways = left[idx]
                more = left[:idx]+left[idx+1:]
                for r,s in ways:
                    if a in p:
                        digits = [(r-p[a])%n]
                    elif b in p:
                        digits = [(s-p[b])%n]
                    else:
                        digits = range(n) if p else [0]
                    for digit in digits:
                        u,v = (r-digit)%n,(s-digit)%n
                        if (p[a]!=u if a in p else u in p.values()):
                            continue
                        if (p[b]!=v if b in p else v in p.values()):
                            continue
                        fresh = [x for x in (a,b) if x not in p]
                        p[a],p[b] = u,v
                        if visit(more):
                            return True
                        for x in fresh:
                            del p[x]
                return False
            return visit(events)

        def walk(i):
            self.stats['replay_nodes'] += 1
            if self.stats['replay_nodes'] % 512 == 0:
                self.budget.check()
            if i==len(order):
                self.stats['explicit'] += 1
                sig = complete(n, assigned)
                renamed = [[sig[j] for j in x] for x in xs]
                z = W.forward(self.c, self.tab, renamed, ys, 'F')
                return (sig,z) if z else None
            a = order[i]
            for v in sorted(domains[a], reverse=True):
                if v not in assigned.values():
                    assigned[a] = v
                    if valid(a) and (i+1==len(order) or compatible()):
                        w = walk(i+1)
                        if w:
                            return w
                    del assigned[a]
            return None
        return walk(0)

    def decide(self, xs, ys, wires=None, cached=None):
        self.budget.check(True)
        assert len(xs) == len(ys) == 2 and list(map(len,xs)) == list(map(len,ys))
        d = self.prepare(xs,ys) if cached is None else cached[0].copy()
        if cached is not None:
            for a, m in cached[1].items():
                d[a] = d.get(a,self.full) & m
        reset = list(self.first(xs,ys))
        if not reset:
            assert not any(all(v in (q[h] for h in self.c.C) for v in (ys[0][0],ys[1][0]))
                           and (ys[0][0] == ys[1][0]) == (xs[0][0] == xs[1][0]) for q in self.c.Q)
            return 'reset'
        if not all(d.values()):
            a = next(a for a in d if not d[a])
            assert all(any(a==j and not any(t==0 or r<self.n for r in self.tab[col][y[t]])
                           for x,y in zip(xs,ys) for t,j in enumerate(x)) for col in range(self.n))
            return 'empty'
        rep = self.forward_domains(xs,ys)
        assert {a:set(W.bits(m)) for a,m in d.items()} == rep
        match, deficient = match_or_prove(d)
        if not match:
            assert len(set.union(*(rep[j] for j in deficient))) < len(deficient)
            self.stats['hall_'+str(len(deficient))] += 1
            return 'hall'
        assert len(set(match.values())) == len(d) and all(v in rep[a] for a,v in match.items())
        w = self.form(xs,ys,d,reset)
        z = self.replay(xs,ys,rep)
        assert bool(w)==bool(z)
        if w:
            for v in (w,z):
                physical(self.c, xs, ys, wires, v)
            return 'ok'
        return 'clock'
