"""Follow-up 1. Independent star-by-star edge coloring and protected controls."""
import json
import time
from pathlib import Path
from check import OUT, recount, verify
from bank import rng
from run import compare, load, save

SHORT = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()


def masks(packet):
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    fixed = [set() for _ in packet]
    assert len(atlas['rows']) == 18
    for row in atlas['rows']:
        legs = []
        for name, (start, end) in zip(row['bodies'], row['coordinates']):
            i = SHORT.index(name)
            assert 0 <= start < end <= len(packet[i])
            fixed[i].update(range(start, end))
            legs.append(packet[i][start:end])
        assert len(legs[0]) == len(legs[1])
        assert set(zip(*legs)) == set(map(tuple, row['forward_map']))
    assert sum(map(len, fixed)) == atlas['overlap']['total_unique_endpoint_coverage'] == 363
    return [s.union(range(24)) for s in fixed]


def stars(packet, trim):
    d, counts = recount(packet, trim)
    k = max(d)
    for rep in range(256):
        rand = rng('star', rep)
        adj = [set() for _ in d]
        for x, y in counts:
            adj[x].add(y)
            adj[y].add(x)
        avail = [set(range(k)) for _ in d]
        classes = [[] for _ in range(k)]
        while any(adj):
            u = max(range(83), key=lambda x: (len(adj[x]), rand.random()))
            owner = {}

            def augment(v, seen):
                for c in sorted((avail[u] & avail[v])-seen):
                    if c in seen:
                        continue
                    seen.add(c)
                    if c not in owner or augment(owner[c], seen):
                        owner[c] = v
                        return True
                return False

            if not all(augment(v, set()) for v in sorted(adj[u])):
                break
            for c, v in owner.items():
                classes[c].append(sorted((u, v)))
                adj[v].remove(u)
                avail[v].remove(c)
                avail[u].remove(c)
            adj[u].clear()
        else:
            result = dict(classes=classes, attempt=rep, minimum=k, degrees=d,
                          centers=[i for i, x in enumerate(d) if x == k], types=len(counts),
                          occurrences=sum(counts.values()),
                          feasible={str(s): s >= k for s in (26, 27, 29, 30)})
            for mode in ('free', 'paired'):
                result[mode] = []
                for row in classes:
                    perm = {x:y for a,b in row for x,y in ((a,b),(b,a))}
                    unused = sorted(set(range(83))-perm.keys())
                    if mode == 'paired':
                        while len(unused) >= 2:
                            x, y = unused.pop(), unused.pop(0)
                            perm[x], perm[y] = y, x
                    result[mode].append([perm.get(i, i) for i in range(83)])
            verify(packet, trim, result)
            return result
    raise RuntimeError('star limit')


def main():
    start = time.perf_counter()
    packet = load()
    eyes = json.loads((OUT/'eye.json').read_text())
    independent = []
    for t, p in enumerate(eyes):
        proof = stars(packet, t)
        assert proof['minimum'] == p['minimum'] and proof['classes'] != p['classes']
        locations = {}
        for center in proof['centers']:
            found = {}
            for name, b in zip(SHORT, packet):
                for i in range(t, len(b)-1):
                    x, y = b[i:i+2]
                    if center in (x, y):
                        found.setdefault(x+y-center, [name, i, x, y])
            assert len(found) == proof['minimum']
            locations[center] = dict(sorted(found.items()))
        proof['stars'] = locations
        for err in ('reciprocity', 'coverage'):
            bad = json.loads(json.dumps(proof))
            if err == 'reciprocity':
                a, b = bad['classes'][0][0]
                bad['paired'][0][a] = a
            else:
                bad['classes'][0].pop()
            try:
                verify(packet, t, bad)
            except AssertionError:
                continue
            raise RuntimeError('corruption missed')
        print(t, proof['attempt'], list(found))
        independent.append(proof)
    save('independent', independent)
    compare(packet, eyes, 'O', [set(range(24)) for _ in packet], 999)
    fixed = masks(packet)
    print('fixed', list(map(len, fixed)))
    compare(packet, eyes, 'M', fixed, 999)
    print('total', time.perf_counter()-start)


if __name__ == '__main__':
    main()
