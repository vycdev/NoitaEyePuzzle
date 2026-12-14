"""W716 library: scattered-alphabet deck autokey, exact union-of-chain-sets obstruction.

Family: W701's GAK-style deck (swap-to-top, optional tail rotation) gives ranks y in Z_m (m = 82).
y = x + sign*k mod m, k = primer p[t] (t < L) else x[t-L] / y[t-L] / x[t-L]+y[t-L].
x may sit on ANY set of at most A ranks. Chain j (t = j mod L) depends only on p[j]; S_j(p) = decoded x values.
Question: is there a choice p[0..L-1] with |union_j S_j(p_j)| <= A ?

Implementation A: direct decoding -> masks -> dominance / compulsory bits / pair consistency -> DFS.
Implementation B: affine coefficient recursion -> masks -> complement masks -> layered BFS intersection.
"""
import numpy as np

M = 82
CAP = 5_000_000


def popcount(v):
    return bin(v).count("1")


# ======================= option sets, implementation A (direct sequential decoding) =======================
def options_direct(ystreams, L, sign, key, m=M):
    """pres[j, p, x] = True if x is decoded somewhere on chain j when primer digit j is p."""
    pv = np.arange(m, dtype=np.int64)
    pres = np.zeros((L, m, m), dtype=bool)
    for Y in ystreams:
        Y = np.asarray(Y, dtype=np.int64)
        n = len(Y)
        prevx = prevy = None
        for b0 in range(0, n, L):
            blk = Y[b0:b0 + L]
            w = len(blk)
            if b0 == 0:
                k = np.broadcast_to(pv[None, :], (w, m))
            elif key == "KX":
                k = prevx[:w]
            elif key == "KY":
                k = np.broadcast_to(prevy[:w, None], (w, m))
            else:
                k = prevx[:w] + prevy[:w, None]
            x = (blk[:, None] - sign * k) % m
            pres[np.arange(w)[:, None], pv[None, :], x] = True
            prevx, prevy = x, blk
    return pres


def pres_to_int_masks(pres):
    L, m, _ = pres.shape
    w = (1 << np.arange(m, dtype=object))
    out = []
    for j in range(L):
        row = []
        for p in range(m):
            idx = np.nonzero(pres[j, p])[0]
            v = 0
            for i in idx.tolist():
                v |= 1 << i
            row.append(v)
        out.append(row)
    return out


# ======================= option sets, implementation B (affine coefficient recursion) =======================
def affine_chain_cells(ys, L, sign, key, m=M):
    """For one panel return per-cell (j, a, s): x[t] = a + s*p[j] mod m. Built without decoding."""
    coef = []
    out = []
    for t, y in enumerate(ys):
        if t < L:
            a, s = y % m, -sign
        else:
            a0, s0 = coef[t - L]
            if key == "KX":
                a, s = (y - sign * a0) % m, -sign * s0
            elif key == "KY":
                a, s = (y - sign * ys[t - L]) % m, 0
            else:  # KXY
                a, s = (y - sign * (a0 + ys[t - L])) % m, -sign * s0
        coef.append((a, s))
        out.append((t % L, a, s))
    return out


def options_affine(ystreams, L, sign, key, m=M):
    """masks[j][p] as Python ints, from deduplicated (a, s) cell formulas."""
    cells = [set() for _ in range(L)]
    for ys in ystreams:
        for j, a, s in affine_chain_cells(ys, L, sign, key, m):
            cells[j].add((a, s))
    masks = []
    for j in range(L):
        row = []
        for p in range(m):
            v = 0
            for a, s in cells[j]:
                v |= 1 << ((a + s * p) % m)
            row.append(v)
        masks.append(row)
    return masks


# ======================= search, implementation A =======================
class Result:
    def __init__(self, verdict, reason, ext=0, pair_entries=0, single_excluded=0, solution=None, depth=0):
        self.verdict = verdict          # "REJECT", "FEASIBLE", "UNKNOWN"
        self.reason = reason            # single / compulsory / pair / search / feasible / cap
        self.ext = ext
        self.pair_entries = pair_entries
        self.single_excluded = single_excluded
        self.solution = solution        # list of per-family masks (one chosen option each) if feasible
        self.depth = depth

    def as_dict(self):
        return dict(verdict=self.verdict, reason=self.reason, ext=self.ext, pair_entries=self.pair_entries,
                    single_excluded=self.single_excluded, depth=self.depth)


def _bits(masks, m=M):
    arr = np.zeros((len(masks), m), dtype=np.int32)
    for i, v in enumerate(masks):
        for b in range(m):
            if v >> b & 1:
                arr[i, b] = 1
    return arr


def minimal_options(masks, A):
    """Drop options above A, duplicates and supersets. Returns sorted list of minimal masks.
    Also returns map from kept mask to one primer digit that gives it (first)."""
    seen = {}
    for p, v in enumerate(masks):
        if popcount(v) <= A and v not in seen:
            seen[v] = p
    cand = sorted(seen, key=lambda v: (popcount(v), v))
    kept = []
    for v in cand:
        if not any((k & ~v) == 0 for k in kept):
            kept.append(v)
    return kept, {v: seen[v] for v in kept}


def translation_symmetric(sign, key):
    """sign -1 with KX or KXY: every chain cell is x = a + p, so shifting all primer digits by d shifts the union by d."""
    return sign == -1 and key in ("KX", "KXY")


def pick_fix(int_masks, A):
    """Chain to pin at primer digit 0 under the translation symmetry: the one with most distinct legal options."""
    best, bj = -1, 0
    for j, row in enumerate(int_masks):
        n = len({v for v in row if popcount(v) <= A})
        if n > best:
            best, bj = n, j
    return bj


def search_A(int_masks, A, cap=CAP, m=M, want_solution=True, fix=None):
    L = len(int_masks)
    fams = []
    digit_of = []
    single = 0
    for j in range(L):
        row = int_masks[j] if fix is None or j != fix else [int_masks[j][0]]
        kept, dmap = minimal_options(row, A)
        if not kept:
            single += 1
        fams.append(kept)
        digit_of.append(dmap)
    if single:
        return Result("REJECT", "single", single_excluded=single)
    # compulsory bits + pair consistency to a fixed point
    U = 0
    pair_entries = 0
    alive = [list(range(len(f))) for f in fams]
    reason_stage = None
    while True:
        changed = False
        # compulsory bits fixpoint
        while True:
            newU = U
            for j in range(L):
                inter = -1
                for i in alive[j]:
                    inter &= fams[j][i]
                newU |= inter
            if popcount(newU) > A:
                return Result("REJECT", "compulsory", pair_entries=pair_entries)
            na = [[i for i in alive[j] if popcount(fams[j][i] | newU) <= A] for j in range(L)]
            if any(len(a) == 0 for a in na):
                return Result("REJECT", "compulsory", pair_entries=pair_entries)
            if newU == U and all(len(x) == len(y) for x, y in zip(na, alive)):
                break
            U = newU
            alive = na
            changed = True
        # families satisfied by U (an option inside U) need nothing more
        active = [j for j in range(L) if not any((fams[j][i] & ~U) == 0 for i in alive[j])]
        if not active:
            sol = [next(fams[j][i] for i in alive[j] if (fams[j][i] & ~U) == 0) for j in range(L)]
            return Result("FEASIBLE", "compulsory", pair_entries=pair_entries, solution=sol)
        # pair tables on residual bits
        rest = {j: [fams[j][i] & ~U for i in alive[j]] for j in active}
        bits = {j: _bits(rest[j], m) for j in active}
        cnt = {j: bits[j].sum(axis=1) for j in active}
        u = popcount(U)
        comp = {}
        for ai, a in enumerate(active):
            for b in active[ai + 1:]:
                inter = bits[a] @ bits[b].T
                ok = (u + cnt[a][:, None] + cnt[b][None, :] - inter) <= A
                pair_entries += ok.size
                comp[a, b] = ok
                comp[b, a] = ok.T
        # arc consistency
        keep = {j: np.ones(len(alive[j]), dtype=bool) for j in active}
        while True:
            ch = False
            for a in active:
                for b in active:
                    if a == b:
                        continue
                    sup = (comp[a, b][:, keep[b]]).any(axis=1) & keep[a]
                    if sup.sum() < keep[a].sum():
                        keep[a] = sup
                        ch = True
                        if not sup.any():
                            return Result("REJECT", "pair", pair_entries=pair_entries)
            if not ch:
                break
        pruned = False
        for j in active:
            if not keep[j].all():
                alive[j] = [i for i, k in zip(alive[j], keep[j]) if k]
                pruned = True
        if not pruned and not changed:
            break
        if not pruned:
            break
    # final structures for DFS
    rest = {j: [fams[j][i] for i in alive[j]] for j in active}
    # recompute pair tables for the alive options (indices into rest[j])
    bits = {j: _bits([v & ~U for v in rest[j]], m) for j in active}
    cnt = {j: bits[j].sum(axis=1) for j in active}
    u = popcount(U)
    comp = {}
    for ai, a in enumerate(active):
        for b in active[ai + 1:]:
            inter = bits[a] @ bits[b].T
            ok = (u + cnt[a][:, None] + cnt[b][None, :] - inter) <= A
            pair_entries += ok.size
            comp[a, b] = ok
            comp[b, a] = ok.T
    state = {"ext": 0, "cap": False, "depth": 0, "sol": None}

    def dfs(Ucur, avail, chosen, depth):
        # avail: dict family -> list of option indices still allowed
        state["depth"] = max(state["depth"], depth)
        if not avail:
            state["sol"] = dict(chosen)
            return True
        f = min(avail, key=lambda j: (len(avail[j]), j))
        order = sorted(avail[f], key=lambda i: popcount(rest[f][i] | Ucur))
        for i in order:
            U2 = Ucur | rest[f][i]
            state["ext"] += 1
            if popcount(U2) > A:
                continue
            nav = {}
            satd = {}
            dead = False
            for g, lst in avail.items():
                if g == f:
                    continue
                cg = comp[f, g][i]
                keepg = []
                sat = False
                for b in lst:
                    if not cg[b]:
                        continue
                    state["ext"] += 1
                    v = rest[g][b]
                    if (v & ~U2) == 0:
                        sat = True
                        keepg = [b]
                        break
                    if popcount(v | U2) <= A:
                        keepg.append(b)
                if state["ext"] >= cap:
                    state["cap"] = True
                    return False
                if not keepg:
                    dead = True
                    break
                if sat:
                    satd[g] = rest[g][keepg[0]]
                    continue
                nav[g] = keepg
            if dead:
                continue
            chosen[f] = rest[f][i]
            chosen.update(satd)
            if dfs(U2, nav, chosen, depth + 1):
                return True
            for g in satd:
                chosen.pop(g, None)
            chosen.pop(f, None)
            if state["cap"]:
                return False
        return False

    avail0 = {j: list(range(len(rest[j]))) for j in active}
    found = dfs(U, avail0, {}, 0)
    if state["cap"]:
        return Result("UNKNOWN", "cap", ext=state["ext"], pair_entries=pair_entries, depth=state["depth"])
    if found:
        sol = []
        for j in range(L):
            if j in state["sol"]:
                sol.append(state["sol"][j])
            else:
                sol.append(next(fams[j][i] for i in alive[j] if (fams[j][i] & ~U) == 0))
        return Result("FEASIBLE", "search", ext=state["ext"], pair_entries=pair_entries, solution=sol,
                      depth=state["depth"])
    return Result("REJECT", "search", ext=state["ext"], pair_entries=pair_entries, depth=state["depth"])


# ======================= search, implementation B =======================
def search_B(int_masks, A, cap=CAP, m=M, fix=None):
    """Complementary masks, layered breadth-first intersection with exact merging and dominance pruning.
    fix: chain pinned at primer digit 0 (translation symmetry; B pins chain 0 by default when given fix=True)."""
    full = (1 << m) - 1
    need = m - A
    fams = []
    for jj, row in enumerate(int_masks):
        if fix is not None and jj == fix:
            row = [row[0]]
        comps = sorted({full & ~v for v in row if popcount(v) <= A})
        fams.append(comps)
    if any(not c for c in fams):
        return Result("REJECT", "single", single_excluded=sum(1 for c in fams if not c))
    order = sorted(range(len(fams)), key=lambda j: (len(fams[j]), j))
    layer = [full]
    ext = 0
    depth = 0
    for j in order:
        depth += 1
        nxt = set()
        for r in layer:
            for c in fams[j]:
                ext += 1
                z = r & c
                if popcount(z) >= need:
                    nxt.add(z)
            if ext >= cap:
                return Result("UNKNOWN", "cap", ext=ext, depth=depth)
        if not nxt:
            return Result("REJECT", "search", ext=ext, depth=depth)
        # dominance: drop residues contained in another residue (only on small layers; comparisons count as work)
        if len(nxt) <= 3000:
            cand = sorted(nxt, key=lambda v: -popcount(v))
            kept = []
            for v in cand:
                dom = False
                for k in kept:
                    ext += 1
                    if (v & ~k) == 0:
                        dom = True
                        break
                if not dom:
                    kept.append(v)
            layer = kept
        else:
            layer = list(nxt)
        if ext >= cap:
            return Result("UNKNOWN", "cap", ext=ext, depth=depth)
    return Result("FEASIBLE", "search", ext=ext, depth=depth)


# ======================= brute force (controls) =======================
def brute_min_union(int_masks, m=M):
    """Exact minimum union size over all primer combinations (small L or small m only)."""
    import itertools
    best = None
    for combo in itertools.product(*[sorted(set(r)) for r in int_masks]):
        v = 0
        for c in combo:
            v |= c
        pc = popcount(v)
        if best is None or pc < best:
            best = pc
    return best


def brute_min_union_np(int_masks, m=M):
    """Exact minimum union for L <= 3 at full size, vectorized over the last family."""
    rows = [sorted(set(r)) for r in int_masks]
    L = len(rows)
    bits = [_bits(r, m).astype(bool) for r in rows]
    if L == 1:
        return int(bits[0].sum(axis=1).min())
    if L == 2:
        u = bits[0][:, None, :] | bits[1][None, :, :]
        return int(u.sum(axis=2).min())
    best = m + 1
    for a in range(len(rows[0])):
        u = bits[0][a][None, None, :] | bits[1][:, None, :] | bits[2][None, :, :]
        best = min(best, int(u.sum(axis=2).min()))
    return best
