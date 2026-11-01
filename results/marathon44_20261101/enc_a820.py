"""Primary: division unranking, modular walks, direct physical decoding."""
import math


def pf_encode(ranks, n, arm):
    previous = 0
    out = []
    for rank in ranks:
        if arm == 'PF':
            f, rest = divmod(rank, math.factorial(n-1))
            f += 1
            available = [(f+i) % n for i in range(1, n)]
            relative = [f]
            while available:
                q, rest = divmod(rest, math.factorial(len(available)-1))
                relative.append(available.pop(q))
            emitted = [(previous + x) % n for x in relative]
        else:
            ds = [0]*n
            for i in range(n-1, -1, -1):
                rank, ds[i] = divmod(rank, n-1)
            emitted = []
            current = previous
            for d in ds:
                current = (current+d+1) % n
                emitted.append(current)
        out.extend(emitted)
        previous = emitted[-1]
    return out


def pf_decode(out, n, arm, k):
    if len(out) % n:
        raise ValueError('partial frame')
    previous = 0
    ranks = []
    for start in range(0, len(out), n):
        frame = out[start:start+n]
        if any(v < 0 or v >= n for v in frame):
            raise ValueError('range')
        if arm == 'PF':
            rel = [(v-previous) % n for v in frame]
            if len(set(rel)) != n or rel[0] == 0:
                raise ValueError('permutation')
            rank = (rel[0]-1)*math.factorial(n-1)
            available = [(rel[0]+i) % n for i in range(1, n)]
            for v in rel[1:]:
                idx = available.index(v)
                rank += idx*math.factorial(len(available)-1)
                available.pop(idx)
        else:
            rank = 0
            q = previous
            for v in frame:
                d = (v-q) % n
                if d == 0:
                    raise ValueError('double')
                rank = rank*(n-1)+d-1
                q = v
        if rank >= 1 << k:
            raise ValueError('unused codeword')
        ranks.append(rank)
        previous = frame[-1]
    return ranks


def tc_maps(p, n, arm):
    maps, hops = [], []
    for b in range(1, p):
        row, times = [], []
        for x in range(n):
            if arm == 'G':
                row.append((x+1+(b-1) % (n-1)) % n)
                times.append(1)
            else:
                y, t = x, 0
                while True:
                    y = (y+b) % p
                    t += 1
                    if y < n:
                        break
                    if t > p:
                        raise ValueError('no return')
                row.append(y)
                times.append(t)
        maps.append(row)
        hops.append(times)
    return maps, hops


def tc_encode(word, maps):
    x, out = 0, []
    for b in word:
        x = maps[b-1][x]
        out.append(x)
    return out


def tc_decode(out, maps, p):
    x, word = 0, []
    for y in out:
        candidates = [b for b in (1, p-1) if maps[b-1][x] == y]
        if len(candidates) != 1:
            raise ValueError('ambiguous binary')
        word.append(candidates[0])
        x = y
    return word


def commutator(a, b):
    bad = [x for x in range(len(a)) if b[a[x]] != a[b[x]]]
    return {'different': len(bad), 'first': None if not bad else [bad[0], b[a[bad[0]]], a[b[bad[0]]]]}
