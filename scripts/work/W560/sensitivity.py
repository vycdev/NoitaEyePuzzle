"""Directed-window compatibility by locality masks. A question mark drops one cell."""
import itertools as it
import json
import time
from collections import Counter
from functools import lru_cache
from screen import OUT, WORDS, forms, data, menu, planted
from free import bits


def variants(ws):
    yield 'intact',ws
    for i,w in enumerate(ws):
        for j,c in enumerate(w):
            yield f'{w}[{j}]', ws[:i]+(w[:j]+'?'+w[j+1:],)+ws[i+1:]


def project(w,x):
    return [(u,c) for u,c in zip(w,x) if u!='?']


def valid(w,x):
    return all((a==b)==(c==d) for (a,c),(b,d) in it.combinations(project(w,x),2))


class Join:
    def __init__(self,b):
        self.b = b

    @lru_cache(None)
    def domain(self,w):
        rows = []
        masks = {}
        for p,a in enumerate(self.b):
            for s in range(1,len(a)-len(w)+1):
                for sign in '+-':
                    x = a[s:s+len(w)]
                    if sign=='-':
                        x = x[::-1]
                    if not valid(w,x):
                        continue
                    flag = 1<<len(rows)
                    rows.append((p,s,sign,x))
                    for key in [(p,)]+project(w,x)+[(u,None) for u,c in project(w,x)]+[(None,c) for u,c in project(w,x)]:
                        masks[key] = masks.get(key,0)|flag
        return rows,masks

    def restrict(self,v,m,w,row):
        table = self.domain(v)[1]
        m &= ~table.get((row[0],),0)
        for u,c in project(w,row[3]):
            # If u is present, force c. Otherwise c is forbidden.
            if u in v:
                m &= table.get((u,c),0)
            else:
                m &= ~table.get((None,c),0)
        return m

    def search(self,ws,fixed=None,initial=None):
        rows = [self.domain(w)[0] for w in ws]
        masks = initial or [(1<<len(r))-1 for r in rows]
        if fixed:
            for j,t in enumerate(fixed):
                masks[j] = sum(1<<k for k,r in enumerate(rows[j]) if r[:3]==t)
        selected = [None]*6
        def visit(remaining,ms):
            if not remaining:
                yield tuple(selected)
                return
            j = min(remaining,key=lambda i:bin(ms[i]).count('1'))
            rest = [i for i in remaining if i!=j]
            for k in bits(ms[j]):
                row = rows[j][k]
                new = ms.copy()
                for i in rest:
                    new[i] = self.restrict(ws[i],ms[i],ws[j],row)
                    if not new[i]:
                        break
                else:
                    selected[j] = row
                    yield from visit(rest,new)
        yield from visit(list(range(6)),masks)


def validate():
    for b,g,bad in planted(list(menu())):
        ps,_,_,ws,ss = g
        fixed = list(zip(ps,ss,'++++++'))
        j = Join(b)
        assert bool(list(j.search(ws,fixed)))== (not bad)
        assert len(list(j.search(ws[:-1]+('HOM?',),fixed)))==1
        Join.domain.cache_clear()


def run():
    start = time.monotonic()
    validate()
    join = Join(data())
    results = {}
    for orig in forms(WORDS):
        table = {}
        for key,ws in variants(orig):
            counts = Counter()
            witnesses = {}
            for rows in join.search(ws):
                assert len(set(r[0] for r in rows))==6
                assert valid(''.join(ws),sum((r[3] for r in rows),()))
                signs = ''.join(r[2] for r in rows)
                counts[signs]+=1
                witnesses.setdefault('forward' if signs=='++++++' else 'other',
                                     [r[:3] for r in rows])
            table[key] = dict(counts=counts,witnesses=witnesses)
            print(orig[4],key,sum(counts.values()),counts['++++++'],flush=True)
        results[orig[4]] = table
    results['elapsed'] = time.monotonic()-start
    print(results['elapsed'])
    (OUT/'sensitivity.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':
    run()
