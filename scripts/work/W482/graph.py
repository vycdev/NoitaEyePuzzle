"""Project the class equations into integer offsets on candidate cycles."""
from collections import defaultdict
from math import gcd
from tree import inverse


def trajectory(b, width):
    path = [0]
    for _ in range(width):
        path.append(b[path[-1]])
    return path


def equations(p, path):
    groups = defaultdict(list)
    groups['zero'] = list(enumerate(path))
    width = len(path)-2
    for i,wire in enumerate(p['wires']):
        back = inverse(p['reset'])
        for k,x in enumerate(wire,1):
            z = back[x]
            c = -1-i if k == 1 else p['classes'][width*i+k-2]
            groups[c].append((k,z))
            g = back.index(path[k])
            back[x],back[g] = back[g],z
    return groups


def components(groups):
    edges = defaultdict(list)
    readers = defaultdict(list)
    for c, obs in groups.items():
        first, root = obs[0]
        readers[root].append((c,-first))
        for t,z in obs:
            edges[root].append((z,t-first))
            edges[z].append((root,first-t))
    parts = []
    seen = set()
    for start in edges:
        if start in seen:
            continue
        offsets = {start:0}
        stack = [start]
        period = 0
        while stack:
            a = stack.pop()
            for b,d in edges[a]:
                u = offsets[a]+d
                if b in offsets:
                    period = gcd(period,offsets[b]-u)
                else:
                    offsets[b] = u
                    stack.append(b)
        marks = {c:offsets[x]+d for x in offsets for c,d in readers[x]}
        seen.update(offsets)
        parts.append((offsets,period,marks))
    return sorted(parts,key=lambda p:-len(p[0]))


if __name__ == '__main__':
    from evaluate import revealed
    for p,_,key in revealed():
        path = trajectory(p['menu'][key['index']],26)
        parts = components(equations(p,path))
        print(p['rune'],83-sum(len(o) for o,g,m in parts),[(len(o),g,len(m)) for o,g,m in parts])
