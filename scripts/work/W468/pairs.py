"""Verify necessary rank cuts only. No selection of a translation schedule."""
from itertools import product
from functools import lru_cache
import json
from time import perf_counter
from bounds import ORDERS, PAIRS, layout, support
from trial import CHART, KEYS, OUT, DIGITS, TEXTS, panels, route


@lru_cache(None)
def options(seq):
    return [tuple(tuple(DIGITS[(v-t)%125][d] for d in order) for v in seq)
            for order in ORDERS for t in range(125)]


def initial(blocks,h):
    n = len(blocks[0])
    table = [options(col) for col in zip(*blocks)]
    domains = []
    for j,opts in enumerate(table):
        visible = [r for r in range(3) if (3*j+r)//n==h]
        if not visible:
            domains.append(set(range(750)))
            continue
        legal = {i for i,opt in enumerate(opts) if all(row[d]<4 for row in opt for d in visible)}
        if not legal:
            return None
        domains.append(legal)
    return table,domains


def deficit(table,domains,h,m):
    n = len(table)
    margins = []
    for b in range(len(table[0][0])):
        diff = 0
        for j,opts in enumerate(table):
            hs = [r for r in range(3) if (3*j+r)//n==h]
            ms = [r for r in range(3) if (3*j+r)//n==m]
            diff += min(sum(opts[i][b][r]==3 for r in hs)-sum(opts[i][b][r]<=1 for r in ms)
                        for i in domains[j])
        margins.append(diff)
    return max(margins)


def aligned(table,domains,h,m):
    n = len(table)
    links = {}
    for c in range(n):
        j,r = divmod(n*h+c,3)
        k,s = divmod(n*m+c,3)
        links.setdefault((j,k),[]).append((r,s))
    # Each bit means a forbidden half of a conjunction at a (column,block).
    masks = {}
    for (j,k),coords in links.items():
        masks[j,k] = (
            [sum((row[r]==3)<<(b*3+a) for b,row in enumerate(opt) for a,(r,s) in enumerate(coords))
             for opt in table[j]],
            [sum((row[s]>1)<<(b*3+a) for b,row in enumerate(opt) for a,(r,s) in enumerate(coords))
             for opt in table[k]])
    current = [set(d) for d in domains]
    trace = []
    while True:
        old = len(trace)
        for (j,k),(left,right) in masks.items():
            for u,v,x,y in [(j,k,left,right),(k,j,right,left)]:
                other = {y[i] for i in current[v]}
                cut = {i for i in current[u] if (x[i]&y[i] if u==v else all(x[i]&z for z in other))}
                if cut:
                    current[u] -= cut
                    trace.append((j,k,u,cut))
                if not current[u]:
                    return True,trace
        if old==len(trace):
            return False,trace


def replay(blocks,h,m,trace):
    # Rebuild digits from string-free arithmetic, never using the forward tables.
    n = len(blocks[0])
    def read(j,i,r):
        place = ORDERS[i//125][r]
        return tuple(((row[j]-i%125)%125)//(25,5,1)[place]%5 for row in blocks)
    data = [[tuple(read(j,i,r) for r in range(3)) for i in range(750)] for j in range(n)]
    live = [{i for i,x in enumerate(opts) if all(max(x[r])<4 for r in range(3) if (3*j+r)//n==h)}
            for j,opts in enumerate(data)]
    assert all(live)
    for j,k,u,cut in trace:
        v = j+k-u
        assert cut <= live[u]
        points = [(a%3,b%3) for a,b in zip(range(n*h,n*h+n),range(n*m,n*m+n)) if a//3==j and b//3==k]
        def ok(x,y):
            return all(5*a+b<=16 for r,s in points for a,b in zip(x[r],y[s]))
        right = {data[v][i] for i in live[v]}
        for x in {data[u][i] for i in cut}:
            assert not any(ok(x,y) if u==j else ok(y,x) for y in ([x] if u==v else right))
        live[u] -= cut
    return not all(live)


def main():
    start = perf_counter()
    rows,sizes = panels()
    earlier = json.loads((OUT/'bounds.json').read_text())['cases']
    result = {}
    ncontrols = 0
    for label,base in earlier.items():
        k,scope,subset = label.split()
        packet = layout(rows,sizes,k,scope,subset=='late')
        widths = len(KEYS[k])
        chart = {mode+''.join(map(str,order)):support(packet,k,mode,order,True)
                 for mode in ['o+','o-','s+','s-','o0'] for order in ORDERS}
        gaps = []
        if subset=='all':
            for h in range(3):
                count = 0
                for a,b in PAIRS:
                    blocks = [x for x in packet[a]+packet[b] if len(x)==widths]
                    initial_state = initial(blocks,h)
                    if initial_state is None:
                        count += 1
                        continue
                    for m in set(range(3))-{h}:
                        margin = deficit(*initial_state,h,m)
                        excluded,trace = aligned(*initial_state,h,m)
                        assert replay(blocks,h,m,trace)==excluded
                        gaps.append([a,b,h,m,margin,excluded,len(trace)])
                assert count==base['translation'][f'125/{h}']['by_size'][1]
                options.cache_clear()
            for order in ORDERS:
                tag = ''.join(map(str,order))
                plain = [CHART.index(c) for c in ''.join(TEXTS)]
                blocks = [route(plain[j:j+widths],(k,scope,tag,'ST'),False)
                          for j in range(0,8*widths,widths)]
                h,m = order.index(0),order.index(1)
                init = initial(blocks,h)
                assert init and deficit(*init,h,m)<=0 and not aligned(*init,h,m)[0]
                options.cache_clear()
                ncontrols += 1
        print(label,min(x[0] for x in chart.values()),min(x[1] for x in chart.values()),gaps,flush=True)
        result[label] = dict(triples=chart,gaps=gaps)
    seconds = perf_counter()-start
    (OUT/'pairs.json').write_text(json.dumps(dict(seconds=seconds,controls=ncontrols,cases=result))+'\n')
    print(seconds,ncontrols)


if __name__=='__main__':
    main()
