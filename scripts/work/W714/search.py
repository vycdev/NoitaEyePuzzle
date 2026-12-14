"""Prefix index, inverse-position state and exact joint consistency on supplied text."""
from bisect import bisect_left
from collections import Counter


def pattern(seq):
    code = {}
    return bytes(code.setdefault(x,len(code)) for x in seq)


class Index:
    """The sorted string interval for a prefix acts as a trie node."""
    def __init__(self, source, starts, depth=24):
        self.text = source
        self.depth = depth
        self.rows = sorted((pattern(source[i:i+depth]),i) for i in starts)
        self.keys = [p for p,_ in self.rows]
        self.cache = {}

    def child(self,prefix,lo,hi):
        if prefix not in self.cache:
            i = bisect_left(self.keys,prefix,lo,hi)
            j = bisect_left(self.keys,prefix+b'\xff',i,hi)
            self.cache[prefix] = (i,j)
        return self.cache[prefix]


class Cap(Exception):
    pass


class Budget:
    def __init__(self,visits=50_000_000,joins=2_000_000):
        self.vmax,self.jmax = visits,joins
        self.visits = self.joins = 0

    def visit(self):
        if self.visits >= self.vmax:
            raise Cap('visits')
        self.visits += 1

    def join(self):
        if self.joins >= self.jmax:
            raise Cap('joins')
        self.joins += 1


class Position:
    """Translate positions by the inverse of a gather after swapping the two cards."""
    def __init__(self,cell,budget,free=False):
        self.free = free
        self.budget = budget
        self.start = bytes(cell.deck.index(i) for i in range(len(cell.deck)))
        self.top = cell.deck[0]
        self.dest = [bytes(row.index(i) for i in range(len(row))).ljust(256,b'\0')
                     for row in cell.q]

    def advance(self,pos,top,c,r,a):
        self.budget.visit()
        out = bytearray(pos.translate(self.dest[a]))
        out[c] = 0
        out[top] = self.dest[a][r]
        return bytes(out)

    def local(self,index,wire,n):
        assert n<=index.depth
        slots = {}
        hits = []
        paths = [0]*(n+1)
        mass = [0]*(n+1)
        fail = Counter()
        before = self.budget.visits

        def walk(prefix,lo,hi,pos,top):
            t = len(prefix)
            paths[t] += 1
            mass[t] += hi-lo
            if t==n:
                for k in range(lo,hi):
                    offset = index.rows[k][1]
                    names = list(dict.fromkeys(index.text[offset:offset+n]))
                    assert len(names)==len(slots)
                    hits.append((offset,{names[j]:(r,0 if self.free else a) for r,(j,a) in slots.items()},pos))
                return
            c = wire[t]
            r = pos[c]
            if not r:
                fail['zero'] += 1
                return
            old = r in slots
            j = slots[r][0] if old else len(slots)
            new = prefix + bytes([j])
            left,right = index.child(new,lo,hi)
            if left==right:
                fail['missing_repeat' if old else 'missing_new'] += 1
                return
            for a in ((slots[r][1],) if old and not self.free else (0,1)):
                slots[r] = j,a
                walk(new,left,right,self.advance(pos,top,c,r,a),c)
            if not old:
                del slots[r]

        walk(b'',0,len(index.rows),self.start,self.top)
        last = max(i for i,v in enumerate(paths) if v)
        return hits,dict(paths=paths, offset_paths=mass,last=last,
                         starts=len({h[0] for h in hits}),hits=len(hits),
                         visits=self.budget.visits-before, fail=fail)

    def extend(self,wire,text,offset,start,n,pos,key):
        """One fixed substring. Continue, preserving all constraints from both sides."""
        if start==n:
            yield key,pos
            return
        c = wire[start]
        top = self.top if start==0 else wire[start-1]
        r = pos[c]
        letter = text[offset+start]
        if not r:
            return
        if letter in key:
            other,a = key[letter]
            if r==other:
                for bit in ((0,1) if self.free else (a,)):
                    yield from self.extend(wire,text,offset,start+1,n,
                                           self.advance(pos,top,c,r,bit),key)
        elif all(s!=r for s,_ in key.values()):
            for a in (0,1):
                nxt = key.copy()
                nxt[letter] = r,0 if self.free else a
                yield from self.extend(wire,text,offset,start+1,n,
                                       self.advance(pos,top,c,r,a),nxt)


def combine(x,y):
    if any(v!=y.get(k,v) for k,v in x.items()):
        return None,'binding'
    both = {**x,**y}
    if len(set(r for r,a in both.values()))!=len(both):
        return None,'collision'
    return both,'ok'


def test(cell,index,wires,tiers=((24,20),(40,40),(64,64)),budget=None):
    budget = budget or Budget()
    machine = Position(cell,budget)
    left,right = wires
    a,b = tiers[0]
    stats = dict(local=[], cap=None)
    pairs = [set() for _ in tiers]
    counts = [0]*len(tiers)
    reasons = Counter()

    def extend(i,j,key,x,y,tier):
        counts[tier] += 1
        pairs[tier].add((i,j))
        if tier+1==len(tiers):
            return
        h,k = tiers[tier]
        u,v = tiers[tier+1]
        for extra,p in machine.extend(left,index.text,i,h,u,x,key):
            for more,q in machine.extend(right,index.text,j,k,v,y,extra):
                budget.join()
                extend(i,j,more,p,q,tier+1)
    try:
        xs,res = machine.local(index,left,a)
        stats['local'].append(res)
        ys,res = machine.local(index,right,b)
        stats['local'].append(res)
        for i,kx,x in xs:
            for j,ky,y in ys:
                budget.join()
                key,why = combine(kx,ky)
                reasons[why] += 1
                if key is not None:
                    extend(i,j,key,x,y,0)
    except Cap as e:
        stats['cap'] = str(e)
    stats.update(visits=budget.visits, joins=budget.joins, reasons=reasons,
                 path_pairs=counts, pairs=list(map(len,pairs)),
                 score=max([0]+[min(tiers[t]) for t,p in enumerate(pairs) if p]))
    return stats
