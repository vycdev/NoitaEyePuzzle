"""Sharp longest common substring bound on single path exchanges."""
import time
from functools import lru_cache
from draws import *
from exchange import blocks,arcs


class Automaton:
    def __init__(self,body):
        self.edges = edges = [{}]
        self.parent = parent = [-1]
        self.length = length = [0]
        last = 0
        for x in body:
            p = last
            last = len(edges)
            length.append(length[p]+1)
            parent.append(0)
            edges.append({})
            while p>=0 and x not in edges[p]:
                edges[p][x] = last
                p = parent[p]
            if p<0:
                continue
            q = edges[p][x]
            if length[p]+1==length[q]:
                parent[last] = q
                continue
            clone = len(edges)
            edges.append(edges[q].copy())
            parent.append(parent[q])
            length.append(length[p]+1)
            parent[last] = parent[q] = clone
            while p>=0 and edges[p].get(x)==q:
                edges[p][x] = clone
                p = parent[p]

    def match(self,body):
        p = n = best = 0
        for x in body:
            while p and x not in self.edges[p]:
                p = self.parent[p]
                n = self.length[p]
            if x in self.edges[p]:
                p = self.edges[p][x]
                n += 1
                if n>best:
                    best = n
        return best


def maxima(b,p):
    options = set(map(tuple,blocks(b)))
    assert options==set(map(tuple,arcs(b)))
    eligible = sorted(x for x in options if 4*hamming([b],[x])>=len(b)-26)
    automaton = Automaton(p[1:])
    text = bytes(p[1:])

    @lru_cache(None)
    def fragments(n):
        return {text[i:i+n] for i in range(len(text)-n+1)}

    def independent(y):
        lo,hi = 0,len(text)+1
        while hi-lo>1:
            mid = (lo+hi)//2
            allowed = fragments(mid)
            if any(y[i:i+mid] in allowed for i in range(len(y)-mid+1)):
                lo = mid
            else:
                hi = mid
        return lo

    best = [[-1,None] for s in running.ORDERS]
    for wire in eligible:
        vals = running.ranks([wire])[0]
        for s in running.ORDERS:
            decoded = running.restore(vals,wire,s)
            y = audit.invert([wire],(s,0))[0][1:]
            assert decoded==y
            value = automaton.match(decoded)
            assert independent(bytes(y))==value
            if value>best[s-1][0]:
                best[s-1] = [value,wire]
    return best


def measure(c,tables,replay):
    rows = [maxima(b,p) for b,p in zip(c['wire'],c['plain'])]
    maxima_by_step = [[m[0] for m in r] for r in zip(*rows)]
    third = [sorted(v)[-3] for v in maxima_by_step]
    def pick(steps):
        s = max(steps,key=lambda x:third[x-1])
        wire = [list(r[s-1][1]) for r in rows]
        dist = samples.check_null(c['wire'],wire)
        key = s,c['key'][1]
        text = audit.invert(wire,key)
        assert emit(text,key)==wire==audit.forward(text,key)
        for n,b,p in zip(maxima_by_step[s-1],text,c['plain']):
            assert any(bytes(b[i:i+n]) in bytes(p[1:]) for i in range(1,len(b)-n+1))
        return dict(s=s,third=third[s-1],distance=dist,wire=wire)
    win = pick(running.ORDERS)
    wrong = pick(s for s in running.ORDERS if s!=c['key'][0])
    if win['third']>=32:
        win['result'] = running.solve(win['wire'],tables)
        audit.verify(win['wire'],win['result'],replay)
    return dict(maxima=maxima_by_step,winner=win,wrong=wrong)


if __name__=='__main__':
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    report = []
    for c in generate(books,'development',False):
        report.append(measure(c,tables,replay))
        print(c['key'],report[-1]['winner']['third'],round(time.process_time()-start,1),flush=True)
    write(OUT/'passages.json',dict(cpu=time.process_time()-start,cases=report))
