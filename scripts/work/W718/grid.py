"""Denominator-64 arithmetic hold tests via chronological first completions."""
from collections import Counter
from fractions import Fraction as F

from math import gcd

from affine import GROUPS, FULL, extract, sizes
from base import A, P, S, Budget, save, LIMIT
from audit import SIZES


def conditions(k):
    return dict(GROUPS,ascending0=1<<(82*83+k-1),ascending1=1<<(82*83+k),
                descending0=1<<83,descending1=1<<84)


def lines(d,i,j):
    out = ['all']
    if not i:
        out.append('a0')
    if not j:
        out.append('b0')
    if i+j==d:
        out.append('outer')
    if 2*j==d:
        out.append('half')
    if 2*j==d-i:
        out.append('centred')
    return out


def bitsets(phase):
    # Shift schedules in the u coordinate by v at each earlier row.
    table = []
    for h in range(83):
        pairs = [(v,h+phase[v]) for v in range(83)]
        table.append(sum(1<<(83*v+(u%83)) for v,u in pairs))
    return table


def layer_options(labels,e):
    t = labels[e]
    seen = 1<<t
    count = 1
    group = []
    for f in range(e+1,e+LIMIT+1):
        if count==81:
            group.append((f, ((1<<83)-1)^seen))
        elif count==82:
            group.append((f,seen^(1<<t)))
        elif count>82:
            break
        j = labels[f]
        if j==t:
            break
        if not (seen>>j)&1:
            count += 1
            seen |= 1<<j
    else:
        raise TimeoutError('row cap')
    return group


class Grid:
    def __init__(self):
        self.xs = [S]
        self.inv = pow(A,-1,P)
        self.bits = [bitsets([-j*v for v in range(83)]) for j in range(82)]
        self.depths = Counter()
        self.best = {}
        self.union = {k:0 for k in SIZES}
        self.tallies = Counter()
        self.sampled = Counter()

    def evaluate(self,d,i,j):
        kinds = lines(d,i,j)
        self.sampled.update(kinds)
        labels = []
        mult,off,den = (82*d+i),j*P,d*P
        def extend(limit):
            while len(self.xs)<=limit:
                self.xs.append(self.xs[-1]*self.inv%P)
            for x in self.xs[len(labels):limit+1]:
                labels.append((x*mult+off)//den)

        # Early failure when the terminal bin is repeated too soon.
        t = (S*mult+off)//den
        if len(self.xs)<81:
            extend(80)
        for r in range(1,81):
            if (self.xs[r]*mult+off)//den == t:
                self.depths[0] += 1
                return
        prev = {0:FULL}
        depth = 0
        for k,table in enumerate(self.bits,1):
            # One scan per distinct prior endpoint. Convert actual choices
            # to schedule masks, OR only at (point,depth,offset) equivalence.
            nxt = {}
            bound = max(prev)+LIMIT
            if len(labels)<=bound:
                extend(bound)
            for e,m in prev.items():
                for f,choices in layer_options(labels,e):
                    small = choices if bin(choices).count('1')==2 else ((1<<83)-1)^choices
                    h1,h2 = (small&-small).bit_length()-1,small.bit_length()-1
                    z = table[h1]|table[h2]
                    eligible = m & (z if small==choices else ~z)
                    if eligible:
                        nxt[f] = nxt.get(f,0) | eligible
            if not nxt:
                break
            depth = k
            if k in SIZES:
                all_hits = 0
                for m in nxt.values():
                    all_hits |= m
                self.union[k] |= all_hits
                for label in kinds:
                    self.tallies[label,k] += 1
                for group,allowed in conditions(k).items():
                    sl = allowed & all_hits
                    if sl:
                        for label in kinds:
                            key = (label,k,group)
                            if key not in self.best:
                                bit = sl&-sl
                                cut = next(f for f,mask in sorted(nxt.items()) if mask&bit)
                                idx = bit.bit_length()-1
                                self.best[key] = (d,i,j,cut,idx)
                                if label=='all':
                                    print('found',k,group,d,i,j,cut,divmod(idx,83),flush=True)
            prev = nxt
        self.depths[depth] += 1

    def witnesses(self):
        cache = {}
        found = []
        for (line,k,group),(d,i,j,cut,idx) in self.best.items():
            key = (k,d,i,j,cut,idx)
            if key not in cache:
                w = extract(S,83,(F(i,d),F(j,d)),k,cut,idx)
                cache[key] = dict(u=w['u'],v=w['v'],check=w['check'])
            found.append(dict(line=line,k=k,group=group,d=d,i=i,j=j,**cache[key]))
        return found


def run():
    b = Budget()
    grid = Grid()
    for d in range(1,65):
        for i in range(d+1):
            for j in range(d-i+1):
                if gcd(d,i,j)==1:
                    grid.evaluate(d,i,j)
                    b.check()
        if d%8==0:
            print(d,grid.sampled,b.report(),flush=True)
    save('grid',dict(points=grid.sampled,depths=grid.depths,
         qualifying={'%s:%d'%key:v for key,v in grid.tallies.items()},
         union={k:sizes(mask) for k,mask in grid.union.items()},
         schedules={k:hex(mask) for k,mask in grid.union.items()},
         examples=grid.witnesses(),resources=b.report()))
    print(grid.depths,b.report())


if __name__ == '__main__':
    run()
