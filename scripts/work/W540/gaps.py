"""Disjoint word placements as a multipartite clique problem."""
import json
import time
from collections import Counter
from itertools import product,combinations
from .screen import OUT
from .replay import source, tokens, physical, windows, pattern, relation, direct

WORDS = ' '.join(source()).split()
ORDER = (1,4,3,2,0)


def bits(x):
    while x:
        v = x & -x
        yield v.bit_length()-1
        x ^= v


class Domain:
    def __init__(self,j,bodies,strict,variants=None):
        self.items = []
        self.touch = {}
        self.token = {}
        self.glyph = {}
        self.pair = {}
        if variants is None:
            variants = [(k,tokens(WORDS[j],k)[0]) for k in 'LR']
        self.edges = [0]*len(variants)
        for edge,(k,s) in enumerate(variants):
            for (n,a,d),w in windows(bodies,len(s)):
                good = relation(s,w)
                assert good==direct(s,w)
                if not good[0 if strict else 1]:
                    continue
                b = 1 << len(self.items)
                self.edges[edge] |= b
                self.items.append((n,a,d,s,w,k))
                for i,(t,y) in enumerate(zip(s,w)):
                    for index,key in [(self.touch,(n,a+i)),(self.token,t),
                                      (self.glyph,y),(self.pair,(t,y))]:
                        index[key] = index.get(key,0)|b
        self.all = sum(self.edges)

    def compatible(self,item,strict):
        n,a,d,s,w,k = item
        mask = self.all
        for i,(t,y) in enumerate(zip(s,w)):
            bad = self.token.get(t,0)
            if strict:
                mask &= ~self.touch.get((n,a+i),0)
                bad |= self.glyph.get(y,0)
            mask &= ~(bad & ~self.pair.get((t,y),0))
        return mask


def ordered(items):
    n,_,d,*_ = items[0]
    if any(v[0]!=n or v[2]!=d for v in items):
        return False
    return all((b[1]-a[1])*d>0 for a,b in zip(items,items[1:]))


def verify(items,strict):
    cells = [(n,i) for n,a,d,s,w,k in items for i in range(a,a+len(w))]
    if strict and len(set(cells))<len(cells):
        return False
    s = sum((x[3] for x in items),[])
    w = sum((x[4] for x in items),[])
    return direct(s,w)[0 if strict else 1]


def solve(bodies,strict):
    ds = [Domain(j,bodies,strict) for j in range(5)]
    # Relation to every later domain by inverted index.
    adj = {(i,j):[ds[j].compatible(item,strict) for item in ds[i].items]
           for i,j in combinations(ORDER,2)}
    counts,ordered_counts = Counter(),Counter()
    def visit(todo,masks,pick,limit):
        i = todo[0]
        for x in bits(masks[i]):
            pick[i] = ds[i].items[x]
            if len(todo)==1:
                if limit:
                    assert verify([pick[j] for j in sorted(pick)],strict)
                    return True
                items = [pick[j] for j in range(5)]
                assert verify(items,strict)
                key = ''.join(v[5] for v in items)
                counts[key] += 1
                if ordered(items):
                    ordered_counts[key] += 1
            else:
                nxt = {j:masks[j]&adj[i,j][x] for j in todo[1:]}
                if all(nxt.values()) and visit(todo[1:],nxt,pick,limit):
                    return True
            del pick[i]
        return False
    def feasible(order,sides):
        return visit(order,{i:ds[i].edges[sides[i]] for i in order},{},True)
    if strict:
        visit(ORDER,{i:d.all for i,d in enumerate(ds)},{},False)
    failures = {}
    ok = []
    for sides in product(range(2),repeat=5):
        key = ''.join('LR'[i] for i in sides)
        passed = feasible(ORDER,sides)
        if strict:
            assert passed==bool(counts[key])
        if passed:
            ok.append(key)
        else:
            for size in range(1,6):
                bad = [sorted(part) for part in combinations(ORDER,size) if not feasible(part,sides)]
                if bad:
                    failures[key] = bad
                    break
    return dict(local=[[bin(mask).count('1') for mask in d.edges] for d in ds],
                feasible=ok,smallest_failures=failures,counts=counts,ordered=ordered_counts)


def controls():
    for k in 'LR':
        s = [tokens(w,k)[0] for w in WORDS]
        seq = pattern(sum(s,[]))
        items = []
        for j,t in enumerate(s):
            items.append((str(j),1,1,t,seq[:len(t)],k))
            seq = seq[len(t):]
        assert verify(items,True)
        for j,item in enumerate(items):
            n,a,d,t,w,_ = item
            ds = Domain(j,{n:[66]+w},True)
            mask = ds.all
            for other in items:
                if item!=other:
                    mask &= ds.compatible(other,True)
            assert any(ds.items[i]==item for i in bits(mask))
        items[1][4][4]=82
        assert not verify(items,False)


if __name__=='__main__':
    start = time.perf_counter()
    controls()
    out = {}
    for strict in (True,False):
        res = solve(physical()[0],strict)
        out[str(strict)] = res
        print(strict,res['local'],res['counts'],res['ordered'],len(res['feasible']),
              Counter(map(str,res['smallest_failures'].values())),flush=True)
    (OUT/'gaps.json').write_text(json.dumps(out)+'\n')
    print(time.perf_counter()-start)
