"""Independent card-location replay, strict key checks and global alignment."""
import itertools

def legal(k):
    try:
        n, a, m = (k[x] for x in ('n', 'a', 'm'))
        if any(type(x) is not int for x in (n, a, m)) or n < 2 or not 0 < a <= n or m < 0:
            return False
        sites = list(range(n))
        if sorted(k['deck']) != sites or sorted(k['S']) != sites:
            return False
        r, f = k['read'], k['F']
        if len(r) != a or len(set(r)) != a or not set(r) <= set(sites):
            return False
        if len(f) != n // 2 or len(set(f)) != len(f) or not set(f) <= set(sites) or not set(r) <= set(f):
            return False
        if len(k['actions']) != a or len(k['pairs']) != a:
            return False
        for j in range(a):
            action = k['S'][:]
            if len(k['pairs'][j]) != m:
                return False
            for pair in k['pairs'][j]:
                if len(pair) != 2:
                    return False
                x, y = pair
                if x not in sites or y not in sites or x == y:
                    return False
                action[x], action[y] = action[y], action[x]
            if action != k['actions'][j] or r[j] in [action[q] for q in r]:
                return False
        return True
    except (KeyError, TypeError, ValueError, IndexError):
        return False

def encode(k, rows):
    if not legal(k):
        return None
    n = k['n']
    initial = [k['deck'].index(card) for card in range(n)]
    inv = [[u.index(site) for site in range(n)] for u in k['actions']]
    out = []
    for row in rows:
        loc = initial[:]
        c = []
        for letter in row:
            if type(letter) is not int or not 0 <= letter < k['a']:
                return None
            c.append(loc.index(k['read'][letter]))
            loc = [inv[letter][x] for x in loc]
        out.append(c)
    return out

def decode(k, ciphertext):
    if not legal(k):
        return None
    n = k['n']
    initial = [k['deck'].index(card) for card in range(n)]
    inv = [[u.index(site) for site in range(n)] for u in k['actions']]
    out = []
    for row in ciphertext:
        loc = initial[:]
        text = []
        for card in row:
            if type(card) is not int or not 0 <= card < n or loc[card] not in k['read']:
                return None
            letter = k['read'].index(loc[card])
            text.append(letter)
            loc = [inv[letter][x] for x in loc]
        out.append(text)
    return out

def align(truth, candidate, a):
    if len(truth) != len(candidate) or any(len(x) != len(y) for x, y in zip(truth, candidate)):
        raise ValueError('body shape mismatch')
    return min((sum(x != perm[y] for r, s in zip(truth, candidate) for x, y in zip(r, s)), perm)
               for perm in itertools.permutations(range(a)))
