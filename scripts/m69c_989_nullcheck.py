from m69c_989_common import *
def certcheck(parent, child, cert, pairs=()):
    assert digest(parent) == cert['parent_sha256'] and digest(child) == cert['null_sha256']
    fixed = [False] * 1027
    mask = [False] * 1027
    for b, n in enumerate(OPEN):
        for t in range(n + 1):
            fixed[OFF[b] + t] = True

    def protect(b, s, n):
        for t in range(s, s + n):
            mask[OFF[b] + t] = True
        for t in [s - 1, s + n]:
            if 0 <= t < L[b]:
                fixed[OFF[b] + t] = True
    witnesses = cert['witnesses']
    for w in witnesses:
        b, c = w['body_pair']
        s, t = w['starts']
        n = w['length']
        protect(b, s, n)
        protect(c, t, n)
        left = child[b][s:s + n]
        right = child[c][t:t + n]
        mapping = {}
        reverse = {}
        for a, z in zip(left, right):
            assert mapping.setdefault(a, z) == z and reverse.setdefault(z, a) == a
        assert n - len(set(left)) == w['repeat_strength']
        assert sum((a == z for a, z in zip(left, right))) == w['literal']
    for b, s, c, t, n in pairs:
        protect(b, s, n)
        protect(c, t, n)
        a = child[b][s:s + n]
        z = child[c][t:t + n]
        mapping = {}
        back = {}
        for x, y in zip(a, z):
            assert mapping.setdefault(x, y) == y and back.setdefault(y, x) == x
    for b, (a, z) in enumerate(zip(parent, child)):
        assert len(a) == len(z) == L[b]
        assert collections.Counter(a) == collections.Counter(z)
        assert all((x != y for x, y in zip(z, z[1:])))
        assert a[:OPEN[b] + 1] == z[:OPEN[b] + 1]
        assert sum((x != y for x, y in zip(a, z))) == cert['rows'][b]['changed']
    flat = flatten(parent)
    out = flatten(child)
    perm = cert['permutation']
    assert sorted(perm) == list(range(83))
    for p in range(1027):
        if fixed[p]:
            assert out[p] == flat[p]
        if mask[p]:
            assert out[p] == perm[flat[p]]
    assert parent != child
    return len(witnesses)
