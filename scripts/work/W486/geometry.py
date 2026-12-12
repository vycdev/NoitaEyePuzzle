"""Count common end-pick sequences without producing a path."""
from collections import defaultdict
from functools import lru_cache
from itertools import product,groupby
import json
from time import monotonic

import trial as t
import audit
from facing import PUNCT
from bounds import SUPPORT

VALID = SUPPORT[1] | PUNCT


class Cap(Exception):
    pass


class Routes:
    # Nodes 0 and 1 are false and true. Preserve even equal branches to
    # maintain a common decision depth. Only the last singleton has no node.
    def __init__(self):
        self.nodes = [None,None]
        self.count = [0,1]
        self.index = {}
        self.cache = {}

    def node(self,x,y):
        if not (x or y):
            return 0
        if (x,y) not in self.index:
            if len(self.nodes)>=2_000_000:
                raise Cap
            self.index[x,y] = len(self.nodes)
            self.nodes.append((x,y))
            self.count.append(self.count[x]+self.count[y])
        return self.index[x,y]

    def combine(self,x,y,both):
        if x==y:
            return x
        if not x or not y:
            return 0 if both else x+y
        a,b = sorted((x,y))
        key = a,b,both
        if key not in self.cache:
            p,q = self.nodes[a]
            r,s = self.nodes[b]
            self.cache[key] = self.node(self.combine(p,r,both),self.combine(q,s,both))
        return self.cache[key]

    def build(self,row):
        n = len(row)
        total = 0
        for phase,fb in product(range(8),[False,True]):
            @lru_cache(None)
            def walk(l,r,prev):
                j = n-(r-l+1)
                def allowed(i):
                    return (fb and j==0) or (row[i]-prev-t.KEY[(j+phase)%8])%83 in VALID
                if l==r:
                    return int(allowed(l))
                left = walk(l+1,r,row[l] if fb else 0) if allowed(l) else 0
                right = walk(l,r-1,row[r] if fb else 0) if allowed(r) else 0
                return self.node(left,right)
            total = self.combine(total,walk(0,n-1,0),False)
            walk.cache_clear()
        return total


def diagram(rows):
    dag = Routes()
    roots = [dag.build(row) for row in rows]
    common = roots[0]
    for root in roots[1:]:
        common = dag.combine(common,root,True)
    return dag.count[common],[dag.count[x] for x in roots],len(dag.nodes)


def propagate(rows):
    n = len(rows[0])
    states = {(0,False,(65535,)*len(rows)):1}
    peak = 1

    @lru_cache(None)
    def phases(value):
        return sum(1<<p for p,k in enumerate(audit.K) if (value-k)%83 in VALID)

    def advance(mask,raw,delta,j):
        good = phases(raw)+((phases(delta) if j else 255)<<8)
        mask &= good
        # Rotate both phase bytes to the next tick.
        return ((mask<<1)&0xfefe)|((mask>>7)&0x0101)

    for j in range(n):
        after = defaultdict(int)
        for (l,was_left,masks),count in states.items():
            r = n-j+l-1
            for left in ([True,False] if l!=r else [True]):
                live = []
                for row,mask in zip(rows,masks):
                    x = row[l if left else r]
                    v = row[l-1 if was_left else r+1] if j else 0
                    bits = advance(mask,x,x-v,j)
                    if not bits:
                        break
                    live.append(bits)
                else:
                    after[l+left,left,tuple(live)] += count
                    if len(after)>500_000:
                        raise Cap
        states = after
        peak = max(peak,len(states))
    return sum(states.values()),peak


def direct(rows):
    total = 0
    for picks in product([0,-1],repeat=len(rows[0])-1):
        for row in rows:
            pool = row.copy()
            seq = [pool.pop(k) for k in picks]+pool
            if not any(all((v-t.KEY[(j+p)%8]-(seq[j-1] if fb else 0))%83 in VALID
                           for j,v in enumerate(seq) if j or not fb)
                       for p,fb in product(range(8),[False,True])):
                break
        else:
            total += 1
    return total


def main():
    before = monotonic()
    base,_ = audit.read()
    tests = 0
    for n in range(1,10):
        for m in [1,3,9]:
            rows = [[(i*41+j*37+i*j*17)%83 for i in range(n)] for j in range(m)]
            assert diagram(rows)[0]==propagate(rows)[0]==direct(rows)
            tests += 1
    for plant in list(t.plants())[:2]:
        for side,fb in product('LR',[False,True]):
            rows = [t.encode(plant[j:j+26],[26],(side,False,fb)) for j in range(0,234,26)]
            assert diagram(rows)[0]==propagate(rows)[0]>0
            tests += 1
    results = []
    for j in range(max(map(len,base))):
        seq = sorted((p[j] for p in base if j<len(p)),key=len)
        for n,g in groupby(seq,len):
            rows = list(g)
            try:
                count,individual,nodes = diagram(rows)
                assert min(individual)>0
                replay,peak = propagate(rows)
                assert count==replay
                if n<=9:
                    assert direct(rows)==count
                record = dict(index=j,length=n,panels=len(rows),count=count,individual=individual,
                              nodes=nodes,peak=peak)
            except Cap:
                record = dict(index=j,length=n,panels=len(rows),count=None)
            print(record,flush=True)
            results.append(record)
    result = dict(groups=results,checks=tests,seconds=monotonic()-before)
    print(result['seconds'])
    (t.OUT/'geometry.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__ == '__main__':
    main()
