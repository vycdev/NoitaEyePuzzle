"""Prefix compatibility only. No action is assigned after a final emission."""
from array import array
from bisect import bisect_left
from collections import Counter
import itertools

CAP = 2_000_000


class Trie:
    """Implicit trie over lexically sorted fixed-length windows with offset suffix."""
    def __init__(self, text, length):
        self.text = text
        self.length = length
        self.words = sorted(text[i:i+length] + i.to_bytes(4, 'big')
                            for i in range(len(text)-length+1))
        self.root = (0, len(self.words))
        self.cache = {}

    def children(self, node, depth):
        lo, hi = node
        key = (node, depth)
        if key in self.cache:
            return self.cache[key]
        out = []
        while lo < hi:
            w = self.words[lo]
            c = w[depth]
            end = bisect_left(self.words, w[:depth] + bytes([c+1]), lo, hi)
            out.append((c, (lo, end), end-lo))
            lo = end
        if depth <= 6:
            self.cache[key] = out
        return out

    def offsets(self, node):
        lo, hi = node
        for word in self.words[lo:hi]:
            yield int.from_bytes(word[-4:], 'big')


class Buckets:
    """Replay index built directly from offsets in source order. No sorting."""
    def __init__(self, text, length):
        self.text = text
        self.length = length
        self.root = range(len(text)-length+1)
        self.cache = {}

    def children(self, offsets, depth):
        key = (offsets[0], depth)
        if key in self.cache:
            return self.cache[key]
        groups = {}
        for i in offsets:
            a = self.text[i+depth]
            if a not in groups:
                groups[a] = array('I')
            groups[a].append(i)
        out = [(c, sub, len(sub)) for c, sub in groups.items()]
        if depth <= 6:
            self.cache[key] = out
        return out


def scan(index, ct, deck, b, names, safe):
    n = index.length
    failures = [0]*n
    reasons = [0]*4  # first, absent, unsafe, different
    found = {}
    bound = {}
    pos = bytes(deck.index(j) for j in range(len(deck)))
    visits = 0

    def step(node, depth, p, positions):
        nonlocal visits
        if depth == n:
            for i in index.offsets(node):
                found[i] = bound.copy()
            return
        visits += 1
        before = b.IQ[positions[ct[depth]]]
        old = bound.get(p)
        for a, child, count in index.children(node, depth):
            r = names[a]
            k = (before - r) % b.m
            if k not in b.cuts:
                why = 1
            elif safe and k not in b.allowed[p]:
                why = 2
            elif old is not None and k != old:
                why = 3
            else:
                bound[p] = k
                step(child, depth+1, r, positions.translate(b.inv[k]))
                if old is None:
                    del bound[p]
                continue
            failures[depth] += count
            reasons[why] += count

    for a, child, count in index.children(index.root, 0):
        r = names[a]
        if pos[ct[0]] == r:
            step(child, 1, r, pos)
        else:
            failures[0] += count
            reasons[0] += count
    assert sum(reasons) == sum(failures) == len(index.words)-len(found)
    return found, failures, reasons, visits


def physical(index, ct, deck, b, names, safe):
    # For every supplied gather q, locate the only site of the next glyph
    # in the physical gathered deck. Discard if that site isn't a reader.
    failures = [0]*index.length
    found = {}
    tried = 0
    menu = b.acts
    dom = b.direct[safe]
    stack = []
    for a, sub, size in index.children(index.root, 0):
        if deck[names[a]] != ct[0]:
            failures[0] += size
        else:
            stack.append((1, sub, names[a], deck, {}))
    while stack:
        t, offsets, p, d, binding = stack.pop()
        if t == index.length:
            for i in offsets:
                found[i] = {r: b.Q.index(menu[j][0]) for r, j in binding.items()}
            continue
        slot = d.index(ct[t])
        options = {}
        for j, q in enumerate(menu):
            r = q.index(slot)
            tried += 1
            if r in names and j in dom[p] and binding.get(p, j) == j:
                assert r not in options
                options[r] = j
        for c, sub, size in index.children(offsets, t):
            r = names[c]
            if r not in options:
                failures[t] += size
                continue
            j = options[r]
            new = binding.copy()
            new[p] = j
            after = menu[j].translate(d.ljust(256, b'\0'))
            assert after[r] == ct[t]
            stack.append((t+1, sub, r, after, new))
    assert sum(failures)+len(found) == len(index.root)
    return found, failures, tried


def compatible(u, v):
    return all(v.get(p, k) == k for p, k in u.items())


def independent(u, v):
    return len(set(u.items()) | set(v.items())) == len(set(u) | set(v))


def single(text, i, n, ct, deck, b, names, safe):
    """Extension at a retained offset. Check by literal trial of *all* actions."""
    if len(text)-i < n:
        return None
    d, used = deck, {}
    sites = [names[a] for a in text[i:i+n]]
    assert d[sites[0]] == ct[0]
    for t, (p, r) in enumerate(zip(sites, sites[1:]), 1):
        possible = [q for j, q in enumerate(b.acts)
                    if d[q[r]] == ct[t] and j in b.direct[safe][p] and used.get(p,q)==q]
        assert len(possible) <= 1
        if not possible:
            return None
        used[p] = possible[0]
        d = bytes(d[s] for s in used[p])
    return {p: b.Q.index(q[0]) for p, q in used.items()}


def tiers(indices, ct, deck, b, names, safe, cap=CAP, longer=(32,48)):
    local = []
    details = []
    sizes = [pair[0].length for pair in indices]
    for (index, check), wire in zip(indices, ct):
        u, fail, why, visits = scan(index, wire, deck, b, names, safe)
        v, stop, tried = physical(check, wire, deck, b, names, safe)
        assert u == v and fail == stop
        local.append(u)
        details.append(dict(fail=fail, why=why, visits=visits, tried=tried, passed=len(u)))
    todo = itertools.product(*[sorted(u) for u in local])
    checks = 0
    counts = [0]*(1+len(longer))
    for j, n in enumerate([None, *longer]):
        keep = []
        if n is not None:
            extended = []
            for side, ((index, _), wire) in enumerate(zip(indices, ct)):
                ext = {}
                for i in {pair[side] for pair in todo}:
                    block = index.text[i:i+n]
                    got = single(index.text, i, n, wire, deck, b, names, safe)
                    if len(block) == n:
                        forced = scan(Trie(block, n), wire, deck, b, names, safe)[0].get(0)
                        assert got == forced
                    if got is not None:
                        ext[i] = got
                extended.append(ext)
            local = extended
        for a, c in todo:
            if checks == cap:
                return details, counts, checks, True
            checks += 1
            if a not in local[0] or c not in local[1]:
                continue
            u, v = local[0][a], local[1][c]
            ok = compatible(u, v)
            assert ok == independent(u, v)
            if ok:
                keep.append((a, c))
                counts[j] += 1
        if not keep:
            break
        todo = keep
    return details, counts, checks, False
