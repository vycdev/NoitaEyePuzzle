"""W705 independent decider: per-letter column sets by physical tape simulation + bipartite matching.
Written separately from the trie decider; shares no code with it except reading the same tape array."""


def column_ok(tape_col, visits, wire, start, prev0):
    """tape_col: list of ints (one column); visits: positions (relative) of this letter in the excerpt."""
    k = 0
    for tau in visits:
        prev = prev0 if tau == 0 else wire[start + tau - 1]
        skips = 0
        while prev is not None and k < len(tape_col) and tape_col[k] == prev:
            k += 1
            skips += 1
            if skips > 256:
                return False
        if k >= len(tape_col):
            return None
        if tape_col[k] != wire[start + tau]:
            return False
        k += 1
    return True


def feasible(tapes_cols, text, wire, start, prev0):
    """tapes_cols: list of column lists. text: excerpt letter codes. Exact: injective map exists?"""
    visits = {}
    for i, x in enumerate(text):
        visits.setdefault(x, []).append(i)
    letters = sorted(visits)
    adj = {}
    for x in letters:
        adj[x] = [c for c in range(len(tapes_cols)) if column_ok(tapes_cols[c], visits[x], wire, start, prev0)]
        if not adj[x]:
            return False
    match_col = {}

    def aug(x, seen):
        for c in adj[x]:
            if c in seen:
                continue
            seen.add(c)
            if c not in match_col or aug(match_col[c], seen):
                match_col[c] = x
                return True
        return False
    for x in letters:
        if not aug(x, set()):
            return False
    return True


def depth(tapes_cols, text, wire, start, prev0, Lmax):
    d = 0
    for L in range(1, Lmax + 1):
        if feasible(tapes_cols, text[:L], wire, start, prev0):
            d = L
        else:
            break
    return d


def joint_feasible(tapes_cols, text1, wire1, text4, wire4, start, prev0):
    """one common injective map for two excerpts on two panels (cursors reset per panel)"""
    v1, v4 = {}, {}
    for i, x in enumerate(text1):
        v1.setdefault(x, []).append(i)
    for i, x in enumerate(text4):
        v4.setdefault(x, []).append(i)
    letters = sorted(set(v1) | set(v4))
    adj = {}
    for x in letters:
        cs = []
        for c in range(len(tapes_cols)):
            ok = True
            if x in v1:
                ok = column_ok(tapes_cols[c], v1[x], wire1, start, prev0) is True
            if ok and x in v4:
                ok = column_ok(tapes_cols[c], v4[x], wire4, start, prev0) is True
            if ok:
                cs.append(c)
        if not cs:
            return False
        adj[x] = cs
    match_col = {}

    def aug(x, seen):
        for c in adj[x]:
            if c in seen:
                continue
            seen.add(c)
            if c not in match_col or aug(match_col[c], seen):
                match_col[c] = x
                return True
        return False
    for x in letters:
        if not aug(x, set()):
            return False
    return True


def encode_phys(rows, text, colmap, prev0):
    """physical forward encoder: list of rows (each a list), pointer per letter into its column."""
    ptr = {}
    out = []
    prev = prev0
    for x in text:
        c = colmap[x]
        k = ptr.get(x, 0)
        while prev is not None and rows[k][c] == prev:
            k += 1
        out.append(rows[k][c])
        ptr[x] = k + 1
        prev = rows[k][c]
    return out
