"""W736: the clock permutes three spellings of each letter.

Family F_d: tag u_t = sigma_t(H(x_{t-d})), sigma_t a common permutation of {0,1,2} per clock, each letter has three
spellings (tags 0,1,2) plus one spare rank. Rank traces from W721 (12 = {D9,D} x {SD c1, SD c3, M F2U0/U1, F3U0/U1}).
Arm L: literal keys/layouts/clock streams. Arm X: decision over unknown T,H (any book) with an exact solver.
"""
import itertools
import json
import os
import random
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
# Work-folder layout: ./lib/w721lib.py and ./data/<file>; repository layout: scripts/work/W736 next to W721.
LOCAL = os.path.isdir(os.path.join(HERE, "data"))
ROOT = HERE if LOCAL else os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "lib") if LOCAL else os.path.join(HERE, "..", "W721"))
os.environ.setdefault("W721_ROOT", ROOT)
import w721lib as W  # noqa: E402

REPO = {"messages.json": "data/derived/messages.json", "trigrams.csv": "data/derived/trigrams.csv",
        "deck.json": "results/work/W671/deck.json",
        "kalevala_english_pg5186.txt": "data/reference_texts/kalevala_english_pg5186.txt",
        "kalevala_finnish_pg7000.txt": "data/reference_texts/kalevala_finnish_pg7000.txt"}


def dpath(name):
    return os.path.join(HERE, "data", name) if LOCAL else os.path.join(ROOT, REPO[name])


DATA = os.path.join(HERE, "data")
W.MSG_PATH = dpath("messages.json")
W.TRI_PATH = dpath("trigrams.csv")
P = 2147483647
G = 16807
STOPS = {"S9": 1465118639, "S82": 278659395, "S1": 1914101305}
KEYWORDS = ("NOITA", "SAMPO", "LUMIKKI", "SALAKIELI", "KIRJOKANSI", "TAIVAANNUPPI",
            "KORTITRIIMUJA", "EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE")
EN27 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI27 = "ABCDEFGHIJKLMNOPRSTUVWYÅÄÖ "   # FI30 without Q, X, Z
assert len(EN27) == 27 and len(FI27) == 27
ALPHAS = {"EN": EN27, "FI": FI27}
BOOKS = {"EN": dpath("kalevala_english_pg5186.txt"), "FI": dpath("kalevala_finnish_pg7000.txt")}
RULES = W.YRULES  # [('SD','c1'),('SD','c3'),('M','F2U0'),('M','F2U1'),('M','F3U0'),('M','F3U1')]
SHORT = W.SHORT


# ------------------------------------------------------------------ inputs
def load_wires():
    a = W.load_messages(W.MSG_PATH)
    b = W.load_trigrams(W.TRI_PATH)
    assert a == b, "messages.json vs trigrams.csv"
    assert [m[0] for m in a] == [50, 80, 36, 76, 63, 34, 27, 77, 33]
    assert all(m[1] == 66 and m[2] == 5 for m in a)
    assert all(x != y for m in a for x, y in zip(m, m[1:]))
    return a


def load_decks():
    d = W.decks()
    ref = json.load(open(dpath("deck.json")))
    assert ref["deck"] == d["D"] and ref["state_after_shuffle"] == 278659395
    dd = list(range(83))
    for i, j in zip(range(82, 0, -1), ref["j"]):
        dd[i], dd[j] = dd[j], dd[i]
    assert dd == d["D"]
    assert G * 278659395 % P == 1914101305
    return d


def start_of(rule):
    return W.start_of(*rule)


def trace(B, wires, rule):
    """Rank trace per panel (W721) or None if a top read rejects the trace."""
    ys, fails = W.y_streams(B, wires, rule)
    if any(f is not None for f in fails):
        return None
    return ys


def encode(B, ys_panel, rule, head):
    kind, frame = rule
    if kind == "SD":
        return W.enc_sd(B, ys_panel, 1 if frame == "c1" else 3, head)
    return W.enc_machine(B, ys_panel, frame, head)


# independent rank reader (positions tracked as a dict; SD by counting cards before the glyph)
def trace_indep(B, wires, rule):
    kind, frame = rule
    out = []
    for m in wires:
        if kind == "SD":
            st = 1 if frame == "c1" else 3
            ys = []
            for c in range(st, len(m)):
                prev = m[c - 1] if c > st else (B[0] if st == 1 else m[2])
                pos = B.index(m[c])
                ys.append(pos - (1 if B.index(prev) < pos else 0))
            out.append(ys)
        else:
            st = 3 if frame.startswith("F2") else 1
            slot = {card: i for i, card in enumerate(B)}
            if frame.startswith("F2"):
                top = [c for c, i in slot.items() if i == 0][0]
                slot[top], slot[5] = slot[5], 0
            ys = []
            for c in m[st:]:
                r = slot[c]
                if r == 0:
                    return None
                ys.append(r - 1)
                top = [k for k, v in slot.items() if v == 0][0]
                slot[top], slot[c] = r, 0
                if frame.endswith("U1"):
                    for k in slot:
                        if slot[k] > 0:
                            slot[k] = 1 + (slot[k] - 1 - r) % 82
            out.append(ys)
    return out


def random_head_decks(B, n, seed):
    """B[:74] permuted with the slots of 66 and 5 fixed; tail fixed."""
    rng = random.Random(seed)
    fixed = [i for i in range(74) if B[i] in (66, 5)]
    free = [i for i in range(74) if i not in fixed]
    out = []
    for _ in range(n):
        cards = [B[i] for i in free]
        rng.shuffle(cards)
        nb = list(B)
        for i, c in zip(free, cards):
            nb[i] = c
        out.append(nb)
    return out


# ------------------------------------------------------------------ clock stream (Arm L)
def R(s, n):
    s = G * s % P
    return s, ((n - 1) * s + P // 2) // P


def clock_stream(stop, n):
    """Per clock: (L as tuple, e). L from [0,1,2] shuffled i=2 (R(3)), i=1 (R(2)); then e = R(2)."""
    s = stop
    out = []
    for _ in range(n):
        L = [0, 1, 2]
        s, a = R(s, 3)
        L[2], L[a] = L[a], L[2]
        s, b = R(s, 2)
        L[1], L[b] = L[b], L[1]
        s, e = R(s, 2)
        out.append((tuple(L), e))
    return out


def sigma_of(L, mode):
    if mode == "W":
        return L
    inv = [0, 0, 0]
    for i, v in enumerate(L):
        inv[v] = i
    return tuple(inv)


def keyed(alpha, kw):
    kw = unicodedata.normalize("NFC", kw).upper()
    out = []
    for ch in kw:
        if ch in alpha and ch not in out:
            out.append(ch)
    out += [ch for ch in alpha if ch not in out]
    assert len(out) == 27
    return "".join(out)


def rank_of(j, u, layout):
    return 3 * j + u if layout == "A3" else j + 27 * u


def unrank(y, layout, jsp):
    if y == 81:
        return jsp, 0, 1
    if layout == "A3":
        return y // 3, y % 3, 0
    return y % 27, y // 27, 0


def decode_panel(ys, stream, d, layout, mode, jsp):
    """Returns (letters, first failing clock or None)."""
    xs = []
    for t, y in enumerate(ys):
        L, e = stream[t]
        sig = sigma_of(L, mode)
        h = xs[t - d] % 3 if t - d >= 0 else 0
        j, u, dup = unrank(y, layout, jsp)
        if u != sig[h]:
            return xs, t
        if j == jsp and u == 0 and dup != e:
            return xs, t
        xs.append(j)
    return xs, None


def encode_panel(xs, stream, d, layout, mode, jsp):
    ys = []
    for t, j in enumerate(xs):
        L, e = stream[t]
        sig = sigma_of(L, mode)
        h = xs[t - d] % 3 if t - d >= 0 else 0
        u = sig[h]
        if j == jsp and u == 0 and e == 1:
            ys.append(81)
        else:
            ys.append(rank_of(j, u, layout))
    return ys


def normalize(text, alpha):
    text = unicodedata.normalize("NFC", text).upper()
    out, space = [], True
    for ch in text:
        if ch in alpha and ch != " ":
            out.append(ch)
            space = False
        elif not space:
            out.append(" ")
            space = True
    return "".join(out).strip()


NRANK = [82]

# ------------------------------------------------------------------ Arm X constraints
def constraints(ys, d):
    """Unordered pair constraints: eqT(a,b) <-> eqH(a2,b2), same clock t >= d, all panel pairs."""
    cons = set()
    n = max(len(y) for y in ys)
    for t in range(d, n):
        act = [p for p in range(len(ys)) if t < len(ys[p])]
        for p, q in itertools.combinations(act, 2):
            a, b = ys[p][t], ys[q][t]
            a2, b2 = ys[p][t - d], ys[q][t - d]
            if a > b:
                a, b = b, a
            if a2 > b2:
                a2, b2 = b2, a2
            if a == b and a2 == b2:
                continue
            cons.add((a, b, a2, b2))
    return sorted(cons)


class UF:
    def __init__(self, n):
        self.p = list(range(n))
        self.sz = [1] * n

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.sz[a] < self.sz[b]:
            a, b = b, a
        self.p[b] = a
        self.sz[a] += self.sz[b]
        return True


def closure(cons, n=None, maxT=None):
    n = n or NRANK[0]; maxT = maxT or (NRANK[0] - 1) // 3 + 1
    """Fixpoint of forced equalities. Returns (ufT, ufH, steps, fatal) where steps = [(side, i, j, cons_index)]
    in order; fatal = (root, size) if a T class exceeds maxT (checked after every T union)."""
    uT, uH = UF(n), UF(n)
    steps = []
    changed = True
    while changed:
        changed = False
        for ci, (a, b, a2, b2) in enumerate(cons):
            te = uT.find(a) == uT.find(b)
            he = uH.find(a2) == uH.find(b2)
            if te and not he:
                uH.union(a2, b2)
                steps.append(("H", a2, b2, ci))
                changed = True
            elif he and not te:
                uT.union(a, b)
                steps.append(("T", a, b, ci))
                changed = True
                r = uT.find(a)
                if uT.sz[r] > maxT:
                    return uT, uH, steps, (r, uT.sz[r])
    return uT, uH, steps, None


def check_chain(ys, d, steps, maxT=None):
    maxT = maxT or (NRANK[0] - 1) // 3 + 1
    """Independent replay of a closure certificate from raw traces: each step's premise must hold when used."""
    n = max(len(y) for y in ys)
    # index of raw events by unordered pair sets (rebuilt independently, by direct scan)
    T = {r: {r} for r in range(NRANK[0])}
    Hc = {r: {r} for r in range(NRANK[0])}

    def same(cl, i, j):
        return j in cl[i]

    def merge(cl, i, j):
        s = cl[i] | cl[j]
        for r in s:
            cl[r] = s

    for side, i, j, _ci in steps:
        ok = False
        # find a raw event justifying the step
        for t in range(d, n):
            act = [p for p in range(len(ys)) if t < len(ys[p])]
            for p in act:
                for q in act:
                    if p == q:
                        continue
                    a, b, a2, b2 = ys[p][t], ys[q][t], ys[p][t - d], ys[q][t - d]
                    if side == "H" and {a2, b2} == {i, j} and same(T, a, b):
                        ok = True
                    if side == "T" and {a, b} == {i, j} and same(Hc, a2, b2):
                        ok = True
                    if ok:
                        break
                if ok:
                    break
            if ok:
                break
        if not ok:
            return False, None
        merge(T if side == "T" else Hc, i, j)
    big = max(len(s) for s in T.values())
    return big > maxT, big


def grouping_ok(Tc, Hc, n=None):
    n = n or NRANK[0]
    """Tc, Hc: lists of colors per rank. Is there a spare s with balanced (H,T) counts on the rest?"""
    cnt = [[0] * 3 for _ in range(3)]
    for r in range(n):
        cnt[Hc[r]][Tc[r]] += 1
    for h in range(3):
        for c in range(3):
            if cnt[h][c] < 2:
                continue
            ok = True
            for h2 in range(3):
                row = list(cnt[h2])
                if h2 == h:
                    row[c] -= 1
                if not (row[0] == row[1] == row[2]):
                    ok = False
                    break
            if ok:
                return (h, c)
    return None


def check_witness(ys, d, Tc, Hc):
    for (a, b, a2, b2) in constraints(ys, d):
        if (Tc[a] == Tc[b]) != (Hc[a2] == Hc[b2]):
            return False
    return grouping_ok(Tc, Hc) is not None


def build_cipher(ys, d, Tc, Hc):
    """Constructive sufficiency: letters (triples + spare) and sigma_t from a witness; re-encrypt every t >= d."""
    sp = grouping_ok(Tc, Hc)
    assert sp is not None
    h0, c0 = sp
    groups = {}
    for r in range(NRANK[0]):
        groups.setdefault((Hc[r], Tc[r]), []).append(r)
    spare = groups[(h0, c0)][-1]
    letters = []
    for h in range(3):
        cols = [list(groups.get((h, c), [])) for c in range(3)]
        if h == h0:
            cols[c0].remove(spare)
        assert len(cols[0]) == len(cols[1]) == len(cols[2])
        for k in range(len(cols[0])):
            letters.append((h, [cols[0][k], cols[1][k], cols[2][k]]))
    let_of = {}
    for li, (h, rs) in enumerate(letters):
        for r in rs:
            let_of[r] = li
    let_of[spare] = let_of[groups[(h0, c0)][0]]
    n = max(len(y) for y in ys)
    for t in range(d, n):
        sig = {}
        for p in range(len(ys)):
            if t < len(ys[p]):
                hh = letters[let_of[ys[p][t - d]]][0]
                tt = Tc[ys[p][t]]
                if sig.get(hh, tt) != tt:
                    return False
                sig[hh] = tt
        if len(set(sig.values())) != len(sig):
            return False
        # re-encrypt every event at this clock with the completed sigma
        full = dict(sig)
        free = [v for v in range(3) if v not in full.values()]
        for hh in range(3):
            if hh not in full:
                full[hh] = free.pop()
        for p in range(len(ys)):
            if t < len(ys[p]):
                li = let_of[ys[p][t]]
                hh = letters[let_of[ys[p][t - d]]][0]
                rs = letters[li][1]
                choice = rs[full[hh]]
                if choice != ys[p][t] and not (ys[p][t] == spare and choice == groups[(h0, c0)][0] or
                                               (ys[p][t] in rs and Tc[ys[p][t]] == full[hh])):
                    return False
    return True


# ------------------------------------------------------------------ Arm X primary search (class variables)
POP = [0, 1, 1, 2, 1, 2, 2, 3]
SINGLE = {1: 0, 2: 1, 4: 2}


def search(cons, uT, uH, cap=5_000_000, maxT=None):
    maxT = maxT or (NRANK[0] - 1) // 3 + 1
    """Branch and propagate over T-class and H-class colors. Returns dict(status, nodes, witness)."""
    n = NRANK[0]
    tr = sorted({uT.find(r) for r in range(n)})
    hr = sorted({uH.find(r) for r in range(n)})
    ti = {r: i for i, r in enumerate(tr)}
    hi = {r: i for i, r in enumerate(hr)}
    tsz = [0] * len(tr)
    for r in range(n):
        tsz[ti[uT.find(r)]] += 1
    C = set()
    for a, b, a2, b2 in cons:
        A, B_ = ti[uT.find(a)], ti[uT.find(b)]
        Cc, D_ = hi[uH.find(a2)], hi[uH.find(b2)]
        if A == B_ or Cc == D_:
            assert A == B_ and Cc == D_, "closure not at fixpoint"
            continue
        if A > B_:
            A, B_ = B_, A
        if Cc > D_:
            Cc, D_ = D_, Cc
        C.add((A, B_, Cc, D_))
    C = sorted(C)
    nT, nH = len(tr), len(hr)
    wT = [[] for _ in range(nT)]
    wH = [[] for _ in range(nH)]
    for k, (A, B_, Cc, D_) in enumerate(C):
        wT[A].append(k); wT[B_].append(k); wH[Cc].append(k); wH[D_].append(k)
    degT = [len(w) for w in wT]
    degH = [len(w) for w in wH]
    stats = {"nodes": 0, "leaves_bad": 0, "tclasses": nT, "hclasses": nH, "pair_constraints": len(C)}

    def prop(dT, dH, queue):
        inq = set(queue)
        while queue:
            k = queue.pop()
            inq.discard(k)
            A, B_, Cc, D_ = C[k]
            ta, tb, hc, hd = dT[A], dT[B_], dH[Cc], dH[D_]
            tE = (ta & tb) != 0
            tN = not (ta == tb and POP[ta] == 1)
            hE = (hc & hd) != 0
            hN = not (hc == hd and POP[hc] == 1)
            E = tE and hE
            N = tN and hN
            if not E and not N:
                return False
            ch = []
            if E and not N:
                x = ta & tb
                if x != ta:
                    dT[A] = x; ch.append(("T", A))
                if x != tb:
                    dT[B_] = x; ch.append(("T", B_))
                y = hc & hd
                if y != hc:
                    dH[Cc] = y; ch.append(("H", Cc))
                if y != hd:
                    dH[D_] = y; ch.append(("H", D_))
            elif N and not E:
                if POP[ta] == 1 and tb & ta:
                    dT[B_] = tb & ~ta; ch.append(("T", B_))
                    if dT[B_] == 0:
                        return False
                elif POP[tb] == 1 and ta & tb:
                    dT[A] = ta & ~tb; ch.append(("T", A))
                    if dT[A] == 0:
                        return False
                if POP[hc] == 1 and hd & hc:
                    dH[D_] = hd & ~hc; ch.append(("H", D_))
                    if dH[D_] == 0:
                        return False
                elif POP[hd] == 1 and hc & hd:
                    dH[Cc] = hc & ~hd; ch.append(("H", Cc))
                    if dH[Cc] == 0:
                        return False
            for side, v in ch:
                for k2 in (wT[v] if side == "T" else wH[v]):
                    if k2 not in inq:
                        inq.add(k2); queue.append(k2)
        return True

    def counts_ok(dT):
        cnt = [0, 0, 0]
        poss = [0, 0, 0]
        for i in range(nT):
            m = dT[i]
            for c in range(3):
                if m >> c & 1:
                    poss[c] += tsz[i]
            if POP[m] == 1:
                cnt[SINGLE[m]] += tsz[i]
        if max(cnt) > maxT or sum(1 for c in cnt if c == maxT) > 1 or min(poss) < maxT - 1:
            return False
        return True

    result = {}

    def dfs(dT, dH):
        stats["nodes"] += 1
        if stats["nodes"] > cap:
            raise TimeoutError
        if not counts_ok(dT):
            return False
        best = None
        for i in range(nT):
            p = POP[dT[i]]
            if p > 1:
                key = (p, -degT[i])
                if best is None or key < best[0]:
                    best = (key, "T", i)
        for i in range(nH):
            p = POP[dH[i]]
            if p > 1:
                key = (p, -degH[i])
                if best is None or key < best[0]:
                    best = (key, "H", i)
        if best is None:
            Tc = [SINGLE[dT[ti[uT.find(r)]]] for r in range(n)]
            Hc = [SINGLE[dH[hi[uH.find(r)]]] for r in range(n)]
            if grouping_ok(Tc, Hc) is not None:
                result["witness"] = (Tc, Hc)
                return True
            stats["leaves_bad"] += 1
            return False
        _, side, v = best
        doms = dT if side == "T" else dH
        used = 0
        for m in doms:
            if POP[m] == 1:
                used |= m
        dom = doms[v]
        vals = [1 << c for c in range(3) if (dom & used) >> c & 1]
        fresh = [1 << c for c in range(3) if (dom & ~used) >> c & 1]
        if fresh:
            vals.append(fresh[0])
        for val in vals:
            nT_, nH_ = list(dT), list(dH)
            (nT_ if side == "T" else nH_)[v] = val
            q = list(wT[v] if side == "T" else wH[v])
            if prop(nT_, nH_, q) and dfs(nT_, nH_):
                return True
        return False

    dT0, dH0 = [7] * nT, [7] * nH
    try:
        ok = prop(dT0, dH0, list(range(len(C)))) and dfs(dT0, dH0)
        stats["status"] = "FEASIBLE" if ok else "EXCLUDED"
    except TimeoutError:
        stats["status"] = "UNKNOWN"
    stats["witness"] = result.get("witness")
    return stats


def decide(ys, d, cap=5_000_000):
    cons = constraints(ys, d)
    uT, uH, steps, fatal = closure(cons)
    out = {"constraints": len(cons), "closure_steps": len(steps)}
    if fatal:
        out.update(status="EXCLUDED", how="closure", big_tclass=fatal[1])
        out["_steps"] = steps
        return out
    tsizes = sorted((uT.sz[uT.find(r)] for r in set(uT.find(r) for r in range(NRANK[0]))), reverse=True)
    out["max_tclass"] = tsizes[0]
    st = search(cons, uT, uH, cap=cap)
    out.update(status=st["status"], how="search", nodes=st["nodes"], tclasses=st["tclasses"],
               hclasses=st["hclasses"], pair_constraints=st["pair_constraints"], leaves_bad=st["leaves_bad"])
    out["_witness"] = st["witness"]
    return out


# ------------------------------------------------------------------ Arm X independent solver (explicit sigma_t domains)
PERMS = list(itertools.permutations(range(3)))


def sigma_solver(ys, d, cap=5_000_000):
    """Variables T[r], H[r] (all 82 ranks, no classes) and sigma_t (6-way domains per clock).
    Events T(y_p[t]) = sigma_t(H(y_p[t-d])) for t >= d. Branching on sigma_t first (most events), then ranks.
    Symmetry: H colors renamed so the first branched clock's sigma is the identity (any sigma can be absorbed by
    renaming H); T colors left free. Grouping checked at leaves. Returns status, nodes."""
    n = max(len(y) for y in ys)
    clocks = []
    for t in range(d, n):
        ev = sorted({(ys[p][t], ys[p][t - d]) for p in range(len(ys)) if t < len(ys[p])})
        clocks.append(ev)
    nc = len(clocks)
    byT = {}
    byH = {}
    for k, ev in enumerate(clocks):
        for a, b in ev:
            byT.setdefault(a, set()).add(k)
            byH.setdefault(b, set()).add(k)
    stats = {"nodes": 0}

    def prop(S, dT, dH, queue):
        inq = set(queue)
        while queue:
            k = queue.pop()
            inq.discard(k)
            s = S[k]
            changed = True
            touched = []
            while changed:
                changed = False
                ns = 0
                for pi in range(6):
                    if not s >> pi & 1:
                        continue
                    perm = PERMS[pi]
                    good = True
                    for a, b in clocks[k]:
                        hb = dH[b]
                        if not any((hb >> h & 1) and (dT[a] >> perm[h] & 1) for h in range(3)):
                            good = False
                            break
                    if good:
                        ns |= 1 << pi
                if ns == 0:
                    return False
                if ns != s:
                    s = ns
                for a, b in clocks[k]:
                    imgT = 0
                    preH = 0
                    for pi in range(6):
                        if s >> pi & 1:
                            perm = PERMS[pi]
                            for h in range(3):
                                if dH[b] >> h & 1 and dT[a] >> perm[h] & 1:
                                    imgT |= 1 << perm[h]
                                    preH |= 1 << h
                    if imgT == 0 or preH == 0:
                        return False
                    if imgT != dT[a]:
                        dT[a] = imgT; changed = True; touched.append(("T", a))
                    if preH != dH[b]:
                        dH[b] = preH; changed = True; touched.append(("H", b))
            S[k] = s
            for side, v in touched:
                for k2 in (byT.get(v, ()) if side == "T" else byH.get(v, ())):
                    if k2 not in inq and k2 != k:
                        inq.add(k2); queue.append(k2)
        return True

    def leafcheck(dT, dH):
        Tc = [SINGLE.get(dT[r]) for r in range(NRANK[0])]
        Hc = [SINGLE.get(dH[r]) for r in range(NRANK[0])]
        return grouping_ok(Tc, Hc) is not None

    order = sorted(range(nc), key=lambda k: -len(clocks[k]))

    def dfs(S, dT, dH, first):
        stats["nodes"] += 1
        if stats["nodes"] > cap:
            raise TimeoutError
        # pick an undecided clock with most events, else an undecided rank
        for k in order:
            if POP6(S[k]) > 1:
                vals = [1 << pi for pi in range(6) if S[k] >> pi & 1]
                if first:
                    vals = [v for v in vals if v == 1] or vals  # identity first; H renaming absorbs it
                    if 1 in [v for v in vals]:
                        vals = [1]
                for v in vals:
                    S2, dT2, dH2 = list(S), list(dT), list(dH)
                    S2[k] = v
                    if prop(S2, dT2, dH2, [k]) and dfs(S2, dT2, dH2, False):
                        return True
                return False
        for side in ("T", "H"):
            doms = dT if side == "T" else dH
            for r in range(NRANK[0]):
                if POP[doms[r]] > 1:
                    for c in range(3):
                        if doms[r] >> c & 1:
                            S2, dT2, dH2 = list(S), list(dT), list(dH)
                            (dT2 if side == "T" else dH2)[r] = 1 << c
                            q = list(byT.get(r, ()) if side == "T" else byH.get(r, ()))
                            if prop(S2, dT2, dH2, q) and dfs(S2, dT2, dH2, False):
                                return True
                    return False
        return leafcheck(dT, dH)

    S0 = [63] * nc
    dT0, dH0 = [7] * NRANK[0], [7] * NRANK[0]
    try:
        ok = prop(S0, dT0, dH0, list(range(nc))) and dfs(S0, dT0, dH0, True)
        stats["status"] = "FEASIBLE" if ok else "EXCLUDED"
    except TimeoutError:
        stats["status"] = "UNKNOWN"
    return stats


def POP6(m):
    return bin(m).count("1")
