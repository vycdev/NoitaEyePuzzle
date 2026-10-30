"""Step415 site->face engine. No historical implementation is imported."""
from itertools import product


def spec(n, a, mode="LF4", guard=True):
    s = list(range(n))
    for j in range(a):
        s[j], s[j+a] = s[j+a], s[j]
    actions = []
    for x in range(a):
        u = list(range(n))
        for j in range(a):
            if j != (x+1) % a:
                u[j], u[j+a] = u[j+a], u[j]
        actions.append(u)
    return dict(N=n, A=a, S=s, U=actions, mode=mode, guard=guard)


def reset(k):
    return (tuple(range(k["N"])), (), -1)


def tick(k, state, a):
    d, h, p = state
    bank = list(d)
    site = d.index(p) if p >= 0 else -1
    active = k["guard"] and 0 <= site < k["A"]
    if active:
        bank[site], bank[k["A"]] = bank[k["A"]], bank[site]
    r = a if k["mode"] == "K0" else (sum(h)-a) % k["A"]
    y = bank[r]
    # bank is temporary; the persistent update reads the ORIGINAL deck.
    d1 = tuple(d[j] for j in k["U"][a])
    return (d1, (h+(a,))[-3:], y), y


def decode(k, state, y):
    hits = [a for a in range(k["A"]) if tick(k, state, a)[1] == y]
    if len(hits) != 1:
        raise ValueError("not an admissible uniquely decoded face")
    return hits[0]


def undo_deck(k, new_deck, a):
    inv = [0]*k["N"]
    for j, v in enumerate(k["U"][a]):
        inv[v] = j
    return tuple(new_deck[j] for j in inv)


def prefix(k, word):
    state = reset(k)
    for a in word:
        state, _ = tick(k, state, a)
    return state


def roots(k):
    words = list(product(range(k["A"]), repeat=2))
    return [(u, v, (prefix(k, u), prefix(k, v))) for u in words for v in words]


def sigma(pair):
    d, e = pair[0][0], pair[1][0]
    f = [0]*len(d)
    for x, y in zip(d, e):
        f[x] = y
    return f


def compatible(pair):
    left, right = pair
    if left[1] != right[1]:
        return False
    p, q = left[2], right[2]
    if p < 0 or q < 0:
        return p == q
    return sigma(pair)[p] == q


def kernel(arrows):
    return all((x == u) == (y == v)
               for x, y in arrows for u, v in arrows)


def partial_map(arrows, n):
    f, g = {}, {}
    for x, y in arrows:
        if (x in f and f[x] != y) or (y in g and g[y] != x):
            return None
        f[x], g[y] = y, x
    for x, y in zip((x for x in range(n) if x not in f),
                    (y for y in range(n) if y not in g)):
        f[x] = y
    return [f[x] for x in range(n)]


def freeze_state(state):
    return (tuple(state[0]), tuple(state[1]), state[2])


def freeze_pair(pair):
    return tuple(freeze_state(s) for s in pair)
