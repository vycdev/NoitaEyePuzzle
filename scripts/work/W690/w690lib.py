"""W690 shared library: data, seeded key material, vectorised forced traces, pair legality,
exact extension test, fixed literal banks.  Python 3 + numpy, no other dependencies."""
import csv
import json

import numpy as np

N = 83
P31 = 2**31 - 1
SEED = 234899046
DEAL = [50, 80, 36, 76, 63, 34, 27, 77, 33]
ORDER = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
NAMES = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]
EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
FORMS = ["whole", 2, 4, 8, 12, 16]
NONE = N  # j index meaning "no second trigger"


# ---------------------------------------------------------------- data
def load_messages(json_path, csv_path=None):
    with open(json_path, encoding="utf-8") as fh:
        msgs = json.load(fh)["messages"]
    vals = [list(msgs[k]["values"]) for k in ORDER]
    assert [len(v) for v in vals] == LENGTHS, [len(v) for v in vals]
    assert [v[0] for v in vals] == DEAL
    assert all(v[1] == 66 and v[2] == 5 for v in vals)
    for v in vals:
        assert all(0 <= x < N for x in v)
        assert all(a != b for a, b in zip(v, v[1:]))  # no immediate doubles
    if csv_path:
        rows = {}
        with open(csv_path, encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                d = row["digits_base5"]
                val = int(d[0]) * 25 + int(d[1]) * 5 + int(d[2])
                assert val == int(row["value"])
                rows.setdefault(row["message"], {})[int(row["index"])] = val
        for k, v in zip(ORDER, vals):
            r = rows[k]
            assert [r[i] for i in range(len(r))] == v, k
    return vals


# ---------------------------------------------------------------- generator
def shuffle_from(state, lst=None, stop=1):
    """Posted rounding shuffle; returns (list, state).  stop=74 gives the nine-swap D9."""
    deck = list(range(N)) if lst is None else list(lst)
    s = state
    for i in range(N - 1, stop - 1, -1):
        s = 16807 * s % P31
        j = (i * s + P31 // 2) // P31
        deck[i], deck[j] = deck[j], deck[i]
    return deck, s


def key_material():
    D, sD = shuffle_from(SEED)
    assert sD == 278659395 and D[74:] == DEAL
    D9, s9 = shuffle_from(SEED, stop=74)
    assert D9[74:] == DEAL
    out = {}
    for name, X, s in (("D9", D9, s9), ("D", D, sD)):
        U, s1 = shuffle_from(s)
        V, s2 = shuffle_from(s1)
        out[name] = dict(X=X, U=U, V=V, state_after_X=s, state_after_U=s1, state_after_V=s2)
    return out


def form_perm(T, form):
    """Gather permutation P (new[i] = old[P[i]]) for a form of table T."""
    if form == "whole":
        return list(T)
    k = int(form)
    P = list(range(N))
    e = T[:k]
    for i in range(k):
        P[e[i]] = e[(i + 1) % k]
    return P


def inverse(P):
    inv = [0] * len(P)
    for i, x in enumerate(P):
        inv[x] = i
    return inv


def slot_map(P, mode):
    """Where the card at old slot s lands: gather new[i]=old[P[i]] -> P^-1[s]; scatter new[P[i]]=old[i] -> P[s]."""
    return inverse(P) if mode == "gather" else list(P)


# ---------------------------------------------------------------- forced traces (primary, vectorised)
def all_rows():
    """Row index = h*84 + jj, jj in 0..83 (83 = none).  valid excludes jj == h."""
    h = np.repeat(np.arange(N), N + 1)
    jj = np.tile(np.arange(N + 1), N)
    return h, jj, h != jj


def forced_traces(bodies, X, d, MU, MV, h, jj):
    """Inverse-card-position implementation.  bodies: list of lists of cards.  d=+1 left, -1 right.
    MU/MV: landing maps (length 83) applied after rotation when the read slot equals h / jj.
    Returns list of reader arrays (rows x len(body)), uint8."""
    n = len(h)
    Xinv = np.array(inverse(X), dtype=np.int64)
    MU = np.array(MU, dtype=np.int64)
    MV = np.array(MV, dtype=np.int64)
    out = []
    for body in bodies:
        q = np.tile(Xinv, (n, 1))  # base coordinate; slot = (q - d t) mod 83
        R = np.empty((n, len(body)), dtype=np.uint8)
        for t, c in enumerate(body):
            r = (q[:, c] - d * t) % N
            R[:, t] = r
            for mask_sel, M in ((r == h, MU), (r == jj, MV)):
                rows = np.nonzero(mask_sel)[0]
                if rows.size:
                    phys = (q[rows] - d * (t + 1)) % N
                    q[rows] = (M[phys] + d * (t + 1)) % N
        out.append(R)
    return out


# ---------------------------------------------------------------- landing function and pair legality
def landing(d, h, j, MU, MV):
    """g[a] = slot where the card read at a lands after the update (d=+1 left, -1 right)."""
    g = [(a - d) % N for a in range(N)]
    g[h] = MU[(h - d) % N]
    if j != NONE:
        g[j] = MV[(j - d) % N]
    return g


def legal_set(F, g):
    S = set(F)
    return all(g[a] not in S for a in S)


def mis_size(vertices, adj):
    """Exact maximum independent set size of the induced subgraph (adj: dict v->set)."""
    vs = set(vertices)
    adj = {v: adj[v] & vs for v in vs}
    return _mis(frozenset(vs), adj)


def _mis(vs, adj):
    if not vs:
        return 0
    best_v, best_deg = None, -1
    for v in vs:
        dv = len(adj[v] & vs)
        if dv > best_deg:
            best_v, best_deg = v, dv
    if best_deg >= 3:
        without = _mis(vs - {best_v}, adj)
        withv = 1 + _mis(vs - {best_v} - adj[best_v], adj)
        return max(without, withv)
    # max degree <= 2: disjoint paths and cycles
    total, seen = 0, set()
    for v in vs:
        if v in seen:
            continue
        comp, stack = [], [v]
        seen.add(v)
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in adj[x] & vs:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        m = len(comp)
        edges = sum(len(adj[x] & vs) for x in comp) // 2
        total += m // 2 if edges == m else (m + 1) // 2  # cycle vs path
    return total


def extendable(F, g, A, n=N):
    """Can F be extended to a pair-legal reader set of size A?  Exact.  Returns (ok, max_size)."""
    if not legal_set(F, g):
        return False, -1
    adj = {v: set() for v in range(n)}
    selfloop = set()
    for a in range(n):
        b = g[a]
        if a == b:
            selfloop.add(a)
        else:
            adj[a].add(b)
            adj[b].add(a)
    Fs = set(F)
    blocked = set(Fs) | selfloop
    for a in Fs:
        blocked |= adj[a]
    rest = [v for v in range(n) if v not in blocked]
    m = len(Fs) + mis_size(rest, adj)
    return m >= A, m


# ---------------------------------------------------------------- fixed literal bank
def fixed_bank(alpha, h, j, U, g):
    """space->h, E/A->j (if j present), remaining letters in alphabet order on sites scanned in U order,
    keeping pair legality.  Returns list site per letter, or None if incomplete/illegal."""
    lang_j = "E" if len(alpha) == 27 else "A"
    site = {" ": h}
    if j != NONE:
        site[lang_j] = j
    S = set(site.values())
    if not legal_set(S, g):
        return None
    images = {g[a] for a in S}
    rest = [ch for ch in alpha if ch not in site]
    it = iter(U)
    for ch in rest:
        for s in it:
            if s in S or s in images or g[s] == s or g[s] in S:
                continue
            site[ch] = s
            S.add(s)
            images.add(g[s])
            break
        else:
            return None
    bank = [site[ch] for ch in alpha]
    assert legal_set(bank, g) and len(set(bank)) == len(alpha)
    return bank


# ---------------------------------------------------------------- physical forward machine (independent)
def physical_run(X, left, h, j, PU, PV, mode, bodies=None, plain_sites=None):
    """Independent physical deck.  Either decode readers of cipher bodies, or encrypt site sequences.
    Returns list of reader lists (decode) or card lists (encrypt)."""
    res = []
    seqs = bodies if bodies is not None else plain_sites
    for seq in seqs:
        deck = list(X)
        out = []
        for x in seq:
            if bodies is not None:
                r = deck.index(x)
                out.append(r)
            else:
                r = x
                out.append(deck[r])
            deck = deck[1:] + deck[:1] if left else deck[-1:] + deck[:-1]
            P = PU if r == h else (PV if (j != NONE and r == j) else None)
            if P is not None:
                if mode == "gather":
                    deck = [deck[P[i]] for i in range(N)]
                else:
                    new = [None] * N
                    for i in range(N):
                        new[P[i]] = deck[i]
                    deck = new
        res.append(out)
    return res
