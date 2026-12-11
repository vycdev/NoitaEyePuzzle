"""Find shortest negative walks via two-sheet cover, greedily pack disjoint certificates."""
from replay import *


def shortest(edges):
    adj = defaultdict(list)
    for k,(a,b,d) in edges.items():
        adj[a].append((b,k,d))
        adj[b].append((a,k,d))
    best = None
    for v in sorted(adj):
        queue = [(v,0,[])]
        seen = {(v,0)}
        for a,x,path in queue:
            if best and len(path)+1>=len(best):
                break
            for b,k,d in adj[a]:
                if (b,x^d) in seen:
                    continue
                seen.add((b,x^d))
                nxt = path+[(a,b,k)]
                if b==v:
                    best = nxt
                    break
                queue.append((b,x^d,nxt))
    return best


def pack(arm,unit):
    graph = edges_for(glyph,arm)
    result = []
    used = set()
    while True:
        path = shortest(graph)
        if not path:
            break
        verify_walk(path,graph)
        result.append(path)
        keys = {k for a,b,k in path}
        banned = {p for k in keys for p in coords[k]} if unit=='site' else keys
        assert used.isdisjoint(banned)
        used.update(banned)
        graph = {k:e for k,e in graph.items() if
                 (banned.isdisjoint(coords[k]) if unit=='site' else k not in keys)}
    assert bfs(graph)[0]
    return result


if __name__=='__main__':
    report = {}
    for arm in ('swap','parity','R1'):
        for unit in ('edge','site'):
            walks = pack(arm,unit)
            report[arm+'_'+unit] = walks
            print(arm,unit,len(walks),Counter(map(len,walks)),walks[0])
    (out/'walks.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
