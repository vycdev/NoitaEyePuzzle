"""Owned copy of the pinned 972 independent short-rule physical oracle."""
import itertools,math
def rotate(v, n):
    n %= len(v)
    return v[n:] + v[:n]

def permutation(law, n, a, w, counter, table):
    v = list(range(n))
    z = a + w[a % 6]
    if law == 'H1':
        v = rotate(v, z)
    elif law == 'H2':
        for _ in range(1 + z % 12):
            v = [x for p in itertools.zip_longest(v[:(n + 1) // 2], v[(n + 1) // 2:]) for x in p if x is not None]
    elif law == 'H3':
        for k in range(3):
            for marker, d in [(n - 2, 1 + (a + w[k]) % 3), (n - 1, 1 + (a + w[k + 3]) % 4)]:
                at = v.index(marker)
                v.pop(at)
                v.insert((at + d) % (n - 1), marker)
            x, y = sorted([v.index(n - 2), v.index(n - 1)])
            v = v[y + 1:] + v[x:y + 1] + v[:x]
    elif law == 'B1':
        code = (a + w[a % 6]) % 4
        v = [v, v[::2] + v[1::2], v[::-1], v[1::2][::-1] + v[::2]][code]
    elif law == 'B3':
        m = n + n % 2
        circle = rotate(list(range(1, m)), z % (m - 1))
        seq = [0] + circle
        pairs = [(seq[i], seq[m - 1 - i]) for i in range(m // 2)]
        v = [x for pair in pairs if all((x < n for x in pair)) for x in pair]
        v += [x for x in range(n) if x not in v]
    elif law == 'L1':
        width = (n - 1).bit_length()
        v.sort(key=lambda i: (int(format(i ^ (z + w[0]) % 16, '04b')[::-1], 2), i))
    elif law == 'L2':
        pool = v
        v = []
        at = 0
        step = 2 + z % 11
        while pool:
            at = (at + step - 1) % len(pool)
            v.append(pool.pop(at))
    elif law == 'L3':
        units = [i for i in range(1, n) if math.gcd(i, n) == 1]
        u = units[z % len(units)]
        v = [(u * i + w[(a + 1) % 6]) % n for i in range(n)]
    elif law == 'M1':
        v.sort(key=lambda i: ((i * i + (a + w[a % 6] + 1) * i + w[(a + 1) % 6]) % 83, i))
    elif law == 'M2':
        rank = ((a + 1) * (counter + 1) + w[a % 6]) % math.factorial(n)
        pool = v
        v = []
        for k in range(n, 0, -1):
            q, rank = divmod(rank, math.factorial(k - 1))
            v.append(pool.pop(q))
    elif law == 'M3':
        code = table[(a + w[a % 6]) % 8]
        v = rotate(v, (code * (n // 4) + a // 8) % n)
    elif law == 'B2':
        axis = z % n
        pairs = []
        used = set()
        for x in rotate(list(range(n)), w[(a + 1) % 6]):
            y = (axis - x) % n
            if x != y and x not in used and (y not in used):
                pairs.append((x, y))
                used |= {x, y}
        v = [x for pair in pairs for x in pair] + [x for x in range(n) if x not in used]
    else:
        raise ValueError(law)
    assert sorted(v) == list(range(n)), (law, n, v)
    return v
_original_permutation = permutation

def permutation(law, n, a, w, counter, table):
    if law == 'T1':
        return sorted(range(n), key=lambda i: (math.gcd(i + 1, a + w[a % 6] + 1), (i + w[(a + 1) % 6]) % n, i))
    if law == 'T2':
        return sorted(range(n), key=lambda i: (math.comb(i + 1 + (a + w[a % 6]) % 7, 1 + (a + w[(a + 1) % 6]) % 4) % 83, i))
    return _original_permutation(law, n, a, w, counter, table)

def maps(rule, A, w, N=83):
    read = [N * a // A for a in range(A)]
    outside = [p for p in range(N) if p not in read]
    support = [read[:14], outside[:13]]
    actions = []
    for a in range(A):
        T = list(range(N))
        for s in support:
            order = permutation(rule, len(s), a, w, 0, [])
            for j in range(0, min(6, len(s) - len(s) % 2), 2):
                x, y = (s[order[j]], s[order[j + 1]])
                T[x], T[y] = (T[y], T[x])
        actions.append([(x + 1) % N for x in T])
    return actions

def encrypt(pt, w, q, rule, A, N=83):
    actions = maps(rule, A, w, N)
    deck = [q.index(p) for p in range(N)]
    out = []
    for text in pt:
        D = deck[:]
        body = []
        for t, a in enumerate(text):
            ix = (a + sum((x + 1 for x in text[max(0, t - 3):t]))) % A
            body.append(D[N * ix // A])
            pull = actions[text[t - 3]] if t >= 3 else list(range(1, N)) + [0]
            D = [D[p] for p in pull]
        out.append(body)
    return out

def decode(ct, w, q, rule, A, N=83):
    acts = maps(rule, A, w, N)
    bank = {N * a // A: a for a in range(A)}
    out = []
    for row in ct:
        D = [q.index(p) for p in range(N)]
        body = []
        for t, c in enumerate(row):
            site = D.index(c)
            if site not in bank:
                return None
            a = (bank[site] - sum((x + 1 for x in body[-3:]))) % A
            body.append(a)
            pull = acts[body[t - 3]] if t >= 3 else list(range(1, N)) + [0]
            D = [D[p] for p in pull]
        out.append(body)
    return out
