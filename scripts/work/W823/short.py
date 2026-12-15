"""Standard-library recheck of all 24/20 decisions with two assumptions switched."""
import itertools
import json
from pathlib import Path
import random
import resource
import time
from verify import deals, wires, surfaces, bad_pairs, source


def possible(x, w, fixed, distinct):
    # A clock can only use a count if a walk on that letter alone
    # reaches its next visit with the same column.
    n = len(w)
    last = {}
    ok = [None]*n
    for i in reversed(range(n)):
        j = last.get(w[i])
        last[w[i]] = i
        if j is None:
            ok[i] = [True]*(i+1)
        else:
            ok[i] = [any(ok[j][b] and x[i][a] == x[j][b] for b in range(a, j-i+1+a))
                     for a in range(i+1)]
            if not any(ok[i]):
                return False
    known = {}
    path = []

    def step(t, a):
        if t == n:
            return True
        if not ok[t][a]:
            return False
        c, v = w[t], x[t][a]
        old = known.get(c)
        if old is not None and old[0] != v:
            return False
        if old is None and distinct and any(v == u for u, f in known.values()):
            return False
        choices = [old[1]] if old and fixed else (0, 1)
        for flag in choices:
            if old is None:
                known[c] = (v, flag)
            path.append(flag)
            if step(t+1, a+flag):
                return True
            path.pop()
            if old is None:
                del known[c]
        return False

    passed = step(0, 0)
    if passed:
        assert len(path) == n
        assert all(x[t][sum(path[:t])] == known[c][0] for t, c in enumerate(w))
        if fixed:
            assert all(known[c][1] == f for c, f in zip(w, path))
        if distinct:
            assert len({v for v, f in known.values()}) == len(known)
    return passed


def short_truth(x, w, fixed, distinct):
    n = len(w)
    for path in itertools.product((0, 1), repeat=n):
        if fixed and len(set(zip(w, path))) != len(set(w)):
            continue
        v = [x[t][sum(path[:t])] for t in range(n)]
        if len(set(zip(w, v))) == len(set(w)) and (not distinct or len(set(v)) == len(set(w))):
            return True
    return False


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (160, 160))
    start = time.process_time()
    r = random.Random('W823/switch')
    modes = list(itertools.product((False, True), repeat=2))
    for _ in range(256):
        x = [[r.randrange(5) for _ in range(t+1)] for t in range(8)]
        w = r.choices(range(4), k=8)
        for a, b in modes:
            assert possible(x, w, a, b) == short_truth(x, w, a, b)
    msg = wires()
    books = [source(lang, True) for lang in (0, 1)]
    results = {}
    for name, (B, stop) in deals():
        for frame, direction, p in itertools.product((1, 3), 'WI', (0, 1)):
            n = (24, 20)[p]
            x = surfaces(B, stop, msg[p*6], frame, direction)[:n]
            edges = bad_pairs(x)
            for lang, (starts, eq, text) in zip(('EN', 'FI'), books):
                label = f'{lang}.eye.{name}.{frame}.{direction}.{p}'
                live = starts
                for e in edges:
                    live &= ~eq[e]
                raw = live.to_bytes((len(text)+7)//8, 'little')
                counts = [0]*5
                for j, v in enumerate(raw):
                    while v:
                        i = 8*j+(v & -v).bit_length()-1
                        v &= v-1
                        w = text[i:i+n]
                        counts[0] += 1
                        for h, (a, b) in enumerate(modes, 1):
                            counts[h] += possible(x, w, a, b)
                assert counts[4] == 0
                results[label] = counts
    print('survivors', list(map(sum, zip(*results.values()))))
    rec = dict(cpu=time.process_time()-start, tiny_decisions=1024, rows=results)
    Path('results/work/W823/short.json').write_text(json.dumps(rec, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    main()
