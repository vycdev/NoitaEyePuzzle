from subsets import *

def maximal(g):
    universe=sum(1<<v for v in g)
    adj={v:universe^g[v]^(1<<v) for v in g}
    def visit(s,p,x):
        if not (p|x):
            yield s
            return
        pivot=max(bits(p|x),key=lambda v:size(p&adj[v]))
        for v in bits(p&~adj[pivot]):
            yield from visit(s+[v],p&adj[v],x&adj[v])
            p^=1<<v
            x|=1<<v
    return list(visit([],universe,0))
