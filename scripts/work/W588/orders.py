"""Finite permutation proof for the quoted word multisets."""
from crib import *
from math import factorial
from functools import lru_cache


def cuts(mask):
    ends = [0]+[k for k in range(1,4) if mask & (1<<(k-1))]+[4]
    chunks = ['EYES'[i:j] for i,j in zip(ends,ends[1:])]
    return chunks,''.join(x if len(x)==1 else str(i) for i,x in enumerate(chunks))


def count_orders(ws):
    z = factorial(len(ws))
    for k in Counter(ws).values():
        z //= factorial(k)
    return z


def find(x,ws):
    # Grow a candidate order word by word, enforcing both directions.
    def visit(rest,offset,last,d,e,used):
        if not rest:
            yield used
        for w in sorted(set(rest)):
            u,v = d.copy(),e.copy()
            prev = last
            for j,c in enumerate(w,offset):
                k = c.lower() if c==prev else c
                g = x[j]
                if u.setdefault(k,g)!=g or v.setdefault(g,k)!=k:
                    break
                prev = k
            else:
                r = list(rest)
                r.remove(w)
                yield from visit(r,offset+len(w),prev,u,v,used+(w,))
    yield from visit(ws,0,None,{},{},())


def ceiling(ws):
    # An extra symbol can only come from a double inside or between words.
    letters = set(''.join(ws))
    extra = {a for w in ws for a,b in zip(w,w[1:]) if a==b}
    extra.update(x[-1] for i,x in enumerate(ws) for j,y in enumerate(ws)
                 if i!=j and x[-1]==y[0])
    return len(letters)+len(extra)


def reverse(x,ws):
    # Suffix DFS. Resolve flags exactly for all runs except the first,
    # whose starting parity may still depend on the missing prefix.
    def grow(rem,suffix):
        if not rem:
            yield suffix
        for w in sorted(set(rem)):
            new = (w,)+suffix
            full = tokens(new,False)
            skip = 0
            if len(rem)>1:
                raw = ''.join(new)
                skip = len(raw)-len(raw.lstrip(raw[0]))
            k = len(full)-skip
            if same(full[skip:],x[len(x)-k:]):
                left = list(rem)
                left.remove(w)
                yield from grow(left,new)
    yield from grow(ws,())


def test(ws,t):
    y = code(t)
    assert legal(y)
    assert tuple(ws) in set(find(y,ws))==set(reverse(y,ws))
    p = next(i for i,c in enumerate(t) if c in t[:i])
    z = y[:p]+bytes([81])+y[p+1:]
    assert legal(z)
    assert tuple(ws) not in set(find(z,ws))
    assert set(find(z,ws))==set(reverse(z,ws))


def main():
    start = perf_counter()
    rows,_ = data()
    result = []
    for m in range(8):
        seg,spelling = cuts(m)
        row = dict(mask=m,cuts=seg,quotes=[])
        found = []
        for v in WORDS:
            ws = [spelling if x=='EYES' else x for x in v]
            t = tokens(ws,False)
            test(ws,t)
            limit = ceiling(ws)
            n = len(t)
            fewest = 83
            todo = scanned = 0
            hits = []
            for i,y in enumerate(rows):
                for s in range(len(y)-n+1):
                    x = y[s:s+n]
                    a = set(find(x,ws))
                    distinct = len(set(x))
                    fewest = min(fewest,distinct)
                    scanned += 1
                    if distinct<=limit:
                        todo += 1
                        assert a==set(reverse(x,ws))
                    else:
                        assert not a
                    for order in sorted(a):
                        assert same(tokens(order,False),x)
                        hits.append((i,s,order))
            found.append(hits)
            row['quotes'].append(dict(n=n,orders=count_orders(ws),max_possible=limit,
                                     min_observed=fewest,windows=scanned,reverse=todo,hits=hits))
        for name,pairs in [('pair',PAIRS),('join',JOINS)]:
            k = 0
            for (i,s,wa),(j,t,wb) in product(*found):
                a,b = tokens(wa,False),tokens(wb,False)
                if (i,j) in pairs and (name=='pair' or (s+len(a)==SIZES[i] and t==0)):
                    x = rows[i][s:s+len(a)]+rows[j][t:t+len(b)]
                    assert same(a+b,x)==(code(a+b)==code(x))
                    k += same(a+b,x)
            row[name] = k
        print(row,flush=True)
        result.append(row)
    (OUT/'orders.json').write_text(json.dumps(dict(rows=result,seconds=perf_counter()-start),indent=2)+'\n')


if __name__=='__main__':
    main()
