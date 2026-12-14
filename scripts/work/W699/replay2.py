"""W699 independent implementation: Schrage arithmetic, slot formula, try all 82 ranks. No import of w699lib."""
M = 2147483647
Q, Rr = 127773, 2836  # Schrage for 16807


def step(s):
    hi, lo = divmod(s, Q)
    t = 16807 * lo - Rr * hi
    return t + M if t < 0 else t


def mulmod_small(u, z):
    """Schrage u*z mod M for 1 <= z <= 83 (r = M % z < q = M // z)."""
    q, r = divmod(M, z)
    hi, lo = divmod(u, q)
    t = z * lo - r * hi
    return t + M if t < 0 else t


def rounded(n, s):
    whole, frac = divmod((n - 1) * s, M)
    return whole + (1 if frac >= (M + 1) // 2 else 0)


def deck(stop):
    s = 234899046
    slots = list(range(83))
    for i in range(82, 82 - stop, -1):
        s = step(s)
        j = rounded(i + 1, s)
        slots[i], slots[j] = slots[j], slots[i]
    return slots, s


def glyph(B, where, prev, k, lmode):
    """k-th entry (0..81) of the event list, computed by slot arithmetic."""
    a = where[prev]
    if lmode == "lin":
        return B[k + (1 if k >= a else 0)]
    return B[(a + 1 + k) % 83]


def drawd(u, dmode):
    return rounded(82, u) if dmode == "R" else u - 82 * (u // 82)


def advance(u, z, fb):
    if fb == "add":
        t = u + z
        return t - M if t >= M else t
    if fb == "addG":
        t = u + 16807 * z  # 16807*83 < M
        return t - M if t >= M else t
    if fb == "mul":
        return mulmod_small(u, z)
    return u


def transition(B, where, s, prev, x, lmode, dmode, sign, zmode, fb):
    u = step(s)
    d = drawd(u, dmode)
    k = (x + d) % 82 if sign > 0 else (x - d) % 82
    c = glyph(B, where, prev, k, lmode)
    z = x + 1 if zmode == "x" else c + 1
    return c, advance(u, z, fb)


def replay_panel(B, s0, prev, seq, lmode, dmode, sign, zmode, fb):
    """Try all 82 ranks at every event; require exactly one match. Returns ranks, states-before, fault index."""
    where = {c: i for i, c in enumerate(B)}
    s = s0; xs = []; states = []
    for c in seq:
        hits = []
        for x in range(82):
            cc, ns = transition(B, where, s, prev, x, lmode, dmode, sign, zmode, fb)
            if cc == c:
                hits.append((x, ns))
        if len(hits) != 1:
            raise AssertionError(("hits", len(hits)))
        x, ns = hits[0]
        states.append(s)
        xs.append(x)
        if ns == 0:
            return xs, states, len(xs)
        s, prev = ns, c
    return xs, states, None


def forward(B, s0, prev, xs, lmode, dmode, sign, zmode, fb):
    where = {c: i for i, c in enumerate(B)}
    s = s0; out = []
    for x in xs:
        c, s = transition(B, where, s, prev, x, lmode, dmode, sign, zmode, fb)
        if s == 0:
            raise ZeroDivisionError("zero state")
        out.append(c); prev = c
    return out
